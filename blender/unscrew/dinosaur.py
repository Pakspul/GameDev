"""The dinosaur for Unscrew's realism mode. The museum's dinosaur has been put together, the doors open in an hour, and there's one bone left over.

A Tyrannosaurus rex with her reading glasses on and a handbag on her little arm: OMA, 66 000 007 years old. She strides over a rock in the
hall of a museum, with a painted landscape behind her, scaffolding at her head and her tail, and staff everywhere who look for the place
of the last bone. Behind the hall is the front of the museum with a queue on its steps, and underneath are the depot, a museum for beetles
and an egg nobody knows about. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/dinosaur.blend and exports games/unscrew/real/dinosaur.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/dinosaur.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down from the foundation:
  * her bones have their screws up or sideways, away from the middle; nothing on the wall behind her points at her;
  * the wall comes apart from the street side: columns, outer layer, painted layer.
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
RND = random.Random(6607)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'bone': ('#f5e6c4', 0.72), 'bone_b': ('#d9c194', 0.8), 'gum': ('#8a6f52', 0.85), 'rock': ('#b7a48a', 0.95), 'sand': ('#e8cf9c', 0.98),
    'sky': ('#2f7c78', 0.95), 'sky_b': ('#4a9690', 0.95), 'hill': ('#c56d43', 0.95), 'hill_b': ('#dc8a55', 0.95), 'fern': ('#7fb05a', 0.9), 'lava': ('#ff9a3c', 0.5, 0, 0.8), 'sun': ('#ffe3a1', 0.9),
    'floor': ('#c98f55', 0.6), 'floor_b': ('#b97f48', 0.6), 'floor_c': ('#d7a067', 0.6), 'joint': ('#8a5f38', 0.9), 'tube': ('#ee7d35', 0.5), 'stone': ('#e6d9bf', 0.9), 'stone_b': ('#cdbd9f', 0.9), 'door': ('#2f5f58', 0.6), 'banner': ('#d8473d', 0.95),
    'slab': ('#cfc8bb', 0.95), 'soil': ('#a9764c', 0.95), 'soil_b': ('#93643f', 0.95), 'soil_c': ('#c08f62', 0.95), 'pebble': ('#b3aaa0', 0.9), 'paving': ('#c4bfb4', 0.95), 'brick': ('#a7604a', 0.95), 'brick_b': ('#955341', 0.95), 'mortar': ('#d9c3ab', 0.95), 'concrete': ('#a8a59c', 0.95),
    'black': ('#2b2a2e', 0.5), 'dark': ('#4a4f55', 0.7), 'iron': ('#3d4349', 0.55), 'white': ('#fbf8f0', 0.7), 'wood': ('#d7a565', 0.8), 'wood_b': ('#a9743f', 0.85), 'crate': ('#c9935a', 0.9), 'steel': ('#cdd5d9', 0.3, 0.6), 'brass': ('#e0b04c', 0.35, 0.6), 'red': ('#d8433f', 0.6), 'yellow': ('#f5c13c', 0.6), 'green': ('#5c9b52', 0.85), 'leaf': ('#79b45c', 0.9), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a9b0', 0.7), 'orange': ('#f08a3c', 0.7), 'navy': ('#39476b', 0.85), 'paper': ('#fdf8ea', 0.9), 'card': ('#cfa06c', 0.95), 'leather': ('#9a5a3a', 0.6), 'glass': ('#bfe2e6', 0.12, 0, 0, 0.28), 'lamp': ('#ffe2a0', 0.4, 0, 1.0),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a86e4b', 0.75), 'hair': ('#6d4a33', 0.9), 'grey': ('#c9c6c0', 0.9), 'ginger': ('#d3743a', 0.9), 'denim': ('#4f6f96', 0.9), 'overall': ('#4f86a8', 0.85), 'coat': ('#f4f1e8', 0.85),
    'cat': ('#e39a4e', 0.9), 'dog': ('#c58a52', 0.9), 'mouse': ('#a9a4a0', 0.9), 'mole': ('#5d5560', 0.95), 'pale': ('#f3e7d3', 0.9), 'hen': ('#fbf3e2', 0.9), 'hen_b': ('#b5673b', 0.9), 'comb': ('#e0403a', 0.6), 'beak': ('#f2a62f', 0.5), 'chick': ('#ffd84f', 0.85), 'dodo': ('#8296a6', 0.9), 'shell': ('#8fc7a6', 0.55), 'dino': ('#6fb35c', 0.8), 'bandage': ('#e9e0c8', 0.95), 'mammoth': ('#e3d2ad', 0.8),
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
# -y is the front. She walks along x with her head on the right; the wall stands behind her, and the street behind that.
GX0, GX1, GY0, GY1 = -4.6, 4.6, -3.6, 3.8
G0, G1, GR, FZ = 0.25, 0.5, 1.8, 2.15
ZF = FZ + GAP
WY, OUT = 1.7, -0.326                            # the wall: its painted face, and its outside
WX0, WX1, WT = -4.2, 3.0, 4.5
XM = (WX0 + WX1) / 2                             # the middle of the museum's front
DOOR = (XM - 0.78, XM + 0.78, FZ, 3.75)
PY = 2.75                                        # the edge of the landing, outside
DX, DY = 0.9, 0.8                                # the depot: its right and back walls
PZ = FZ + 0.3                                    # the top of her rock
FLOOR, SOIL, SLAB, STREET, ROCK, DEPOT = {}, {}, {}, {}, {}, {}
HALL = R.Wall('x', WY)
# These hide no screw: with one under everything, the hidden ones push those underneath the ground out of the most difficult levels
LOOSE = {'second_box', 'coffee_break', 'coffee_corner', 'dodo', 'early_suitcase', 'old_tortoise', 'tourist', 'first_in_line', 'grandpa', 'stone_hen', 'globe', 'jar_shelf', 'covered_one', 'breakfast', 'mummy_case', 'archivist', 'beetle_nanny', 'painter',
         'caretaker', 'fitter', 'surveyor', 'duster', 'dentist', 'empty_case', 'dino_crate', 'name_sign', 'watchman_boots'}


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(FLOOR, x, y), name, m, V(x, y, ZF), half, h, look, turn, **k)


def man(name, coat, legs, c, turn, h, hair, style, arms, extra=None, host=None, mc=0.0):
    """Somebody who stands at c. extra(d, k) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    def more(p, k):
        extra(lambda m, fn: deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4))), k)
    if host is not None and name not in LOOSE:
        anchor(host, V(*c) - Z * GAP, Z)
    return K.folk(B, name, coat, legs, V(*c), turn, h, hair, style, arms, more if extra else None, mc)


def closed(pts, n=3):
    """A closed line that bends softly through points of the plane."""
    m, out = len(pts), []
    for i in range(m):
        a, b, c, d = (Vector(pts[(i + k) % m]) for k in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def shrunk(loop, d):
    """The same loop, d further in."""
    n = len(loop)
    s = 1 if sum(loop[i].x * loop[(i + 1) % n].y - loop[(i + 1) % n].x * loop[i].y for i in range(n)) > 0 else -1
    out = []
    for i in range(n):
        t = (loop[(i + 1) % n] - loop[i - 1]).normalized()
        out.append(loop[i] + Vector((-t.y, t.x)) * (d * s))
    return out


def ellipse(x, y, a, b, n=12, tilt=0.0):
    c, s = math.cos(tilt * D2R), math.sin(tilt * D2R)
    return [Vector((x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c)) for t in (2 * PI * i / n for i in range(n))]


def plate(f, outline, holes, at, th, edge=0.045, coarse=2):
    """A flat bone with openings: outline and holes are loops in the plane, at(u, v, w) puts them in the world (w from -th at the back to 0 at the
    front), so a bone can curve. Its edges are round. The collision shape has no openings."""
    bm = bmesh.new()
    loops = [outline] + list(holes)
    rows = []
    for w, d in ((-th, edge), (-th + edge * 0.8, 0.0), (-edge * 0.8, 0.0), (0.0, edge)):
        rows.append([[bm.verts.new((p.x, p.y, w)) for p in shrunk(lp, d if k == 0 else -d)] for k, lp in enumerate(loops)])
    for a, b in zip(rows, rows[1:]):
        for u, v in zip(a, b):
            for i in range(len(u)):
                bm.faces.new((u[i], u[(i + 1) % len(u)], v[(i + 1) % len(u)], v[i]))
    for r in (rows[0], rows[-1]):
        es = [bm.edges.get((lp[i], lp[(i + 1) % len(lp)])) for lp in r for i in range(len(lp))]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for q in bm.faces:
        q.smooth = True
    for v in bm.verts:
        v.co = at(*v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    f.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    c = outline[::coarse]
    lo, hi = [[f.px.bm.verts.new(at(p.x, p.y, w)) for p in c] for w in (-th, 0.0)]
    fs = [f.px.bm.faces.new((lo[i], lo[(i + 1) % len(c)], hi[(i + 1) % len(c)], hi[i])) for i in range(len(c))]
    fs += [f.px.bm.faces.new(list(reversed(lo))), f.px.bm.faces.new(hi)]
    tri = bmesh.ops.triangulate(f.px.bm, faces=fs[-2:])['faces']
    bmesh.ops.recalc_face_normals(f.px.bm, faces=fs[:-2] + tri)
    return f


def shaft(sh, rows, side, seg=10):
    """A bone along a line: rows of (point, half width along side, half depth)."""
    ps = [Vector(r[0]) for r in rows]
    rings = []
    for i, (p, a, b) in enumerate(rows):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        s = (Vector(side) - t * t.dot(Vector(side))).normalized()
        w = t.cross(s)
        rings.append([Vector(p) + s * (a * math.cos(2 * PI * k / seg)) + w * (b * math.sin(2 * PI * k / seg)) for k in range(seg)])
    return K.loft(sh, rings, ends=True)


def long_bone(name, a, b, r0, r1, rm, side, screws, bend_=0.0, knobs=True):
    """A leg or an arm: thick ends, a thin middle, two knuckles at each end. side points outwards; screws = [(share of its length, minCx)]."""
    a, b, side = V(*a), V(*b), V(*side).normalized()
    t = (b - a).normalized()
    fwd = t.cross(side).normalized()
    pro = ((0.0, r0 * 0.7), (0.05, r0), (0.13, r0 * 0.95), (0.27, rm * 1.05), (0.5, rm), (0.73, rm * 1.05), (0.87, r1 * 0.92), (0.95, r1), (1.0, r1 * 0.7))
    rows = [(a.lerp(b, u) + fwd * (bend_ * math.sin(PI * u)), r * 0.86, r) for u, r in pro]
    f = Fine()
    f.look(lambda q: shaft(q, rows, side, 12))
    if knobs:
        for p, r, e in ((a, r0, 0.02), (b, r1, 0.98)):
            for s in (-1, 1):
                f.look(lambda q: q.blob(a.lerp(b, e) + side * (s * r * 0.5), (r * 0.62, r * 0.62, r * 0.62), seg=12, rings=8))  # noqa: B023
    shaft(f.px, [rows[0], rows[1], rows[3], rows[5], rows[7], rows[8]], side, 8)
    p = part(name, 'bone', f)
    for u, mc in screws:
        r = next(r1_ + (r2_ - r1_) * (u - u1_) / (u2_ - u1_) for (u1_, r1_), (u2_, r2_) in zip(pro, pro[1:]) if u1_ <= u <= u2_)
        o = a.lerp(b, u) + fwd * (bend_ * math.sin(PI * u))
        pad(p, o + side * (r * 0.86 - 0.02), side, 0.13, 0.05, mc)
    return p


def pad(p, o, n, r=0.13, h=0.05, mc=0.0, force=None, m='bone'):
    """A flat spot for a screw: a disc on o along n."""
    o, n = V(*o), V(*n).normalized()
    deco(p, m, Shape().cyl(o + n * (h / 2), r, h, axis=n, seg=16, bev=0.012))
    scr(p, o + n * h, n, not mc if force is None else force, mc)


# ===================================================================== the ground =====================================================================
def ground():
    xm, ym = 0.0, 0.1
    SLAB.update(R.slabs(B, 'slab', (GX0, xm, GX1), (GY0, ym, GY1), G0, G1))
    lo = G1 + 0.006
    e = 0.004
    # soil: the beetles' corner in front, the edge on the right, two blocks in the middle and two with the moles behind
    for x0, x1, y0, y1, den in ((DX, GX1, GY0, -2.35, (0, (0.24, 3.45, 0.66, 1.62))), (3.6, GX1, -2.35, DY, None), (GX0, 0.2, DY, 2.5, None), (0.2, GX1, DY, 2.5, None),
                                (GX0, 0.0, 2.5, GY1, (2, (0.75, 3.95, 0.66, 1.62))), (0.0, GX1, 2.5, GY1, (2, (0.7, 3.7, 0.66, 1.62)))):
        a, b, c, d = x0 + e * (x0 > GX0), x1 - e * (x1 < GX1), y0 + e * (y0 > GY0), y1 - e * (y1 < GY1)
        f = Fine()
        if den:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], den[0], lo, GR, *den[1], 0.86, step=0.062, even=True)
            yf, s = (c, 1) if den[0] == 0 else (d, -1)       # the burrow's walls without the steps of its grid
            (u0, u1, v0, v1), us = den[1], (lambda x: x - a) if den[0] == 0 else (lambda x: b - x)
            um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
            q_of = lambda v: (abs((us(v.co.x) - um) / hu) ** 3 + abs((v.co.z - vm) / hv) ** 3) ** (1 / 3)  # noqa: E731, B023
            deep = [v for v in f.bm.verts if 0.01 < s * (v.co.y - yf) < 0.95]
            for v in deep:                        # where the rim crosses an edge of the grid, the nearest end goes onto it
                for w in [h.other_vert(v) for h in v.link_edges]:
                    if q_of(w) > 1.002 and q_of(v) < 0.998:
                        o = v if 1 - q_of(v) < q_of(w) - 1 else w
                        k = 1 / q_of(o)
                        x_ = um + (us(o.co.x) - um) * k
                        o.co.x, o.co.z = a + x_ if den[0] == 0 else b - x_, vm + (o.co.z - vm) * k
            for v in deep:
                v.co.y = yf + s * 0.877 * (1 - max(0.0, 1 - max(0.0, 1 - q_of(v)) / 0.4) ** 3)
            rim = lambda v: abs(q_of(v) - 1) < 0.004  # noqa: E731, B023
            for h in {h for v in deep for h in v.link_faces if len(h.verts) == 4}:
                o = list(h.verts)
                for e_ in (0, 1):                 # folded along the rim, not across it
                    if rim(o[e_]) and rim(o[e_ + 2]) and not (rim(o[1 - e_]) or rim(o[3 - e_])):
                        bmesh.utils.face_split(h, o[e_], o[e_ + 2])
                        break
            for h in {h for v in deep for h in v.link_faces}:
                h.smooth = True
        else:
            bx(a, b, c, d, lo, GR, 0.32, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, stones=('pebble',))
                for t, mc in ((0.4, 0), (-0.4, 0.2)):
                    scr(p, V(xo, (c + d) / 2 + t, 1.15), X * s, not mc, mc)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = den[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('pebble',))  # noqa: B023
                scr(p, o + X * -s * (b - a - 0.18) + Z * 1.2, Y * s, True)
        if not den:
            anchor(R.host_at(SLAB, (x0 + x1) / 2 + 0.3, (y0 + y1) / 2), V((x0 + x1) / 2 + 0.3, (y0 + y1) / 2, G1), Z)
        else:
            for k in (0.12, 0.6):
                x, y = x0 + (x1 - x0) * k, (y0 + y1) / 2 + (0.35 if y0 < 0 else -0.4)
                anchor(R.host_at(SLAB, x, y), V(x, y, G1), Z)
    # in the soil behind the depot: what they'd find if they looked under their own floor
    p = R.host_at(SOIL, -2, 1.6)
    q = Shape()
    pts, rs = [], []
    for i in range(44):
        t = i / 43
        a = t * 5.2 * PI
        r = 0.07 + 0.42 * t ** 1.3
        pts.append(V(-2.6 + r * math.cos(a), 1.62 + r * math.sin(a), GR + 0.004))
        rs.append(0.022 + 0.07 * t)
    rope(q, pts, rs, 7)
    deco(p, 'pebble', q)
    # ----- the floor of the hall: herringbone in six pieces, with a brass edge
    ys = (GY0, -0.95, WY - OUT + 0.004)
    xs = (GX0, -1.55, 1.5, GX1)
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            a, b, c, d = x0 + e * (x0 > GX0), x1 - e * (x1 < GX1), y0 + e * (y0 > GY0), y1 - e
            t = part('floor', 'joint', bx(a, b, c, d, GR + 0.006, FZ, 0.5), bev=0.012)
            FLOOR[x0, x1, y0, y1] = t
            R.herringbone(B, t, (a + 0.05, b - 0.05, c + 0.05, d - 0.05), FZ, ('floor', 'floor_b', 'floor', 'floor_c'), RND, 0.62, 0.155)
            if j == 0:
                deco(t, 'floor_b', Shape().box(V(a, GY0 - 0.012, GR + 0.05), V(b, GY0 + 0.02, FZ - 0.09), 0.006))
                for u, mc in ((0.22, 0), (0.78, 0.12)):
                    scr(t, V(a + (b - a) * u, GY0 - 0.012, 1.975), -Y, not mc, mc)
            for xo, s in ((GX0, -1), (GX1, 1)):
                if xo in (x0, x1):
                    for u, mc in ((0.25, 0), (0.75, 0.2)):
                        scr(t, V(xo, c + (d - c) * u, 1.975), X * s, not mc, mc)
            for u in (0.3, 0.8):
                x, y = a + (b - a) * u, c + (d - c) * 0.72
                for reg in (SOIL,):
                    try:
                        anchor(R.host_at(reg, x, y), V(x, y, GR), Z)
                    except ValueError:
                        pass
    # ----- the street, the landing and its step
    for i, (x0, x1) in enumerate(((GX0, XM - 0.004), (XM + 0.004, GX1))):
        p = part('pavement', 'paving', bx(x0, x1, PY + 0.206, GY1, GR + 0.006, GR + 0.13, 0.4), bev=0.01)
        STREET[x0 - 0.01, x1 + 0.01, PY + 0.2, GY1] = p
        decal(deco(p, 'dark', K.joints(Shape(), x0, x1, PY + 0.21, GY1 - 0.004, GR + 0.13, 0.4, 0.3, 0.008, True)))
        for u, mc in ((0.12, 0), (0.6, 0.15)) if i == 0 else ((0.4, 0), (0.88, 0.15)):
            scr(p, V(x0 + (x1 - x0) * u, GY1, GR + 0.07) - Z * 0.0, Y, not mc, mc)
        anchor(R.host_at(SOIL, (x0 + x1) / 2, 3.3), V((x0 + x1) / 2, 3.4, GR), Z)
        a, b = (GX0, x1) if i == 0 else (x0, WX1 + 0.1)
        f = bx(a, b, WY - OUT + 0.006, PY, GR + 0.006, FZ, 0.4)
        f.box(V(a, PY + 0.001, GR + 0.006), V(b, PY + 0.2, FZ - 0.11), 0.0, step=0.4)
        p = part('landing', 'stone', f, bev=0.015)
        STREET[a - 0.01, b + 0.01, WY - OUT, PY] = p
        s = (-1, 1)[i]
        scr(p, V(XM + s * 0.42, 2.42, FZ), Z, True)
        scr(p, V(XM + s * 2.3, 2.52, FZ), Z, min_cx=0.1)
        if i == 0:
            scr(p, V(GX0, 2.4, 1.975), -X, min_cx=0.05)
        anchor(R.host_at(SOIL, (a + b) / 2, 2.4), V((a + b) / 2, 2.4, GR), Z)
        if i == 1:                                # grass beside the landing
            u0, u1 = b + 0.006, GX1
            q = part('lawn', 'green', bx(u0, u1, WY - OUT + 0.006, PY + 0.2, GR + 0.006, GR + 0.2, 0.3), bev=0.02)
            g = Shape()
            K.tufts(g, [V(RND.uniform(u0 + 0.05, u1 - 0.05), RND.uniform(2.1, PY + 0.1), GR + 0.2) for _ in range(50)], RND, (0.05, 0.12), 5, 0.012)
            deco(q, 'leaf', g)
            scr(q, V((u0 + u1) / 2, 2.35, GR + 0.2), Z, True)
            anchor(R.host_at(SOIL, (u0 + u1) / 2, 2.35), V((u0 + u1) / 2, 2.35, GR), Z)
            STREET[u0 - 0.001, u1 + 0.001, WY - OUT, PY + 0.2] = q


# ===================================================================== her rock =====================================================================
RX0, RX1, RY0, RY1 = -2.75, 1.95, -1.5, 0.85


def rock():
    r = random.Random(3)
    for i, (x0, x1) in enumerate(((RX0, -0.4), (-0.4, RX1))):
        for j, (y0, y1) in enumerate(((RY0, 0.05), (0.05, RY1))):
            a, b, c, d = x0 + 0.004 * i, x1 - 0.004 * (1 - i), y0 + 0.004 * j, y1 - 0.004 * (1 - j)
            f = Fine()
            bx(a, b, c, d, ZF, PZ - 0.012, 0.3, f)
            p = part('rock', 'rock', f, bev=0.06)
            ROCK[x0, x1, y0, y1] = p
            deco(p, 'sand', Shape().box(V(a + 0.07 * (1 - i), c + 0.07 * (1 - j), PZ - 0.04), V(b - 0.07 * i, d - 0.07 * j, PZ), 0.012))
            q = Shape()                           # loose stones along the edge
            for _ in range(7):
                x = r.uniform(a + 0.1, b - 0.1)
                k = r.uniform(0.05, 0.12)
                q.blob(V(x, (c if j == 0 else d) + r.uniform(-0.03, 0.03), ZF + k * 0.5), (k * 1.3, k, k * 0.8), seg=7, rings=5)
            deco(p, 'rock', q)
            xo, s = (a, -1) if i == 0 else (b, 1)
            scr(p, V(xo, (c + d) / 2, FZ + 0.172), X * s, True)
            scr(p, V((a + b) / 2 + 0.3 * s, c if j == 0 else d, FZ + 0.172), -Y if j == 0 else Y, min_cx=0.1)
            anchor(R.host_at(FLOOR, (a + b) / 2 + 0.2, (c + d) / 2), V((a + b) / 2 + 0.2, (c + d) / 2, FZ), Z)
    # footprints of somebody smaller: a hen's
    for reg, pts in ((ROCK[RX0, -0.4, RY0, 0.05], ((-2.4, -1.25), (-2.05, -1.15), (-1.72, -1.27))), (ROCK[-0.4, RX1, RY0, 0.05], ((0.5, -1.2), (0.85, -1.3), (1.2, -1.18), (1.55, -1.25)))):
        q = Shape()
        for x, y in pts:
            for t in (-0.5, 0, 0.5):
                R.quad(q, [V(x, y, PZ + 0.003), V(x + 0.13 * math.cos(t - 0.12), y + 0.13 * math.sin(t - 0.12), PZ + 0.003), V(x + 0.13 * math.cos(t + 0.12), y + 0.13 * math.sin(t + 0.12), PZ + 0.003)], Z)
        decal(deco(reg, 'gum', q))


# ===================================================================== her bones =====================================================================
SY = -0.3
SPINE = K.flowing([V(-4.42, -1.12, 5.5), V(-3.55, -0.72, 5.12), V(-2.5, -0.42, 5.0), V(-1.25, SY, 5.2), V(0.0, SY, 5.6), V(1.05, SY, 5.95), V(1.62, SY, 6.3), V(1.95, -0.32, 6.78), V(2.2, -0.4, 7.2)], [0.055, 0.1, 0.15, 0.2, 0.21, 0.2, 0.17, 0.16, 0.15], 8)
LEN = [0.0]
for a_, b_ in zip(SPINE[0], SPINE[0][1:]):
    LEN.append(LEN[-1] + (b_ - a_).length)


def spine_at(u):
    """Point, direction, up, side and radius at u along her spine, from the tip of her tail."""
    i = next((k for k in range(1, len(LEN)) if LEN[k] >= u), len(LEN) - 1)
    t = (u - LEN[i - 1]) / (LEN[i] - LEN[i - 1])
    p = SPINE[0][i - 1].lerp(SPINE[0][i], t)
    d = (SPINE[0][min(i + 1, len(LEN) - 1)] - SPINE[0][max(i - 2, 0)]).normalized()
    s = Z.cross(d).normalized()                   # to her left: -y is her right side
    return p, d, d.cross(s), s, SPINE[1][i - 1] + (SPINE[1][i] - SPINE[1][i - 1]) * t


def u_at_x(x):
    i = next(k for k in range(1, len(LEN)) if SPINE[0][k].x >= x)
    a, b = SPINE[0][i - 1], SPINE[0][i]
    return LEN[i - 1] + (LEN[i] - LEN[i - 1]) * (x - a.x) / (b.x - a.x)


def vertebra(u0, u1, high, wing, look='up', mc=0.0, tail=False):
    um, h = (u0 + u1) / 2, u1 - u0 - 0.014
    o, d, up, s, r = spine_at(um)
    fr = K.frame(o, d, s, up)
    f = Fine()
    f.look(lambda q: into(q, lambda g: K.loft(g, [[V(h * z, r * k * math.cos(2 * PI * i / 14), r * k * math.sin(2 * PI * i / 14)) for i in range(14)] for z, k in ((-0.5, 0.8), (-0.44, 1.0), (-0.3, 0.92), (0, 0.72), (0.3, 0.92), (0.44, 1.0), (0.5, 0.8))], ends=True), fr))
    into(f.px, lambda g: g.cyl(V(0, 0, 0), r * 0.98, h, axis=X, seg=10), fr)
    p = part('tail_bone' if tail else 'vertebra', 'bone', f)
    q = Shape()

    def fins(g):
        lean = -0.35 * high
        w = h * 0.3
        g.prism([V(-w, -0.045, r * 0.7), V(w, -0.045, r * 0.7), V(w * 0.8 + lean, -0.03, r + high), V(-w * 0.8 + lean, -0.03, r + high)], V(0, 0.09, 0), 0.02)
        for e in (-1, 1):
            if wing:
                shaft(g, [(V(0, e * r * 0.6, r * 0.45), 0.09, 0.05), (V(-0.03, e * (r + wing * 0.6), r * 0.6), 0.065, 0.04), (V(-0.05, e * (r + wing), r * 0.62), 0.075, 0.045)], X, 7)
        if tail and high > 0.05:
            g.prism([V(-0.05, -0.03, -r * 0.8), V(0.05, -0.03, -r * 0.8), V(-0.06, -0.02, -r - high * 0.9), V(-0.16, -0.02, -r - high * 0.8)], V(0, 0.06, 0), 0.012)
    into(q, fins, fr)
    deco(p, 'bone', q)
    if look == 'up':
        pad(p, fr @ V(-0.35 * high, 0, r + high - 0.02), up, 0.13, 0.05, mc)
    else:
        e = -1 if look == 'front' else 1
        pad(p, fr @ V(0, e * (r * 0.72 - 0.0), 0), s * e, 0.13, max(0.05, wing * 0.9), mc)
    return p, fr, r


def backbone():
    out = {}
    uh, us = u_at_x(-1.62), u_at_x(1.08)
    # the tail, thinner and thinner
    n = 7
    cuts = [uh * (k / n) for k in range(n + 1)]
    for k in range(n):
        t = k / (n - 1)
        vertebra(cuts[k], cuts[k + 1], 0.02 + 0.3 * t - 0.12 * (k == 6), 0.0 if k < 2 else 0.05 + 0.22 * t, 'front' if k % 2 else 'up', 0.0, True)
    # the hip and the back
    n = 5
    for k in range(n):
        a, b = uh + (us - uh) * k / n, uh + (us - uh) * (k + 1) / n
        out['back', k] = vertebra(a, b, (0.42, 0.28, 0.42, 0.28, 0.42)[k], 0.22)
    # the neck
    n = 4
    for k in range(n):
        a, b = us + (LEN[-1] - us) * k / n, us + (LEN[-1] - us) * (k + 1) / n
        out['neck', k] = vertebra(a, b, 0.2 - 0.02 * k, 0.12, 'up' if k % 2 else 'front')
    return out


def rib(name, x, s, low, out_, k, mc=0.0):
    """One rib: from her backbone out, down, and forward to her belly. s: -1 her right side (the camera's), 1 her left."""
    o, d, up, side, r = spine_at(u_at_x(x))
    pts = [V(x - 0.02, SY + s * (r + 0.03), o.z + 0.05), V(x - 0.05, SY + s * (r + 0.24), o.z + 0.04), V(x - 0.09, SY + s * out_ * 0.82, o.z - 0.22), V(x - 0.08, SY + s * out_, o.z - 0.68), V(x + 0.02, SY + s * out_ * 0.86, (o.z - 0.68) * 0.45 + low * 0.55), V(x + 0.17, SY + s * out_ * 0.42, low)]
    P, W = K.flowing(pts, [0.06, 0.075, 0.075, 0.075, 0.068, 0.055], 3)
    f = Fine()
    f.look(lambda q: shaft(q, [(p, w * 1.12, w * 0.72) for p, w in zip(P, W)], X, 8))
    shaft(f.px, [(p, w * 1.12, w * 0.72) for p, w in list(zip(P, W))[::3]], X, 6)
    p = part(name, 'bone', f)
    i = (6, 10)[k % 2]
    q = P[i]
    n = V(0, s, 0.0 if i == 10 else 0.6).normalized()
    pad(p, q + n * 0.02, n, 0.13, 0.05, mc)
    return P


def ribs():
    for k in range(6):
        x = -0.74 + 0.36 * k
        t = k / 5
        for s in (-1, 1):
            rib('rib', x, s, 4.62 - 0.62 * math.sin(PI * min(1, t * 0.72 + 0.1)), (0.5, 0.7, 0.87, 0.94, 0.92, 0.82)[k], k)
    # the breastbone, which holds the ribs together below
    f = Fine()
    pts = [(V(-0.45, SY, 4.24), 0.07, 0.05), (V(0.1, SY, 3.98), 0.12, 0.06), (V(0.7, SY, 3.93), 0.15, 0.07), (V(1.2, SY, 4.06), 0.17, 0.07), (V(1.5, SY, 4.3), 0.1, 0.06)]
    f.look(lambda q: shaft(q, pts, Y, 12))
    shaft(f.px, pts, Y, 8)
    p = part('breastbone', 'bone', f)
    pad(p, V(1.52, SY, 4.3), V(1, 0, 0.15), 0.13, 0.05)


def hips():
    c = V(-1.25, SY, 5.1)
    for s in (-1, 1):
        # the fan of the hip bone
        f = Fine()
        ol = closed([(-0.95, 0.1), (-0.78, 0.38), (-0.35, 0.52), (0.15, 0.5), (0.6, 0.3), (0.72, 0.02), (0.5, -0.16), (0.24, -0.2), (0.2, -0.42), (-0.12, -0.44), (-0.2, -0.22), (-0.55, -0.16)], 3)
        at = lambda u, v, w: c + V(u, s * (0.34 + w + 0.08 * (1 - (v / 0.5) ** 2)), v)  # noqa: E731, B023
        plate(f, ol, [ellipse(0.04, -0.16, 0.11, 0.11, 12)], at, 0.13, 0.04)
        p = part('hip', 'bone', f)
        q = Shape()
        for a in (-0.55, -0.25, 0.1, 0.42):      # ridges
            shaft(q, [(at(a * 0.55, 0.02, 0.0), 0.03, 0.02), (at(a, 0.36, 0.01), 0.045, 0.03)], X, 6)
        deco(p, 'bone_b', q)
        pad(p, at(-0.42, 0.18, 0.0), Y * s, 0.13, 0.05)
    # two bones that point down: one ends in a boot
    for name, pts, n, scr_u in (('pubis', [(V(-1.05, SY, 4.72), 0.1, 0.1), (V(-0.85, SY, 4.3), 0.07, 0.08), (V(-0.66, SY, 3.95), 0.07, 0.08), (V(-0.6, SY, 3.84), 0.08, 0.17), (V(-0.6, SY, 3.74), 0.06, 0.15)], X, 1), ('ischium', [(V(-1.5, SY, 4.75), 0.1, 0.1), (V(-1.85, SY, 4.4), 0.06, 0.07), (V(-2.2, SY, 4.12), 0.05, 0.06), (V(-2.32, SY, 4.03), 0.05, 0.05)], -X, 1)):
        f = Fine()
        f.look(lambda q: shaft(q, pts, Y, 10))  # noqa: B023
        shaft(f.px, pts, Y, 8)
        p = part(name, 'bone', f)
        o = pts[scr_u][0]
        nn = (V(0.55, 0, 0.3) if name == 'pubis' else V(-0.45, 0, -0.5)).normalized()
        pad(p, o + nn * 0.05, nn, 0.13, 0.05)


def leg(s, hip, knee, ankle, toe, tag):
    side = V(0.0, s, 0.0)
    long_bone('thigh_bone', hip, knee, 0.24, 0.22, 0.125, side, ((0.3, 0),), -0.06)
    p = long_bone('shin_bone', V(*knee) + V(-0.03, 0, -0.2), ankle, 0.21, 0.15, 0.1, side, ((0.18, 0), (0.7, 0.25)), 0.03)
    a, b = V(*knee) + V(-0.12, s * 0.12, -0.28), V(*ankle) + V(-0.06, s * 0.1, 0.1)      # the thin one beside it
    deco(p, 'bone_b', shaft(Shape(), [(a, 0.06, 0.06), (a.lerp(b, 0.2), 0.035, 0.035), (b, 0.03, 0.03)], side, 7))
    f = Fine()                                    # the long foot
    m0, m1 = V(*ankle) + V(0.02, 0, -0.15), V(*toe) + V(0, 0, 0.12)
    f.look(lambda q: [shaft(q, [(m0 + side * (0.075 * e), 0.06, 0.075), (m0.lerp(m1, 0.4) + side * (0.075 * e), 0.05, 0.06), (m1 + side * (0.12 * e), 0.075, 0.08)], side, 8) for e in (-1, 0, 1)])
    shaft(f.px, [(m0, 0.13, 0.08), (m1, 0.19, 0.09)], side, 8)
    p = part('foot_bone', 'bone', f)
    pad(p, m0.lerp(m1, 0.42) + side * 0.12, side, 0.13, 0.05)
    f = Fine()                                    # and the toes
    t = V(*toe)
    f.px.box(V(t.x - 0.2, t.y - 0.3, PZ + GAP), V(t.x + 0.5, t.y + 0.3, PZ + 0.2), 0)

    def toes(q):
        for a in (-0.42, 0.0, 0.42):
            e = V(math.cos(a), math.sin(a), 0)
            L = 0.62 if a == 0 else 0.52
            for u0, u1, r in ((0.0, 0.3, 0.085), (0.3, 0.55, 0.075), (0.55, 0.76, 0.065)):
                k0, k1 = t + e * (L * u0 + 0.03) + Z * (0.1 - 0.02 * u0), t + e * (L * u1) + Z * (0.1 - 0.02 * u1)
                shaft(q, [(k0, r, r), (k0.lerp(k1, 0.5), r * 0.72, r * 0.72), (k1, r * 0.95, r * 0.95)], Y, 8)
        q.blob(t + V(-0.03, 0, 0.1), (0.13, 0.2, 0.1), seg=14, rings=8)
        shaft(q, [(t + V(-0.06, 0, 0.12), 0.05, 0.05), (t + V(-0.2, -s * 0.1, 0.08), 0.045, 0.04)], Y, 7)
    f.look(toes)
    p = part('toes', 'bone', f)
    q = Shape()
    for a in (-0.42, 0.0, 0.42):
        e = V(math.cos(a), math.sin(a), 0)
        L = 0.62 if a == 0 else 0.52
        rope(q, *K.flowing([t + e * (L * 0.78) + Z * 0.09, t + e * (L * 0.95) + Z * 0.1, t + e * (L * 1.14) + Z * 0.02], [0.062, 0.05, 0.008], 2), seg=7)
    deco(p, 'gum', q)
    pad(p, t + V(0.3, 0, 0.14), Z, 0.13, 0.05)
    anchor(R.host_at(ROCK, t.x + 0.32, t.y), V(t.x + 0.32, t.y, PZ), Z)


def shoulders():
    for s in (-1, 1):
        f = Fine()                                # the shoulder blade, along the ribs
        ol = closed([(-0.62, 0.62), (-0.42, 0.72), (-0.1, 0.4), (0.18, 0.05), (0.34, -0.2), (0.3, -0.45), (0.08, -0.5), (-0.06, -0.3), (-0.12, -0.05), (-0.42, 0.36)], 3)
        c = V(1.42, SY + s * 1.0, 5.2)
        at = lambda u, v, w: c + V(u, s * (w - 0.28 * max(0, v) - 0.1 * abs(min(0, v))), v)  # noqa: E731, B023
        plate(f, ol, [ellipse(0.16, -0.27, 0.05, 0.05, 8)], at, 0.11, 0.035)
        p = part('shoulder_blade', 'bone', f)
        pad(p, at(0.02, 0.04, -0.02), V(0, s, 0.22), 0.13, 0.05)
        # the little arm
        e = V(1.62, SY + s * 1.12, 4.78)
        el, wr = V(1.5, SY + s * 1.2, 4.32), V(1.98, SY + s * 1.12, 4.28)
        long_bone('upper_arm', e, el, 0.095, 0.085, 0.055, V(0, s, 0), ((0.1, 0),), 0.0)
        f = Fine()
        f.look(lambda q: [shaft(q, [(el + V(0.04, 0, e_ * 0.035), 0.05, 0.05), (el.lerp(wr, 0.5) + Z * (e_ * 0.045), 0.035, 0.035), (wr + Z * (e_ * 0.03), 0.045, 0.045)], Y, 7) for e_ in (-1, 1)])  # noqa: B023
        shaft(f.px, [(el + X * 0.04, 0.07, 0.09), (wr, 0.06, 0.08)], Y, 6)
        p = part('forearm', 'bone', f)
        pad(p, el.lerp(wr, 0.9) + Y * (s * 0.05), Y * s, 0.13, 0.05)
        q, g = Shape(), Shape()
        for a in (-0.5, 0.35):
            k0, k1, k2, k3 = wr, wr + V(0.16, s * 0.02, 0.1 * a), wr + V(0.27, 0, 0.12 * a - 0.08), wr + V(0.3, 0, 0.12 * a - 0.25)
            rope(q, [k0, k1, k2], [0.05, 0.036, 0.04], 7)
            rope(g, [k2, k2.lerp(k3, 0.5) + X * 0.02, k3], [0.042, 0.03, 0.006], 7)
        deco(p, 'bone', q)
        deco(p, 'gum', g)


# ===================================================================== her head =====================================================================
HM = Matrix.Translation(V(2.12, -0.42, 6.86)) @ Matrix.Rotation(-15 * D2R, 4, 'Z') @ Matrix.Rotation(4 * D2R, 4, 'Y')
JM = HM @ Matrix.Translation(V(0.16, 0, -0.1)) @ Matrix.Rotation(19 * D2R, 4, 'Y')
HX = lambda x, y, z: HM @ V(x, y, z)  # noqa: E731


def half_wide(x, z=0.0):
    return 0.5 - 0.28 * K.soft((x - 0.55) / 1.5) - 0.13 * max(0, z) ** 2


def head():
    Q = HM.to_3x3()
    ol = closed([(0.1, -0.1), (0.42, -0.1), (0.78, -0.01), (1.2, 0.0), (1.7, 0.0), (2.05, 0.05), (2.2, 0.24), (2.2, 0.52), (2.06, 0.74), (1.7, 0.88), (1.32, 0.95), (1.02, 1.06), (0.78, 1.14), (0.45, 1.12), (0.16, 1.02), (0.05, 0.78), (0.13, 0.5), (0.03, 0.2)], 3)
    holes = [ellipse(1.95, 0.56, 0.12, 0.085, 12, -25), ellipse(1.74, 0.36, 0.05, 0.06, 8), closed([(1.02, 0.27), (1.5, 0.25), (1.62, 0.42), (1.42, 0.66), (1.12, 0.72)], 3), closed([(0.8, 0.98), (0.64, 0.84), (0.66, 0.6), (0.74, 0.36), (0.82, 0.6), (0.94, 0.84)], 3), closed([(0.38, 0.9), (0.24, 0.72), (0.27, 0.42), (0.24, 0.18), (0.44, 0.16), (0.5, 0.45), (0.53, 0.75)], 3)]
    for s in (-1, 1):
        at = lambda u, v, w: HX(u, s * (half_wide(u, v) + w), v)  # noqa: E731, B023
        f = Fine()
        plate(f, ol, holes, at, 0.13, 0.042)
        p = part('skull_side', 'bone', f)
        q = Shape()                               # teeth, big and small
        for i, x in enumerate((0.98, 1.12, 1.26, 1.42, 1.57, 1.72, 1.85, 1.97, 2.08)):
            L = (0.2, 0.26, 0.31, 0.25, 0.34, 0.27, 0.3, 0.2, 0.16)[i]
            o = V(x, s * (half_wide(x) - 0.065), 0.03)
            pts = [HM @ (o + V(-0.06 * t * t, 0, -L * t)) for t in (0, 0.35, 0.7, 1.0)]
            if i == 4 and s < 0:
                deco(p, 'brass', rope(Shape(), pts, [0.062, 0.056, 0.036, 0.006], 8))
            else:
                rope(q, pts, [0.058, 0.052, 0.034, 0.006], 7)
        deco(p, 'white', q)
        q = Shape()                               # a ridge along her cheek, a horn over her eye
        shaft(q, [(at(0.3, 0.02, 0.0), 0.05, 0.03), (at(0.7, 0.13, 0.01), 0.04, 0.03), (at(1.2, 0.13, 0.005), 0.035, 0.022), (at(1.9, 0.15, 0.0), 0.03, 0.02)], Z, 7)
        q.blob(at(0.86, 1.05, 0.0), (0.13, 0.06, 0.07), seg=12, rings=7)
        deco(p, 'bone_b', q)
        pad(p, at(1.82, 0.14, 0.0), Q @ V(0.18, s, 0), 0.13, 0.05)
        pad(p, at(0.62, 0.2, 0.0), Q @ V(0, s, 0), 0.13, 0.05, 0.1)
    # the roof of her snout, down to the front
    path = [(0.98, 1.08), (1.3, 0.96), (1.7, 0.89), (2.03, 0.76), (2.2, 0.55), (2.23, 0.26), (2.12, 0.05)]

    def roof(pts, w_, th, lift):
        rows = []
        n = len(pts)
        for i, (x, z) in enumerate(pts):
            tx, tz = pts[min(i + 1, n - 1)][0] - pts[max(i - 1, 0)][0], pts[min(i + 1, n - 1)][1] - pts[max(i - 1, 0)][1]
            L = math.hypot(tx, tz)
            nx, nz = -tz / L, tx / L
            w = half_wide(x, z) - 0.135 + w_
            rows.append([HX(x + nx * (h + lift * (1 - (y / w) ** 2)), y, z + nz * (h + lift * (1 - (y / w) ** 2))) for y, h in [(w * k, 0.0) for k in (-1, -0.6, 0, 0.6, 1)] + [(w * k, -th) for k in (1, 0, -1)]])
        return rows
    f = Fine()
    rows = roof([(q.x, q.z) for q in K.flowing([V(x, 0, z) for x, z in path], 0.1, 2)[0]], 0.0, 0.1, 0.05)
    f.look(lambda q: K.loft(q, rows))
    K.loft(f.px, rows[::2])
    p = part('snout', 'bone', f)
    q = Shape()
    for x, z in ((1.15, 1.06), (1.36, 0.99), (1.56, 0.965), (1.76, 0.92)):
        q.blob(HX(x, 0.0, z), (0.09, 0.07, 0.04), seg=9, rings=5)
    deco(p, 'bone_b', q)
    pad(p, HX(1.98, 0, 0.83), Q @ V(0.35, 0, 1), 0.13, 0.05)
    # the lid: under it is what she thinks with
    f = Fine()
    rows = roof([(0.06, 0.92), (0.16, 1.04), (0.45, 1.13), (0.75, 1.15), (0.965, 1.085)], 0.0, 0.16, 0.05)
    f.look(lambda q: K.loft(q, rows))
    K.loft(f.px, rows)
    p = part('skull_lid', 'bone', f)
    pad(p, HX(0.55, 0, 1.185), Q @ V(0, 0, 1), 0.13, 0.05)
    # the back of it, and a floor
    f = Fine()
    f.look(lambda q: K.loft(q, [[HX(x, y * w, z) for y, z in ((-1, 0.1), (1, 0.1), (1, 0.62), (0.7, 0.86), (-0.7, 0.86), (-1, 0.62))] for x, w in ((0.0, 0.3), (0.1, 0.33))], smooth=False))
    K.loft(f.px, [[HX(x, y * w, z) for y, z in ((-1, 0.1), (1, 0.1), (1, 0.62), (0.7, 0.86), (-0.7, 0.86), (-1, 0.62))] for x, w in ((0.0, 0.3), (0.1, 0.33))])
    p = part('skull_back', 'bone', f)
    pad(p, HX(0.0, 0, 0.62), Q @ V(-1, 0, 0), 0.13, 0.05)
    f = Fine()
    fl = [(0.14, 0.33), (0.7, 0.3), (1.3, 0.24), (2.0, 0.1)]
    out = [HX(x, -w, 0.03) for x, w in fl] + [HX(x, w, 0.03) for x, w in reversed(fl)]
    f.prism(out, Q @ V(0, 0, 0.06), 0.0)
    p = part('skull_floor', 'wood', f)
    q = Shape()
    for x in (0.4, 0.66, 0.92, 1.18, 1.44, 1.7):
        q.box(V(x - 0.006, -0.22, 0.09), V(x + 0.006, 0.22, 0.094), 0, HM)
    deco(p, 'wood_b', q)
    scr(p, HX(1.25, 0, 0.09), Q @ V(0, 0, 1), True)
    return p


def jaw():
    Q = JM.to_3x3()
    ol = closed([(0.0, 0.1), (-0.04, -0.12), (0.3, -0.27), (0.8, -0.3), (1.4, -0.25), (1.82, -0.24), (2.0, -0.1), (1.96, 0.04), (1.4, 0.0), (0.85, 0.04), (0.55, 0.15), (0.25, 0.2)], 3)
    out = []
    for s in (-1, 1):
        at = lambda u, v, w: JM @ V(u, s * (half_wide(u + 0.12) - 0.035 + w), v)  # noqa: E731, B023
        f = Fine()
        plate(f, ol, [ellipse(0.52, -0.06, 0.13, 0.06, 10, 8)], at, 0.13, 0.04)
        p = part('jaw', 'bone', f)
        q = Shape()
        for i, x in enumerate((0.86, 1.0, 1.15, 1.3, 1.45, 1.6, 1.75, 1.88)):
            L = (0.15, 0.19, 0.22, 0.18, 0.24, 0.2, 0.24, 0.16)[i]
            o = V(x, s * (half_wide(x + 0.12) - 0.1), -0.02)
            rope(q, [JM @ (o + V(-0.05 * t * t, 0, L * t)) for t in (0, 0.35, 0.7, 1.0)], [0.052, 0.046, 0.03, 0.006], 7)
        deco(p, 'white', q)
        pad(p, at(0.82, -0.17, 0), Q @ V(0, s, 0), 0.13, 0.05)
        pad(p, at(1.5, -0.13, 0), Q @ V(0.12, s, 0), 0.13, 0.05, 0.1)
        out.append(p)
    return out


def posts():
    """What keeps her up."""
    for x, z, name in ((-1.32, 4.98, 'hip_post'), (0.72, 3.86, 'chest_post')):
        f = Fine()
        f.px.box(V(x - 0.18, SY - 0.18, PZ + GAP), V(x + 0.18, SY + 0.18, PZ + 0.16), 0)
        f.px.cyl(V(x, SY, (PZ + 0.17 + z) / 2), 0.05, z - PZ - 0.17, seg=8)
        f.look(lambda q: q.cyl(V(x, SY, PZ + GAP + 0.04), 0.2, 0.08, seg=20, bev=0.01).cyl(V(x, SY, (PZ + z) / 2), 0.045, z - PZ - 0.02, seg=10).cyl(V(x, SY, PZ + 0.13), 0.09, 0.14, seg=14).cyl(V(x, SY, 3.4), 0.075, 0.12, seg=12))  # noqa: B023
        p = part(name, 'iron', f)
        pad(p, V(x, SY - 0.06, 3.4), -Y, 0.14, 0.08, m='iron')
        anchor(R.host_at(ROCK, x, SY - 0.2), V(x, SY, PZ), Z)


# ===================================================================== the wall and the front of the museum =====================================================================
def strips(host, m, u0, u1, z0, top, d, hole=None, step=0.14, low=None):
    """A painted shape on the wall between z0 and the line top(u), in upright strips, cut out round a hole."""
    q = Shape()
    n = max(1, round((u1 - u0) / step))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        lo = low((a + b) / 2) if low else z0
        if hole and b > hole[0] - 0.01 and a < hole[1] + 0.01:
            lo = max(lo, hole[3])
        ta, tb = max(lo, min(top(a), WT - 0.02)), max(lo, min(top(b), WT - 0.02))
        if max(ta, tb) - lo > 0.01:
            R.quad(q, [HALL.at(a, d, lo), HALL.at(b, d, lo), HALL.at(b, d, tb), HALL.at(a, d, ta)], -Y)
    if q.bm.faces:
        decal(deco(host, m, q))
    else:
        q.bm.free()


def mural(p, u0, u1, hole):
    """A landscape of long ago: haze, hills, a volcano that smokes, ferns."""
    a, b = u0 + 0.006, u1 - 0.006
    far = lambda u: 3.0 + 0.16 * math.sin(u * 1.7 + 0.4) + 0.1 * math.sin(u * 4.1)  # noqa: E731
    near = lambda u: 2.62 + 0.1 * math.sin(u * 2.3 + 1) + 0.05 * math.sin(u * 7)  # noqa: E731
    strips(p, 'sky_b', a, b, FZ + 0.02, lambda u: 3.86 + 0.1 * math.sin(u * 1.1 + 2), 0.003, hole)
    strips(p, 'hill_b', a, b, FZ + 0.02, far, 0.006, hole)
    for c, h, w in ((-3.05, 1.6, 1.25), (2.2, 1.45, 1.1)):
        cone = lambda u: 2.5 + h * max(0.0, 1 - abs(u - c) / w) ** 1.35 if abs(u - c) > 0.13 else 2.5 + h * max(0.0, 1 - 0.13 / w) ** 1.35 - 0.03  # noqa: E731, B023
        lo, hi = max(a, c - w), min(b, c + w)
        if hi - lo > 0.2:
            strips(p, 'hill', lo, hi, FZ + 0.02, cone, 0.009, hole, 0.09)
            if a < c < b:
                tp = cone(c)
                strips(p, 'lava', c - 0.13, c + 0.13, tp - 0.3, lambda u: tp + 0.005, 0.0125, None, 0.022, lambda u: tp - 0.1 - 0.4 * max(0, math.cos((u - c) * 34 + 0.5)) ** 0.7 * (1 - 2.5 * abs(u - c)))  # noqa: B023
                q = Shape()
                for k in range(5):
                    q.cyl(HALL.at(c + 0.05 + 0.13 * k, 0.002, min(tp + 0.13 + 0.09 * k, WT - 0.16)), 0.1 + 0.018 * k, 0.012 + 0.002 * k, axis=Y, seg=16)
                deco(p, 'white', q)
    strips(p, 'fern', a, b, FZ + 0.02, near, 0.012, hole)
    q = Shape()                                   # ferns and palms
    r = random.Random(round(u0 * 10))
    for k in range(round((b - a) * 3.2)):
        u = a + 0.25 + (b - a - 0.5) * (k + 0.5) / round((b - a) * 3.2)
        if hole and hole[0] - 0.3 < u < hole[1] + 0.3:
            continue
        z = near(u) + r.uniform(-0.18, 0.05)
        s = r.uniform(0.2, 0.36)
        for j in range(5):
            t = (j - 2) * 0.55 + PI / 2
            e, f = V(math.cos(t), 0, math.sin(t)), V(-math.sin(t), 0, math.cos(t))
            o = HALL.at(u, 0.015, z)
            R.quad(q, [o, o + e * s * 0.5 + f * s * 0.14, o + e * s, o + e * s * 0.5 - f * s * 0.14], -Y)
    if q.bm.faces:
        decal(deco(p, 'leaf', q))
    else:
        q.bm.free()


def museum():
    z0 = ZF
    cuts = (WX0, -1.75, 0.55, WX1)
    for i, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        a, b = u0 + 0.003 * (i > 0), u1 - 0.003 * (i < 2)
        hole = DOOR if i == 1 else None
        p = HALL.slab(B, 'painted_wall', 'sky', a, b, -0.16, 0, z0, WT, hole)
        mural(p, a, b, hole)
        deco(p, 'wood_b', HALL.box(Shape(), a, DOOR[0] - 0.09 if hole else b, 0, 0.03, z0, z0 + 0.14, 0.006))
        if hole:
            deco(p, 'wood_b', HALL.box(Shape(), DOOR[1] + 0.09, b, 0, 0.03, z0, z0 + 0.14, 0.006))
            R.casing(B, p, HALL, DOOR, 'wood_b', 0.0, 0.09)
            deco(p, 'green', HALL.box(Shape(), XM - 0.36, XM + 0.36, 0, 0.06, 3.96, 4.18, 0.012))
            R.words(B, p, 'white', 'UITGANG', HALL.at(XM, 0.062, 4.07), -Y, 0.11, 0.012, 0.004)
        q = HALL.slab(B, 'stone_wall', 'stone', a, b, OUT, -0.166, z0, WT, hole)
        if not hole:
            R.masonry(B, q, HALL.at(b, OUT, z0), -X, b - a, Y, z0, WT - 0.02, 0.62, 0.29, ('stone_b',), 'stone_b', 0.18, None, 0.014, 5 + i)
        else:
            R.casing(B, q, HALL, DOOR, 'stone_b', OUT, 0.11, side=-1)
        for u, z, mc in (((-2.9, 3.98, 0), (-3.52, 3.2, 0.1)), None, ((2.24, 3.6, 0), (2.24, 2.7, 0.1)))[i] if not hole else ((a + 0.19, 3.3, 0), (b - 0.19, 3.3, 0.1)):
            scr(q, HALL.at(u, OUT, z), Y, not mc, mc)
        for u in ((a + 0.45, b - 0.45) if not hole else (XM,)):
            anchor(p, HALL.at(u, -0.16, 4.15 if hole else 3.5), Y)
    for i, s in enumerate((-1, 1)):               # what covers the top
        a, b = sorted((XM + s * 0.003, XM + s * (WX1 - XM + 0.05)))
        p = part('coping', 'stone', bx(a, b, 1.6, WY - OUT + 0.03, WT + GAP, WT + 0.17, 0.4), bev=0.02)
        for u, mc in ((0.35, 0), (0.75, 0.1)):
            scr(p, V(XM + s * (WX1 - XM) * u, 1.8, WT + 0.17), Z, not mc, mc)
        # the doors: green outside as well
        a, b = sorted((XM + s * 0.004, XM + s * 0.772))
        f = Fine()
        HALL.box(f, a, b, -0.2, -0.1, FZ + 0.012, DOOR[3] - 0.008, step=0.4)
        p = part('museum_door', 'door', f, bev=0.01)
        for d0, d1 in ((-0.1, -0.075), (-0.225, -0.2)):
            q = Shape()
            for v0, v1 in ((2.3, 2.75), (2.85, 3.62)):
                for lo, hi in ((v0, v0 + 0.05), (v1 - 0.05, v1)):
                    HALL.box(q, a + 0.1, b - 0.1, d0, d1, lo, hi, 0.006)
                for lo, hi in ((a + 0.1, a + 0.15), (b - 0.15, b - 0.1)):
                    HALL.box(q, lo, hi, d0, d1, v0 + 0.05, v1 - 0.05, 0.006)
            deco(p, 'door', q)
        deco(p, 'brass', Shape().cyl(HALL.at(XM + s * 0.1, -0.25, 2.95), 0.03, 0.36, seg=10).cyl(HALL.at(XM + s * 0.1, -0.06, 2.95), 0.03, 0.36, seg=10))
        scr(p, HALL.at(XM + s * 0.45, -0.2, 3.25), Y, True)
        scr(p, HALL.at(XM + s * 0.45, -0.2, 2.5), Y, min_cx=0.2)
    # ----- columns
    cy = 2.45
    for x in (XM - 3.25, XM - 1.35, XM + 1.35, XM + 3.25):
        f = Fine()
        f.px.box(V(x - 0.22, cy - 0.22, ZF), V(x + 0.22, cy + 0.22, 4.2), 0)
        f.look(lambda q: K.loft(q, [[V(x + r * (1 - 0.09 * (k % 2)) * math.cos(2 * PI * k / 28), cy + r * (1 - 0.09 * (k % 2)) * math.sin(2 * PI * k / 28), z) for k in range(28)] for z, r in ((ZF + 0.14, 0.2), (3.0, 0.195), (3.96, 0.165))], smooth=False))  # noqa: B023
        f.look(lambda q: q.box(V(x - 0.25, cy - 0.25, ZF), V(x + 0.25, cy + 0.25, ZF + 0.09), 0.015).cyl(V(x, cy, ZF + 0.12), 0.225, 0.07, seg=24, bev=0.02).cyl(V(x, cy, 4.0), 0.215, 0.08, seg=24, r2=0.24).box(V(x - 0.25, cy - 0.25, 4.05), V(x + 0.25, cy + 0.25, 4.2), 0.02))  # noqa: B023
        p = part('column', 'stone', f)
        pad(p, V(x, cy + 0.17, 3.35), Y, 0.15, 0.06, m='stone_b')
        anchor(R.host_at(STREET, x, cy), V(x, cy, FZ), Z)
    # ----- what they carry
    for s, t in ((1, 'MUS'), (-1, 'EUM')):        # read from the street: the first letters are on the right of the plan
        a, b = sorted((XM + s * 0.003, XM + s * 3.62))
        f = bx(a, b, WY - OUT + 0.006, 2.76, 4.207, 4.62, 0.4)
        p = part('frieze', 'stone', f, bev=0.015)
        deco(p, 'stone_b', Shape().box(V(a, 2.74, 4.22), V(b, 2.785, 4.27), 0.006))
        R.words(B, p, 'door', t, V(XM + s * 0.475, 2.762, 4.44), Y, 0.27, 0.03, 0.008, 1.3)
        scr(p, V(XM + s * 1.9, 2.76, 4.45), Y, True)
        scr(p, V(XM + s * 3.1, 2.76, 4.45), Y, min_cx=0.1)
        for x in (1.35, 3.25):
            anchor(next(o for o in bpy.context.scene.objects if o.name.startswith('column') and '-' not in o.name and 'proxy' not in o.name and abs(o.data.vertices[0].co.x - XM - s * x) < 0.6), V(XM + s * x, cy, 4.2), Z)
        f = Fine()                                # the gable: half a triangle
        P = [V(XM + s * 0.003, 2.1, 4.627), V(XM + s * 3.72, 2.1, 4.627), V(XM + s * 3.72, 2.1, 4.7), V(XM + s * 0.003, 2.1, 5.36)]
        f.prism(P, V(0, 0.52, 0), 0.0)
        p = part('gable', 'stone', f)
        q = Shape()
        q.prism([V(XM + s * 0.003, 2.06, 5.36), V(XM + s * 3.78, 2.06, 4.7), V(XM + s * 3.78, 2.06, 4.79), V(XM + s * 0.003, 2.06, 5.46)], V(0, 0.68, 0), 0.0)
        q.box(V(min(XM + s * 0.003, XM + s * 3.75), 2.6, 4.627), V(max(XM + s * 0.003, XM + s * 3.75), 2.7, 4.71), 0.008)
        deco(p, 'stone_b', q)
        scr(p, V(XM + s * 1.75, 2.62, 4.87), Y, True)
        scr(p, V(XM + s * 0.93, 2.62, 5.0), Y, min_cx=0.12)
        anchor(R.host_at({(min(XM, XM + s * 9), max(XM, XM + s * 9), 0, 9): [o for o in bpy.context.scene.objects if o.name.startswith('frieze') and '-' not in o.name and 'proxy' not in o.name][-1]}, XM + s, 2.4), V(XM + s * 1.0, 2.36, 4.62), Z)
    # a medallion in the middle: the founder
    f = Fine()
    c = V(XM, 2.627, 4.99)
    f.cyl(c + Y * 0.03, 0.29, 0.06, axis=Y, seg=32, bev=0.012)
    p = part('medallion', 'door', f)
    deco(p, 'brass', K.torus(Shape(), c + Y * 0.06, 0.28, 0.022, Y, 32, 6))
    q = Shape()
    g = K.frame(c + Y * 0.06, -X, Z, Y)
    into(q, lambda e: e.blob(V(-0.03, -0.05, 0), (0.13, 0.1, 0.04), seg=16, rings=7).blob(V(0.09, 0.07, 0), (0.06, 0.07, 0.035), seg=12, rings=6).prism([V(-0.1, -0.02, 0), V(-0.21, 0.09, 0), V(-0.16, -0.08, 0)], Z * 0.03).prism([V(0.14, 0.09, 0), V(0.2, 0.06, 0), V(0.14, 0.04, 0)], Z * 0.03).box(V(-0.05, -0.2, 0), V(-0.03, -0.12, 0.025)).box(V(0.0, -0.2, 0), V(0.02, -0.12, 0.025)), g)
    deco(p, 'brass', q)
    scr(p, c + V(0.0, 0.1, -0.05), Y, True)
    # a banner
    x = 1.72
    f = Fine()
    f.px.box(V(x - 0.36, 2.033, 2.6), V(x + 0.36, 2.12, 4.02), 0)
    f.look(lambda q: K.sheet(q, [[V(x + u, 2.075 + 0.014 * math.sin(u * 14 + z), z) for z in (2.6, 2.9, 3.2, 3.5, 3.98)] for u in [-0.36 + 0.072 * k for k in range(11)]], 0.02))
    p = part('banner', 'banner', f)
    deco(p, 'wood', Shape().cyl(V(x, 2.075, 4.0), 0.028, 0.84, axis=X, seg=10).blob(V(x - 0.44, 2.075, 4.0), (0.045,) * 3, seg=10).blob(V(x + 0.44, 2.075, 4.0), (0.045,) * 3, seg=10))
    R.words(B, p, 'white', 'OMA', V(x, 2.105, 3.75), Y, 0.26, 0.012, 0.01)
    skull_mark(p, 'white', facing(V(x, 2.108, 3.36), Y), 0.27)
    pad(p, V(x, 2.09, 2.85), Y, 0.14, 0.05, m='banner')
    # the ticket window, shut
    x = -2.9
    p, d = on(None, 'ticket_window', 'wood_b', V(x, 2.175, 2.95), (0.45, 0.14), 0.75, lambda q: q.box(V(-0.45, -0.14, 0.0), V(0.45, 0.14, 0.75), 0.02), 180, at=(0, -0.14, 0.2), n=(0, -1, 0))
    d('dark', lambda q: q.box(V(-0.36, -0.146, 0.1), V(0.36, -0.13, 0.52), 0))
    d('steel', lambda q: [q.box(V(-0.36, -0.156, 0.11 + 0.06 * k), V(0.36, -0.14, 0.158 + 0.06 * k), 0.004) for k in range(7)])
    d('wood', lambda q: q.box(V(-0.52, -0.26, 0.0), V(0.52, 0.1, 0.05), 0.01))
    decal(d('white', lambda q: K.letters(q, 'KASSA', facing(V(0, -0.142, 0.635), -Y), 0.14, 0.012, 0.004)))


def skull_mark(p, m, fr, w):
    """Her portrait in one line of paint: a skull from the side."""
    f = Shape()
    ol = [(-1, -0.2), (-0.62, -0.32), (0.1, -0.2), (0.95, -0.2), (1.05, 0.1), (0.9, 0.36), (0.2, 0.55), (-0.4, 0.72), (-0.95, 0.5)]
    tm = bmesh.new()
    a = closed(ol, 3)
    b = ellipse(-0.25, 0.25, 0.17, 0.2, 10)
    c = ellipse(0.75, 0.15, 0.1, 0.08, 8)
    es = []
    for lp in (a, b, c):
        vs = [tm.verts.new((p_.x * w, p_.y * w, 0)) for p_ in lp]
        es += [tm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(tm, use_beauty=True, edges=es)
    for q in tm.faces:
        q.normal_update()
        if q.normal.z < 0:
            q.normal_flip()
    me = bpy.data.meshes.new('tmp')
    tm.to_mesh(me)
    tm.free()
    f.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    f.prism([V(x * w, y * w, 0) for x, y in ((-0.7, -0.42), (0.1, -0.36), (0.85, -0.42), (0.75, -0.62), (0.0, -0.62), (-0.6, -0.58))], Z * 0.004, 0)
    place(f, fr)
    return decal(deco(p, m, f))


# ===================================================================== scaffolding =====================================================================
def frame_side(name, x, ys, z1, s, wheels=False, screws=(0.5,)):
    """One upright side of a scaffold: two tubes with rungs between them."""
    f = Fine()
    z0 = ZF
    for y in ys:
        f.px.box(V(x - 0.035, y - 0.035, z0), V(x + 0.035, y + 0.035, z1), 0)
    n = round((z1 - z0) / 0.46)
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        if k % 3 == 1:
            f.px.box(V(x - 0.02, ys[0] + 0.036, z - 0.02), V(x + 0.02, ys[1] - 0.036, z + 0.02), 0)

    def look(q):
        for y in ys:
            q.cyl(V(x, y, (z0 + 0.06 + z1) / 2), 0.036, z1 - z0 - 0.06, seg=10)
        for k in range(1, n):
            q.cyl(V(x, (ys[0] + ys[1]) / 2, z0 + (z1 - z0) * k / n), 0.022, ys[1] - ys[0], axis=Y, seg=8)
    f.look(look)
    p = part(name, 'tube', f)
    q = Shape()
    for y in ys:
        q.cyl(V(x, y, z0 + 0.025), 0.1, 0.05, seg=14).cyl(V(x, y, z0 + 0.12), 0.05, 0.1, seg=10)
    deco(p, 'iron', q)
    for i, u in enumerate(screws):
        z = z0 + (z1 - z0) * u
        o = V(x, ys[i % 2], z)
        deco(p, 'iron', Shape().box(o - V(0.05, 0.05, 0.07), o + V(0.05, 0.05, 0.07), 0.012))
        pad(p, o + X * (s * 0.045), X * s, 0.12, 0.05, 0.1 * i, m='tube')
    return p


def deck_of(name, x0, x1, y0, y1, z, screw_at, mc=0.0):
    f = Fine()
    f.px.box(V(x0, y0, z), V(x1, y1, z + 0.07), 0)
    n = round((y1 - y0) / 0.19)
    f.look(lambda q: [q.box(V(x0, y0 + (y1 - y0) * k / n + 0.006, z), V(x1, y0 + (y1 - y0) * (k + 1) / n - 0.006, z + 0.07), 0.008) for k in range(n)])
    p = part(name, 'wood', f)
    q = Shape()
    for x in (x0 + 0.04, x1 - 0.04):
        q.box(V(x - 0.03, y0, z - 0.03), V(x + 0.03, y1, z + 0.002), 0.004)
    deco(p, 'iron', q)
    for i, (x, y) in enumerate(screw_at):
        scr(p, V(x, y, z + 0.07), Z, i == 0, 0.1 * i)
    return p


def rail(name, m, a, b, zs, n, braces=(), kick=None):
    """The rails between two frames, with a cross below them."""
    a, b = V(*a), V(*b)
    f = Fine()
    for z in zs:
        f.px.box(V(min(a.x, b.x), a.y - 0.02, z - 0.02), V(max(a.x, b.x), a.y + 0.02, z + 0.02), 0)
    f.look(lambda q: [q.cyl(V((a.x + b.x) / 2, a.y, z), 0.022, abs(b.x - a.x), axis=X, seg=8) for z in zs])
    f.look(lambda q: [q.cyl((V(*u) + V(*v)) / 2, 0.018, (V(*v) - V(*u)).length, axis=V(*v) - V(*u), seg=7) for u, v in braces])
    p = part(name, m, f)
    o = V((a.x + b.x) / 2, a.y, zs[-1])
    deco(p, 'iron', Shape().box(o - V(0.09, 0.035, 0.05), o + V(0.09, 0.035, 0.05), 0.01))
    pad(p, o + n * 0.03, n, 0.12, 0.04, m='tube')
    return p


def scaffolds():
    # ----- behind her head
    x0, x1, y0, y1 = 2.28, 4.32, 0.78, 1.5
    frame_side('scaffold_frame', x0 - 0.045, (y0, y1), 7.05, -1, screws=(0.3, 0.72))
    frame_side('scaffold_frame', x1 + 0.045, (y0, y1), 7.05, 1, screws=(0.22, 0.6, 0.86))
    lo = deck_of('scaffold_deck', x0, x1, y0 - 0.06, y1 + 0.06, 4.18, ((2.6, 0.95), (4.05, 1.4)))
    hi = deck_of('scaffold_deck', x0, x1, y0 - 0.06, y1 + 0.06, 6.0, ((4.05, 0.95), (2.6, 1.4)))
    rail('scaffold_rail', 'tube', (x0, y1, 0), (x1, y1, 0), (6.42, 6.82), Y, (((x0, y1, 2.5), (x1, y1, 4.1)), ((x0, y1, 4.4), (x1, y1, 5.95))))
    man('duster', 'overall', 'overall', (2.85, 1.1, 6.077), 20, 0.78, 'ginger', 'tails', ((-0.2, -0.24, 0.56), (0.17, -0.1, 0.42)), lambda d, k: (d('wood', lambda q: q.cyl(V(-0.22, -0.42, 0.66), 0.012, 0.5, axis=V(-0.1, -0.9, 0.4), seg=7)), d('pink', lambda q: [q.blob(V(-0.245 + 0.035 * math.sin(i * 2), -0.66 - 0.04 * i, 0.77 + 0.025 * math.cos(i * 2)), (0.06, 0.06, 0.06), seg=8) for i in range(4)])), hi)
    man('surveyor', 'coat', 'denim', (3.55, 1.12, 6.077), -8, 0.8, 'hair', 'short', ((-0.15, -0.26, 0.58), (0.15, -0.24, 0.56)), lambda d, k: (d('paper', lambda q: q.box(V(-0.17, -0.3, 0.46), V(0.17, -0.285, 0.7), 0.003)), d('yellow', lambda q: q.lathe([(0.1, 0.66), (0.098, 0.7), (0.06, 0.755), (0, 0.77)], V(0, 0.005, 0)).box(V(-0.1, -0.14, 0.665), V(0.1, -0.05, 0.68), 0.004))), hi)
    # lunch on the lower one, with the legs over the edge
    p, d = on(lo, 'coffee_break', 'overall', V(3.35, 0.96, 4.257), (0.17, 0.2), 0.5, lambda q: q.box(V(-0.14, -0.02, 0.0), V(0.14, 0.18, 0.03), 0.004), at=(0, 0, 0.5))
    K.human(B, p, at_(V(3.35, 0.93, 4.257), 0, 1.05), 'orange', 'down', 5, 'denim', 'hair', 'skin_b', ((-0.13, -0.17, 0.26), (0.15, -0.14, 0.12)), 'short', nod=8)
    d('yellow', lambda q: q.lathe([(0.1, 0.45), (0.098, 0.49), (0.06, 0.535), (0, 0.55)], V(0, -0.03, -0.045)))
    d('paper', lambda q: q.box(V(-0.2, -0.235, 0.245), V(-0.07, -0.15, 0.295), 0.008))
    c = V(2.75, 1.3, 4.257)
    deco(lo, 'red', Shape().box(c + V(-0.19, -0.08, 0.0), c + V(0.19, 0.08, 0.25), 0.02))
    deco(lo, 'dark', Shape().cyl(c + V(-0.08, -0.085, 0.12), 0.065, 0.02, axis=Y, seg=16).cyl(c + V(0.15, 0, 0.36), 0.006, 0.26, axis=V(0.2, 0, 1), seg=5))
    deco(lo, 'white', Shape().box(c + V(0.02, -0.09, 0.13), c + V(0.15, -0.075, 0.18), 0.003))
    # ----- at the end of her tail
    x0, x1, y0, y1 = -4.3, -3.2, -2.0, -0.5
    frame_side('tail_scaffold', x0 - 0.045, (y0, y1), 4.85, -1, screws=(0.4, 0.75))
    frame_side('tail_scaffold', x1 + 0.045, (y0, y1), 4.85, 1, screws=(0.55, 0.3))
    dk = deck_of('tail_deck', x0, x1, y0 - 0.06, y1 + 0.06, 3.95, ((-3.45, -1.8), (-4.05, -0.72)))
    deco(dk, 'tube', Shape().cyl(V((x0 + x1) / 2, y0, 4.35), 0.022, x1 - x0, axis=X, seg=8).cyl(V((x0 + x1) / 2, y0, 4.75), 0.022, x1 - x0, axis=X, seg=8))
    man('fitter', 'teal', 'navy', (-3.95, -1.45, 4.027), 165, 0.8, 'grey', 'short', ((-0.17, -0.17, 0.66), (0.16, -0.2, 0.62)), lambda d, k: (d('steel', lambda q: K.torus(q.cyl(V(0, -0.24, 0.72), 0.02, 0.44, axis=V(0.8, 0.1, -0.15), seg=8), V(-0.27, -0.26, 0.76), 0.055, 0.02, Y, 12, 6, -50, 230)), d('yellow', lambda q: q.lathe([(0.1, 0.66), (0.098, 0.7), (0.06, 0.755), (0, 0.77)], V(0, 0.005, 0)))), dk)


# ===================================================================== what she wears, and who lives in her =====================================================================
def granny_things():
    Q = HM.to_3x3()
    # reading glasses, low on her snout
    f = Fine()
    x, z = 1.42, 0.76
    w = half_wide(x, z) + 0.07
    for e in (-1, 1):
        c = HX(x, e * (w + 0.03), z - 0.02)
        n = Q @ V(0.45, e, 0.1)
        f.look(lambda q: K.torus(q, c, 0.235, 0.032, n, 28, 7))  # noqa: B023
    top = [HX(x + 0.06, -w * 0.9, z + 0.14), HX(x + 0.05, -0.12, 0.99), HX(x + 0.05, 0.12, 0.99), HX(x + 0.06, w * 0.9, z + 0.14)]
    f.look(lambda q: rope(q, *K.flowing(top, 0.03, 4), seg=8))
    f.look(lambda q: [rope(q, [HX(x - 0.1, e * (w + 0.06), z + 0.03), HX(0.9, e * (half_wide(0.9, 0.8) + 0.05), z + 0.12), HX(0.58, e * (half_wide(0.58, 0.8) + 0.045), z + 0.06)], 0.022, 6) for e in (-1, 1)])
    f.px.box(V(x + 0.0, -0.17, 0.985), V(x + 0.2, 0.17, 1.03), 0, HM)
    for e in (-1, 1):
        f.px.box(V(x - 0.2, e * (w + 0.04) - 0.03, z - 0.22), V(x + 0.2, e * (w + 0.04) + 0.03, z + 0.2), 0, HM)
    p = part('reading_glasses', 'banner', f)
    q = Shape()
    for e in (-1, 1):
        q.cyl(HX(x, e * (w + 0.03), z - 0.02), 0.22, 0.012, axis=Q @ V(0.45, e, 0.1), seg=24)
    decal(deco(p, 'glass', q))
    deco(p, 'banner', Shape().box(V(x - 0.02, -0.13, 0.985), V(x + 0.16, 0.13, 1.035), 0.02, HM))
    scr(p, HX(x + 0.07, 0, 1.035), Q @ Z, True)
    # a handbag on her little arm
    c = V(1.86, SY - 1.2, 3.55)
    f = Fine()
    f.px.box(c + V(-0.24, -0.11, 0), c + V(0.24, 0.11, 0.36), 0)
    f.look(lambda q: K.loft(q, [[c + V(sx * a, sy * b, zz) for sx, sy in ((-1, -0.5), (-0.85, -1), (0.85, -1), (1, -0.5), (1, 0.5), (0.85, 1), (-0.85, 1), (-1, 0.5))] for a, b, zz in ((0.2, 0.09, 0.0), (0.25, 0.11, 0.05), (0.23, 0.1, 0.2), (0.19, 0.05, 0.36))]))
    p = part('handbag', 'banner', f)
    deco(p, 'banner', rope(Shape(), *K.flowing([c + V(-0.14, 0, 0.34), c + V(-0.13, 0, 0.56), c + V(0, 0, 0.72), c + V(0.13, 0, 0.56), c + V(0.14, 0, 0.34)], 0.02, 4), seg=7))
    deco(p, 'brass', Shape().cyl(c + V(0, 0, 0.375), 0.02, 0.4, axis=X, seg=8).blob(c + V(-0.02, 0, 0.42), (0.03,) * 3, seg=8).blob(c + V(0.03, 0, 0.42), (0.03,) * 3, seg=8))
    pad(p, c + V(0, -0.08, 0.17), V(0, -1, 0.0), 0.13, 0.05, m='banner')


def inside_her():
    # the night watchman, still asleep between her ribs
    f = Fine()
    a, b = V(-0.55, SY, 4.86), V(1.25, SY, 4.98)
    f.px.box(V(-0.35, SY - 0.24, 4.5), V(1.05, SY + 0.24, 4.78), 0)
    f.look(lambda q: K.sheet(q, [[a.lerp(b, u) + V(0, v * 0.3 * math.sin(PI * min(0.92, max(0.08, u))) ** 0.5, -0.42 * math.sin(PI * u) + 0.16 * (v * v)) for v in (-1, -0.5, 0, 0.5, 1)] for u in [k / 12 for k in range(13)]], 0.02))
    p = part('hammock', 'teal', f)
    q = Shape()
    for e, d_ in ((a, -1), (b, 1)):
        q.cyl(e + V(0.09 * d_, 0, 0.09), 0.01, 0.26, axis=V(d_, 0, 1), seg=5)
    deco(p, 'wood_b', q)
    g = Matrix.Translation(V(0.62, SY, 4.55)) @ Matrix.Rotation(-90 * D2R, 4, 'Z') @ Matrix.Rotation(0.0, 4, 'X')
    H = K.human(B, p, g @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Scale(1.15, 4), 'navy', 'out', 62, 'navy', 'grey', 'skin', ((-0.05, -0.13, 0.14), (0.06, -0.13, 0.12)), 'short')
    deco(p, 'navy', into(Shape(), lambda q: q.cyl(V(0, 0, 0.475), 0.095, 0.05, seg=16).box(V(-0.07, -0.15, 0.45), V(0.07, -0.05, 0.462), 0.004), H))
    pad(p, V(0.1, SY, 4.66), Z, 0.14, 0.12, m='teal')
    # his boots and his lantern stand ready below
    x, y = 0.55, -0.82
    p, d = on(R.host_at(ROCK, x, y), 'watchman_boots', 'black', V(x, y, PZ + GAP), (0.27, 0.17), 0.4, lambda q: [q.cyl(V(a, 0.06, 0.14), 0.05, 0.26, seg=10).blob(V(a, -0.03, 0.035), (0.055, 0.11, 0.045), seg=10, rings=6) for a in (-0.2, -0.07)], -12, at=(0.14, 0, 0.4))
    d('iron', lambda q: q.cyl(V(0.14, 0, 0.025), 0.11, 0.05, seg=14, bev=0.008).cyl(V(0.14, 0, 0.31), 0.1, 0.05, seg=14, r2=0.05).cyl(V(0.14, 0, 0.37), 0.1, 0.05, seg=14))
    d('lamp', lambda q: q.cyl(V(0.14, 0, 0.17), 0.07, 0.24, seg=14))
    # what she thinks with
    k = 0.72
    body, bits, H = R.critter('mouse', ((-0.17, -0.2, 0.33), (0.17, -0.2, 0.36)))
    o = HM @ at_(V(0.42, 0, 0.1), 90, k)
    f = Fine()
    f.px.box(V(0.2, -0.17, 0.097), V(0.66, 0.17, 0.52), 0, HM)
    f.look(lambda q: into(q, body, o))
    p = part('thinking_mouse', 'mouse', f)
    bits(lambda m, fn: deco(p, m, into(Shape(), fn, o)))
    deco(p, 'red', Shape().box(V(0.6, -0.2, 0.1), V(0.76, 0.2, 0.3), 0.02, HM))
    q, h = Shape(), Shape()
    for y in (-0.12, 0.0, 0.12):
        q.cyl(HX(0.66 - 0.03 * (y == 0), y, 0.36), 0.01, 0.16, axis=HM.to_3x3() @ V(-0.3, 0, 1), seg=6)
        h.blob(HX(0.63 - 0.03 * (y == 0), y, 0.44), (0.028,) * 3, seg=8)
    deco(p, 'steel', q)
    deco(p, 'yellow', h)
    scr(p, HX(0.42, 0, 0.525), HM.to_3x3() @ Z, True)
    # lunch in her mouth
    f = Fine()
    f.px.box(V(0.75, -0.17, -0.12), V(1.35, 0.17, -0.06), 0, JM)
    f.look(lambda q: into(q, lambda e: K.loft(e, [[V(x, y * w, z) for y, z in ((-1, -0.12), (1, -0.12), (1, -0.085), (0.5, -0.06), (-0.5, -0.06), (-1, -0.085))] for x, w in ((0.4, 0.17), (0.8, 0.21), (1.2, 0.2), (1.5, 0.15), (1.62, 0.08))]), JM))
    p = part('tongue', 'pink', f)
    g = JM @ at_(V(1.12, 0.0, -0.05), 90, 0.98)
    H = K.human(B, p, g, 'yellow', 'out', 6, 'denim', 'ginger', 'skin', ((-0.13, -0.17, 0.27), (0.14, -0.15, 0.13)), 'long')
    deco(p, 'paper', into(Shape(), lambda q: q.box(V(-0.17, -0.24, 0.25), V(-0.07, -0.13, 0.3), 0.008), g))
    deco(p, 'red', into(Shape(), lambda q: q.box(V(0.2, -0.08, 0.0), V(0.42, 0.08, 0.13), 0.015), g))
    pad(p, JM @ V(0.62, 0.0, -0.075), JM.to_3x3() @ Z, 0.13, 0.05, m='pink')


# ===================================================================== birds, big and small =====================================================================
def hen(d, k=1.0, at=(0, 0, 0), turn=0.0, m='hen', plain=None, up=0.0):
    """A hen that looks to -y, 0.62 high. plain: one material for all of her, for a statue."""
    g = Matrix.Translation(V(*at)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Scale(k, 4)
    P = lambda mm, fn: d(plain or mm, lambda q: into(q, fn, g))  # noqa: E731
    h = V(0, -0.13, 0.5 + 0.02 * up)
    P(m, lambda q: K.blend(q, [(V(0, 0.02, 0.25), (0.13, 0.17, 0.12)), (V(0, -0.1, 0.36), (0.075, 0.075, 0.13)), (V(0, 0.18, 0.34), (0.05, 0.09, 0.1)), (h, (0.062, 0.065, 0.062))], 0.034))
    P('hen_b' if m == 'hen' else m, lambda q: [q.blob(V(e * 0.115, 0.03, 0.27), (0.03, 0.11, 0.075), seg=10, rings=6) for e in (-1, 1)])
    P('comb', lambda q: [q.blob(h + V(0, -0.035 + 0.035 * i, 0.07 - 0.012 * abs(i - 1)), (0.013, 0.024, 0.034), seg=8, rings=5) for i in range(3)] and q.blob(h + V(0, -0.07, -0.05), (0.018, 0.016, 0.032), seg=8, rings=5))
    P('beak', lambda q: q.cyl(h + V(0, -0.085, 0.0), 0.022, 0.07, axis=V(0, -1, -0.1 + up), r2=0.003, seg=7) and [q.cyl(V(e * 0.05, 0.0, 0.08), 0.011, 0.16, seg=6).box(V(e * 0.05 - 0.035, -0.07, 0.0), V(e * 0.05 + 0.035, 0.02, 0.016), 0.004) for e in (-1, 1)])
    P('black', lambda q: [q.blob(h + V(e * 0.056, -0.025, 0.012), (0.009, 0.011, 0.012), seg=7, rings=5) for e in (-1, 1)])


def family():
    """Her nearest living relatives, who know a face when they see one."""
    x, y = -2.62, -2.72
    f_ = R.host_at(FLOOR, x, y)
    p, d = on(f_, 'grandchild_hen', 'hen', V(x, y, ZF), (0.17, 0.2), 0.8, lambda q: None, 150, at=(0, -0.05, 0.86))
    hen(d, 1.35)
    d('banner', lambda q: q.lathe([(0.1, 0.72), (0.11, 0.735), (0.075, 0.745), (0.07, 0.83), (0.0, 0.86)], V(0, -0.155, 0.02), seg=16))
    d('yellow', lambda q: q.blob(V(0.06, -0.2, 0.79), (0.03, 0.02, 0.03), seg=8))
    for i, (dx, dy, t) in enumerate(((0.56, 0.05, 165), (1.12, -0.05, 190), (0.76, -0.46, 170))):
        p, d = on(None, 'chick', 'chick', V(x + dx, y + dy, ZF), (0.1, 0.1), 0.26, lambda q: q.blob(V(0, 0.01, 0.1), (0.075, 0.09, 0.075), seg=12, rings=8).blob(V(0, -0.045, 0.2), (0.055, 0.055, 0.052), seg=12, rings=8), t, at=(0, -0.03, 0.25))
        d('beak', lambda q: q.cyl(V(0, -0.105, 0.2), 0.014, 0.04, axis=V(0, -1, 0.2), r2=0.002, seg=6).cyl(V(-0.025, 0, 0.02), 0.006, 0.05, seg=5).cyl(V(0.025, 0, 0.02), 0.006, 0.05, seg=5))
        d('black', lambda q: [q.blob(V(e * 0.045, -0.07, 0.215), (0.007,) * 3, seg=6, rings=4) for e in (-1, 1)])
    # the sign says who she is
    x, y = -1.62, -2.0
    p, d = stand('name_sign', 'door', x, y, (0.68, 0.17), 1.02, lambda q: q.box(V(-0.68, -0.04, 0.2), V(0.68, 0.04, 1.02), 0.02), 8, at=(0.0, -0.04, 0.32), n=(0, -1, 0))
    d('brass', lambda q: [q.cyl(V(e * 0.5, 0, 0.12), 0.025, 0.22, seg=10).cyl(V(e * 0.5, 0, 0.015), 0.12, 0.03, seg=18) for e in (-1, 1)] and [q.box(V(-0.68, -0.05, z), V(0.68, 0.05, z + 0.025), 0.004) for z in (0.195, 1.0)])
    decal(d('white', lambda q: K.letters(q, 'OMA', facing(V(0, -0.042, 0.82), -Y), 0.27, 0.016, 0.01, 1.1)))
    decal(d('white', lambda q: K.letters(q, '66 000 007 JAAR', facing(V(0, -0.042, 0.605), -Y), 0.112, 0.012, 0.004)))


# ===================================================================== an hour before opening =====================================================================
GLASSES = lambda d: d('black', lambda q: [K.torus(q, V(e * 0.034, -0.088, 0.632), 0.024, 0.005, Y, 12, 4) for e in (-1, 1)])  # noqa: E731


def staff():
    # the professor, and the manual that goes on and on
    x, y = -0.35, -2.75

    def prof(d, k):
        GLASSES(d)
        d('white', lambda q: q.blob(V(0, -0.07, 0.575), (0.05, 0.03, 0.04), seg=9, rings=6))
        pts = [V(0.0, -0.3, 0.62), V(0.02, -0.3, 0.42), V(0.05, -0.29, 0.2), V(0.1, -0.33, 0.03), V(0.3, -0.4, 0.012), V(0.6, -0.38, 0.03), V(0.85, -0.36, 0.012), V(1.15, -0.38, 0.05), V(1.4, -0.4, 0.012)]
        P, _ = K.flowing(pts, 0.1, 3)
        d('paper', lambda q: K.sheet(q, [[p_ + (V(v * 0.19, 0, 0) if i < 7 else V(0, v * 0.19, 0) if i > 11 else V(v * 0.19 * (12 - i) / 5, v * 0.19 * (i - 7) / 5, 0)) for v in (-1, 0, 1)] for i, p_ in enumerate(P)], 0.008))

        def steps(q):                             # step after step: a bone, an arrow, a bone with a cross through it
            for i in range(4):
                c = V(0.36 + 0.27 * i, -0.385, (0.024, 0.036, 0.03, 0.045)[i])
                q.box(c + V(-0.06, -0.018, 0), c + V(0.06, 0.018, 0.006)).blob(c + V(-0.06, 0.025, 0.003), (0.03, 0.03, 0.006), seg=7, rings=4).blob(c + V(-0.06, -0.025, 0.003), (0.03, 0.03, 0.006), seg=7, rings=4).blob(c + V(0.06, 0.025, 0.003), (0.03, 0.03, 0.006), seg=7, rings=4).blob(c + V(0.06, -0.025, 0.003), (0.03, 0.03, 0.006), seg=7, rings=4)
        d('navy', steps)
    man('professor', 'coat', 'grey', (x, y, ZF), 14, 0.86, 'grey', 'long', ((-0.15, -0.29, 0.52), (0.15, -0.29, 0.52)), prof, R.host_at(FLOOR, x, y))
    # the one with the bone
    x, y = 0.72, -2.05
    p = man('assistant', 'overall', 'overall', (x, y, ZF), 24, 0.84, 'hair', 'tails', ((-0.21, -0.06, 0.84), (0.21, -0.06, 0.84)), None, R.host_at(FLOOR, x, y))
    f = Fine()
    a, b, sd = V(x - 0.66, y - 0.36, 3.3), V(x + 0.66, y + 0.24, 3.46), V(0.4, -0.92, 0)
    rows = [(a, 0.1, 0.09), (a.lerp(b, 0.06), 0.15, 0.12), (a.lerp(b, 0.15), 0.11, 0.1), (a.lerp(b, 0.3), 0.075, 0.075), (a.lerp(b, 0.7), 0.075, 0.075), (a.lerp(b, 0.86), 0.11, 0.1), (a.lerp(b, 0.94), 0.14, 0.12), (b, 0.1, 0.09)]
    f.look(lambda q: shaft(q, rows, sd, 14))
    for e in (-1, 1):
        f.look(lambda q: q.blob(a + V(0, 0, e * 0.09), (0.13, 0.13, 0.115), seg=14, rings=9).blob(b + V(0, 0, e * 0.08), (0.12, 0.12, 0.105), seg=14, rings=9))  # noqa: B023
    shaft(f.px, rows[1:-1], sd, 8)
    p = part('left_over_bone', 'bone', f)
    pad(p, a.lerp(b, 0.22) + sd * 0.07, sd, 0.14, 0.05)
    deco(p, 'red', into(Shape(), lambda q: q.box(V(-0.12, 0, -0.2), V(0.12, 0.012, 0.0), 0.004), facing(V(x + 0.42, y + 0.02, 3.32), sd) @ Matrix.Rotation(PI / 2, 4, 'X').inverted()))
    decal(deco(p, 'white', K.letters(Shape(), '?', facing(V(x + 0.42, y + 0.012, 3.21) + sd * 0.014, sd), 0.15, 0.008, 0.008)))
    # somebody who knows nothing about it
    x, y = 1.72, -2.72
    p, d = R.pet(B, 'innocent_dog', 'dog', V(x, y, ZF + 0.1), -18, 1.05, None, arms=((-0.09, -0.12, 0.2), (0.09, -0.12, 0.2)), nod=-16, look_=-14)
    p, d = stand('dog_basket', 'leather', x, y, (0.4, 0.34), 0.1, lambda q: q.lathe([(0.34, 0), (0.42, 0.05), (0.43, 0.2), (0.38, 0.21), (0.36, 0.09), (0, 0.08)], seg=30), -18, at=False)
    scr(p, V(x, y, ZF) + Matrix.Rotation(-18 * D2R, 3, 'Z') @ V(-0.375, -0.2, 0.17), Matrix.Rotation(-18 * D2R, 3, 'Z') @ V(-0.88, -0.47, 0), True)
    d('banner', lambda q: q.lathe([(0.0, 0.12), (0.3, 0.115), (0.36, 0.09)], seg=26))
    decal(d('white', lambda q: K.letters(q, 'BOT', facing(V(0.1, -0.442, 0.115), V(0.0, -1, 0)), 0.13, 0.02, 0.006)))
    d('leather', lambda q: q.box(V(-0.08, -0.44, 0.03), V(0.28, -0.32, 0.2), 0.015))
    # the cat from the station, an hour early
    x, y = 2.85, -3.05
    p, d = stand('early_suitcase', 'leather', x, y, (0.3, 0.17), 0.34, lambda q: q.box(V(-0.3, -0.12, 0), V(0.3, 0.12, 0.34), 0.03), -12, at=(0.0, -0.12, 0.17), n=(0, -1, 0))
    d('brass', lambda q: [q.box(V(a - 0.025, -0.125, 0.0), V(a + 0.025, 0.125, 0.346), 0.004) for a in (-0.19, 0.19)])
    d('paper', lambda q: q.box(V(0.02, -0.126, 0.05), V(0.14, -0.118, 0.13), 0.002))
    K.cat(B, 'early_cat', V(x, y, ZF + 0.35), -12, 'cat', 'white', 'sit', 1.25)
    # the caretaker, who has been here for seven years
    x, y = 3.05, -1.75

    def care(d, k):
        d('navy', lambda q: q.cyl(V(0, 0.005, 0.72), 0.094, 0.05, seg=16).box(V(-0.075, -0.16, 0.695), V(0.075, -0.06, 0.71), 0.004))
        d('wood', lambda q: q.cyl(V(-0.12, -0.36, 0.38), 0.014, 0.88, axis=V(0.1, 0.38, 0.8), seg=7))
        d('paper', lambda q: [q.blob(V(-0.17 + 0.05 * math.cos(i * 1.3), -0.55 + 0.05 * math.sin(i * 1.3), 0.03), (0.055, 0.03, 0.028), seg=7, rings=4) for i in range(5)])
        d('grey', lambda q: q.blob(V(0, -0.082, 0.595), (0.05, 0.016, 0.014), seg=8, rings=5))
    man('caretaker', 'plum', 'navy', (x, y, ZF), -30, 0.84, 'grey', 'short', ((-0.09, -0.24, 0.46), (0.06, -0.17, 0.62)), care, R.host_at(FLOOR, x, y))
    x, y = 2.5, -1.95
    g, q = R.host_at(FLOOR, x, y), V(x, y, ZF)
    deco(g, 'yellow', Shape().lathe([(0.13, 0.04), (0.17, 0.34), (0.15, 0.34), (0.12, 0.12), (0, 0.11)], q, seg=18))
    deco(g, 'white', into(Shape(), lambda e: [e.blob(V(0.07 * math.cos(i * 1.9), 0.07 * math.sin(i * 1.9), 0.3), (0.06, 0.06, 0.05), seg=8) for i in range(4)], Matrix.Translation(q)))
    K.duck(lambda m, fn: deco(g, m, into(Shape(), fn, Matrix.Translation(q))), 0.5, (0.0, 0.0, 0.32), 'chick', -20)
    deco(g, 'black', into(Shape(), lambda e: [e.blob(V(s * 0.11, t * 0.09, 0.03), (0.03,) * 3, seg=8) for s in (-1, 1) for t in (-1, 1)], Matrix.Translation(q)))
    # the dodo is having coffee; there's a note on its case
    x, y = -3.78, -2.92
    p, d = stand('empty_case', 'wood_b', x, y, (0.36, 0.36), 0.42, lambda q: q.box(V(-0.36, -0.36, 0), V(0.36, 0.36, 0.4), 0.02), 0, at=(-0.22, -0.36, 0.165), n=(0, -1, 0))
    d('wood', lambda q: q.box(V(-0.3, -0.3, 0.4), V(0.3, 0.3, 0.42), 0.006))
    decal(d('white', lambda q: K.letters(q, 'DODO', facing(V(0.08, -0.362, 0.31), -Y), 0.105, 0.012, 0.004)))
    d('leaf', lambda q: K.tufts(q, [V(0.2 * math.cos(i * 2.4), 0.2 * math.sin(i * 2.4), 0.42) for i in range(9)], random.Random(2), (0.06, 0.13), 5, 0.012))
    f = Fine()
    c = V(x, y, ZF + 0.427)
    f.px.box(c + V(-0.33, -0.33, 0), c + V(0.33, 0.33, 0.85), 0)
    f.look(lambda q: q.box(c + V(-0.33, -0.33, 0.79), c + V(0.33, 0.33, 0.85), 0.012))
    q = part('case_glass', 'wood_b', f)
    e = Shape()
    for a in (-1, 1):
        for b in (-1, 1):
            e.box(c + V(a * 0.31 - 0.02, b * 0.31 - 0.02, 0), c + V(a * 0.31 + 0.02, b * 0.31 + 0.02, 0.8), 0.004)
    deco(q, 'wood_b', e)
    g = Shape()
    for a in (-1, 1):
        g.box(c + V(-0.29, a * 0.31 - 0.004, 0.0), c + V(0.29, a * 0.31 + 0.004, 0.79)).box(c + V(a * 0.31 - 0.004, -0.29, 0.0), c + V(a * 0.31 + 0.004, 0.29, 0.79))
    decal(deco(q, 'glass', g))
    scr(q, c + V(0, 0, 0.85), Z, True)
    g = facing(c + V(0.0, -0.318, 0.42), -Y) @ Matrix.Rotation(0.07, 4, 'Z')
    deco(q, 'yellow', into(Shape(), lambda s: s.box(V(-0.21, -0.13, 0), V(0.21, 0.13, 0.006)), g))
    for i, t in enumerate(('BEN ZO', 'TERUG')):
        decal(deco(q, 'black', K.letters(Shape(), t, g @ Matrix.Translation(V(0, 0.052 - 0.105 * i, 0.007)), 0.085, 0.005, 0.003)))
    x, y = 3.62, -3.12
    p, d = stand('dodo', 'dodo', x, y, (0.2, 0.22), 0.72, lambda q: K.blend(q, [(V(0, 0.05, 0.3), (0.17, 0.2, 0.17)), (V(0, -0.08, 0.5), (0.08, 0.08, 0.14)), (V(0, -0.12, 0.64), (0.085, 0.095, 0.08))], 0.036), 42, at=(0, -0.11, 0.73))
    d('beak', lambda q: rope(q, *K.flowing([V(0, -0.18, 0.64), V(0, -0.28, 0.64), V(0, -0.36, 0.6), V(0, -0.37, 0.54)], [0.055, 0.045, 0.045, 0.01], 3), seg=9) and [q.cyl(V(e * 0.07, 0.02, 0.08), 0.024, 0.16, seg=7).box(V(e * 0.07 - 0.05, -0.09, 0), V(e * 0.07 + 0.05, 0.04, 0.025), 0.006) for e in (-1, 1)])
    d('white', lambda q: [q.blob(V(0.03 * (i - 1), 0.27, 0.42 + 0.03 * i), (0.045, 0.06, 0.07), seg=8) for i in range(3)] and [q.blob(V(e * 0.062, -0.175, 0.67), (0.028, 0.024, 0.03), seg=9, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.07, -0.195, 0.67), (0.012, 0.01, 0.014), seg=6, rings=4) for e in (-1, 1)])
    d('dodo', lambda q: [rope(q, [V(e * 0.14, 0.0, 0.36), V(e * 0.2, -0.12, 0.34), V(e * 0.12, -0.24, 0.42)], [0.05, 0.045, 0.03], 7) for e in (-1, 1)])
    d('red', lambda q: q.lathe([(0.03, 0.4), (0.042, 0.5), (0.034, 0.5), (0.0, 0.43)], V(0.1, -0.27, 0), seg=12))
    x, y = 4.12, -2.55
    p, d = stand('coffee_corner', 'wood', x, y, (0.3, 0.3), 0.5, lambda q: q.cyl(V(0, 0, 0.48), 0.32, 0.045, seg=26, bev=0.012).cyl(V(0, 0, 0.25), 0.045, 0.45, seg=10).cyl(V(0, 0, 0.02), 0.2, 0.04, seg=20), 0, at=(0.1, 0.05, 0.95))
    d('steel', lambda q: q.cyl(V(0.1, 0.05, 0.71), 0.13, 0.4, seg=20, bev=0.015).lathe([(0.12, 0.9), (0.06, 0.94), (0, 0.95)], V(0.1, 0.05, 0), seg=18))
    d('black', lambda q: q.cyl(V(0.1, -0.1, 0.6), 0.016, 0.07, axis=Y, seg=8).box(V(0.08, -0.14, 0.59), V(0.12, -0.12, 0.65), 0.004))
    d('white', lambda q: [q.lathe([(0.03, 0.5), (0.05, 0.57), (0.04, 0.57), (0.0, 0.52)], V(a, b, 0), seg=12) for a, b in ((-0.16, -0.1), (-0.18, 0.08))])
    # the toothbrush, and who can reach
    x, y, h = 3.72, -1.98, 3.55
    ladder = steps_up('step_ladder', x, y, h, 180)

    def brush(d, k):
        d('blue', lambda q: q.cyl(V(-0.12, -0.42, 0.9), 0.018, 0.9, axis=V(0.25, -0.62, 0.55), seg=8))
        d('white', lambda q: q.box(V(-0.13, -0.05, 0.0), V(0.13, 0.03, 0.12), 0.012, Matrix.Translation(V(0.03, -0.72, 1.12)) @ Matrix.Rotation(-0.8, 4, 'X')))
        d('blue', lambda q: q.box(V(-0.14, -0.06, -0.05), V(0.14, 0.04, 0.005), 0.015, Matrix.Translation(V(0.03, -0.72, 1.12)) @ Matrix.Rotation(-0.8, 4, 'X')))
        d('white', lambda q: q.box(V(-0.1, -0.112, 0.2), V(0.1, -0.08, 0.45), 0.02))
    man('dentist', 'teal', 'white', (x, y, ZF + h + GAP), 178, 0.82, 'hair', 'bun', ((-0.13, -0.24, 0.66), (0.08, -0.2, 0.5)), brush, ladder)
    # somebody finishes the landscape
    x, y = -2.75, 1.28

    def paints(d, k):
        d('leaf', lambda q: q.cyl(V(-0.2, -0.3, 0.72), 0.035, 0.16, axis=X, seg=12))
        d('wood', lambda q: q.cyl(V(-0.2, -0.25, 0.58), 0.012, 0.26, axis=V(0, -0.3, 1), seg=6))
        d('banner', lambda q: q.blob(V(0, 0.01, 0.705), (0.1, 0.105, 0.03), seg=14, rings=6).blob(V(0, 0, 0.74), (0.015,) * 3, seg=6))
        d('leaf', lambda q: [q.blob(V(a, -0.105, b), (0.02, 0.008, 0.025), seg=6, rings=4) for a, b in ((-0.05, 0.4), (0.06, 0.33), (0.02, 0.45))])
    man('painter', 'white', 'denim', (x, y, ZF), 180, 0.8, 'ginger', 'long', ((-0.2, -0.22, 0.5), (0.16, -0.08, 0.38)), paints, R.host_at(FLOOR, x, y))
    g = R.host_at(FLOOR, -3.35, 1.3)
    deco(g, 'steel', Shape().cyl(V(-3.46, 1.3, ZF + 0.13), 0.11, 0.25, seg=18, bev=0.008).cyl(V(-3.22, 1.33, ZF + 0.1), 0.1, 0.19, seg=18, bev=0.008))
    deco(g, 'leaf', Shape().cyl(V(-3.46, 1.3, ZF + 0.255), 0.095, 0.02, seg=16))
    deco(g, 'orange', Shape().cyl(V(-3.22, 1.33, ZF + 0.195), 0.085, 0.02, seg=16))
    # the crate she came in
    x, y = 3.35, 0.0
    p, d = stand('dino_crate', 'crate', x, y, (0.62, 0.42), 0.74, lambda q: q.box(V(-0.6, -0.4, 0.05), V(0.6, 0.4, 0.62), 0.01), -6, at=(0.62, 0.0, 0.33), n=(1, 0, 0))
    d('wood', lambda q: [q.box(V(a - 0.045, b * 0.42 - 0.02, 0.0), V(a + 0.045, b * 0.42 + 0.02, 0.66), 0.006) for a in (-0.55, 0.55) for b in (-1, 1)] and [q.box(V(-0.6, b * 0.425 - 0.02, z), V(0.6, b * 0.425 + 0.02, z + 0.08), 0.006) for z in (0.06, 0.56) for b in (-1, 1)] and [q.box(V(a * 0.615 - 0.02, -0.4, z), V(a * 0.615 + 0.02, 0.4, z + 0.08), 0.006) for z in (0.06, 0.56) for a in (-1, 1)])
    decal(d('door', lambda q: K.letters(q, 'DINO', facing(V(0.1, -0.402, 0.32), -Y), 0.24, 0.012, 0.008, 1.1)))
    decal(d('door', lambda q: K.letters(q, 'BOVEN', facing(V(0.602, 0.02, 0.17), X) @ Matrix.Rotation(PI, 4, 'Z'), 0.12, 0.012, 0.004)))
    d('chick', lambda q: [q.tube([V(r_ * math.cos(i * 2.1), 0.7 * r_ * math.sin(i * 2.1), 0.6), V(r_ * 1.1 * math.cos(i * 2.1 + 0.3), 0.8 * r_ * math.sin(i * 2.1 + 0.3), 0.72 + 0.03 * (i % 3))], [0.012, 0.006], seg=4) for i, r_ in ((i, 0.12 + 0.35 * ((i * 0.37) % 1)) for i in range(26))] and q.box(V(-0.55, -0.36, 0.6), V(0.55, 0.36, 0.64), 0.02))


def steps_up(name, x, y, h, t):
    """A step ladder, h high, going up from -y."""
    def look(q):
        for s in (-1, 1):
            K.bar(q, V(s * 0.36, -0.46, 0), V(s * 0.17, -0.12, h), 0.06)
            K.bar(q, V(s * 0.36, 0.46, 0), V(s * 0.17, 0.12, h), 0.045)
        n = round(h / 0.29)
        for k in range(1, n):
            f = k / n
            w, yy = 0.36 - 0.19 * f, -0.46 + 0.34 * f
            q.box(V(-w, yy - 0.05, h * f - 0.018), V(w, yy + 0.06, h * f + 0.018), 0.006)
        for f in (0.12, 0.45, 0.75):
            q.box(V(-0.36 + 0.19 * f, 0.46 - 0.34 * f - 0.015, h * f - 0.02), V(0.36 - 0.19 * f, 0.46 - 0.34 * f + 0.015, h * f + 0.02), 0.004)
        q.box(V(-0.24, -0.22, h - 0.05), V(0.24, 0.22, h), 0.012)
    p, d = stand(name, 'teal', x, y, (0.2, 0.2), h, look, turn=t, at=(0, 0.24, 1.5), n=Y, more=(((0, -0.24, 2.4), -Y, 0.1),))
    d('teal', lambda q: q.cyl(V(0, 0.21, 1.5), 0.14, 0.05, axis=Y, seg=18, bev=0.01).cyl(V(0, -0.21, 2.4), 0.14, 0.05, axis=Y, seg=18, bev=0.01).box(V(-0.25, 0.2, 1.46), V(0.25, 0.23, 1.54), 0.004))
    return p


# ===================================================================== the queue =====================================================================
def street():
    P1 = GR + 0.13 + GAP
    host = lambda x, y: R.host_at(STREET, x, y)  # noqa: E731
    # hens in stone on both sides of the steps: whoever ordered them knew
    for x in (XM - 3.0, XM + 3.0):
        p, d = on(host(x, 3.3), 'stone_hen', 'stone', V(x, 3.32, P1), (0.26, 0.26), 0.44, lambda q: q.box(V(-0.26, -0.26, 0), V(0.26, 0.26, 0.38), 0.03).box(V(-0.3, -0.3, 0.38), V(0.3, 0.3, 0.44), 0.015), 180, at=(0, -0.26, 0.2), n=(0, -1, 0))
        hen(d, 1.25, (0, 0.02, 0.44), 0, 'stone', 'stone')
    # the first in line has been there since yesterday
    x, y = 3.86, 2.4
    lw = host(x, y)
    f = Fine()
    z = GR + 0.2 + GAP
    f.px.box(V(x - 0.6, y - 0.3, z), V(x + 0.6, y + 0.36, z + 0.3), 0)
    f.look(lambda q: q.prism([V(x - 0.62, y - 0.3, z), V(x - 0.62, y + 0.42, z), V(x - 0.62, y + 0.06, z + 0.72)], V(1.24, 0, 0), 0.02))
    p = part('tent', 'orange', f)
    deco(p, 'yellow', Shape().prism([V(x - 0.63, y - 0.06, z), V(x - 0.63, y + 0.18, z), V(x - 0.63, y + 0.06, z + 0.5)], V(-0.012, 0, 0), 0.0))
    deco(p, 'wood', Shape().cyl(V(x - 0.6, y + 0.06, z + 0.4), 0.016, 0.85, seg=7).cyl(V(x + 0.6, y + 0.06, z + 0.4), 0.016, 0.85, seg=7))
    pad(p, V(x + 0.1, y + 0.23, z + 0.32), V(0, 0.9, 0.45), 0.13, 0.05, m='orange')
    anchor(lw, V(x, y, GR + 0.2), Z)
    x, y = 1.15, 3.36
    p, d = on(host(x, y), 'first_in_line', 'blue', V(x, y, P1), (0.2, 0.2), 0.8, lambda q: q.box(V(-0.2, -0.17, 0.26), V(0.2, 0.17, 0.3), 0.01).box(V(-0.2, 0.15, 0.3), V(0.2, 0.18, 0.62), 0.01), 150, at=(0, 0.0, 0.82))
    d('steel', lambda q: [q.cyl(V(a * 0.18, 0, 0.13), 0.012, 0.36, axis=V(0, b * 0.8, 1), seg=6) for a in (-1, 1) for b in (-1, 1)])
    H = K.human(B, p, at_(V(x, y, P1 + 0.29), 150, 1.05), 'plum', 'down', -4, 'denim', 'ginger', 'skin', ((-0.13, -0.18, 0.22), (0.14, -0.14, 0.1)), 'short', nod=12)
    deco(p, 'teal', into(Shape(), lambda q: q.lathe([(0.098, 0.4), (0.1, 0.45), (0.06, 0.52), (0, 0.53)], V(0, 0.01, 0)).blob(V(0, 0.01, 0.535), (0.03,) * 3, seg=8), H))
    d('red', lambda q: q.box(V(-0.17, -0.27, 0.3), V(0.17, 0.06, 0.4), 0.03).cyl(V(-0.14, -0.2, 0.56), 0.03, 0.12, seg=10))
    # grandpa with somebody on his shoulders
    x, y = 0.2, 3.38

    def grandpa(d, k):
        d('dark', lambda q: q.blob(V(0, -0.075, 0.6), (0.05, 0.02, 0.02), seg=8))
        body = at_(V(0, 0.07, 0.68), 0, 0.72)
        for m_, fn in (('yellow', lambda q: K.blend(q, [(V(0, 0, 0.12), (0.115, 0.09, 0.15)), (V(0, 0, 0.24), (0.11, 0.08, 0.07))], 0.045)), ('denim', lambda q: [rope(q, [V(e * 0.06, 0.0, 0.04), V(e * 0.12, -0.14, 0.03), V(e * 0.11, -0.19, -0.16)], [0.055, 0.05, 0.04], 7) for e in (-1, 1)]), ('skin', lambda q: q.blob(V(0, 0, 0.4), (0.08, 0.08, 0.088), seg=14, rings=9) and [rope(q, [V(e * 0.1, 0, 0.25), V(e * 0.24, -0.06, 0.44)], [0.034, 0.03], 6) for e in (-1, 1)])):
            d(m_, lambda q, fn=fn: into(q, fn, body))
        d('dino', lambda q: into(q, lambda e: e.blob(V(0, 0.02, 0.44), (0.095, 0.095, 0.075), seg=14, rings=8).box(V(-0.06, -0.16, 0.45), V(0.06, -0.05, 0.47), 0.006).blob(V(0, 0.02, 0.53), (0.012, 0.05, 0.03), seg=8).blob(V(0, 0.09, 0.5), (0.012, 0.04, 0.03), seg=8), body))
        d('black', lambda q: into(q, lambda e: [e.blob(V(s * 0.03, -0.076, 0.41), (0.009, 0.008, 0.012), seg=6, rings=4) for s in (-1, 1)], body))
    man('grandpa', 'green', 'dark', (x, y, P1), 172, 0.8, 'grey', 'short', ((-0.13, -0.14, 0.62), (0.13, -0.14, 0.62)), grandpa, host(x, y))
    q = [o for o in bpy.context.scene.objects if o.name == 'grandpa'][0]
    for o in list(q.children):                    # the screw goes on the cap of whoever is higher
        if o.type == 'EMPTY':
            bpy.data.objects.remove(o)
    k = 0.8 / 0.72
    M = Matrix.Translation(V(x, y, P1)) @ Matrix.Rotation(172 * D2R, 4, 'Z')
    for o in list(q.children):
        if o.name.endswith('_proxy'):
            o.data = o.data.copy()
            t = Shape().box(V(-0.17, -0.165, 0), V(0.17, 0.165, 1.09 * k), 0)
            place(t, o.matrix_world.inverted() @ M)
            me = bpy.data.meshes.new('px')
            t.bm.to_mesh(me)
            t.bm.free()
            o.data = me
    scr(q, M @ V(0, 0.08 * k, 1.09 * k), Z, True)
    # a tourist who takes a picture of everything
    x, y = -0.95, 3.36
    man('tourist', 'orange', 'skin_b', (x, y, P1), 196, 0.78, 'hair', 'long', ((-0.08, -0.2, 0.6), (0.08, -0.2, 0.6)), lambda d, k: (d('black', lambda q: q.box(V(-0.07, -0.25, 0.58), V(0.07, -0.17, 0.67), 0.008).cyl(V(0, -0.27, 0.62), 0.03, 0.05, axis=Y, seg=12)), d('blue', lambda q: q.box(V(-0.11, 0.08, 0.28), V(0.11, 0.2, 0.52), 0.03)), d('white', lambda q: q.lathe([(0.15, 0.69), (0.1, 0.7), (0.09, 0.76), (0, 0.775)]))), host(x, y))
    # a tortoise, who remembers her
    x, y = -1.95, 3.36
    p, d = on(host(x, y), 'old_tortoise', 'dino', V(x, y, P1), (0.26, 0.2), 0.36, lambda q: K.blend(q, [(V(0, 0.02, 0.12), (0.2, 0.2, 0.08)), (V(0, -0.25, 0.2), (0.06, 0.07, 0.07))], 0.034), 215, at=(0, 0.03, 0.38))
    d('leather', lambda q: q.lathe([(0.24, 0.12), (0.23, 0.2), (0.16, 0.31), (0.06, 0.365), (0, 0.37)], V(0, 0.03, 0), seg=20))
    d('dino', lambda q: [q.cyl(V(a * 0.14, b * 0.13 + 0.02, 0.05), 0.05, 0.1, seg=9) for a in (-1, 1) for b in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.045, -0.3, 0.225), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)] and [K.torus(q, V(e * 0.035, -0.312, 0.222), 0.024, 0.005, Y, 12, 4) for e in (-1, 1)])
    # when they open
    q, g = host(XM + 0.2, 2.62), Matrix.Translation(V(XM + 0.42, 2.62, FZ)) @ Matrix.Rotation(PI, 4, 'Z')
    deco(q, 'door', Shape().box(V(-0.24, -0.02, 0.24), V(0.24, 0.02, 0.62), 0.01, g))
    deco(q, 'brass', into(Shape(), lambda s: s.cyl(V(0, 0.02, 0.14), 0.02, 0.26, seg=8).cyl(V(0, 0.02, 0.015), 0.13, 0.03, seg=18), g))
    for i, (t, h) in enumerate((('OPEN', 0.09), ('10 UUR', 0.085))):
        decal(deco(q, 'white', K.letters(Shape(), t, g @ facing(V(0, -0.022, 0.53 - 0.115 * i), -Y), h, 0.008, 0.003)))


# ===================================================================== the depot =====================================================================
def depot():
    z0 = G1 + 0.006
    zf = 0.672
    xm = -1.9
    for i, (a, b) in enumerate(((GX0, xm - 0.004), (xm + 0.004, DX - 0.006))):
        p = part('depot_floor', 'concrete', bx(a, b, GY0, DY - 0.006, z0, zf, 0.4), bev=0.01)
        DEPOT[a - 0.01, b + 0.01, GY0, DY] = p
        decal(deco(p, 'yellow', Shape().box(V(a + 0.05 * (1 - i), -2.02, zf - 0.01), V(b - 0.05 * i, -1.97, zf + 0.002))))
        for x in ((a + b) / 2 - 0.5, (a + b) / 2 + 0.5):
            anchor(R.host_at(SLAB, x, -1.2), V(x, -1.2, G1), Z)
        scr(p, V((-3.25, 0.25)[i], GY0, 0.59), -Y, True)
        q = part('depot_wall', 'brick', bx(a, b, 0.6, DY - 0.006, zf + GAP, GR - 0.004, 0.35))
        R.masonry(B, q, V(a, 0.6, zf + GAP), X, b - a, -Y, zf + GAP, GR - 0.01, 0.3, 0.11, ('brick_b',), 'mortar', 0.3, None, 0.01, 9 + i)
        scr(q, V((-2.7, 0.5)[i], 0.6, 1.45), -Y, True)
        x = (GX0 + 0.12, DX - 0.14)[i]
        deco(p, 'concrete', Shape().box(V(x - 0.11, GY0 + 0.02, zf - 0.01), V(x + 0.11, GY0 + 0.24, 1.6), 0.015))
    q = part('depot_beam', 'iron', bx(GX0, DX - 0.006, GY0 + 0.004, GY0 + 0.26, 1.607, GR - 0.004, 0.4), bev=0.01)
    R.words(B, q, 'white', 'DEPOT', V(-3.35, GY0 + 0.002, 1.7), -Y, 0.12, 0.01, 0.004, 1.3)
    R.words(B, q, 'white', 'STIL', V(-0.95, GY0 + 0.002, 1.7), -Y, 0.12, 0.01, 0.004, 1.3)
    scr(q, V(-2.72, GY0 + 0.004, 1.7), -Y, True)
    scr(q, V(0.2, GY0 + 0.004, 1.7), -Y, min_cx=0.1)
    host = lambda x, y: R.host_at(DEPOT, x, y)  # noqa: E731
    F_ = lambda x, y: V(x, y, zf + GAP)  # noqa: E731
    # a mammoth that doesn't fit its crate
    x, y = -3.55, -2.85
    p, d = on(host(x, y), 'mammoth_crate', 'crate', F_(x, y), (0.5, 0.34), 0.42, lambda q: q.box(V(-0.5, -0.34, 0), V(0.5, 0.34, 0.42), 0.015), 6, at=(0.36, -0.34, 0.165), n=(0, -1, 0))
    d('wood', lambda q: [q.box(V(a - 0.04, -0.355, 0), V(a + 0.04, -0.335, 0.43), 0.004) for a in (-0.45, 0.46)])
    d('mammoth', lambda q: K.blend(q, [(V(0, 0.03, 0.62), (0.17, 0.16, 0.18)), (V(0, -0.1, 0.5), (0.1, 0.12, 0.13))], 0.04) and [rope(q, *K.flowing([V(e * 0.09, -0.16, 0.5), V(e * 0.2, -0.4, 0.42), V(e * 0.34, -0.52, 0.52), V(e * 0.33, -0.5, 0.7), V(e * 0.22, -0.44, 0.78)], [0.05, 0.05, 0.045, 0.035, 0.012], 3), seg=8) for e in (-1, 1)])
    d('dark', lambda q: [q.blob(V(e * 0.08, -0.1, 0.65), (0.045, 0.05, 0.05), seg=9, rings=6) for e in (-1, 1)] and q.blob(V(0, -0.14, 0.72), (0.05, 0.04, 0.035), seg=9, rings=6))
    decal(d('door', lambda q: K.letters(q, 'MAMMOET', facing(V(0.0, -0.342, 0.33), -Y), 0.09, 0.012, 0.004)))
    # box two of two
    x, y = -0.75, -3.05
    p, d = on(host(x, y), 'second_box', 'card', F_(x, y), (0.36, 0.26), 0.44, lambda q: q.box(V(-0.36, -0.26, 0), V(0.36, 0.26, 0.44), 0.01), -8, at=(0.26, -0.26, 0.165), n=(0, -1, 0))
    d('card', lambda q: [q.box(V(-0.34, e * 0.25 - 0.025, 0.43), V(0.34, e * 0.25 + 0.025, 0.445), 0.002, Matrix.Translation(V(0, 0, 0.0))) for e in (-1, 1)])
    d('bone', lambda q: [shaft(q, [(V(a, b, 0.35), 0.03, 0.03), (V(a + c, b, 0.62), 0.028, 0.028), (V(a + c * 1.15, b, 0.67), 0.055, 0.045), (V(a + c * 1.3, b, 0.71), 0.04, 0.035)], X, 8) for a, b, c in ((-0.22, 0.02, -0.08), (-0.08, 0.1, 0.03), (0.08, -0.06, -0.04), (0.2, 0.08, 0.1))] and K.torus(q, V(0.0, -0.02, 0.5), 0.13, 0.03, V(1, 0.3, 0), 18, 6))
    for i, t in enumerate(('OMA', 'DOOS 2')):
        decal(d('door', lambda q, t=t, i=i: K.letters(q, t, facing(V(-0.07, -0.262, 0.35 - 0.13 * i), -Y), 0.11 - 0.02 * i, 0.012, 0.005)))
    # who'd rather not talk about it
    x, y = -1.75, -2.95
    man('archivist', 'coat', 'plum', F_(x, y), 10, 0.72, 'grey', 'bun', ((-0.03, -0.125, 0.585), (0.18, -0.1, 0.4)), lambda d, k: (GLASSES(d), d('steel', lambda q: q.cyl(V(0.18, -0.16, 0.4), 0.025, 0.14, axis=Y, seg=10)), d('lamp', lambda q: q.cyl(V(0.18, -0.235, 0.4), 0.03, 0.02, axis=Y, seg=12))), host(x, y))
    # something with horns under a sheet
    x, y = -2.55, -1.55
    p, d = on(host(x, y), 'covered_one', 'white', F_(x, y), (0.55, 0.4), 0.7, lambda q: K.loft(q, [[V(0.58 * a * math.cos(t) * (1 + 0.05 * math.sin(t * 7) * (1 - z)), 0.42 * a * math.sin(t) * (1 + 0.05 * math.sin(t * 7) * (1 - z)), z) for t in (2 * PI * k / 36 for k in range(36))] for a, z in ((1.05, 0.0), (0.98, 0.2), (0.86, 0.45), (0.6, 0.62), (0.25, 0.69))]), 0, at=(0, -0.0, 0.7))
    d('bone', lambda q: [rope(q, [V(e * 0.2, -0.3, 0.5), V(e * 0.24, -0.46, 0.62), V(e * 0.25, -0.56, 0.78)], [0.055, 0.04, 0.008], 8) for e in (-1, 1)] and rope(q, [V(0, -0.38, 0.28), V(0, -0.52, 0.36), V(0, -0.57, 0.46)], [0.045, 0.034, 0.007], 8))
    d('yellow', lambda q: q.box(V(0.2, -0.45, 0.1), V(0.38, -0.44, 0.22), 0.002))
    # jars on a shelf
    x, y = -0.55, 0.37
    p, d = on(host(x, y), 'jar_shelf', 'wood_b', F_(x, y), (0.75, 0.18), 0.98, lambda q: [q.box(V(-0.75, -0.18, z), V(0.75, 0.18, z + 0.045), 0.006) for z in (0.06, 0.42, 0.93)] and [q.box(V(a - 0.03, -0.18, 0), V(a + 0.03, 0.18, 0.98), 0.006) for a in (-0.74, 0, 0.74)], 0, at=(0, -0.18, 0.62), n=(0, -1, 0))
    cols = ('leaf', 'yellow', 'pink', 'teal', 'orange', 'plum', 'blue')
    for i, m_ in enumerate(cols):
        a, z = -0.58 + 0.3 * (i % 5) + (0.15 if i > 4 else 0), 0.465 if i < 5 else 0.105
        d(m_, lambda q, a=a, z=z: q.cyl(V(a, -0.02, z + 0.11), 0.095, 0.22, seg=14, bev=0.012))
        d('white', lambda q, a=a, z=z: q.cyl(V(a, -0.02, z + 0.24), 0.085, 0.035, seg=14))
        d('black', lambda q, a=a, z=z: [q.blob(V(a + e * 0.03, -0.112, z + 0.13), (0.013, 0.01, 0.015), seg=6, rings=4) for e in (-1, 1)])
    d('wood_b', lambda q: q.box(V(-0.12, -0.185, 0.52), V(0.12, -0.15, 0.72), 0.01))
    # a mummy who got up, and what it got up from
    x, y = -3.95, 0.3
    p, d = on(host(x, y), 'mummy_case', 'brass', F_(x, y), (0.27, 0.2), 0.98, lambda q: K.loft(q, [[V(w * u, 0.18 * v, z) for u, v in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 1), (-1, 1))] for z, w in ((0, 0.17), (0.3, 0.2), (0.62, 0.28), (0.74, 0.17), (0.9, 0.17), (0.98, 0.1))]), 0, at=(0, -0.19, 0.5), n=(0, -1, 0))
    d('blue', lambda q: [q.box(V(-0.2 - 0.02 * i, -0.195, 0.12 + 0.13 * i), V(0.2 + 0.02 * i, -0.17, 0.165 + 0.13 * i), 0.004) for i in range(4)])
    d('brass', lambda q: q.cyl(V(0, -0.17, 0.5), 0.13, 0.05, axis=Y, seg=16))
    d('black', lambda q: [q.blob(V(e * 0.06, -0.182, 0.83), (0.03, 0.01, 0.016), seg=8, rings=4) for e in (-1, 1)])
    x, y = -3.1, 0.05
    p, d = on(host(x, y), 'breakfast', 'wood', F_(x, y), (0.34, 0.24), 0.78, lambda q: q.box(V(0.02, -0.2, 0.3), V(0.42, 0.2, 0.34), 0.01).cyl(V(0.24, 0, 0.15), 0.03, 0.3, seg=8).box(V(-0.38, -0.15, 0.22), V(-0.08, 0.15, 0.26), 0.01).cyl(V(-0.23, 0, 0.11), 0.03, 0.22, seg=8), 0, at=(-0.2, 0, 0.79))
    g = Matrix.Translation(F_(x, y)) @ at_(V(-0.2, 0, 0.27), 90, 1.05)
    K.human(B, p, g, 'bandage', 'down', 0, 'bandage', 'bandage', 'bandage', ((-0.12, -0.26, 0.17), (0.1, -0.16, 0.33)), 'short', 'bandage')
    d('white', lambda q: q.cyl(V(0.24, 0.0, 0.35), 0.1, 0.015, seg=18).lathe([(0.03, 0.34), (0.045, 0.42), (0, 0.36)], V(0.1, -0.13, 0), seg=10))
    d('yellow', lambda q: q.blob(V(0.24, 0, 0.36), (0.035, 0.035, 0.02), seg=8))
    # the whole world, for whoever needs to know where a bone came from
    x, y = 0.38, -1.95
    p, d = on(host(x, y), 'globe', 'blue', F_(x, y), (0.27, 0.27), 0.74, lambda q: q.blob(V(0, 0, 0.45), (0.26, 0.26, 0.26), seg=24, rings=14), 0)
    d('green', lambda q: [q.blob(V(0.25 * math.cos(a) * math.cos(b), 0.25 * math.sin(a) * math.cos(b), 0.45 + 0.25 * math.sin(b)), (c, c, c * 0.8), seg=8, rings=5) for a, b, c in ((-1.4, 0.5, 0.08), (-1.7, 0.1, 0.09), (-2.4, 0.4, 0.1), (-0.6, 0.0, 0.1), (-1.2, -0.5, 0.07), (0.6, 0.3, 0.1), (2.2, 0.1, 0.1))])
    d('brass', lambda q: K.torus(q, V(0, 0, 0.45), 0.285, 0.014, Y, 30, 5).cyl(V(0, 0, 0.1), 0.02, 0.18, seg=8).cyl(V(0, 0, 0.015), 0.16, 0.03, seg=18))


# ===================================================================== in the soil =====================================================================
def beetle(arms=((-0.17, -0.12, 0.26), (0.17, -0.12, 0.26))):
    """A beetle on its hind legs, 0.5 high, looking to -y: look() for its shell, bits(d) for the rest."""
    def look(q):
        q.blob(V(0, 0.045, 0.2), (0.125, 0.09, 0.165), seg=14, rings=9)
        q.blob(V(0, 0.0, 0.385), (0.085, 0.075, 0.07), seg=12, rings=8)

    def bits(d):
        d('black', lambda q: q.blob(V(0, -0.01, 0.2), (0.095, 0.085, 0.14), seg=12, rings=8).box(V(-0.006, 0.13, 0.06), V(0.006, 0.142, 0.34), 0) and [rope(q, [V(s * 0.08, -0.03, 0.29), V(s * 0.15, -0.05, 0.24), V(*a)], 0.013, 5) for s, a in zip((-1, 1), arms)] and [rope(q, [V(s * 0.08, -0.03, 0.18), V(s * 0.15, -0.07, 0.17), V(s * 0.14, -0.11, 0.12)], 0.011, 5) for s in (-1, 1)] and [rope(q, [V(s * 0.05, 0, 0.08), V(s * 0.08, -0.02, 0.0)], 0.018, 5) for s in (-1, 1)] and [rope(q, *K.flowing([V(s * 0.035, -0.03, 0.44), V(s * 0.07, -0.07, 0.52), V(s * 0.12, -0.08, 0.53)], 0.007, 2), seg=4) for s in (-1, 1)])
        d('white', lambda q: [q.blob(V(s * 0.04, -0.062, 0.4), (0.032, 0.026, 0.036), seg=9, rings=6) for s in (-1, 1)])
        d('black', lambda q: [q.blob(V(s * 0.038, -0.085, 0.4), (0.014, 0.01, 0.017), seg=6, rings=4) for s in (-1, 1)])
    return look, bits


def beetle_in(host, name, m, c, turn, z=0.2, k=1.0, **kw):
    look, bits = beetle(**kw)
    p, g, d = K.den(B, host, name, m, c, 0.18, z, lambda q: into(q, look, Matrix.Scale(k, 4)), turn, 0.5, GAP)
    bits(lambda mm, fn: d(mm, lambda q: into(q, fn, Matrix.Scale(k, 4))))
    d(m, lambda q: q.blob(V(0, -0.13, z), (0.085, 0.05, 0.085), seg=12, rings=6))
    return p, g, d


def below():
    fr = R.host_at(SOIL, 2.5, -3)
    y, zf = GY0 + 0.24, 0.672
    # ----- the beetles have a museum too: one chicken bone, on a rock of its own, with a scaffold of matches
    x = 2.72
    p, g, d = K.den(B, fr, 'chicken_bone', 'rock', V(x, y, zf), 0.42, 0.18, lambda q: q.box(V(-0.42, -0.16, 0), V(0.42, 0.16, 0.3), 0.04), 0, 0.72, GAP)
    up = lambda fn: lambda q: into(q, fn, Matrix.Translation(V(0, 0, 0.15)))  # noqa: E731
    d('bone', up(lambda q: shaft(q, [(V(-0.34, 0, 0.36), 0.05, 0.05), (V(-0.3, 0, 0.375), 0.075, 0.07), (V(-0.22, 0, 0.4), 0.05, 0.05), (V(0.0, 0, 0.47), 0.042, 0.042), (V(0.2, 0, 0.53), 0.055, 0.055), (V(0.29, 0, 0.56), 0.085, 0.08), (V(0.35, 0, 0.58), 0.05, 0.05)], Y, 10) and [q.blob(V(-0.35, 0, 0.36 + e * 0.045), (0.05, 0.05, 0.045), seg=9, rings=6).blob(V(0.34, e * 0.04, 0.58), (0.055, 0.055, 0.055), seg=9, rings=6) for e in (-1, 1)]))
    d('iron', up(lambda q: [q.cyl(V(a, 0, (0.13 + b) / 2), 0.012, b - 0.13, seg=6) for a, b in ((-0.2, 0.38), (0.18, 0.49))]))
    d('wood', up(lambda q: [q.cyl(V(a, b, 0.38), 0.011, 0.6, seg=5) for a in (0.3, 0.46) for b in (0.1, 0.2)] and q.box(V(0.28, 0.08, 0.4), V(0.48, 0.22, 0.415))))
    d('red', up(lambda q: [q.blob(V(a, b, 0.69), (0.02, 0.02, 0.026), seg=6, rings=4) for a in (0.3, 0.46) for b in (0.1, 0.2)]))
    d('door', lambda q: q.box(V(-0.4, -0.18, 0.1), V(-0.15, -0.155, 0.22), 0.006))
    decal(deco(p, 'white', K.letters(Shape(), 'KIP', g @ facing(V(-0.275, -0.183, 0.16), -Y), 0.075, 0.008, 0.003)))
    p, g, d = beetle_in(fr, 'beetle_guide', 'teal', V(x - 0.78, y, zf), 25, arms=((-0.17, -0.1, 0.5), (0.16, -0.12, 0.3)))
    d('wood', lambda q: q.cyl(V(-0.17, -0.1, 0.58), 0.008, 0.3, seg=5))
    d('yellow', lambda q: q.prism([V(-0.17, -0.1, 0.73), V(-0.17, -0.1, 0.6), V(-0.02, -0.12, 0.665)], V(0, 0.01, 0)))
    p, g, d = beetle_in(fr, 'beetle_visitor', 'plum', V(x + 0.72, y, zf), -28, arms=((-0.12, -0.16, 0.36), (0.12, -0.16, 0.36)))
    d('black', lambda q: q.box(V(-0.05, -0.2, 0.33), V(0.05, -0.15, 0.39), 0.006).cyl(V(0, -0.21, 0.36), 0.02, 0.03, axis=Y, seg=9))
    p, g, d = beetle_in(fr, 'beetle_child', 'red', V(x + 1.14, y, zf), -20, 0.18, 0.74, arms=((-0.17, -0.12, 0.44), (0.17, -0.12, 0.44)))
    p, g, d = beetle_in(fr, 'beetle_cashier', 'yellow', V(x - 1.2, y + 0.07, zf + 0.07), 10, 0.3, 0.95)
    d('card', lambda q: q.box(V(-0.17, -0.24, -0.07), V(0.17, -0.12, 0.2), 0.01))
    decal(deco(p, 'door', K.letters(Shape(), 'KASSA', g @ facing(V(0, -0.243, 0.135), -Y), 0.065, 0.006, 0.002)))
    # ----- behind, on the left: moles dig up something very old
    bl, br = R.host_at(SOIL, -2, 3), R.host_at(SOIL, 2, 3)
    y = GY1 - 0.24
    p, g, d = K.den(B, bl, 'garden_gnome', 'soil_c', V(-2.35, y, zf), 0.5, 0.19, lambda q: q.blob(V(0, 0.02, 0.0), (0.55, 0.24, 0.16), seg=20, rings=8).blob(V(0.0, -0.12, 0.13), (0.17, 0.08, 0.13), seg=12, rings=7), 180, 0.62, GAP)
    Mg = Matrix.Translation(V(0.16, 0.0, 0.16)) @ Matrix.Rotation(-68 * D2R, 4, 'Y')
    for mm, fn in (('blue', lambda q: q.blob(V(0, 0, 0.0), (0.12, 0.11, 0.17), seg=12, rings=8)), ('skin', lambda q: q.blob(V(0, -0.02, 0.2), (0.085, 0.08, 0.08), seg=12, rings=8).blob(V(0, -0.1, 0.2), (0.03, 0.03, 0.03), seg=7, rings=5)), ('white', lambda q: q.blob(V(0, -0.06, 0.11), (0.08, 0.06, 0.11), seg=10, rings=7)), ('red', lambda q: q.cyl(V(0, 0.0, 0.39), 0.1, 0.32, r2=0.005, seg=14)), ('black', lambda q: [q.blob(V(e * 0.035, -0.09, 0.235), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])):
        d(mm, lambda q, fn=fn: into(q, fn, Mg))
    d('white', lambda q: [q.cyl(V(a, -0.2, 0.17), 0.008, 0.2, seg=5) for a in (-0.48, 0.48)] and q.cyl(V(0, -0.2, 0.25), 0.004, 0.96, axis=X, seg=4))
    p, g, d = R.in_den(B, bl, 'digging_mole', 'mole', V(-1.5, y, zf), 0.2, 158, 0.86, arms=((-0.2, -0.16, 0.26), (0.13, -0.15, 0.22)))
    d('wood', lambda q: q.cyl(V(-0.22, -0.18, 0.24), 0.01, 0.16, axis=V(-1, -0.3, -0.4), seg=6))
    d('yellow', lambda q: q.box(V(-0.33, -0.22, 0.17), V(-0.28, -0.16, 0.22), 0.004).lathe([(0.105, 0.52), (0.1, 0.56), (0.05, 0.61), (0, 0.615)], V(0, 0, 0)))
    p, g, d = R.in_den(B, bl, 'sieving_mole', 'mole', V(-3.18, y, zf), 0.2, 200, 0.86, arms=((-0.15, -0.17, 0.32), (0.15, -0.17, 0.32)))
    d('wood', lambda q: K.torus(q, V(0, -0.2, 0.34), 0.13, 0.02, Z, 20, 6))
    d('soil_c', lambda q: q.blob(V(0, -0.2, 0.35), (0.11, 0.11, 0.04), seg=12, rings=5) and [q.blob(V(0.03 * math.sin(i * 3), -0.2 + 0.03 * math.cos(i * 2), 0.27 - 0.05 * i), (0.014,) * 3, seg=5, rings=4) for i in range(5)])
    # ----- on the right: what they found before
    p, g, d = R.in_den(B, br, 'map_mole', 'mole', V(3.35, y, zf), 0.19, 168, 0.88, arms=((-0.16, -0.18, 0.34), (0.16, -0.18, 0.34)), eyes='shades')
    d('paper', lambda q: q.box(V(-0.2, -0.215, 0.27), V(0.2, -0.205, 0.47), 0.003))
    d('red', lambda q: [q.box(V(-0.05, -0.222, 0.0), V(0.05, -0.214, 0.016), 0, Matrix.Translation(V(0.08, 0, 0.37)) @ Matrix.Rotation(e * 0.8, 4, 'Y')) for e in (-1, 1)])
    p, g, d = K.den(B, br, 'mole_cart', 'wood_b', V(2.35, y, zf), 0.4, 0.2, lambda q: q.box(V(-0.4, -0.16, 0.12), V(0.4, 0.14, 0.32), 0.015), 180, 0.72, GAP)
    d('iron', lambda q: [K.torus(q, V(a, -0.175, 0.09), 0.07, 0.018, Y, 16, 5) for a in (-0.25, 0.25)] and q.box(V(-1.2, -0.2, 0.0), V(1.0, -0.17, 0.02)))
    d('orange', lambda q: q.lathe([(0.05, 0.3), (0.11, 0.42), (0.1, 0.52), (0.045, 0.6), (0.06, 0.66), (0.045, 0.66), (0, 0.6)], V(-0.2, 0, 0), seg=16))
    d('black', lambda q: q.lathe([(0.112, 0.45), (0.112, 0.48)], V(-0.2, 0, 0), seg=16))
    d('steel', lambda q: q.lathe([(0.05, 0.3), (0.13, 0.46), (0.14, 0.5), (0.0, 0.42)], V(0.14, 0.0, 0), seg=16) and q.cyl(V(0.14, 0, 0.34), 0.03, 0.16, seg=8))
    d('white', lambda q: [q.blob(V(0.14 + 0.05 * math.cos(i * 2.1), 0.05 * math.sin(i * 2.1), 0.5), (0.05,) * 3, seg=8) for i in range(3)])
    p, g, d = R.in_den(B, br, 'pushing_mole', 'mole', V(1.55, y, zf), 0.2, 215, 0.84, arms=((-0.18, -0.16, 0.36), (0.02, -0.2, 0.36)))
    d('lamp', lambda q: q.blob(V(0, -0.1, 0.545), (0.03, 0.026, 0.03), seg=8, rings=6))
    d('banner', lambda q: q.lathe([(0.105, 0.52), (0.1, 0.56), (0.05, 0.61), (0, 0.615)], V(0, 0, 0)))


def nest():
    """Under the hall, where nobody looks: she has a grandchild."""
    z = G1 + 0.006
    c = V(2.25, -0.75, z)
    p = fl_ = part('nest_floor', 'soil_c', bx(DX + 0.004, 3.594, -2.344, DY - 0.006, z, 0.64, 0.35), bev=0.01)
    for x, y in ((1.4, -1.7), (3.0, 0.2)):
        anchor(R.host_at(SLAB, x, y), V(x, y, G1), Z)
        scr(p, V(x, y, 0.64), Z, x < 2, 0.1)
    zf = 0.647
    c.z = zf
    f = Fine()
    f.px.box(c + V(-0.75, -0.75, 0), c + V(0.75, 0.75, 0.16), 0)
    f.look(lambda q: q.lathe([(0.55, 0), (0.85, 0.05), (0.92, 0.16), (0.8, 0.26), (0.6, 0.2), (0.45, 0.12), (0, 0.1)], c, seg=32))
    n = part('nest', 'crate', f)
    q, r = Shape(), random.Random(8)
    for _ in range(150):
        a, rr = r.uniform(0, 2 * PI), r.uniform(0.6, 0.95)
        o = c + V(rr * math.cos(a), rr * math.sin(a), 0.12 + 0.14 * (1 - abs(rr - 0.8) / 0.25))
        d_ = V(-math.sin(a) + r.uniform(-0.5, 0.5), math.cos(a) + r.uniform(-0.5, 0.5), r.uniform(-0.15, 0.3)).normalized()
        q.cyl(o, 0.012, r.uniform(0.25, 0.45), axis=d_, seg=4)
    deco(n, 'chick', q)
    anchor(p, V(c.x, c.y, 0.64), Z)
    e = c
    f = Fine()
    f.px.cyl(e + Z * 0.41, 0.4, 0.48, seg=14)
    zig = lambda k: 0.62 + 0.05 * (1 if k % 2 else -1)  # noqa: E731
    f.look(lambda q: K.loft(q, [[e + V(r_ * math.cos(2 * PI * k / 24), r_ * math.sin(2 * PI * k / 24), (zz if zz else zig(k))) for k in range(24)] for r_, zz in ((0.18, 0.13), (0.3, 0.2), (0.39, 0.36), (0.42, 0.5), (0.405, 0), (0.38, 0), (0.37, 0.5))]))
    p = part('egg', 'shell', f)
    anchor(n, c + Z * 0.16, Z)
    q = Shape()
    for a, b, k in ((-1.2, 0.35, 0.07), (-1.9, 0.45, 0.05), (-0.4, 0.42, 0.06), (0.6, 0.35, 0.07), (2.2, 0.4, 0.08), (-2.7, 0.3, 0.06)):
        q.blob(e + V(0.39 * math.cos(a), 0.39 * math.sin(a), b), (k, k, k), seg=9, rings=5)
    deco(p, 'fern', q)
    hd = e + V(0.02, -0.06, 0.7)                 # who looks over the edge
    deco(p, 'dino', K.blend(Shape(), [(hd, (0.19, 0.2, 0.17)), (hd + V(0.0, -0.2, -0.05), (0.125, 0.14, 0.1)), (e + V(0, 0.05, 0.5), (0.24, 0.24, 0.2))], 0.045))
    deco(p, 'white', Shape().blob(hd + V(-0.11, -0.12, 0.09), (0.062, 0.055, 0.068), seg=12, rings=8).blob(hd + V(0.11, -0.12, 0.09), (0.062, 0.055, 0.068), seg=12, rings=8).cyl(hd + V(-0.05, -0.31, -0.13), 0.02, 0.05, r2=0.002, axis=-Z, seg=6).cyl(hd + V(0.05, -0.31, -0.13), 0.02, 0.05, r2=0.002, axis=-Z, seg=6))
    deco(p, 'black', Shape().blob(hd + V(-0.105, -0.17, 0.095), (0.026, 0.018, 0.032), seg=8, rings=5).blob(hd + V(0.105, -0.17, 0.095), (0.026, 0.018, 0.032), seg=8, rings=5).blob(hd + V(-0.035, -0.335, 0.0), (0.012,) * 3, seg=6, rings=4).blob(hd + V(0.035, -0.335, 0.0), (0.012,) * 3, seg=6, rings=4))
    f = Fine()                                    # the top of the shell, worn as a hat
    f.px.box(hd + V(-0.19, -0.19, 0.12), hd + V(0.19, 0.19, 0.27), 0)
    f.look(lambda q: K.loft(q, [[hd + V(r_ * math.cos(2 * PI * k / 20), 0.02 + r_ * math.sin(2 * PI * k / 20), zz + (0.03 * (-1) ** k if i == 0 else 0)) for k in range(20)] for i, (r_, zz) in enumerate(((0.22, 0.12), (0.2, 0.19), (0.14, 0.25), (0.05, 0.275)))]))
    h = part('egg_hat', 'shell', f)
    scr(h, hd + V(0, 0, 0.275), Z, True)
    scr(p, e + V(0.0, 0.32, 0.65), Z, True)
    # a beetle keeps it warm
    look, bits = beetle(((-0.12, -0.16, 0.3), (0.12, -0.16, 0.3)))
    q, d = on(fl_, 'beetle_nanny', 'blue', V(1.45, 0.25, zf), (0.17, 0.17), 0.46, look, 130)
    bits(d)
    d('banner', lambda s: s.box(V(-0.12, -0.2, 0.12), V(0.12, -0.17, 0.3), 0.02))
    d('steel', lambda s: [s.cyl(V(e_ * 0.05, -0.2, 0.34), 0.006, 0.26, axis=V(e_ * 0.6, 0, 1), seg=5) for e_ in (-1, 1)])


# ===================================================================== put together =====================================================================
ground()
rock()
backbone()
ribs()
hips()
leg(-1, (-1.2, SY - 0.5, 4.95), (-0.52, SY - 0.68, 4.0), (-0.95, SY - 0.66, 3.05), (-0.15, SY - 0.68, 2.45), 'r')
leg(1, (-1.25, SY + 0.5, 4.95), (-0.95, SY + 0.68, 3.95), (-1.95, SY + 0.66, 3.2), (-1.75, SY + 0.7, 2.45), 'l')
shoulders()
head()
jaw()
posts()
museum()
scaffolds()
granny_things()
inside_her()
family()
staff()
street()
depot()
below()
nest()

K.fewer_shades(K.FAMILIES + (('white', 'paper', 'coat'),))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.14, grime=0.09, base=0.95, decal_ao=0.4,
                   grain={'wood': ((2, 14, 14), 0.1), 'wood_b': ((2, 14, 14), 0.1), 'crate': ((14, 2, 14), 0.1), 'bone': ((5, 5, 5), 0.07), 'rock': ((6, 6, 6), 0.14), 'sand': ((30, 30, 30), 0.1), 'stone': ((8, 8, 8), 0.06)})
    print('meshes saved:', K.mix_colours(ROOT, 'dinosaur'))
B.save(ROOT, 'dinosaur')
