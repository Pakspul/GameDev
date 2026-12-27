"""The duck factory for Unscrew: BADEEND (Dutch for rubber duck), the place all the family's rubber ducks come from. One in ten thousand comes
out real, and number 70.000 has just come off the belt. The inspector's form only knows GOED (good) and FOUT (wrong).

Nothing is static: yard, pond, cellar, drain, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/duckfactory.blend and exports games/unscrew/real/duckfactory.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/duckfactory.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. The giant duck opens before the office tower under it, floor by floor; the hall
goes from its saw-tooth roof to the machines; the chimneys go from their bubbles to the boiler house.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: ducks > belt > yard > cellar and soil > foundation;
  * nothing in the yard points back at the factory (+y), and nothing beside it at its right wall (-x);
  * the tower's wall on the hall's side hangs from the floor above it, so the two never wait for each other.
"""
# ruff: noqa: B023, E731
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
from unscrew_kit import Shape, Fine, bx, sb, solid, decal, facing, at_, into  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7)
PI = math.pi


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
_link = K.link_parent


def quick_link(obj, parent):
    """link_parent() without a scene update for what hasn't been moved: with this many small pieces that update is most of the build."""
    if obj.matrix_basis != Matrix.Identity(4) or parent.matrix_basis != Matrix.Identity(4):
        return _link(obj, parent)
    obj.parent = parent
    return obj


K.link_parent = quick_link
_blob, _torus = K.Shape.blob, K.torus


def light_blob(self, center, radii, seg=16, rings=8, shape=None):
    """A blob with no more cuts than its size asks for: hands, eyes and buttons are most of the pieces here."""
    r = max(radii)
    s, n = (6, 4) if r < 0.035 else (9, 5) if r < 0.06 else (10, 6) if r < 0.1 else (13, 8) if r < 0.16 else (99, 99)
    return _blob(self, center, radii, min(seg, s), min(rings, n), shape)


def light_torus(sh, center, R_, r, axis=(0, 0, 1), seg=28, ring=8, **kw):
    return _torus(sh, center, R_, r, axis, min(seg, 10 if R_ < 0.04 else 16 if R_ < 0.11 else 20 if R_ < 0.24 else 99), min(ring, 4 if r < 0.013 else 6 if r < 0.03 else 99), **kw)


def finish(self, name, material):
    """Shape.finish(), which lets every open sheet keep the front it was drawn with. It gives them a random one otherwise, and shadows
    then speckle on half of them."""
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
        if any(e.is_boundary for f in isle for e in f.edges):
            sheets += isle
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in sheets:
        if f.normal.dot(was[f]) < 0:
            f.normal_flip()
    return K.mesh_obj(name, bm, material, smooth=False)


_letters = K.letters


def light_letters(sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=4):
    """Letters; small ones are paint, only their fronts."""
    if height > 0.09:
        return _letters(sh, text, fr, height, depth, fat, spacing, slant, min(curve, 2 if height < 0.18 else 4))
    t = _letters(Shape(), text, Matrix.Identity(4), height, depth, fat, spacing, slant, 1 if height < 0.06 else 2)
    t.bm.normal_update()
    top = max(v.co.z for v in t.bm.verts)
    bmesh.ops.delete(t.bm, geom=[f for f in t.bm.faces if f.normal.z < 0.9 and f.normal.z > -0.9 or f.calc_center_median().z < top - 1e-5], context='FACES')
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


K.Shape.blob, K.torus, K.Shape.finish, K.letters = light_blob, light_torus, finish, light_letters
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'tile': ('#7fcac8', 0.32), 'tile_j': ('#e4f5f2', 0.6), 'tile_d': ('#23858c', 0.35), 'plaster': ('#f3ead8', 0.8), 'frame': ('#fbf7ec', 0.5), 'roof': ('#e35f4b', 0.6), 'roof_b': ('#c94c3b', 0.65),
    'brick': ('#c9775c', 0.88), 'brick_b': ('#b7644b', 0.88), 'brick_j': ('#e6c9b2', 0.9), 'stack': ('#fbf4e6', 0.6), 'stack_b': ('#e35f4b', 0.6), 'sign': ('#1f4f73', 0.5), 'floor': ('#c4b496', 0.7), 'floor_b': ('#a89878', 0.7),
    'truck': ('#3a6fc0', 0.38, 0.1), 'truck_b': ('#fbf6ea', 0.42), 'paving': ('#b9b2a4', 0.9), 'paving_b': ('#968e80', 0.9), 'concrete': ('#bdb8ac', 0.9), 'concrete_b': ('#a29c8f', 0.9),
    'glass': ('#c8ecef', 0.06, 0.1, 0, 0.26), 'bubble': ('#e2f4ff', 0.03, 0.1, 0, 0.3), 'glass_d': ('#21404f', 0.1, 0.3), 'water': ('#4fb6cf', 0.12, 0.1), 'water_b': ('#8fdbe6', 0.2), 'foam': ('#ffffff', 0.8),
    'machine': ('#4f7f8f', 0.45, 0.2), 'machine_b': ('#f0a63c', 0.45, 0.1), 'metal': ('#b4bac1', 0.35, 0.5), 'steel': ('#77808b', 0.45, 0.4), 'copper': ('#c97f48', 0.35, 0.6), 'black': ('#23262d', 0.6), 'rubber': ('#3a3f49', 0.9), 'paint': ('#f8f3e7', 0.65), 'enamel': ('#fcfbf7', 0.22),
    'duck': ('#ffcf33', 0.38), 'beak': ('#f2812b', 0.45), 'red': ('#d8443a', 0.5), 'yellow': ('#f5b935', 0.5), 'grass': ('#86b257', 0.95), 'leaf': ('#5a9c4f', 0.9), 'leaf_b': ('#79b457', 0.9), 'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95), 'rock': ('#9a948a', 0.95), 'rock_b': ('#7f7a72', 0.95),
    'overall': ('#2f7f8c', 0.8), 'coat': ('#fbf8f0', 0.8), 'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'c_red': ('#cf4a3f', 0.75), 'c_green': ('#3f9364', 0.75), 'c_plum': ('#8a4a86', 0.75), 'c_pink': ('#f08ca5', 0.7), 'c_blue': ('#3f78c0', 0.7), 'c_cream': ('#ecdfc2', 0.75), 'c_orange': ('#ec8336', 0.75),
    'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c3c0ba', 0.85), 'hair_d': ('#b5532f', 0.85),
    'wood': ('#c0925c', 0.85), 'wood_b': ('#8f6540', 0.85), 'leather': ('#9a6238', 0.65), 'card': ('#cfa472', 0.9), 'straw': ('#e3c26c', 0.95),
    'mallard': ('#1f7a58', 0.4), 'drake': ('#b9b4aa', 0.8), 'drake_b': ('#6d4a38', 0.8), 'hen': ('#a5794f', 0.85), 'white': ('#faf7f0', 0.8),
    'frog': ('#6cb04a', 0.6), 'pale': ('#eef0c4', 0.8), 'mole': ('#4b4650', 0.9), 'mouse': ('#a19ea8', 0.9), 'hedgehog': ('#c9a27c', 0.85), 'spine': ('#6b4d38', 0.9), 'pink': ('#f2a29a', 0.7), 'mask': ('#3a3d44', 0.9),
    'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'screen': ('#6fd0ff', 0.4, 0.0, 1.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: along the front, with the yard before it; y: from the yard (front) through the factory to the pond (back); z: up.
X0, X1, YY = -4.8, 4.8, 3.6
BZ0, BZ = 0.2, 0.45                                      # the foundation
AZ0, GZ = 1.357, 1.66                                    # the ground: its underside, and what everything stands on
CY, CX = -0.65, 0.2                                      # cellar and drain lie in front of CY, on either side of CX; behind it is soil
FY, RY = -0.55, 2.05                                     # the hall's front and back
TX0, TX1, TY = -4.5, -2.6, -0.95                         # the office tower, and its front
HX0, HX1 = -2.56, 2.5                                    # the hall
BAY = (HX1 - HX0) / 3
EZ, RZ = 3.72, 4.74                                      # the eaves and the ridges of the saw-tooth roof
FL = (GZ, 2.98, 4.2, 5.44)                               # the tower's floors, and its roof
S = K.Site(B, GZ, GAP, G)
stand, folk = S.stand, S.folk
DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


# ===================================================================== helpers =====================================================================
def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0, curve=3):
    return decal(deco(host, m, K.letters(Shape(), s, facing(at, d), h, depth, fat, spacing, curve=curve), mc))


def flat_text(host, m, s, x, y, z, h, turn=0.0, fat=0.004):
    fr = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    return decal(deco(host, m, K.letters(Shape(), s, fr, h, 0.006, fat, 1.05, curve=3)))


def both(*fs):
    def on(p, k):
        for f in fs:
            if f:
                f(p, k)
    return on


def quad(q, pts):
    return q.bm.faces.new([q.bm.verts.new(p) for p in pts])


def ducky(d, k=1.0, at=(0, 0, 0), turn=0.0, m='duck', beak='beak', eyes=True, fr=None):
    """A rubber duck looking to -y, 0.41 high for k = 1, out of three round pieces: a good deal lighter than the kit's duck()."""
    M = (fr or Matrix.Identity(4)) @ at_(at, turn, k)

    def body(v):
        up = max(0.0, v.y) ** 2
        z = v.z * (0.75 if v.z < 0 else 1.0) + up * 0.55 - 0.25 * max(0, v.y) * max(0, v.z)
        return V(v.x * (1 - 0.45 * up), v.y * (1 + 0.12 * up), z)
    n = 2 if k > 0.8 else 1 if k > 0.45 else 0           # a small one needs fewer cuts

    def look(s):
        s.blob(V(0, 0.03, 0.105), (0.142, 0.18, 0.115), seg=(8, 10, 14)[n], rings=(5, 6, 8)[n], shape=body)
        s.blob(V(0, -0.07, 0.3), (0.1, 0.104, 0.1), seg=(7, 9, 12)[n], rings=(4, 6, 7)[n])
        if n > 1:
            s.blob(V(0, -0.045, 0.21), (0.082, 0.08, 0.06), seg=11, rings=4)
    d(m, lambda q: into(q, look, M))
    d(m, lambda q: into(q, lambda s: [s.blob(V(e * 0.13, 0.055, 0.125), (0.03, 0.1, 0.055), seg=(5, 6, 9)[n], rings=(3, 4, 5)[n], shape=lambda v: V(v.x, v.y, v.z + 0.6 * max(0, v.y) ** 2)) for e in (-1, 1)], M))
    d(beak, lambda q: into(q, lambda s: s.blob(V(0, -0.178, 0.288), (0.052, 0.058, 0.022), seg=(6, 7, 10)[n], rings=(3, 4, 5)[n], shape=lambda v: V(v.x, v.y, v.z + 0.9 * max(0, -v.y) ** 2)), M))
    if eyes:
        d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.052, -0.148, 0.335), (0.017, 0.012, 0.021), seg=(5, 5, 7)[n], rings=(3, 3, 4)[n]) for e in (-1, 1)], M))


def real_duck(d, kind='drake', k=1.0, at=(0, 0, 0), turn=0.0, sit=False, look=0.0, fr=None):
    """A living duck looking to -y, 0.5 high on its feet for k = 1. kind: 'drake' (a mallard), 'hen' or 'white'."""
    M = (fr or Matrix.Identity(4)) @ at_(at, turn, k)
    dz = -0.11 if sit else 0.0
    H = Matrix.Translation(V(0, -0.13, 0.41 + dz)) @ Matrix.Rotation(math.radians(look), 4, 'Z')
    I = lambda fn, T=None: (lambda q: into(q, fn, M @ T if T is not None else M))
    body, head = {'drake': ('drake', 'mallard'), 'hen': ('hen', 'hen'), 'white': ('white', 'white')}[kind]

    def hull(v):
        u = max(0.0, v.y)
        return V(v.x * (1 - 0.6 * u * u), v.y * (1 + 0.22 * u * u), v.z * (1 - 0.35 * u) + 0.4 * u * u)
    d(body, I(lambda s: s.blob(V(0, 0.05, 0.2 + dz), (0.115, 0.2, 0.1), seg=15, rings=9, shape=hull)))
    d(head, I(lambda s: s.tube([V(0, -0.1, 0.24 + dz), V(0, -0.125, 0.33 + dz), V(0, -0.13, 0.4 + dz)], [0.062, 0.043, 0.05], seg=10)))
    d(head, I(lambda s: s.blob(V(0, -0.012, 0.012), (0.063, 0.076, 0.062), seg=12, rings=8), H))
    d('yellow' if kind != 'white' else 'beak', I(lambda s: s.blob(V(0, -0.105, -0.004), (0.031, 0.058, 0.014), seg=9, rings=5, shape=lambda v: V(v.x, v.y, v.z + 0.7 * max(0, -v.y) ** 2)), H))
    d('black', I(lambda s: [s.blob(V(e * 0.05, -0.05, 0.028), (0.009, 0.011, 0.012), seg=6, rings=4) for e in (-1, 1)], H))
    if kind == 'drake':
        d('white', I(lambda s: K.torus(s, V(0, -0.122, 0.325 + dz), 0.041, 0.012, axis=V(0, -0.2, 1), seg=14, ring=5)))
        d('drake_b', I(lambda s: s.blob(V(0, -0.072, 0.21 + dz), (0.104, 0.105, 0.092), seg=12, rings=8)))
        d('black', I(lambda s: s.tube([V(0, 0.24, 0.27 + dz), V(0, 0.285, 0.31 + dz), V(0, 0.262, 0.335 + dz)], [0.018, 0.013, 0.005], seg=6)))
    d({'drake': 'wood_b', 'hen': 'wood_b', 'white': 'c_cream'}[kind], I(lambda s: [s.blob(V(e * 0.105, 0.085, 0.215 + dz), (0.026, 0.13, 0.058), seg=9, rings=6, shape=lambda v: V(v.x * (1 - 0.5 * max(0, v.y)), v.y, v.z * (1 - 0.5 * max(0, v.y)) + 0.25 * max(0, v.y) ** 2)) for e in (-1, 1)]))
    if not sit:
        d('beak', I(lambda s: [s.tube([V(e * 0.052, 0.02, 0.13), V(e * 0.055, 0.01, 0.02)], [0.014, 0.011], seg=6) for e in (-1, 1)] + [s.prism([V(e * 0.055, 0.035, 0.004), V(e * 0.055 - 0.045, -0.075, 0.004), V(e * 0.055, -0.055, 0.004), V(e * 0.055 + 0.045, -0.075, 0.004)], Z * 0.014) for e in (-1, 1)]))


def dp(p, k=1.0):
    """What deco() of thing() is, for somebody made with folk(): d(material, look) in units of a person 0.72 high."""
    return lambda m, fn, paint=False: (decal if paint else (lambda o: o))(deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4))))


def cap(m='overall', peak=True):
    def on(p, k):
        s = Shape().cyl(V(0, 0.005, 0.722) * k, 0.09 * k, 0.05 * k, r2=0.082 * k, seg=16)
        if peak:
            s.blob(V(0, -0.085, 0.704) * k, (0.066 * k, 0.055 * k, 0.011 * k), seg=12, rings=5)
        deco(p, m, s)
    return on


def hold(p, k, m, w, h, d, at, turn=0.0):
    """A flat thing in somebody's hands: a form, a box."""
    return deco(p, m, into(Shape(), lambda q: q.box(V(-w / 2, -d / 2, -h / 2), V(w / 2, d / 2, h / 2), 0), Matrix.Translation(V(*at) * k) @ Matrix.Rotation(math.radians(turn), 4, 'X') @ Matrix.Scale(k, 4)))


def spread(a, b, holes):
    """The pieces of a..b outside the holes [(c, d), ...]."""
    out = [(a, b)]
    for c, d in holes:
        out = [r for p, q in out for r in ((p, min(q, c)), (max(p, d), q)) if r[1] - r[0] > 1e-4]
    return out


def wall(name, m, o, n, w, h, t=0.13, ops=(), rise=None, tiles='tile_j', inner='plaster', base=None, bond=False, size=0.17, step=0.4, mc=0.0):
    """An upright wall whose outer face looks along n; o is the middle of that face's foot. To the screws it is a plain slab. ops: openings
    (u, sill, half width, height, kind), measured from o: kind 'w<cols>x<rows>' is a window, 'hole' stays open, 'door' gets a door.
    rise: (left, right) heights of a sloping top above h. tiles: the joints' colour. Returns the part and its frame (x to the right as you
    look at it, y up, z out)."""
    fr = facing(V(*o), n)
    f = Fine()
    top = rise or (0, 0)
    f.px.prism([fr @ V(-w / 2, 0, -t), fr @ V(w / 2, 0, -t), fr @ V(w / 2, h + top[1], -t), fr @ V(-w / 2, h + top[0], -t)], fr.to_3x3() @ (Z * t))
    P = lambda u, v, z: fr @ V(u, v, z)
    us, vs = {-w / 2, w / 2}, {0.0, h}
    for u, sill, hw, hh, _ in ops:
        us |= {u - hw, u + hw}
        vs |= {sill, sill + hh}

    def cut(ts):
        ts = sorted(ts)
        r = []
        for a, b in zip(ts, ts[1:]):
            r += K.span(a, b, max(1, math.ceil((b - a) / step - 0.2)))[:-1]
        return r + [ts[-1]]
    us, vs = cut(us), cut(vs)
    full = lambda i, j: 0 <= i < len(us) - 1 and 0 <= j < len(vs) - 1 and not any(u - hw - 1e-6 < us[i] and us[i + 1] < u + hw + 1e-6 and s - 1e-6 < vs[j] and vs[j + 1] < s + hh + 1e-6 for u, s, hw, hh, _ in ops)

    def look(q):
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                if not full(i, j):
                    continue
                a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]
                quad(q, [P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)])
                quad(q, [P(b, c, -t), P(a, c, -t), P(a, d, -t), P(b, d, -t)])
                for (di, dj), (p, r) in (((-1, 0), ((a, d), (a, c))), ((1, 0), ((b, c), (b, d))), ((0, -1), ((a, c), (b, c))), ((0, 1), ((b, d), (a, d)))):
                    if not full(i + di, j + dj):
                        quad(q, [P(*p, 0), P(*p, -t), P(*r, -t), P(*r, 0)])
        if rise:
            q.prism([P(-w / 2, h - 0.003, -t)] + [P(w / 2, h - 0.003, -t), P(w / 2, h + top[1], -t), P(-w / 2, h + top[0], -t)], fr.to_3x3() @ (Z * t))
        bmesh.ops.remove_doubles(q.bm, verts=q.bm.verts, dist=1e-5)
    f.look(look)
    p = part(name, m, f, mc)
    line = lambda q, a, b, c, d, z=0.0026: quad(q, [P(a, c, z), P(b, c, z), P(b, d, z), P(a, d, z)])
    if tiles:
        q, g = Shape(), 0.0045
        rows, cols = round(h / size), round(w / (size * (2.4 if bond else 1)))
        su, sv = w / cols, h / rows
        slope = lambda u: h + top[0] + (top[1] - top[0]) * (u + w / 2) / w
        for j in range(1, math.ceil((h + max(top)) / sv)):
            v = j * sv
            a, b = -w / 2, w / 2
            if v > h:
                e = -w / 2 + (v - h - top[0]) / (top[1] - top[0]) * w if top[1] != top[0] else -w / 2
                a, b = (max(a, e), b) if top[1] > top[0] else (a, min(b, e))
            for c, d in spread(a, b, [(u - hw, u + hw) for u, s, hw, hh, _ in ops if s < v < s + hh]):
                line(q, c, d, v - g, v + g)
        for i in range(1, cols * (2 if bond else 1)):
            u = -w / 2 + i * su / (2 if bond else 1)
            if not bond:
                for c, d in spread(0, slope(u), [(s, s + hh) for x, s, hw, hh, _ in ops if x - hw < u < x + hw]):
                    line(q, u - g, u + g, c, d)
            else:
                for j in range(i % 2, math.ceil((h + max(top)) / sv), 2):
                    c, d = j * sv, min((j + 1) * sv, slope(u))
                    if d - c > 0.02 and not any(x - hw < u < x + hw and s - 0.01 < (c + d) / 2 < s + hh for x, s, hw, hh, _ in ops):
                        line(q, u - g, u + g, c, d)
        decal(deco(p, tiles, q))
    if base:
        bm, bh = base
        q = Shape()
        for a, b in spread(-w / 2, w / 2, [(u - hw, u + hw) for u, s, hw, hh, _ in ops if s < bh]):
            q.box(V(a, 0, -0.01), V(b, bh, 0.016), 0, fr)
        deco(p, bm, q)
    if inner:
        q = Shape()
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                if full(i, j):
                    quad(q, [P(us[i + 1], vs[j], -t - 0.003), P(us[i], vs[j], -t - 0.003), P(us[i], vs[j + 1], -t - 0.003), P(us[i + 1], vs[j + 1], -t - 0.003)])
        decal(deco(p, inner, q))
    wf, gl, dr = Shape(), Shape(), Shape()
    for u, s, hw, hh, kind in ops:
        if kind == 'hole':
            continue
        e = 0.035
        lo = s if kind != 'door' else 0.0
        for a, b, c, d in ((u - hw, u - hw + e, lo, s + hh), (u + hw - e, u + hw, lo, s + hh), (u - hw, u + hw, s + hh - e, s + hh)) + (((u - hw, u + hw, s, s + e),) if kind != 'door' else ()):
            wf.box(V(a, c, -t * 0.75), V(b, d, 0.012), 0, fr)
        if kind == 'door':
            dr.box(V(u - hw + e, 0.01, -t * 0.55), V(u + hw - e, s + hh - e, -t * 0.25), 0, fr)
            gl.box(V(u - hw * 0.5, s + hh * 0.55, -t * 0.26), V(u + hw * 0.5, s + hh * 0.86, -t * 0.2), 0, fr)
            continue
        nc, nr = (int(x) for x in kind[1:].split('x'))
        for k in range(1, nc):
            a = u - hw + 2 * hw * k / nc
            wf.box(V(a - 0.011, s + e, -t * 0.62), V(a + 0.011, s + hh - e, -t * 0.3), 0, fr)
        for k in range(1, nr):
            a = s + hh * k / nr
            wf.box(V(u - hw + e, a - 0.011, -t * 0.62), V(u + hw - e, a + 0.011, -t * 0.3), 0, fr)
        gl.box(V(u - hw + 0.02, s + 0.02, -t * 0.5), V(u + hw - 0.02, s + hh - 0.02, -t * 0.42), 0, fr)
        wf.box(V(u - hw - 0.03, s - 0.035, -t * 0.4), V(u + hw + 0.03, s + 0.004, 0.045), 0, fr)
    for m2, q in (('frame', wf), ('glass', gl), ('sign', dr)):
        if q.bm.faces:
            deco(p, m2, q)
        else:
            q.bm.free()
    return p, fr


def on(fr, u, v, z=0.0):
    """A point on a wall, and its normal."""
    return fr @ V(u, v, z)


def nrm(fr):
    return fr.to_3x3() @ Z


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.6, 1.6, X1)
den_of = {}
SOIL = {}


def foundation():
    for i, (p, a, b, c, d) in enumerate(S.slabs('foundation', [(-YY, CY, BXS), (CY, YY, BXS)], BZ0, BZ, 'concrete', 0.03, 0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-1.05, -0.8, 0), (1.05, 0.8, 0), (0.0, 0.0, 0.4)):
            scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
        rb = Shape()
        for k in (-1.3, -0.45, 0.45, 1.3):
            sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, BZ0 + 0.02, 0.01)
        for u, v in ((-0.88, 1.0), (0.88, -1.0)):
            rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=14)
        deco(p, 'concrete_b', rb)
        # the drain goes on below: a pipe under the slab, with its collar
        if i in (1, 4):
            pi = Shape().cyl(V(xm + 0.95, (c + d) / 2, 0.13), 0.09, d - c - 0.02, axis=Y, seg=14)
            for y in (c + 0.35, d - 0.35):
                pi.cyl(V(xm + 0.95, y, 0.13), 0.115, 0.1, axis=Y, seg=14)
            deco(p, 'copper', pi)
        if i < 3:           # tiles on the cellar's floor
            jt = Shape()
            K.joints(jt, a, min(b, CX), c, d, BZ, 0.4, 0.4, 0.004)
            if jt.bm.faces and a < CX:
                decal(deco(p, 'tile_j', jt))


def soils():
    zt = AZ0 - GAP
    f = Fine()
    a, b, c, d = X0, -G, CY + G, YY
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2, BZ + GAP, zt, 0.6, 4.2, 0.6, 1.27, 0.8, step=0.06, even=True)
    p = den_of['back'] = SOIL['l'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND, lambda u, z: 0.48 < u < 4.32)
    K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND)
    for y, mc in ((0.4, 0), (2.4, 0.3)):
        scr(p, V(a, y, 0.9), -X, not mc, mc)
    scr(p, V(-0.32, d, 0.9), Y, False, 0.2)
    anchor(p, V(-3.6, 0.6, zt), Z)
    anchor(p, V(-1.2, 1.0, zt), Z, 0.4)
    anchor(S.at(-2.4, 1.0, 'foundation'), V(-2.4, 1.0, BZ), Z)
    f = Fine()
    a, b = G, X1
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, BZ + GAP, zt, 1.0, 3.6, 0.6, 1.27, 0.8, step=0.06, even=True)
    p = den_of['right'] = SOIL['r'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(b, c, 0), Y, d - c, X, BZ, zt, RND, lambda u, z: 0.88 < u < 3.72)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
    for x, mc in ((3.9, 0), (1.2, 0.3)):
        scr(p, V(x, d, 0.9), Y, not mc, mc)
    scr(p, V(b, CY + 0.42, 0.9), X, False, 0.2)
    anchor(p, V(1.4, 0.6, zt), Z)
    anchor(p, V(3.4, -0.2, zt), Z, 0.4)
    anchor(S.at(2.6, 1.0, 'foundation'), V(2.6, 1.0, BZ), Z)
    # the back walls of cellar and drain: tiles on the left, brick on the right
    y = CY + G
    for key, x0, x1 in (('l', X0, -G), ('r', G, CX - 0.02)):
        q, w, j, pi, lm = Shape(), Shape(), Shape(), Shape(), Shape()
        sb(q, x0, x1, y - 0.012, y + 0.004, BZ + 0.02, zt - 0.01)
        sb(w, x0, x1, y - 0.018, y - 0.008, BZ + 0.02, BZ + 0.42)
        decal(deco(SOIL[key], 'plaster', q))
        decal(deco(SOIL[key], 'tile', w))
        for k in range(1, 4):
            sb(j, x0, x1, y - 0.021, y - 0.016, BZ + k * 0.105 - 0.003, BZ + k * 0.105 + 0.003)
        if key == 'l':
            for k in range(1, 40):
                x = x0 + k * 0.12
                sb(j, x - 0.003, x + 0.003, y - 0.021, y - 0.016, BZ + 0.02, BZ + 0.42)
            pi.cyl(V((x0 + x1) / 2, y - 0.07, 1.26), 0.035, x1 - x0 - 0.04, axis=X, seg=10)
            pi.cyl(V((x0 + x1) / 2, y - 0.06, 1.175), 0.022, x1 - x0 - 0.04, axis=X, seg=8)
            deco(SOIL[key], 'copper', pi)
            for x in (-4.0, -2.6, -1.2):
                sb(lm, x - 0.18, x + 0.18, y - 0.05, y - 0.008, 1.06, 1.1)
            deco(SOIL[key], 'lamp', lm)
        decal(deco(SOIL[key], 'tile_j', j))
    o = V(CX + 0.02, y, 0)
    jj, br = Shape(), Shape()
    sb(br, CX - 0.02, X1, y - 0.014, y + 0.004, BZ + 0.02, zt - 0.01)
    decal(deco(SOIL['r'], 'brick', br))
    R.masonry(B, SOIL['r'], V(CX, y - 0.014, BZ), X, X1 - CX, -Y, BZ + 0.02, zt - 0.02, 0.24, 0.095, ('brick_b',), 'brick_j', 0.3)
    # the mouth of the pipe that everything comes out of
    c = V(3.55, y - 0.02, 0.98)
    pm = K.hoop(Shape(), [(0.2, -0.02), (0.29, -0.02), (0.29, 0.1), (0.2, 0.1)], c, axis=-Y, seg=26)
    deco(SOIL['r'], 'concrete_b', pm)
    deco(SOIL['r'], 'black', Shape().cyl(c - Y * 0.01, 0.21, 0.02, axis=Y, seg=26))
    wt = Shape()
    K.sheet(wt, [[c + V(0.12 * u, -0.05 - 0.17 * (t ** 0.6), -0.13 - 0.2 * t * t) for u in K.span(1, -1, 4)] for t in K.span(0, 1, 6)], 0.03)
    deco(SOIL['r'], 'water_b', wt)


# ===================================================================== the ground =====================================================================
def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, CY, (X0, -1.6, 1.6, X1)), (CY, RY + 0.06, (X0, -2.58, 0.2, 2.6, X1)), (RY + 0.06, YY, (X0, -1.6, 1.6, X1))]
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, lambda a, b, c, d: 'grass' if c > 2 else 'paving')):
        xm = (a + b) / 2
        if i < 3 or i > 6:
            s = -1 if i < 3 else 1
            us = (-1.05, 1.05) if i > 6 else ((-0.75, 1.35), (-1.15, 1.15), (-1.35, 0.92))[i]
            for u, mc in zip(us, (0, 0.3)):
                scr(p, V(xm + u, s * YY, zm), Y * s, not mc, mc)
        if a == X0 or b == X1:
            sx = -1 if a == X0 else 1
            ym = (c + d) / 2
            for v, mc in ((-0.45, 0), (0.45, 0.45)):
                scr(p, V(sx * X1, ym + v, zm), X * sx, i in (3, 6) and not mc, mc)
        jt = Shape()
        if i < 7:
            K.joints(jt, a, b, c, d, GZ, 0.6, 0.6, 0.0045)
            decal(deco(p, 'paving_b', jt))
        else:
            q = Shape()         # the soil under the grass shows at the edge
            sb(q, a, b, YY - 0.004, YY + 0.004, AZ0 + 0.0, GZ - 0.09)
            for sx, x in ((-1, X0), (1, X1)):
                if (a if sx < 0 else b) == x:
                    sb(q, x - 0.004, x + 0.004, c, d, AZ0 + 0.0, GZ - 0.09)
            decal(deco(p, 'soil', q))
            t = Shape()
            K.tufts(t, [V(RND.uniform(a + 0.1, b - 0.1), RND.uniform(YY - 0.3, YY - 0.05), GZ) for _ in range(9)], RND, (0.05, 0.12), 4)
            decal(deco(p, 'leaf', t))
        if i < 3:           # a band with the names of what is below, and the drain of the yard
            q = Shape()
            sb(q, a, b, -YY - 0.005, -YY + 0.004, zm - 0.09, zm + 0.09)
            decal(deco(p, 'tile_d', q))
    text(S.at(-2.9, -2), 'paint', 'FOUTJES', V(-3.2, -YY - 0.005, zm), -Y, 0.13, 0.01, 0.004, 1.1)
    text(S.at(2.9, -2), 'paint', 'DRIJFTEST', V(3.2, -YY - 0.005, zm), -Y, 0.13, 0.01, 0.004, 1.1)


# ===================================================================== the hall =====================================================================
def hall():
    z0 = GZ + GAP
    h, rise = EZ - z0, RZ - EZ
    w = BAY - 2 * G
    ops = [[(0, 0.55, 0.6, 0.86, 'w4x3')], [(0.24, 0.0, 0.5, 1.4, 'hole')], [(0, 0.28, 0.36, 0.52, 'hole')]]
    for i in range(3):
        xm = HX0 + BAY * (i + 0.5)
        p, fr = wall('hall_front', 'tile', V(xm, FY, z0), -Y, w, h, 0.13, ops[i], (0, rise), base=('tile_d', 0.26) if i != 1 else ('tile_d', 0.26))
        for u, v, mc in (((-0.3, 0.27, 0), (0.6, h + 0.5, 0.2)), ((-0.55, 0.8, 0), (0.6, h + 0.5, 0.2)), ((-0.6, 0.6, 0), (0.6, h + 0.5, 0.2)))[i]:
            scr(p, on(fr, u, v), -Y, not mc, mc)
        anchor(p, on(fr, 0.0, 1.78), -Y)
        eye = K.torus(Shape(), on(fr, 0.1, h + 0.2, 0.004), 0.14, 0.026, axis=Y, seg=24, ring=6)
        sb(eye, -0.009, 0.009, -0.14, 0.14, 0.004, 0.018, 0, Matrix.Translation(on(fr, 0.1, h + 0.2)) @ fr.to_3x3().to_4x4())
        sb(eye, -0.14, 0.14, -0.009, 0.009, 0.004, 0.018, 0, Matrix.Translation(on(fr, 0.1, h + 0.2)) @ fr.to_3x3().to_4x4())
        deco(p, 'frame', eye)
        deco(p, 'glass_d', Shape().cyl(on(fr, 0.1, h + 0.2), 0.135, 0.012, axis=Y, seg=24))
        if i == 1:          # the door, rolled up
            rd = Shape()
            for k in range(4):
                sb(rd, xm - 0.26, xm + 0.74, FY + 0.05, FY + 0.09, z0 + 1.2 + k * 0.05, z0 + 1.243 + k * 0.05, 0.004)
            deco(p, 'metal', rd)
        if i == 2:          # rubber flaps, and how many there have been
            fl = Shape()
            for k in range(6):
                u = -0.3 + k * 0.12
                fl.box(V(u - 0.055, 0.52 + (0.05 if k in (2, 3) else 0), -0.08), V(u + 0.055, 0.8, -0.066), 0, fr)
            deco(p, 'c_orange', fl)
            bd = Shape().box(V(-0.5, 0.98, 0), V(0.5, 1.3, 0.05), 0.012, fr)
            deco(p, 'black', bd)
            pl, dg = Shape(), Shape()
            for k, s in enumerate('70000'):
                u = -0.37 + k * 0.185
                pl.box(V(u - 0.08, 1.03, 0.045), V(u + 0.08, 1.25, 0.056), 0.004, fr)
                K.letters(dg, s, facing(on(fr, u, 1.14, 0.056), -Y), 0.15, 0.006, 0.006, curve=3)
            deco(p, 'paint', pl)
            decal(deco(p, 'black', dg))
        # the back
        ob = [[(0, 0.5, 0.55, 0.88, 'w4x3')], [(-0.36, 0, 0.24, 0.98, 'door'), (0.38, 0.5, 0.26, 0.88, 'w2x3')], [(0, 0.5, 0.55, 0.88, 'w4x3')]][i]
        q, fr = wall('hall_back', 'tile', V(xm, RY, z0), Y, w, h, 0.13, ob, (rise, 0), base=('tile_d', 0.26))
        for u, v, mc in (((0.0, 1.62, 0), (-0.55, h + 0.36, 0.25)) if i != 1 else ((0.02, 1.62, 0), (-0.55, h + 0.36, 0.25))):
            scr(q, on(fr, u, v), Y, not mc, mc)
        if i == 1:
            text(q, 'paint', 'VIJVER', on(fr, -0.36, 0.42, -0.028), Y, 0.055, 0.006, 0.001)
            deco(q, 'lamp', Shape().blob(on(fr, -0.36, 1.12, 0.08), (0.05, 0.05, 0.05), seg=10, rings=7))
            deco(q, 'sign', Shape().cyl(on(fr, -0.36, 1.17, 0.08), 0.1, 0.05, r2=0.03, seg=14).box(V(-0.375, 1.15, 0), V(-0.345, 1.19, 0.08), 0, fr))
    # the right side: a wall, with the last pane of the roof above it
    ym, wd = (FY + RY) / 2, RY - FY - 0.26 - 2 * G
    p, fr = wall('hall_side', 'tile', V(HX1, ym, z0), X, wd, h, 0.13, [(-0.62, 0.5, 0.36, 0.88, 'w3x3')], base=('tile_d', 0.26))
    scr(p, on(fr, -0.62, 1.66), X, True)
    scr(p, on(fr, 0.55, 1.7), X, False, 0.3)
    # the saw teeth: a slope and a wall of glass each
    sl = math.atan2(rise, BAY)
    n = V(-math.sin(sl), 0, math.cos(sl))
    ex = V(math.cos(sl), 0, math.sin(sl))
    L = BAY / math.cos(sl)
    for i in range(3):
        xl = HX0 + BAY * i
        o = V(xl + G, ym, EZ + GAP + 0.004)
        fr = K.frame(o, ex, Y, n)
        hy = (RY - FY) / 2 + 0.14
        f = Fine()
        f.box(V(0.075 if i else 0.0, -hy, 0), V(L - 0.012, hy, 0.13), 0.0, fr, step=0.35)
        r = part('saw_tooth', 'roof', f, bev=0.012, seg=1)
        for u, v, mc in ((0.86, -0.95, 0), (1.5, 0.85, 0.0), (1.5, -0.4, 0.3), (0.86, 0.3, 0.6)):
            scr(r, fr @ V(u, v, 0.13), n, not mc, mc)
        rb = Shape()
        for k in range(12):
            v = -hy + 0.06 + (2 * hy - 0.12) * k / 11
            rb.box(V(0.09, v - 0.014, 0.12), V(L - 0.03, v + 0.014, 0.158), 0, fr)
        deco(r, 'roof_b', rb)
        deco(r, 'frame', Shape().box(V(L - 0.05, -hy - 0.02, -0.02), V(L + 0.02, hy + 0.02, 0.165), 0.012, fr))
        x = HX0 + BAY * (i + 1) - G
        zg0, zg1 = EZ + GAP, RZ - 0.085
        f = Fine()
        f.px.box(V(x - 0.1, ym - wd / 2, zg0), V(x, ym + wd / 2, zg1), 0)

        def bars(q):
            for a, b in ((zg0, zg0 + 0.12), (zg1 - 0.07, zg1)):
                q.box(V(x - 0.1, ym - wd / 2, a), V(x, ym + wd / 2, b), 0)
            for k in range(9):
                y = ym - wd / 2 + wd * k / 8
                e = 0.022 if k != 4 else 0.05
                q.box(V(x - 0.09, max(y - e, ym - wd / 2), zg0 + 0.1), V(x - 0.01, min(y + e, ym + wd / 2), zg1 - 0.05), 0)
            q.box(V(x - 0.1, ym - 0.24, 4.2), V(x, ym + 0.24, 4.52), 0.015)
        f.look(bars)
        g = part('saw_glass', 'frame', f, bev=0.006, seg=1)
        deco(g, 'glass', Shape().box(V(x - 0.055, ym - wd / 2 + 0.01, zg0 + 0.1), V(x - 0.045, ym + wd / 2 - 0.01, zg1 - 0.05), 0))
        scr(g, V(x, ym, 4.36), X, True)
    # the name
    zc = z0 + 1.78
    f = Fine()
    f.px.box(V(-2.2, FY - 0.17, zc - 0.25), V(2.14, FY - 0.004, zc + 0.25), 0)
    f.look(lambda q: q.box(V(-2.2, FY - 0.17, zc - 0.25), V(2.14, FY - 0.004, zc + 0.25), 0.03))
    s = part('name_board', 'sign', f)
    for x, mc in ((-2.02, 0), (1.96, 0)):
        scr(s, V(x, FY - 0.17, zc), -Y, True)
    text(s, 'duck', 'BADEEND', V(-0.03, FY - 0.17, zc), -Y, 0.36, 0.04, 0.012, 1.12, curve=5)
    ed = Shape()
    for a, b in ((zc - 0.25, zc - 0.215), (zc + 0.215, zc + 0.25)):
        sb(ed, -2.2, 2.14, FY - 0.178, FY - 0.16, a, b)
    deco(s, 'frame', ed)


# ===================================================================== the office tower =====================================================================
def tower():
    t, xm, ym = 0.13, (TX0 + TX1) / 2 - 0.05, (TY + RY) / 2
    x1 = TX1 - 0.1
    w, wd = x1 - TX0, RY - TY - 2 * t - 2 * G
    side = lambda sill, hh, k: [(-0.74, sill, 0.42, hh, k), (0.74, sill, 0.42, hh, k)]
    opn = [
        [[(0.5, 0.0, 0.26, 0.98, 'door'), (-0.5, 0.4, 0.26, 0.58, 'w2x2')], side(0.4, 0.58, 'w3x2'), [(0, 0.4, 0.4, 0.58, 'w3x2')]],
        [[(0, 0.3, 0.42, 0.62, 'w3x2')], side(0.3, 0.62, 'w3x2'), [(0, 0.3, 0.42, 0.62, 'w3x2')]],
        [[(0, 0.18, 0.44, 0.74, 'w1x1')], side(0.18, 0.74, 'w1x1'), [(0, 0.3, 0.42, 0.62, 'w3x2')]]]
    T = {}
    for i in range(3):
        z0, z1 = FL[i] + GAP, FL[i + 1] - 0.12 - GAP
        h = z1 - z0
        host = S.at(xm, 0) if i == 0 else T[i - 1]
        bs = ('tile_d', 0.2) if i == 0 else None
        for k, (o, n, ww) in enumerate(((V((TX0 + x1) / 2, TY, z0), -Y, w), (V(TX0, ym, z0), -X, wd), (V((TX0 + x1) / 2, RY, z0), Y, w), (V(x1, ym, z0), X, wd))):
            p, fr = wall('office_wall', 'tile', o, n, ww, h, t, opn[i][k] if k < 3 else [], base=bs)
            if k < 3:
                for u, v, mc in (((0, 0.55, 0),) if (i, k) == (0, 0) else ((0, 0.28, 0),) if (i, k) == (1, 1) else ((0, 0.28, 0), (0, 0.86, 0.4)) if k == 1 else ((-0.67, 0.6, 0), (0.67, 0.6, 0.4))):
                    scr(p, on(fr, u, v), n, not mc, mc)
            else:
                anchor(p, V(x1 - t / 2, ym - 0.7, z1), Z)
                anchor(p, V(x1 - t / 2, ym + 0.7, z1), Z, 0.4)
            if (i, k) == (0, 0):
                text(p, 'paint', 'KANTOOR', on(fr, 0.5, 0.44, -0.03), -Y, 0.045, 0.006, 0.0)
        s = T[i] = part('office_floor' if i < 2 else 'office_roof', 'frame', bx(TX0 - 0.1, TX1, TY - 0.1, RY + 0.1, FL[i + 1] - 0.12, FL[i + 1], step=0.4), bev=0.018, seg=2)
        if i < 2:
            fl = Shape()
            sb(fl, TX0 + t, x1 - t, TY + t, RY - t, FL[i + 1] - 0.002, FL[i + 1] + 0.003)
            decal(deco(s, 'wood' if i == 0 else 'tile', fl))
            jt = Shape()
            K.joints(jt, TX0 + t, x1 - t, TY + t, RY - t, FL[i + 1] + 0.002, 0.24 if i else 0.9, 0.24 if i else 0.15, 0.004, i == 0)
            decal(deco(s, 'wood_b' if i == 0 else 'tile_j', jt))
        else:                    # gravel, in a kerb
            fl, st = Shape(), Shape()
            sb(fl, TX0 - 0.02, TX1 - 0.08, TY - 0.02, RY + 0.02, FL[3] - 0.002, FL[3] + 0.003)
            decal(deco(s, 'concrete_b', fl))
            rr = random.Random(5)
            for _ in range(60):
                u, v = rr.uniform(TX0, TX1 - 0.1), rr.uniform(TY, RY)
                a = rr.uniform(0, 3)
                quad(st, [V(u + 0.02 * math.cos(a + j), v + 0.02 * math.sin(a + j), FL[3] + 0.0045) for j in (0, 1.3, 2.8, 4.4)])
            decal(deco(s, 'concrete', st))
    fl = Shape()
    sb(fl, TX0 + t, x1 - t, TY + t, RY - t, GZ - 0.002, GZ + 0.004)
    decal(deco(S.at(xm, 0), 'floor', fl))
    return T


# ===================================================================== the giant duck =====================================================================
DX, DY, DZ = (TX0 + TX1) / 2 - 0.04, 0.62, FL[3] + GAP


class Big:
    """The body of the duck on the roof: P(z, t, d) is its skin at height z, t degrees round (0 at +x, 90 at the tail), d outside it."""
    H = 1.32
    r = K.Curve([(0.0, 0.62, 0.95, 0.0, 0.0), (0.1, 0.78, 1.12, 0.0, 0.0), (0.45, 0.93, 1.27, 0.0, 0.06), (0.8, 0.88, 1.2, 0.02, 0.2), (1.05, 0.72, 0.94, -0.08, 0.36), (1.2, 0.55, 0.68, -0.3, 0.26), (1.32, 0.42, 0.44, -0.5, 0.0)])

    def __call__(self, z, t, d=0.0):
        w, l, cy, tail = self.r(z)
        a = math.radians(t)
        dt = (t - 90 + 180) % 360 - 180
        return V(DX + (w + d) * math.cos(a), DY + cy + (l + d) * math.sin(a) + tail * math.exp(-(dt / 24) ** 2), DZ + z)

    def normal(self, z, t):
        a = self(z, t + 1) - self(z, t - 1)
        b = self(min(z + 0.01, self.H), t) - self(max(z - 0.01, 0), t)
        n = a.cross(b).normalized()
        return n if n.dot(self(z, t, 0.1) - self(z, t)) > 0 else -n


def giant_duck(roof):
    P = Big()
    halves = {}
    for s, nm, t0, t1 in ((1, 'duck_side', -90, 90), (-1, 'duck_side', 90, 270)):
        g = 0.35
        f = Fine()
        K.shell(f, lambda z, t: P(z, t), lambda z, t: P(z, t, -0.1 if z < 1.2 else -0.06), (0.0, P.H), (t0 + g, t1 - g), (18, 34), (8, 14))
        p = halves[s] = part(nm, 'duck', f)
        tt = -40 if s > 0 else 220
        scr(p, P(0.36, tt), P.normal(0.36, tt), True)
        tt = 58 if s > 0 else 122
        scr(p, P(0.42, tt), P.normal(0.42, tt), False, 0.35)
        # the wing hides the screw in the middle
        f = Fine()
        c = P(0.62, 0 if s > 0 else 180, -0.03)
        c.y += 0.12

        def wg(v):
            u = max(0, v.y)
            return V(v.x, v.y, v.z * (1 - 0.35 * u) + 0.55 * u * u)
        f.look(lambda q: q.blob(c, (0.17, 0.62, 0.36), seg=22, rings=14, shape=wg))
        o = P(0.62, 0 if s > 0 else 180)
        f.px.box(V(min(o.x + s * 0.008, o.x + s * 0.2), c.y - 0.42, c.z - 0.26), V(max(o.x + s * 0.008, o.x + s * 0.2), c.y + 0.4, c.z + 0.26), 0)
        w = part('duck_wing', 'duck', f)
        scr(w, c + V(s * 0.17, -0.05, 0.0), X * s, True)
        anchor(p, P(0.62, 0 if s > 0 else 180), X * s)
    # the head, and the beak it quacks with
    hc = V(DX, DY - 0.54, DZ + 1.86)
    f = Fine()
    K.turned(f, [(0.4, -0.53), (0.42, -0.47), (0.53, -0.3), (0.6, -0.1), (0.61, 0.08), (0.54, 0.32), (0.38, 0.5), (0.18, 0.59), (0.0, 0.61)], hc, seg=36, coarse=14)
    h = part('duck_head', 'duck', f)
    scr(h, hc + Z * 0.6, Z, True)
    scr(h, hc + V(0.0, 0.59, 0.1), Y, False, 0.3)
    ey, wh = Shape(), Shape()
    for s in (-1, 1):
        d = V(s * 0.52, -0.8, 0.3).normalized()
        ey.blob(hc + d * 0.585, (0.1, 0.07, 0.125), seg=14, rings=9)
        wh.blob(hc + d * 0.63 + V(-0.012, -0.022, 0.045), (0.03, 0.025, 0.034), seg=8, rings=6)
    deco(h, 'black', ey)
    deco(h, 'white', wh)
    f = Fine()
    bc = hc + V(0, -0.72, -0.08)
    up = lambda v: V(v.x, v.y, v.z + 0.85 * max(0, -v.y) ** 2)
    f.look(lambda q: q.blob(bc + V(0, 0, 0.02), (0.3, 0.34, 0.12), seg=20, rings=10, shape=up).blob(bc + V(0, 0.04, -0.09), (0.24, 0.26, 0.09), seg=18, rings=9, shape=up))
    f.px.box(bc + V(-0.22, -0.26, -0.18), bc + V(0.22, 0.113, 0.17), 0)
    k = part('duck_beak', 'beak', f)
    scr(k, bc + V(0, -0.27, 0.0), -Y, True)
    anchor(h, hc + V(0, -0.6, -0.08), -Y)
    for x, mc in ((DX - 0.6, 0), (DX + 0.6, 0.2)):
        scr(roof, V(x, TY + 0.08, FL[3]), Z, not mc, mc)


# ===================================================================== the boiler house =====================================================================
KX0, KX1, KY0, KY1, KZ = 2.72, 4.62, 0.75, 2.05, 3.0


def boiler_house():
    z0, z1, t = GZ + GAP, KZ - 0.15 - GAP, 0.13
    h, w, xm, ym = z1 - z0, KX1 - KX0, (KX0 + KX1) / 2, (KY0 + KY1) / 2
    p, fr = wall('boiler_front', 'brick', V(xm, KY0, z0), -Y, w, h, t, [(-0.3, 0.42, 0.42, 0.52, 'hole')], tiles='brick_j', bond=True, size=0.1)
    scr(p, on(fr, 0.6, 0.45), -Y, True)
    q = Shape().box(V(-0.78, 0.4, -0.1), V(0.18, 0.425, 0.13), 0.006, fr)
    deco(p, 'wood', q)
    aw, aw2 = Shape(), Shape()
    for k in range(8):
        u = -0.8 + k * 0.125
        (aw if k % 2 else aw2).prism([on(fr, u, 0.985, 0.0), on(fr, u, 0.9, 0.26), on(fr, u, 0.84, 0.262), on(fr, u, 0.955, 0.0)], X * 0.125)
    deco(p, 'roof', aw)
    deco(p, 'frame', aw2)
    text(p, 'paint', 'GARANTIE', on(fr, 0.02, 1.07, 0.001), -Y, 0.13, 0.014, 0.005)
    p, fr = wall('boiler_side', 'brick', V(KX1, ym, z0), X, KY1 - KY0 - 2 * t - 2 * G, h, t, [(0.2, 0.5, 0.24, 0.46, 'w2x2')], tiles='brick_j', bond=True, size=0.1)
    scr(p, on(fr, -0.27, 0.35), X, True)
    p, fr = wall('boiler_back', 'brick', V(xm, KY1, z0), Y, w, h, t, [(0.4, 0.0, 0.26, 0.92, 'door')], tiles='brick_j', bond=True, size=0.1)
    scr(p, on(fr, -0.35, 0.6), Y, True)
    text(p, 'paint', 'ZEEP', on(fr, 0.4, 0.42, -0.03), Y, 0.07, 0.006, 0.001)
    r = part('boiler_roof', 'concrete', bx(KX0 - 0.02, KX1 + 0.1, KY0 - 0.1, KY1 + 0.1, KZ - 0.15, KZ, step=0.35), bev=0.02)
    for x, y, mc in ((3.65, KY0 + 0.12, 0), (3.65, KY1 - 0.1, 0.3)):
        scr(r, V(x, y, KZ), Z, not mc, mc)
    return r


def chimneys(roof):
    for j, (x, y, top, r0) in enumerate(((3.17, 1.4, 7.6, 0.33), (4.16, 1.4, 6.7, 0.33))):
        zs = K.span(KZ, top, 3)
        R_ = lambda z: r0 - 0.075 * (z - KZ) / (top - KZ)
        prev = roof
        anchor(roof, V(x, y, KZ), Z)
        for i in range(3):
            a, b = zs[i] + GAP, zs[i + 1]
            f = Fine()
            pr = [(R_(a) + (0.09 if i == 0 else 0), a), (R_(a) + (0.09 if i == 0 else 0), a + 0.2), (R_(a + 0.21), a + 0.21)] if i == 0 else [(R_(a), a)]
            f.lathe([(0.02, a - 0.0)] + pr + [(R_(z), z) for z in K.span(a + 0.3, b, 5)] + [(0.02, b)], V(x, y, 0), seg=28)
            p = part('chimney', 'stack', f)
            bd = Shape()
            for k in range(2):
                z = a + (b - a) * (0.42 + 0.36 * k)
                K.hoop(bd, [(R_(z) - 0.01, z), (R_(z) + 0.012, z), (R_(z + 0.2) + 0.012, z + 0.2), (R_(z + 0.2) - 0.01, z + 0.2)], V(x, y, 0), seg=28)
            deco(p, 'stack_b', bd)
            z = (a + b) / 2 - 0.12 if i else a + 0.55
            for n, mc in ((V(0.62, -0.78, 0), 0), (V(-0.4, 0.92, 0), 0.5)):
                n = n.normalized()
                scr(p, V(x, y, z) + n * R_(z), n, not mc, mc)
            if i < 2:
                anchor(p, V(x, y, b), Z)
        c = part('chimney_crown', 'stack_b', solid(V(x - 0.3, y - 0.3, top + GAP), V(x + 0.3, y + 0.3, top + 0.22), lambda q: K.turned(q, [(R_(top) + 0.02, top + GAP), (R_(top) + 0.1, top + 0.08), (R_(top) + 0.1, top + 0.2), (R_(top) + 0.03, top + 0.22), (R_(top) - 0.05, top + 0.22), (R_(top) - 0.07, top + 0.12)], V(x, y, 0), seg=30)))
        anchor(p, V(x, y, top), Z)
        d = lambda m, fn, paint=False: deco(c, m, into(Shape(), fn, Matrix.Translation(V(x, y, top))))
        scr(c, V(x, y - 0.0, top + 0.22), Z, True)
        rr = random.Random(j + 3)
        bs = [(0.12, -0.05, 0.42, 0.17), (-0.13, 0.06, 0.55, 0.13), (0.05, 0.12, 0.8, 0.22), (-0.2, -0.1, 0.95, 0.12), (0.25, -0.12, 1.12, 0.15), (-0.02, 0.05, 1.35, 0.28 if j == 0 else 0.18)] + ([(0.42, 0.0, 1.75, 0.13), (0.2, 0.2, 1.98, 0.09)] if j == 0 else [(0.3, 0.05, 1.6, 0.1)])
        d('bubble', lambda q: [q.blob(V(*b[:3]), (b[3],) * 3, seg=13, rings=8) for b in bs])
        d('white', lambda q: [q.blob(V(b[0] - 0.42 * b[3], b[1] - 0.62 * b[3], b[2] + 0.58 * b[3]), (0.14 * b[3],) * 3, seg=6, rings=4) for b in bs])
        if j == 0:
            ducky(lambda m, fn: d(m, fn), 0.62, (-0.02, 0.05, 1.22), 25)


def wear(*fns):
    """extra() for folk(): every fn(d, p, k) draws with d = dp(p, k)."""
    def on_(p, k):
        d = dp(p, k)
        for f in fns:
            f(d, p, k)
    return on_


def muffs(d, p, k):
    d('red', lambda q: [q.cyl(V(e * 0.088, 0, 0.63), 0.036, 0.034, axis=X, seg=12) for e in (-1, 1)] + [K.torus(q, V(0, 0, 0.64), 0.092, 0.01, axis=Y, seg=16, ring=5, a0=0, a1=180)])


def badge(d, p, k):
    d('duck', lambda q: q.blob(V(0.055, -0.092, 0.45), (0.018, 0.01, 0.014), seg=8, rings=5).blob(V(0.045, -0.096, 0.468), (0.01, 0.008, 0.01), seg=7, rings=4))


def slip(m, w, h, at, ink=None, words=None, size=0.04, turn=0.0):
    """A sheet or a board somebody holds up, facing out."""
    def on_(d, p, k):
        fr = Matrix.Translation(V(*at)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ facing(V(0, 0, 0), -Y)
        d(m, lambda q: q.box(V(-w / 2, -h / 2, -0.012), V(w / 2, h / 2, 0), 0.002, fr))
        if words:
            ls = words.split('\n')
            d(ink, lambda q: [K.letters(q, t, fr @ Matrix.Translation(V(0, ((len(ls) - 1) / 2 - j) * size * 1.4, 0.001)), size, 0.005, 0.002, 1.05, curve=2) for j, t in enumerate(ls)], True)
    return on_


def bib(d, m='c_cream'):
    at = lambda a, z: V((0.15 + 0.1 * max(0, 0.36 - z)) * math.sin(a), -(0.122 + 0.1 * max(0, 0.36 - z)) * math.cos(a), z)
    d(m, lambda q: K.sheet(q, [[at(a * (1.15 if z < 0.35 else 0.55), z) for z in (0.16, 0.3, 0.36, 0.48)] for a in K.span(-1, 1, 7)], 0.008))


IDLE = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))
OUT = ((-0.12, -0.18, 0.42), (0.12, -0.18, 0.42))


# ===================================================================== the belt =====================================================================
BH = 0.42                                               # how high the belts carry their ducks
IN_Y, OUT_X, OUT_Y = 0.72, HX0 + BAY * 2.5, -1.58        # the belt inside along x, the one through the flaps along y, the one in the yard along x


def belt(name, x0, x1, y0, y1, us, mc=(0, 0.3), side=None):
    """A conveyor belt: legs, rollers, a rail with its screws. Longest along x or y; side: which of its long sides has the screws."""
    lx, ly = x1 - x0, y1 - y0
    ax = lx >= ly
    L, w = (lx, ly) if ax else (ly, lx)
    turn = 0 if ax else 90
    fr = at_(V((x0 + x1) / 2, (y0 + y1) / 2, 0), turn)
    s_ = side if side is not None else -1
    c = V((x0 + x1) / 2, (y0 + y1) / 2, GZ + GAP)
    pts = [((u, s_ * w / 2, BH - 0.1), (0, s_, 0), m) for u, m in zip(us, mc)]
    p, d = K.thing(B, name, 'machine', c, (L / 2, w / 2), BH, lambda q: [q.box(V(-L / 2, e * w / 2 - (0.03 if e > 0 else 0), BH - 0.2), V(L / 2, e * w / 2 + (0.03 if e < 0 else 0), BH), 0.008) for e in (-1, 1)] + [q.box(V(-L / 2 + 0.02, -w / 2 + 0.02, BH - 0.17), V(L / 2 - 0.02, w / 2 - 0.02, BH - 0.03), 0)], None, turn, 0.0, *pts[0][:2], GAP, pts[1:])
    n = max(2, round(L / 0.6))
    d('steel', lambda q: [q.box(V(u - 0.025, e * (w / 2 - 0.035) - 0.02, 0), V(u + 0.025, e * (w / 2 - 0.035) + 0.02, BH - 0.18), 0) for u in K.span(-L / 2 + 0.08, L / 2 - 0.08, n) for e in (-1, 1)] + [q.box(V(-L / 2 + 0.08, e * (w / 2 - 0.035) - 0.012, 0.09), V(L / 2 - 0.08, e * (w / 2 - 0.035) + 0.012, 0.115), 0) for e in (-1, 1)])
    d('rubber', lambda q: q.box(V(-L / 2 + 0.005, -w / 2 + 0.032, BH - 0.04), V(L / 2 - 0.005, w / 2 - 0.032, BH - 0.006), 0.004))
    d('machine_b', lambda q: [K.skin(q, lambda a, b: (V(a, b * (w / 2 - 0.04), BH - 0.005), Z), (u, u + 0.03), (-1, 1), (1, 1), 0.002) for u in K.span(-L / 2 + 0.1, L / 2 - 0.13, max(2, round(L / 0.28)))], True)
    d('metal', lambda q: [q.cyl(V(u, e * w / 2, BH - 0.1), 0.028, 0.012, axis=Y, seg=10) for u in K.span(-L / 2 + 0.16, L / 2 - 0.16, max(2, round(L / 0.3))) for e in (-1, 1) if not (e == s_ and any(abs(u - v) < 0.2 for v in us))])
    return p


def on_belt(host, name, x, y, turn, look=None, m='duck', h=0.37, mc=0.0, more=None):
    """A duck on a belt, with its screw on its head."""
    p, d = K.thing(B, name, m, V(x, y, GZ + GAP + BH + GAP), (0.165, 0.165), h, lambda q: q.blob(V(0, 0.03, 0.09), (0.03, 0.03, 0.03), seg=6, rings=4), host, turn, mc, None, Z, GAP)
    (look or (lambda d: ducky(d, 0.9)))(d)
    return p, d


def yard_belt():
    a = belt('belt', OUT_X - 0.22, OUT_X + 0.22, -1.34, FY - 0.02, (0.0,), (0,), -1)
    b1 = belt('belt', 0.45, OUT_X + 0.24, OUT_Y - 0.22, OUT_Y + 0.22, (-0.5, 0.5))
    b2 = belt('belt', -1.32, 0.44, OUT_Y - 0.22, OUT_Y + 0.22, (-0.5, 0.5))
    on_belt(a, 'rubber_duck', OUT_X, -0.92, 0, mc=0.2)
    on_belt(b1, 'rubber_duck', 1.55, OUT_Y, -70)
    on_belt(b1, 'rubber_duck', 1.0, OUT_Y, -8, mc=0.35)
    on_belt(b2, 'rubber_duck', -0.42, OUT_Y, -25)
    on_belt(b2, 'rubber_duck', -1.0, OUT_Y, -90, mc=0.35)

    def drake(d):
        real_duck(d, 'drake', 1.06, look=0)
        d('red', lambda q: K.torus(q, V(0, -0.125, 0.33), 0.055, 0.018, axis=V(0, -0.2, 1), seg=14, ring=6).prism([V(-0.03, -0.18, 0.33), V(0.03, -0.18, 0.33), V(0.05, -0.2, 0.22), V(0, -0.2, 0.245), V(-0.05, -0.2, 0.22)], -Y * 0.012))
    on_belt(b2, 'number_70000', 0.22, OUT_Y, 0, drake, 'drake', 0.52)
    # the man who has a form with two boxes on it

    def doubt(d, p, k):
        slip('paint', 0.25, 0.27, (-0.13, -0.2, 0.42), 'navy', 'GOED\nFOUT', 0.058, 6)(d, p, k)
        d('red', lambda q: [K.torus(q, V(-0.03, -0.192, 0.462 - 0.08 * j), 0.014, 0.004, axis=Y, seg=8, ring=4) for j in (0, 1)])
        d('black', lambda q: [K.torus(q, V(e * 0.031, -0.084, 0.635), 0.024, 0.005, axis=Y, seg=12, ring=5) for e in (-1, 1)])
        d('yellow', lambda q: q.tube([V(0.12, -0.02, 0.7), V(0.17, -0.05, 0.76)], [0.008, 0.005], seg=6))
        d('leather', lambda q: q.box(V(-0.018, -0.115, 0.32), V(0.018, -0.1, 0.51), 0.004))
    folk('inspector', 'coat', 'navy', -0.08, -1.03, 0, 0.74, 'hair', 'short', ((-0.13, -0.19, 0.36), (0.12, -0.03, 0.68)), wear(doubt))
    folk('personnel_lady', 'c_plum', 'c_plum', 0.72, -1.03, -28, 0.7, 'hair_d', 'bun', ((-0.13, -0.18, 0.43), (0.13, -0.18, 0.43)), wear(slip('paint', 0.24, 0.2, (0, -0.21, 0.45), 'c_plum', 'CONTRACT', 0.036), badge))

    def horn(d, p, k):
        cap()(p, k)
        d('duck', lambda q: q.tube([V(0, -0.09, 0.6), V(0, -0.2, 0.62), V(0, -0.33, 0.66)], [0.01, 0.014, 0.045], seg=9))
        d('red', lambda q: q.cyl(V(0, -0.19, 0.617), 0.018, 0.03, axis=Y, seg=8))
        for (x, z, m) in ((0.24, 0.98, 'red'), (0.13, 1.1, 'duck'), (0.32, 1.13, 'c_blue')):
            d(m, lambda q: q.blob(V(x, 0.02, z), (0.075, 0.075, 0.092), seg=12, rings=8))
            d('paint', lambda q: q.tube([V(0.17, -0.06, 0.4), V(x, 0.02, z - 0.09)], [0.003, 0.003], seg=4))
    folk('party_horn', 'overall', 'overall', -0.66, -1.02, 28, 0.7, 'hair_b', 'short', ((-0.04, -0.17, 0.58), (0.17, -0.06, 0.4)), wear(horn))

    # the one who takes the picture for the staff magazine
    def snap(d, p, k):
        d('black', lambda q: q.box(V(-0.06, -0.3, 0.5), V(0.06, -0.2, 0.6), 0.01).cyl(V(0, -0.325, 0.55), 0.035, 0.06, axis=Y, seg=14))
        d('wood', lambda q: [K.bar(q, V(0, -0.25, 0.5), V(0.15 * math.sin(a), -0.25 - 0.13 * math.cos(a), 0.0), 0.014) for a in (0, 2.1, 4.2)])
        d('lamp', lambda q: q.blob(V(0.1, -0.27, 0.66), (0.04, 0.025, 0.04), seg=9, rings=6))
        d('steel', lambda q: q.tube([V(0.04, -0.25, 0.59), V(0.1, -0.25, 0.65)], [0.006, 0.006], seg=5))
        d('c_red', lambda q: q.cyl(V(0, 0.01, 0.715), 0.115, 0.018, seg=18).cyl(V(0, 0.01, 0.745), 0.08, 0.06, r2=0.07, seg=16))
        d('leather', lambda q: q.box(V(0.1, 0.0, 0.2), V(0.19, 0.12, 0.31), 0.012).tube([V(0.13, 0.05, 0.31), V(0.0, 0.1, 0.5), V(-0.1, 0.06, 0.5)], [0.007] * 3, seg=5))
    folk('photographer', 'c_green', 'denim', 0.32, -2.55, 173, 0.7, 'hair_d', 'long', ((-0.08, -0.19, 0.52), (0.08, -0.19, 0.52)), wear(snap))


# ===================================================================== the yard =====================================================================
def carton(d, w, l, h, fr=None, words='BADEEND', z0=0.0, opened=False):
    """The print and the tape on a cardboard box."""
    d('c_cream', lambda q: q.box(V(-0.022, -l / 2 - 0.002, z0 + h * 0.6), V(0.022, l / 2 + 0.002, z0 + h + 0.002), 0) if not opened else q.box(V(-0.022, -l / 2 - 0.002, z0 + h * 0.6), V(0.022, l / 2 + 0.002, z0 + h * 0.99), 0))
    for n in (-Y, X):
        o = V(n.x * w / 2, n.y * l / 2, z0 + h * 0.36)
        wd = l if n.x else w
        d('sign', lambda q: K.letters(q, words, facing(o + n * 0.001, n), min(0.085, wd * 0.145), 0.004, 0.002, 1.05, curve=2), True)


def yard():
    # the packer at the end of the belt, and his boxes
    folk('packer', 'overall', 'denim', -1.72, -1.52, 78, 0.72, 'hair', 'short', OUT, wear(lambda d, p, k: cap()(p, k), badge))
    p, d = stand('open_box', 'card', -1.3, -2.25, (0.27, 0.22), 0.3, lambda q: [q.box(V(-0.27, -0.22, 0), V(0.27, 0.22, 0.22), 0.004)] + [q.prism([V(-0.27, e * 0.22, 0.215), V(0.27, e * 0.22, 0.215), V(0.27, e * 0.32, 0.29), V(-0.27, e * 0.32, 0.29)], Z * 0.01) for e in (-1, 1)], at=(0, 0, 0.42))
    carton(d, 0.54, 0.44, 0.22, opened=True)
    for x, t in ((-0.12, 20), (0.12, -30)):
        ducky(d, 0.62, (x, 0.0, 0.17), t)
    # the school trip: whoever joins the end of the line comes along
    def guide(d, p, k):
        d('wood', lambda q: q.tube([V(0.17, -0.08, 0.36), V(0.19, -0.08, 1.02)], [0.011, 0.009], seg=7))
        ducky(d, 0.42, (0.19, -0.08, 1.02), 20)
        d('c_red', lambda q: K.torus(q, V(0, 0, 0.53), 0.062, 0.02, seg=14, ring=6))
        badge(d, p, k)
    folk('guide', 'c_blue', 'navy', 1.12, -3.08, -72, 0.7, 'hair_b', 'long', ((-0.17, -0.1, 0.5), (0.17, -0.08, 0.5)), wear(guide))
    for i, (x, m, h, st, hr, sk) in enumerate(((1.68, 'c_red', 0.5, 'tails', 'hair_d', 0), (2.2, 'c_green', 0.54, 'short', 'hair', 1), (2.72, 'c_pink', 0.48, 'short', 'hair_b', 0))):
        def kid(d, p, k):
            d('duck', lambda q: q.blob(V(0, 0.01, 0.67), (0.093, 0.092, 0.06), seg=14, rings=7).blob(V(0, 0.0, 0.725), (0.04, 0.045, 0.035), seg=9, rings=6))
            d('beak', lambda q: q.blob(V(0, -0.1, 0.675), (0.05, 0.06, 0.012), seg=10, rings=5))
            d(('c_plum', 'c_orange', 'c_blue')[i], lambda q: q.box(V(-0.075, 0.08, 0.27), V(0.075, 0.17, 0.47), 0.025))
            if i == 1:
                ducky(d, 0.4, (0.1, -0.2, 0.38), -20)
            if i == 2:
                d('red', lambda q: q.cyl(V(-0.15, -0.16, 0.44), 0.035, 0.008, axis=Y, seg=14))
                d('paint', lambda q: q.cyl(V(-0.15, -0.16, 0.38), 0.005, 0.1, seg=5))
        folk('child', m, 'denim', x, -3.08 + 0.03 * (i % 2), (-90, -60, -95)[i], h, hr, st, ((-0.15, -0.14, 0.42), (0.13, -0.16, 0.4)), wear(kid))

    def chicks(d):
        for k, (y, x, a) in enumerate(((-0.3, 0.0, 0), (-0.06, 0.03, 8), (0.17, -0.02, -12), (0.38, 0.02, 25))):
            M = at_((x, y, 0), a, 0.5)
            d('duck' if k != 2 else 'hen', lambda q: into(q, lambda t: t.blob(V(0, 0.02, 0.15), (0.095, 0.13, 0.095), seg=10, rings=7).blob(V(0, -0.075, 0.29), (0.075, 0.075, 0.072), seg=10, rings=7).blob(V(0, 0.14, 0.2), (0.03, 0.05, 0.03), seg=6, rings=4), M))
            d('beak', lambda q: into(q, lambda t: [t.blob(V(0, -0.155, 0.28), (0.03, 0.04, 0.012), seg=7, rings=4)] + [t.blob(V(e * 0.045, -0.02, 0.015), (0.03, 0.05, 0.014), seg=6, rings=4) for e in (-1, 1)] + [t.cyl(V(e * 0.045, 0, 0.04), 0.012, 0.08, seg=5) for e in (-1, 1)], M))
            d('black', lambda q: into(q, lambda t: [t.blob(V(e * 0.042, -0.135, 0.31), (0.011, 0.008, 0.012), seg=5, rings=4) for e in (-1, 1)], M))
    p, d = stand('ducklings', 'duck', 3.5, -3.08, (0.17, 0.48), 0.2, lambda q: q.blob(V(0, -0.06, 0.06), (0.03, 0.03, 0.03), seg=6, rings=4), turn=-90, at=(0, 0.17, 0.2))
    chicks(d)
    # footprints for the visitors to follow
    for x in K.span(-0.6, 4.4, 9):
        q = Shape()
        for e in (-1, 1):
            o = V(x + 0.07 * e, -3.4 + 0.055 * e, GZ + 0.003)
            q.bm.faces.new([q.bm.verts.new(o + V(*v)) for v in ((0.055, 0.012, 0), (-0.055, 0.055, 0), (-0.035, 0.012, 0), (-0.065, 0.0, 0), (-0.035, -0.012, 0), (-0.055, -0.055, 0), (0.055, -0.012, 0))])
        decal(deco(S.at(x, -3.4), 'duck', q))
    # no hedgehogs, for obvious reasons
    p, d = stand('no_hedgehogs', 'red', 4.42, -2.6, (0.17, 0.165), 1.02, lambda q: q.cyl(V(0, 0, 0.02), 0.13, 0.04, seg=18).cyl(V(0, -0.03, 0.8), 0.2, 0.03, axis=Y, seg=28), turn=8)
    d('steel', lambda q: q.cyl(V(0, 0, 0.45), 0.02, 0.86, seg=8))
    d('paint', lambda q: q.cyl(V(0, -0.045, 0.8), 0.15, 0.012, axis=Y, seg=26))
    d('black', lambda q: q.blob(V(0.01, -0.055, 0.79), (0.095, 0.01, 0.055), seg=14, rings=7).blob(V(-0.085, -0.055, 0.775), (0.04, 0.008, 0.022), seg=8, rings=5) and [q.prism([V(0.01 + 0.08 * math.cos(a) - 0.012, -0.05, 0.79 + 0.045 * math.sin(a)), V(0.01 + 0.08 * math.cos(a) + 0.012, -0.05, 0.79 + 0.045 * math.sin(a)), V(0.01 + 0.13 * math.cos(a), -0.05, 0.79 + 0.095 * math.sin(a))], -Y * 0.01) for a in K.span(0.0, 2.6, 7)])
    d('red', lambda q: q.box(V(-0.17, -0.068, -0.018), V(0.17, -0.056, 0.018), 0, Matrix.Translation(V(0, 0, 0.8)) @ Matrix.Rotation(math.radians(45), 4, 'Y')))
    d('paint', lambda q: q.box(V(-0.21, -0.045, 0.42), V(0.21, -0.025, 0.55), 0.004))
    d('red', lambda q: K.letters(q, 'GEEN EGELS', facing(V(0, -0.046, 0.485), -Y), 0.055, 0.006, 0.002, curve=2), True)
    p, dk = R.pet(B, 'hedgehog', 'hedgehog', V(3.85, -2.42, GZ + GAP), 38, 0.72, S.at(3.85, -2.42), arms=((-0.13, -0.13, 0.3), (0.13, -0.13, 0.3)), at=None)
    dk('wood', lambda q: [q.cyl(V(0.14 * math.cos(b) * math.cos(a), 0.075 + 0.13 * math.cos(b) * abs(math.sin(a)), 0.27 + 0.18 * math.sin(b)), 0.026, 0.05, axis=V(math.cos(b) * math.cos(a), 0.6 * math.cos(b) * abs(math.sin(a)) + 0.3, math.sin(b)), seg=8) for b in (-0.6, 0.1, 0.8) for a in K.span(0.25, 2.9, 4)])
    # what the inspector did have a box for
    p, d = stand('reject_bin', 'machine_b', 2.72, -2.08, (0.28, 0.24), 0.44, lambda q: K.loft(q, [[V(x * k, y * k, z) for x, y in ((-0.28, -0.24), (0.28, -0.24), (0.28, 0.24), (-0.28, 0.24))] for k, z in ((0.82, 0.06), (1.0, 0.42), (0.92, 0.42), (0.8, 0.3))], False), turn=-10, at=(0, 0, 0.62))
    d('black', lambda q: [q.cyl(V(a * 0.18, b * 0.15, 0.035), 0.035, 0.03, axis=X, seg=10) for a in (-1, 1) for b in (-1, 1)])
    d('paint', lambda q: K.letters(q, 'FOUT', facing(V(0, -0.224, 0.25), V(0, -1, 0)), 0.13, 0.02, 0.005))
    d('duck', lambda q: q.box(V(-0.11, -0.08, 0.36), V(0.11, 0.14, 0.52), 0.02).box(V(-0.075, -0.13, 0.5), V(0.075, 0.02, 0.63), 0.018))
    d('beak', lambda q: q.box(V(-0.045, -0.19, 0.53), V(0.045, -0.12, 0.555), 0.005))
    d('black', lambda q: [q.box(V(e * 0.04 - 0.012, -0.136, 0.585), V(e * 0.04 + 0.012, -0.128, 0.61), 0) for e in (-1, 1)])
    ducky(d, 0.6, (-0.17, -0.06, 0.36), 100)
    ducky(d, 0.6, (0.16, 0.08, 0.52), -40, fr=Matrix.Translation(V(0, 0, 0.42)) @ Matrix.Rotation(PI, 4, 'X') @ Matrix.Translation(V(0, 0, -0.62)))
    flat_text(S.at(-3.3, -3.1), 'paint', 'LADEN EN LOSSEN', -3.3, -3.12, GZ + 0.002, 0.2)
    zb = Shape()
    for a, b, c, d in ((-4.7, -1.75, -2.975, -2.935), (-4.7, -1.75, -3.32, -3.28)):
        sb(zb, a, b, c, d, GZ, GZ + 0.003)
    decal(deco(S.at(-3.3, -3.1), 'paint', zb))
    # a bicycle at the office
    K.bicycle(B, 'bicycle', V(-4.12, -1.32, GZ + GAP), -X, 'c_green')
    anchor(S.at(-4.1, -1.3), V(-4.12, -1.32, GZ), Z)


def forklift():
    """Number 7, with a pallet of rubber."""
    x, y = 3.62, -1.55
    p, d = stand('forklift', 'machine_b', x, y, (0.4, 0.24), 0.42, lambda q: q.box(V(-0.36, -0.22, 0.08), V(0.4, 0.22, 0.2), 0.02).box(V(0.12, -0.22, 0.18), V(0.4, 0.22, 0.42), 0.05).box(V(-0.36, -0.22, 0.18), V(-0.24, 0.22, 0.36), 0.03), at=(0.31, -0.22, 0.32), n=-Y)
    ty, hb = Shape(), Shape()
    for a in (-0.24, 0.25):
        for e in (-1, 1):
            K.tyre(ty, hb, V(x + a, y + e * 0.2, GZ + GAP + 0.1), 0.1, 0.09, seg=12)
    deco(p, 'rubber', ty)
    deco(p, 'metal', hb)
    d('machine_b', lambda q: q.box(V(-0.06, -0.245, 0.2), V(0.1, -0.2, 0.34), 0.01))
    d('steel', lambda q: [q.box(V(-0.44, e * 0.12 - 0.02, 0.03), V(-0.39, e * 0.12 + 0.02, 1.0), 0) for e in (-1, 1)] + [q.box(V(-0.44, -0.14, z), V(-0.39, 0.14, z + 0.04), 0) for z in (0.3, 0.62, 0.96)] + [q.box(V(-0.85, e * 0.12 - 0.03, 0.05), V(-0.4, e * 0.12 + 0.03, 0.075), 0) for e in (-1, 1)])
    d('paint', lambda q: K.letters(q, '7', facing(V(0.02, -0.246, 0.27), -Y), 0.12, 0.01, 0.006))
    q, e = K.thing(B, 'forklift_driver', 'leather', V(x + 0.0, y, GZ + GAP + 0.2 + GAP), (0.12, 0.17), 0.66, lambda s: s.box(V(-0.12, -0.13, 0), V(0.1, 0.13, 0.05), 0.015), p, 0, 0.0, (0.0, 0, 0.665))
    human_on(q, V(x + 0.02, y, GZ + GAP + 0.2 + GAP + 0.05), -90, 'overall', arms=((-0.1, -0.2, 0.16), (0.1, -0.2, 0.16)), hair='hair_c', size=0.98, hat=('duck', True))
    f = Fine()
    a = V(x, y, GZ + GAP)
    f.px.box(a + V(-0.4, -0.24, 1.02), a + V(0.42, 0.24, 1.15), 0)
    f.look(lambda s: s.box(a + V(-0.38, -0.23, 1.03), a + V(0.4, 0.23, 1.08), 0.02).box(a + V(-0.09, -0.09, 1.07), a + V(0.09, 0.09, 1.15), 0.02))
    r = part('forklift_roof', 'machine_b', f)
    scr(r, a + V(0, 0, 1.15), Z, True)
    st = Shape()
    for u in (-0.35, 0.37):
        for e in (-1, 1):
            K.bar(st, a + V(u, e * 0.2, 0.36), a + V(u, e * 0.2, 1.04), 0.022)
    deco(r, 'black', st)
    deco(r, 'red_l', Shape().cyl(a + V(0.3, 0, 1.105), 0.035, 0.06, seg=12))
    f = K.solid(a + V(-0.84, -0.22, 0.08), a + V(-0.46, 0.22, 0.52), lambda s: [s.box(a + V(-0.84, -0.22 + 0.15 * k, 0.1), a + V(-0.46, -0.1 + 0.15 * k, 0.13), 0) for k in range(3)] + [s.box(a + V(-0.84 + 0.17 * k, -0.22, 0.08), a + V(-0.8 + 0.17 * k, 0.22, 0.1), 0) for k in range(3)])
    b = part('rubber_bale', 'wood', f)
    scr(b, a + V(-0.65, 0, 0.52), Z, True)
    deco(b, 'yellow', Shape().box(a + V(-0.82, -0.2, 0.13), a + V(-0.48, 0.2, 0.52), 0.03))
    deco(b, 'sign', Shape().box(a + V(-0.76, -0.205, 0.125), a + V(-0.73, 0.205, 0.525), 0).box(a + V(-0.57, -0.205, 0.125), a + V(-0.54, 0.205, 0.525), 0))
    text(b, 'sign', 'RUBBER', a + V(-0.65, -0.2, 0.32), -Y, 0.07, 0.006, 0.002)


def human_on(host, c, turn, coat, legs='down', lean=0.0, trousers='denim', hair='hair', skin='skin', arms=((-0.16, -0.16, 0.12), (0.16, -0.16, 0.12)), style='short', nod=0.0, size=1.0, hat=None):
    """human() on a part, at c, with a cap if asked for: (material, peak)."""
    H = K.human(B, host, at_(c, turn, size), coat, legs, lean, trousers, hair, skin, arms, style, 'black', nod)
    if hat:
        deco(host, hat[0], into(Shape(), lambda q: (q.blob(V(0, 0.005, 0.445), (0.092, 0.09, 0.062), seg=14, rings=7), q.blob(V(0, -0.095, 0.44), (0.055, 0.05, 0.01), seg=9, rings=4) if hat[1] else None), H))
    return H


# ===================================================================== the truck =====================================================================
def truck():
    """The EIDER, facing left: a chassis, a cab with its driver, and a van body full of ducks. One of the passengers hasn't paid."""
    y, z = -2.32, GZ + GAP
    x0, xc, x1 = -4.64, -3.82, -2.08          # nose, back of the cab, tail
    hw = 0.54
    axles = (-4.24, -2.6)
    P = lambda x, a, h: V(x, y + a, z + h)
    f = Fine()
    f.px.box(P(x0 + 0.05, -0.4, 0.17), P(x1, 0.4, 0.31), 0).box(P(xc, -hw, 0.25), P(x1, hw, 0.36), 0)
    for a in axles:
        f.px.box(P(a - 0.17, -hw + 0.02, 0), P(a + 0.17, hw - 0.02, 0.2), 0)

    def look(q):
        q.box(P(x0 + 0.05, -0.4, 0.17), P(x1, 0.4, 0.31), 0.01).box(P(xc + 0.0, -hw, 0.29), P(x1, hw, 0.36), 0.008)
        q.box(P(-3.6, -hw + 0.04, 0.1), P(-2.84, -0.38, 0.3), 0.02).box(P(-3.6, 0.38, 0.1), P(-2.84, hw - 0.04, 0.3), 0.02)
        for a in axles:
            q.cyl(P(a, 0, 0.17), 0.05, 2 * hw - 0.1, axis=Y, seg=10).blob(P(a, 0, 0.14), (0.13, 0.15, 0.12), seg=12, rings=8)
    f.look(look)
    ch = part('truck_chassis', 'black', f)
    for a in axles:
        anchor(S.at(a, y), V(a, y, GZ), Z, 0 if a < -3 else 0.3)
    scr(ch, P(-2.95, -hw + 0.04, 0.2), -Y, True)
    ty, hb = Shape(), Shape()
    for a in axles:
        for e in (-1, 1):
            K.tyre(ty, hb, P(a, e * (hw - 0.1), 0.18), 0.18, 0.15, seg=18)
    deco(ch, 'rubber', ty)
    deco(ch, 'truck_b', hb)
    deco(ch, 'red_l', Shape().box(P(x1 - 0.01, -0.36, 0.2), P(x1 + 0.015, -0.24, 0.27), 0.004).box(P(x1 - 0.01, 0.24, 0.2), P(x1 + 0.015, 0.36, 0.27), 0.004))
    deco(ch, 'paint', Shape().box(P(x1 - 0.01, -0.15, 0.19), P(x1 + 0.012, 0.15, 0.27), 0.004))
    text(ch, 'black', 'KW-4K', P(x1 + 0.013, 0, 0.23), X, 0.055, 0.005, 0.001)
    # the cab: an open tub with its doors, and what goes on top
    f = Fine()
    cb = [((x0, -hw, 0.32), (xc - 0.02, hw, 0.44)), ((x0, -hw, 0.2), (x0 + 0.12, hw, 0.78)), ((x0 + 0.1, -hw, 0.43), (xc - 0.02, -hw + 0.1, 0.78)), ((x0 + 0.1, hw - 0.1, 0.43), (xc - 0.02, hw, 0.78)), ((xc - 0.1, -hw + 0.08, 0.43), (xc - 0.02, hw - 0.08, 0.78))]
    for a, b in cb:
        f.px.box(P(*a), P(*b), 0)
    f.look(lambda q: [q.box(P(*a), P(*b), 0.03 if i == 1 else 0.012) for i, (a, b) in enumerate(cb)] + [q.tube([P(axles[0] + 0.225 * math.cos(a), e * (hw - 0.012), 0.18 + 0.225 * math.sin(a)) for a in K.span(0.05, PI - 0.05, 12)], [0.024] * 13, seg=6) for e in (-1, 1)])
    c = part('truck_cab', 'truck', f)
    scr(c, P(x0, 0, 0.62), -X, True)
    scr(c, P(-4.1, -hw, 0.6), -Y, False, 0.3)
    scr(c, P(-4.1, hw, 0.6), Y, False, 0.5)
    deco(c, 'truck_b', Shape().box(P(x0 - 0.035, -hw - 0.01, 0.2), P(x0 + 0.02, hw + 0.01, 0.32), 0.015))
    deco(c, 'black', Shape().box(P(x0 - 0.008, -0.26, 0.36), P(x0 + 0.01, 0.26, 0.5), 0.004))
    gr = Shape()
    for k in range(4):
        gr.box(P(x0 - 0.016, -0.25, 0.372 + 0.033 * k), P(x0, 0.25, 0.385 + 0.033 * k), 0)
    for e in (-1, 1):
        K.torus(gr, P(x0 - 0.006, e * 0.4, 0.46), 0.075, 0.014, axis=X, seg=18, ring=6)
        gr.box(P(-3.9, e * hw - 0.012, 0.66), P(-3.8 - 0.06, e * hw + 0.012, 0.685), 0)
    deco(c, 'metal', gr)
    deco(c, 'lamp', Shape().cyl(P(x0 - 0.006, -0.4, 0.46), 0.068, 0.02, axis=X, seg=16).cyl(P(x0 - 0.006, 0.4, 0.46), 0.068, 0.02, axis=X, seg=16))
    q, d = K.thing(B, 'truck_driver', 'leather', P(-4.12, 0.16, 0.44 + GAP), (0.17, 0.17), 0.57, lambda s: s.box(V(-0.15, -0.14, 0), V(0.15, 0.14, 0.08), 0.02).box(V(-0.14, 0.09, 0.05), V(0.14, 0.15, 0.32), 0.02), c, -90, 0.0, (0, 0, 0.57), Z, GAP)
    human_on(q, P(-4.14, 0.16, 0.51), -90, 'c_red', arms=((-0.09, -0.25, 0.14), (0.1, -0.24, 0.16)), hair='hair_c', nod=10, size=0.9, hat=('navy', True))
    deco(q, 'black', K.torus(Shape(), P(-4.41, 0.16, 0.66), 0.085, 0.013, axis=V(1, 0, 0.6), seg=18, ring=6))
    q, d = K.thing(B, 'co_driver', 'leather', P(-4.12, -0.24, 0.44 + GAP), (0.17, 0.17), 0.46, lambda s: s.box(V(-0.15, -0.14, 0), V(0.15, 0.14, 0.08), 0.02).box(V(-0.14, 0.09, 0.05), V(0.14, 0.15, 0.32), 0.02), c, -90, 0.2, (0, -0.05, 0.46), Z, GAP)
    ducky(d, 0.92, (0, 0.0, 0.075))
    d('sign', lambda s: s.prism([V(-0.09, -0.12, 0.27), V(-0.06, -0.12, 0.27), V(0.07, -0.16, 0.12), V(0.05, -0.16, 0.1)], -Y * 0.012))
    f = Fine()
    zt = 1.21
    f.px.box(P(x0 + 0.04, -hw + 0.02, zt), P(xc - 0.03, hw - 0.02, zt + 0.13), 0)
    f.px.box(P(xc - 0.1, -hw + 0.03, 0.79), P(xc - 0.03, hw - 0.03, zt + 0.01), 0)

    def top(q):
        q.box(P(x0 + 0.04, -hw + 0.02, zt), P(xc - 0.03, hw - 0.02, zt + 0.13), 0.045).box(P(xc - 0.1, -hw + 0.03, 0.79), P(xc - 0.03, hw - 0.03, zt + 0.05), 0.01)
        for e in (-1, 1):
            K.bar(q, P(x0 + 0.07, e * (hw - 0.05), 0.79), P(x0 + 0.13, e * (hw - 0.05), zt + 0.02), 0.045)
            K.bar(q, P(x0 + 0.38, e * (hw - 0.05), 0.79), P(x0 + 0.38, e * (hw - 0.05), zt + 0.02), 0.03)
    f.look(top)
    r = part('cab_roof', 'truck', f)
    scr(r, P(-4.36, 0.14, zt + 0.13), Z, True)
    deco(r, 'glass', Shape().prism([P(x0 + 0.075, -hw + 0.07, 0.79), P(x0 + 0.075, hw - 0.07, 0.79), P(x0 + 0.13, hw - 0.07, zt), P(x0 + 0.13, -hw + 0.07, zt)], X * 0.01))
    ducky(lambda m, fn: deco(r, m, into(Shape(), fn, Matrix.Translation(P(-4.14, -0.26, zt + 0.12)))), 0.62, turn=-90)
    # the body
    bz0, bz1, t = 0.36 + GAP, 1.42, 0.1
    zz = z
    for e in (-1, 1):
        f = Fine()
        a, b = sorted((e * hw, e * (hw - t)))
        f.box(P(xc + 0.03, a, bz0), P(x1, b, bz1), 0, step=0.35)
        if e > 0:                # this one brings the wall behind the cab
            f.box(P(xc + 0.03, -hw + t + G, bz0), P(xc + 0.13, a + 0.01, bz1), 0, step=0.35)
        w = part('truck_side', 'truck_b', f, bev=0.01, seg=1)
        if e < 0:
            for u, h, mc in ((-3.44, 0.55, 0), (-2.35, 0.55, 0.2)):
                scr(w, P(u, e * hw, h), Y * e, not mc, mc)
        else:                    # and hangs from the roof, or it and the office would wait for each other
            anchor(w, P(xc + 0.08, 0.25, bz1), Z)
            anchor(w, P(xc + 0.08, -0.25, bz1), Z, 0.4)
        cx = (xc + x1) / 2 + 0.02
        n = Y * e
        text(w, 'truck', 'EIDER', P(cx, e * hw, 1.1), n, 0.27, 0.014, 0.008, 1.08, curve=4)
        text(w, 'truck', 'VOOR AL UW BADEENDEN', P(cx, e * hw, 0.84), n, 0.07, 0.008, 0.002, curve=2)
        st = Shape()
        st.box(P(xc + 0.03, e * hw - 0.004, 0.37), P(x1, e * hw + 0.004, 0.44), 0)
        deco(w, 'truck', st)
        du = facing(P(cx, e * hw + 0.002 * e, 0.58), n) @ Matrix.Scale(0.55, 4)
        dk = Shape()
        into(dk, lambda q: q.blob(V(0, 0.1, 0), (0.17, 0.11, 0.02), seg=16, rings=6).blob(V(-0.11, 0.27, 0), (0.09, 0.085, 0.02), seg=14, rings=6).blob(V(0.15, 0.17, 0), (0.07, 0.05, 0.018), seg=8, rings=5), du)
        deco(w, 'duck', dk)
        deco(w, 'beak', into(Shape(), lambda q: q.blob(V(-0.21, 0.26, 0), (0.05, 0.022, 0.02), seg=8, rings=5), du))
    r = part('truck_roof', 'truck', bx(P(xc - 0.1, 0, 0).x, P(x1 + 0.03, 0, 0).x, y - hw - 0.03, y + hw + 0.03, zz + bz1 + GAP, zz + bz1 + 0.15, step=0.4), bev=0.03)
    for u, v, mc in ((-3.45, 0.25, 0), (-2.4, -0.25, 0)):
        scr(r, P(u, v, bz1 + 0.15), Z, True, mc)
    deco(r, 'truck_b', Shape().box(P(-3.05, -0.3, bz1 + 0.14), P(-2.78, 0.3, bz1 + 0.19), 0.015))
    rl = Shape()
    for k in range(4):
        rl.box(P(x1 - 0.06, -hw + t + 0.01, bz1 - 0.055 * (k + 1)), P(x1 - 0.02, hw - t - 0.01, bz1 - 0.055 * k - 0.006), 0.003)
    deco(r, 'metal', rl)
    # what it carries
    fz = 0.36 + GAP
    q, d = K.thing(B, 'cargo', 'card', P(-3.38, 0, fz), (0.2, 0.4), 0.46, lambda s: s.box(V(-0.2, -0.4, 0), V(0.2, -0.01, 0.46), 0.004).box(V(-0.2, 0.01, 0), V(0.2, 0.4, 0.46), 0.004), ch, 0, 0.0, False, Z, GAP)
    for b in (-0.205, 0.205):
        d('sign', lambda s: K.letters(s, 'BADEEND', facing(V(0.201, b, 0.24), X), 0.07, 0.004, 0.002, curve=2), True)
    q2, d = K.thing(B, 'stowaway', 'straw', P(-3.38, 0, fz + 0.46 + GAP), (0.2, 0.3), 0.3, lambda s: K.torus(s, V(0, 0, 0.05), 0.17, 0.05, seg=20, ring=7).cyl(V(0, 0, 0.02), 0.16, 0.04, seg=18), q, 0, 0.0, (0, 0.06, 0.3), Z, GAP)
    d('white', lambda s: s.blob(V(0, 0.04, 0.12), (0.12, 0.19, 0.1), seg=14, rings=9).blob(V(0, -0.12, 0.24), (0.06, 0.075, 0.06), seg=11, rings=7).tube([V(0, -0.08, 0.14), V(0, -0.11, 0.22)], [0.06, 0.045], seg=8))
    d('black', lambda s: s.blob(V(0, 0.09, 0.09), (0.124, 0.17, 0.085), seg=14, rings=8).blob(V(0, -0.11, 0.268), (0.05, 0.062, 0.04), seg=10, rings=6))
    d('frog', lambda s: s.blob(V(0, -0.21, 0.23), (0.028, 0.06, 0.022), seg=8, rings=5))
    d('paint', lambda s: s.box(V(-0.12, -0.27, 0.2), V(-0.02, -0.255, 0.27), 0.0))
    q, d = K.thing(B, 'cargo', 'card', P(-2.62, 0.17, fz), (0.22, 0.24), 0.36, lambda s: s.box(V(-0.22, -0.24, 0), V(0.22, 0.24, 0.36), 0.004), ch, 0, 0.0, None, Z, GAP)
    d('sign', lambda s: K.letters(s, 'BADEEND', facing(V(0.221, 0, 0.16), X), 0.085, 0.004, 0.002, curve=2), True)
    ducky(d, 0.75, (-0.0, -0.13, 0.36), 90)
    ducky(d, 0.95, (0.04, -0.44, 0.0), 70)


# ===================================================================== inside the hall =====================================================================
def inside():
    z = GZ + GAP
    host = lambda x, y_: S.at(x, y_)
    for (xa, xb) in ((HX0 + 0.13, 0.2), (0.2, HX1 - 0.13)):
        q = Shape()
        sb(q, xa, xb, FY + 0.13, RY - 0.13, GZ - 0.002, GZ + 0.004)
        decal(deco(host((xa + xb) / 2, 0.5), 'floor', q))
        j = Shape()
        K.joints(j, xa, xb, FY + 0.13, RY - 0.13, GZ + 0.003, 0.32, 0.32, 0.004)
        decal(deco(host((xa + xb) / 2, 0.5), 'floor_b', j))
    # the moulding machine: rubber goes in at the top, a duck without a face comes out
    x, y = -1.68, 1.02
    p, d = stand('press', 'machine', x, y, (0.52, 0.46), 0.42, lambda q: q.box(V(-0.52, -0.46, 0), V(0.52, 0.46, 0.1), 0.012).box(V(-0.48, -0.42, 0.08), V(0.48, 0.42, 0.42), 0.02), at=(-0.36, -0.42, 0.27), n=-Y)
    d('machine_b', lambda q: K.stripes(q, facing(V(0.12, -0.461, 0.05), -Y), 0.76, 0.08, 0.09))
    d('metal', lambda q: q.box(V(-0.26, -0.4, 0.4), V(0.26, 0.08, 0.425), 0.004))
    d('screen', lambda q: q.box(V(0.1, -0.43, 0.22), V(0.3, -0.415, 0.33), 0.003))
    d('red_l', lambda q: q.cyl(V(0.38, -0.425, 0.28), 0.03, 0.03, axis=Y, seg=12))
    zb = z + 0.42 + GAP
    f = Fine()
    A = lambda a, b, h: V(x + a, y + b, zb + h)
    f.px.box(A(-0.4, 0.09, 0), A(0.4, 0.46, 1.1), 0).box(A(-0.39, -0.38, 0.62), A(0.39, 0.15, 1.09), 0)
    f.look(lambda q: q.box(A(-0.4, 0.09, 0), A(0.4, 0.46, 1.1), 0.03).box(A(-0.4, -0.38, 0.62), A(0.4, 0.2, 1.1), 0.04))
    h = part('press_head', 'machine', f)
    scr(h, A(-0.25, -0.38, 0.76), -Y, True)
    anchor(p, A(0, 0.275, -GAP), Z)
    deco(h, 'metal', Shape().cyl(A(0, -0.14, 0.58), 0.09, 0.12, seg=18).box(A(-0.24, -0.35, 0.46), A(0.24, 0.07, 0.54), 0.015))
    deco(h, 'machine_b', Shape().box(A(-0.36, -0.392, 0.9), A(0.36, -0.375, 1.05), 0.004))
    text(h, 'black', 'EENDENPERS', A(0, -0.392, 0.975), -Y, 0.08, 0.008, 0.002, curve=2)
    ga = K.torus(Shape(), A(0.27, -0.385, 0.76), 0.075, 0.014, axis=Y, seg=18, ring=6)
    deco(h, 'metal', ga)
    deco(h, 'paint', Shape().cyl(A(0.27, -0.382, 0.76), 0.07, 0.012, axis=Y, seg=18))
    deco(h, 'red', Shape().box(A(0.265, -0.395, 0.755), A(0.275, -0.388, 0.815), 0))
    q, d = K.thing(B, 'fresh_duck', 'metal', A(0, -0.16, 0), (0.17, 0.17), 0.42, lambda s: s.cyl(V(0, 0.03, 0.02), 0.17, 0.04, seg=20), p, 0, 0.0, None, Z, GAP)
    ducky(d, 0.95, (0, 0, 0.03), eyes=False, beak='duck')
    # the hopper, with somebody who thinks it's a nest
    f = Fine()
    hz = zb + 1.1 + GAP
    K.turned(f, [(0.13, 0.142), (0.15, 0.16), (0.36, 0.42), (0.38, 0.55), (0.33, 0.55), (0.3, 0.44), (0.05, 0.4)], V(x, y - 0.05, hz), seg=30, coarse=12)
    f.look(lambda s: s.box(V(x - 0.17, y - 0.22, hz), V(x + 0.17, y + 0.12, hz + 0.06), 0.01).cyl(V(x, y - 0.05, hz + 0.1), 0.12, 0.1, seg=16))
    f.px.box(V(x - 0.17, y - 0.22, hz), V(x + 0.17, y + 0.12, hz + 0.13), 0)
    hp = part('hopper', 'metal', f)
    anchor(h, V(x, y - 0.05, hz - GAP), Z)
    scr(hp, V(x, y - 0.05 - 0.29, hz + 0.31), V(0, -1, -0.6).normalized(), True)
    deco(hp, 'straw', K.torus(Shape(), V(x, y - 0.05, hz + 0.5), 0.22, 0.09, seg=20, ring=7, wobble=lambda a: 0.02 * math.sin(5 * a)).cyl(V(x, y - 0.05, hz + 0.45), 0.24, 0.08, seg=18))
    text(hp, 'black', 'RUBBER', V(x, y - 0.05 - 0.37, hz + 0.47), -Y, 0.085, 0.02, 0.004)
    q, d = K.thing(B, 'nesting_hen', 'hen', V(x, y - 0.05, hz + 0.49 + GAP), (0.165, 0.2), 0.36, lambda s: s.blob(V(0, 0.05, 0.08), (0.04, 0.04, 0.04), seg=6, rings=4), hp, 25, 0.0, (0, 0.06, 0.24), Z, GAP)
    real_duck(d, 'hen', 1.05, (0, 0, -0.06), sit=True, look=-30)

    # everybody at work
    def press(d, p, k):
        cap()(p, k)
        muffs(d, p, k)
        d('leather', lambda q: [q.blob(V(e * 0.12, -0.18, 0.44), (0.045, 0.05, 0.045), seg=9, rings=6) for e in (-1, 1)])
    folk('press_operator', 'overall', 'overall', -0.85, 0.2, -132, 0.72, 'hair', 'short', ((-0.12, -0.18, 0.44), (0.12, -0.18, 0.44)), wear(press))
    a = belt('inner_belt', -0.95, 1.41, IN_Y - 0.22, IN_Y + 0.22, (-0.7, 0.55), (0, 0.2))
    belt('inner_belt', OUT_X - 0.22, OUT_X + 0.22, FY + 0.15, IN_Y + 0.24, (0.0,), (0,), 1)
    on_belt(a, 'blank_duck', -0.6, IN_Y, 0, lambda d: ducky(d, 0.9, eyes=False, beak='duck'))
    on_belt(a, 'half_a_duck', 0.14, IN_Y, 0, lambda d: ducky(d, 0.9, eyes=False), mc=0.0)
    on_belt(a, 'nearly_a_duck', 0.86, IN_Y, 0, lambda d: ducky(d, 0.9))
    anchor(S.at(OUT_X, 0.0), V(OUT_X, 0.0, GZ), Z)

    def painter(d, p, k):
        d('c_red', lambda q: q.blob(V(-0.03, 0.01, 0.72), (0.12, 0.11, 0.035), seg=16, rings=7).cyl(V(-0.03, 0.01, 0.755), 0.012, 0.03, seg=6))
        d('wood', lambda q: q.blob(V(0.17, -0.17, 0.42), (0.1, 0.08, 0.012), seg=14, rings=5).tube([V(-0.13, -0.19, 0.42), V(-0.1, -0.34, 0.44)], [0.008, 0.006], seg=6))
        d('beak', lambda q: q.blob(V(-0.098, -0.35, 0.44), (0.015, 0.025, 0.015), seg=7, rings=5).blob(V(0.13, -0.2, 0.436), (0.022, 0.018, 0.008), seg=7, rings=4).blob(V(0.1, 0.0, 0.3), (0.03, 0.02, 0.03), seg=6, rings=4))
        d('c_blue', lambda q: q.blob(V(0.19, -0.2, 0.436), (0.022, 0.018, 0.008), seg=7, rings=4))
        d('duck', lambda q: q.blob(V(0.2, -0.14, 0.436), (0.022, 0.018, 0.008), seg=7, rings=4))
        bib(d)
    folk('beak_painter', 'c_blue', 'denim', 0.14, 1.28, 0, 0.7, 'hair', 'short', ((-0.13, -0.19, 0.42), (0.16, -0.12, 0.4)), wear(painter))

    def granny(d, p, k):
        d('glass', lambda q: q.cyl(V(0.12, -0.2, 0.46), 0.075, 0.15, seg=16))
        d('black', lambda q: [q.blob(V(0.12 + 0.045 * math.cos(j * 2.4), -0.2 + 0.045 * math.sin(j * 2.4), 0.41 + 0.012 * j), (0.015, 0.015, 0.015), seg=6, rings=4) for j in range(9)] + [K.torus(q, V(e * 0.031, -0.084, 0.635), 0.026, 0.005, axis=Y, seg=12, ring=5) for e in (-1, 1)])
        d('paint', lambda q: q.box(V(0.06, -0.283, 0.43), V(0.18, -0.272, 0.49), 0.002))
        d('red', lambda q: K.letters(q, 'OGEN', facing(V(0.12, -0.284, 0.46), -Y), 0.038, 0.004, 0.001, curve=2), True)
        d('c_red', lambda q: q.cyl(V(0.12, -0.2, 0.545), 0.078, 0.025, seg=16))
        d('steel', lambda q: q.tube([V(-0.13, -0.19, 0.42), V(-0.1, -0.3, 0.45)], [0.006, 0.003], seg=5))
    folk('eye_granny', 'c_pink', 'c_plum', 0.8, 1.28, 0, 0.66, 'hair_c', 'bun', ((-0.13, -0.19, 0.42), (0.12, -0.14, 0.4)), wear(granny))

    def squeak(d, p, k):
        muffs(d, p, k)
        cap('c_orange')(p, k)
        ducky(d, 0.5, (0, -0.21, 0.36), 0)
        d('paint', lambda q: q.box(V(0.13, -0.1, 0.76), V(0.4, -0.085, 0.9), 0.012).prism([V(0.16, -0.09, 0.77), V(0.21, -0.09, 0.77), V(0.1, -0.09, 0.7)], -Y * 0.01))
        d('red', lambda q: K.letters(q, 'PIEP!', facing(V(0.265, -0.101, 0.83), -Y), 0.075, 0.006, 0.003, curve=2), True)
    folk('squeak_tester', 'overall', 'overall', 2.18, 0.2, -80, 0.7, 'hair_d', 'short', ((-0.08, -0.17, 0.42), (0.08, -0.17, 0.42)), wear(squeak))
    # ducks on the drying rack, by the tail
    p, d = stand('drying_rack', 'wood', 1.72, 1.72, (0.6, 0.17), 1.55, lambda q: [q.box(V(e * 0.56 - 0.025, -0.15, 0), V(e * 0.56 + 0.025, 0.15, 0.05), 0.006) for e in (-1, 1)] + [q.box(V(e * 0.56 - 0.022, -0.022, 0.03), V(e * 0.56 + 0.022, 0.022, 1.5), 0) for e in (-1, 1)] + [q.box(V(-0.6, -0.03, z_), V(0.6, 0.03, z_ + 0.05), 0.006) for z_ in (0.75, 1.5)], at=(-0.5, 0, 1.55))
    for h_ in (0.75, 1.5):
        for k in range(4):
            u = -0.39 + 0.26 * k
            ducky(d, 0.72, eyes=k % 2 == 0, beak='beak' if k != 3 else 'duck', fr=Matrix.Translation(V(u, -0.02, h_ - 0.08)) @ Matrix.Rotation(math.radians(8 * (k - 1.5)), 4, 'Y') @ Matrix.Rotation(math.radians(-68), 4, 'X') @ Matrix.Translation(V(0, -0.2, -0.2)))
            d('c_red', lambda q: q.box(V(u - 0.012, -0.045, h_ - 0.05), V(u + 0.012, 0.045, h_ + 0.03), 0))
    # bales, and paint
    p, d = stand('paint_tins', 'steel', -2.1, 0.05, (0.22, 0.2), 0.56, lambda q: [q.box(V(-0.22, -0.2, h_), V(0.22, 0.2, h_ + 0.025), 0) for h_ in (0.08, 0.34)] + [q.box(V(a * 0.21 - 0.012, b * 0.19 - 0.012, 0), V(a * 0.21 + 0.012, b * 0.19 + 0.012, 0.36), 0) for a in (-1, 1) for b in (-1, 1)], at=(0, 0, 0.56))
    d('metal', lambda q: [q.cyl(V(u, v, h_ + 0.09), 0.075, 0.13, seg=14) for u, v, h_ in ((-0.1, -0.08, 0.1), (0.1, -0.08, 0.1), (0.0, 0.08, 0.1), (-0.12, 0.07, 0.36), (0.12, -0.06, 0.36))] + [q.cyl(V(0, 0, 0.46), 0.1, 0.2, seg=16)])
    d('duck', lambda q: q.cyl(V(0, 0, 0.45), 0.102, 0.11, seg=16).cyl(V(-0.12, 0.07, 0.516), 0.066, 0.006, seg=12))
    d('beak', lambda q: q.cyl(V(0.12, -0.06, 0.516), 0.066, 0.006, seg=12).cyl(V(0.12, -0.06, 0.44), 0.077, 0.06, seg=14).cyl(V(-0.1, -0.08, 0.18), 0.077, 0.06, seg=14))


# ===================================================================== inside the boiler house =====================================================================
def boiler_inside():
    p, d = stand('kettle', 'copper', 4.06, 1.42, (0.36, 0.36), 0.98, lambda q: q.lathe([(0.02, 0.1), (0.3, 0.1), (0.37, 0.2), (0.37, 0.68), (0.3, 0.84), (0.14, 0.92), (0.14, 0.97), (0.02, 0.98)], seg=32), at=(0, -0.0, 0.98))
    d('black', lambda q: [q.box(V(a * 0.2 - 0.04, b * 0.2 - 0.04, 0), V(a * 0.2 + 0.04, b * 0.2 + 0.04, 0.14), 0) for a in (-1, 1) for b in (-1, 1)] and q.box(V(-0.16, -0.39, 0.16), V(0.16, -0.32, 0.34), 0.01))
    d('lamp', lambda q: q.box(V(-0.12, -0.396, 0.19), V(0.12, -0.388, 0.31), 0))
    d('paint', lambda q: K.letters(q, 'SOP', facing(V(0, -0.372, 0.52), -Y), 0.17, 0.02, 0.006))
    d('foam', lambda q: [q.blob(V(0.24 * math.cos(a * 1.3), 0.24 * math.sin(a * 1.3), 0.85 + 0.02 * (a % 3)), (0.075, 0.075, 0.06), seg=8, rings=6) for a in range(9)])
    d('metal', lambda q: [K.torus(q, V(0, 0, h_), 0.372, 0.012, seg=32, ring=5) for h_ in (0.24, 0.65)])

    def stoker(d, p, k):
        cap('c_red', False)(p, k)
        d('metal', lambda q: q.cyl(V(0, -0.22, 0.4), 0.09, 0.15, r2=0.075, seg=14))
        d('frog', lambda q: q.cyl(V(0, -0.22, 0.472), 0.084, 0.012, seg=14))
        d('paint', lambda q: K.letters(q, 'ZEEP', facing(V(0, -0.312, 0.4), -Y), 0.05, 0.006, 0.002, curve=2), True)
    folk('stoker', 'c_orange', 'denim', 3.1, 1.66, 78, 0.68, 'hair_b', 'short', ((-0.1, -0.18, 0.4), (0.1, -0.18, 0.4)), wear(stoker))
    folk('guarantee_clerk', 'c_plum', 'navy', 3.35, 1.13, 8, 0.7, 'hair_c', 'short', ((-0.12, -0.19, 0.46), (0.16, -0.05, 0.4)), wear(slip('paint', 0.17, 0.2, (-0.1, -0.21, 0.5), 'red', 'BON', 0.05), badge))


# ===================================================================== the race car with a puncture =====================================================================
def tub_racer():
    """The bath tub of the pit stop, with its driver, who comes here to have himself repaired."""
    x, y = 3.92, -0.28
    p, d = stand('tub_racer', 'steel', x, y, (0.68, 0.24), 0.22, lambda q: q.box(V(-0.68, -0.2, 0.12), V(0.68, 0.2, 0.17), 0.015).box(V(-0.2, -0.18, 0.14), V(0.2, 0.18, 0.22), 0.012).box(V(0.6, -0.26, 0.06), V(0.72, 0.26, 0.12), 0.015), at=False)
    ty, hb = Shape(), Shape()
    for a in (-0.5, 0.5):
        for b in (-0.29, 0.29):
            K.tyre(ty, hb, V(x + a, y + b, GZ + GAP + 0.15), 0.15, 0.1, seg=14)
    deco(p, 'rubber', ty)
    deco(p, 'c_red', hb)
    a0 = V(x - 0.02, y, GZ + GAP + 0.22 + GAP)
    f = Fine()
    f.px.box(a0 + V(-0.6, -0.26, 0), a0 + V(0.6, 0.26, 0.16), 0).box(a0 + V(-0.62, -0.29, 0.15), a0 + V(0.62, -0.23, 0.42), 0).box(a0 + V(-0.62, 0.23, 0.15), a0 + V(0.62, 0.29, 0.42), 0).box(a0 + V(-0.62, -0.24, 0.15), a0 + V(-0.56, 0.24, 0.42), 0).box(a0 + V(0.56, -0.24, 0.15), a0 + V(0.62, 0.24, 0.42), 0)
    f.look(lambda q: bath(q, a0))
    t = part('racing_tub', 'enamel', f)
    anchor(p, V(x - 0.02, y, GZ + GAP + 0.22), Z)
    scr(t, a0 + V(-0.2, -0.275, 0.24), -Y, True)
    text(t, 'c_blue', '2', a0 + V(0.17, -0.285, 0.23), -Y, 0.2, 0.012, 0.006)
    deco(t, 'copper', Shape().tube(*K.flowing([a0 + V(0.6, 0, 0.36), a0 + V(0.7, 0, 0.42), a0 + V(0.72, 0, 0.6), a0 + V(0.62, 0, 0.68), a0 + V(0.5, 0, 0.62)], [0.022] * 5, 4), seg=8).cyl(a0 + V(0.7, -0.09, 0.48), 0.032, 0.03, seg=10).cyl(a0 + V(0.7, 0.09, 0.48), 0.032, 0.03, seg=10))
    q, d = K.thing(B, 'tub_driver', 'duck', a0 + V(-0.05, 0, 0.16 + GAP), (0.17, 0.17), 0.68, lambda s: K.blend(s, [(V(0, 0.03, 0.18), (0.19, 0.24, 0.17)), (V(0, -0.08, 0.46), (0.135, 0.14, 0.135)), (V(0, 0.24, 0.3), (0.08, 0.08, 0.07))], 0.04), t, 35)
    d('beak', lambda s: s.blob(V(0, -0.235, 0.44), (0.07, 0.085, 0.03), seg=12, rings=7))
    d('leather', lambda s: s.blob(V(0, -0.07, 0.505), (0.142, 0.145, 0.115), seg=18, rings=10).blob(V(-0.13, -0.07, 0.42), (0.025, 0.05, 0.06), seg=8, rings=6).blob(V(0.13, -0.07, 0.42), (0.025, 0.05, 0.06), seg=8, rings=6).cyl(V(0, -0.07, 0.62), 0.05, 0.12, seg=14))
    d('metal', lambda s: [K.torus(s, V(k * 0.062, -0.2, 0.525), 0.048, 0.013, axis=Y, seg=16, ring=6) for k in (-1, 1)])
    d('glass_d', lambda s: [s.cyl(V(k * 0.062, -0.2, 0.525), 0.044, 0.012, axis=Y, seg=16) for k in (-1, 1)])
    d('c_blue', lambda s: K.torus(s, V(0, -0.04, 0.33), 0.125, 0.036, seg=18, ring=7).tube(*K.flowing([V(0.08, 0.06, 0.33), V(0.14, 0.24, 0.38), V(0.1, 0.42, 0.36), V(0.16, 0.56, 0.42)], [0.045, 0.045, 0.04, 0.02], 4), seg=8))
    d('c_red', lambda s: s.blob(V(-0.15, -0.13, 0.2), (0.05, 0.05, 0.06), seg=12, rings=7))       # the patch
    # the pump

    def pump(d, p, k):
        d('red', lambda q: q.cyl(V(0, -0.23, 0.17), 0.045, 0.32, seg=12))
        d('steel', lambda q: q.cyl(V(0, -0.23, 0.37), 0.012, 0.14, seg=7).cyl(V(0, -0.23, 0.44), 0.016, 0.28, axis=X, seg=8).box(V(-0.09, -0.27, 0), V(0.09, -0.19, 0.02), 0.004))
        d('black', lambda q: q.tube(*K.flowing([V(0.03, -0.24, 0.06), V(0.16, -0.3, 0.03), V(0.2, -0.42, 0.14), V(0.12, -0.5, 0.42), V(0.12, -0.62, 0.52)], [0.013] * 5, 5), seg=6))
        cap('sign')(p, k)
    folk('duck_doctor', 'coat', 'denim', 2.93, -0.42, 78, 0.7, 'hair_b', 'short', ((-0.12, -0.23, 0.45), (0.12, -0.23, 0.45)), wear(pump))


def sq(a, k=3.0):
    """A point of a rounded rectangle at a degrees: (sin, cos)-like, fuller for higher k."""
    a = math.radians(a)
    s_, c_ = math.sin(a), math.cos(a)
    r = (abs(s_) ** k + abs(c_) ** k) ** (-1 / k)
    return s_ * r, c_ * r


def bath(q, a0, l=0.6, w=0.28, h=0.44):
    def ring(s_, zz):
        n = 40
        return [a0 + V(l * s_ * sq(360 * j / n)[1], w * s_ * sq(360 * j / n)[0], zz * h / 0.44) for j in range(n)]
    K.looped(q, [ring(0.72, 0.0), ring(0.9, 0.12), ring(0.98, 0.3), ring(1.0, 0.4), ring(1.07, 0.405), ring(1.07, 0.44), ring(0.94, 0.44), ring(0.9, 0.3), ring(0.82, 0.16), ring(0.1, 0.13), ring(0.1, 0.0)], True)


# ===================================================================== inside the tower =====================================================================
def offices(T):
    g0 = S.at(-3.5, 0)
    # reception: the very first duck, and a porter who hasn't noticed that the day has begun
    p, d = K.thing(B, 'reception_desk', 'wood', V(-3.62, 0.42, GZ + GAP), (0.55, 0.17), 0.42, lambda q: q.box(V(-0.55, -0.15, 0), V(0.55, 0.15, 0.38), 0.01).box(V(-0.58, -0.18, 0.37), V(0.58, 0.18, 0.42), 0.01), g0, 0, 0.0, (-0.32, 0, 0.42), Z, GAP)
    d('paint', lambda q: K.letters(q, 'WELKOM', facing(V(0, -0.151, 0.2), -Y), 0.12, 0.012, 0.004))
    d('copper', lambda q: q.blob(V(0.36, -0.04, 0.435), (0.05, 0.05, 0.035), seg=12, rings=6).cyl(V(0.36, -0.04, 0.475), 0.008, 0.02, seg=6))
    q, d = K.thing(B, 'porter', 'leather', V(-3.62, 0.92, GZ + GAP), (0.17, 0.17), 0.72, lambda s: s.box(V(-0.16, -0.12, 0.2), V(0.16, 0.14, 0.26), 0.02).box(V(-0.15, 0.1, 0.24), V(0.15, 0.15, 0.6), 0.02).box(V(-0.03, -0.03, 0), V(0.03, 0.03, 0.21), 0), g0, 0, 0.0, (0, 0.05, 0.74), Z, GAP)
    human_on(q, V(-3.62, 0.92, GZ + GAP + 0.25), 0, 'navy', lean=14, nod=24, hair='hair_c', trousers='navy', arms=((-0.05, -0.14, 0.12), (0.05, -0.15, 0.14)), hat=('navy', True))
    for k, (zz, sz) in enumerate(((0.86, 0.06), (0.95, 0.08))):
        d('paint', lambda s: K.letters(s, 'Z', facing(V(0.16 + 0.08 * k, 0, zz), -Y), sz, 0.01, 0.004))
    p, d = K.thing(B, 'first_duck', 'wood_b', V(-4.13, -0.5, GZ + GAP), (0.19, 0.19), 0.86, lambda q: q.box(V(-0.19, -0.19, 0), V(0.19, 0.19, 0.36), 0.012).box(V(-0.19, -0.19, 0.82), V(0.19, 0.19, 0.86), 0.008), g0, 0, 0.0, None, Z, GAP)
    d('glass', lambda q: q.box(V(-0.175, -0.175, 0.36), V(0.175, 0.175, 0.82), 0))
    d('wood', lambda q: q.box(V(-0.09, -0.12, 0.41), V(0.09, 0.14, 0.53), 0.03).box(V(-0.06, -0.15, 0.52), V(0.06, -0.02, 0.65), 0.025).cyl(V(0.095, 0, 0.4), 0.04, 0.02, axis=X, seg=10).cyl(V(-0.095, 0, 0.4), 0.04, 0.02, axis=X, seg=10))
    d('beak', lambda q: q.box(V(-0.035, -0.2, 0.565), V(0.035, -0.14, 0.59), 0.004))
    d('black', lambda q: [q.blob(V(e * 0.03, -0.152, 0.62), (0.01, 0.006, 0.01), seg=6, rings=4) for e in (-1, 1)])
    d('duck', lambda q: q.box(V(-0.13, -0.202, 0.16), V(0.13, -0.19, 0.28), 0.003))
    d('black', lambda q: K.letters(q, 'NR. 1', facing(V(0, -0.203, 0.22), -Y), 0.07, 0.005, 0.002, curve=2), True)
    decal(deco(g0, 'c_red', Shape().cyl(V(-3.05, -0.4, GZ + 0.006), 0.3, 0.004, seg=26)))
    decal(deco(g0, 'c_cream', K.hoop(Shape(), [(0.25, 0), (0.265, 0), (0.265, 0.002), (0.25, 0.002)], V(-3.05, -0.4, GZ + 0.009), seg=26)))
    # an applicant
    q, d = K.thing(B, 'applicant', 'c_red', V(-3.05, 1.55, GZ + GAP), (0.17, 0.17), 0.74, lambda s: s.box(V(-0.15, -0.14, 0.18), V(0.15, 0.14, 0.24), 0.02).box(V(-0.15, 0.1, 0.22), V(0.15, 0.15, 0.55), 0.02), g0, -20, 0.0, (0, 0.03, 0.72), Z, GAP)
    d('steel', lambda s: [s.cyl(V(a * 0.12, b * 0.11, 0.09), 0.012, 0.18, seg=6) for a in (-1, 1) for b in (-1, 1)])
    real_duck(d, 'white', 1.05, (0, 0, 0.17), sit=True)
    d('navy', lambda s: s.prism([V(-0.02, -0.175, 0.47), V(0.02, -0.175, 0.47), V(0.03, -0.205, 0.34), V(0, -0.21, 0.31), V(-0.03, -0.205, 0.34)], -Y * 0.01))
    d('leather', lambda s: s.box(V(-0.12, -0.3, 0.0), V(0.12, -0.23, 0.17), 0.012).tube([V(-0.04, -0.265, 0.165), V(-0.03, -0.265, 0.2), V(0.03, -0.265, 0.2), V(0.04, -0.265, 0.165)], [0.008] * 4, seg=5))
    # the drawing office: the model who has stood still since this morning, and what the artist makes of it
    z = FL[1] + GAP
    p, d = K.thing(B, 'model', 'wood', V(-4.02, 0.0, z), (0.18, 0.18), 0.82, lambda q: q.cyl(V(0, 0, 0.15), 0.18, 0.3, seg=20).cyl(V(0, 0, 0.29), 0.2, 0.03, seg=20), T[0], 40, 0.0, None, Z, GAP)
    real_duck(d, 'drake', 1.0, (0, 0, 0.3), look=40)

    def artist(d, p, k):
        d('c_plum', lambda q: q.blob(V(0.03, 0.01, 0.72), (0.12, 0.11, 0.035), seg=16, rings=7))
        d('steel', lambda q: q.box(V(-0.16, -0.28, 0.42), V(-0.14, -0.17, 0.44), 0))
        bib(d)
    folk('sculptor', 'c_green', 'denim', -3.06, -0.05, -62, 0.7, 'hair_d', 'long', ((-0.14, -0.19, 0.44), (0.12, -0.18, 0.46)), wear(artist), T[0], FL[1])
    p, d = K.thing(B, 'clay_duck', 'wood_b', V(-3.46, 0.42, z), (0.17, 0.17), 0.68, lambda q: q.cyl(V(0, 0, 0.35), 0.15, 0.03, seg=18).cyl(V(0, 0, 0.18), 0.02, 0.34, seg=8).cyl(V(0, 0, 0.015), 0.11, 0.03, seg=16), T[0], 60, 0.0, None, Z, GAP)
    d('soil_c', lambda q: q.box(V(-0.11, -0.05, 0.365), V(0.11, 0.13, 0.5), 0.03).cyl(V(0, -0.02, 0.55), 0.035, 0.14, seg=9).box(V(-0.08, -0.11, 0.57), V(0.08, 0.05, 0.68), 0.025).box(V(-0.045, -0.18, 0.6), V(0.045, -0.1, 0.625), 0.005))
    p, d = K.thing(B, 'drawing_board', 'wood', V(-3.98, 1.35, z), (0.34, 0.2), 0.86, lambda q: q.box(V(-0.34, -0.012, -0.24), V(0.34, 0.012, 0.24), 0.004, Matrix.Translation(V(0, -0.02, 0.6)) @ Matrix.Rotation(math.radians(-18), 4, 'X')), T[0], 60, 0.0, (0, 0.05, 0.86), Z, GAP)
    d('steel', lambda q: [K.bar(q, V(e * 0.3, 0.12, 0.0), V(e * 0.3, 0.0, 0.62), 0.022) for e in (-1, 1)] + [K.bar(q, V(e * 0.3, -0.16, 0.0), V(e * 0.3, 0.0, 0.62), 0.022) for e in (-1, 1)] + [K.bar(q, V(-0.3, 0.06, 0.3), V(0.3, 0.06, 0.3), 0.018)])
    bf = Matrix.Translation(V(0, -0.02, 0.6)) @ Matrix.Rotation(math.radians(-18), 4, 'X') @ facing(V(0, -0.013, 0), -Y)
    d('paint', lambda q: q.box(V(-0.29, -0.2, 0), V(0.29, 0.2, 0.004), 0, bf))
    d('c_blue', lambda q: [K.torus(q, bf @ V(0.02, -0.04, 0.006), 0.11, 0.005, axis=bf.to_3x3() @ Z, seg=22, ring=4), K.torus(q, bf @ V(-0.08, 0.1, 0.006), 0.065, 0.005, axis=bf.to_3x3() @ Z, seg=18, ring=4), q.box(V(-0.21, 0.09, 0.003), V(-0.145, 0.105, 0.008), 0, bf), q.box(V(-0.27, -0.18, 0.003), V(0.27, -0.172, 0.008), 0, bf)])
    p, d = K.thing(B, 'eye_cabinet', 'c_orange', V(-3.12, 1.62, z), (0.24, 0.17), 0.8, lambda q: q.box(V(-0.24, -0.15, 0), V(0.24, 0.15, 0.8), 0.012), T[0], 0, 0.0, None, Z, GAP)
    d('c_cream', lambda q: [q.box(V(-0.21 + 0.145 * i, -0.158, 0.06 + 0.18 * j), V(-0.08 + 0.145 * i, -0.148, 0.2 + 0.18 * j), 0.003) for i in range(3) for j in range(4)])
    d('black', lambda q: [q.blob(V(-0.145 + 0.145 * i + e * 0.028, -0.16, 0.13 + 0.18 * j), (0.014 + 0.004 * ((i + j) % 3), 0.008, 0.012 + 0.006 * ((i * j) % 3)), seg=5, rings=3) for i in range(3) for j in range(4) for e in (-1, 1)])
    # the director, in a meeting
    z = FL[2] + GAP
    f = Fine()
    a0 = V(-3.62, -0.02, z)
    f.px.box(a0 + V(-0.62, -0.29, 0), a0 + V(0.62, 0.29, 0.2), 0)
    for a, b in (((-0.62, -0.29, 0.18), (0.62, -0.22, 0.44)), ((-0.62, 0.22, 0.18), (0.62, 0.29, 0.44)), ((-0.615, -0.23, 0.17), (-0.55, 0.23, 0.435)), ((0.55, -0.23, 0.17), (0.615, 0.23, 0.435))):
        f.px.box(a0 + V(*a), a0 + V(*b), 0)
    f.look(lambda q: (bath(q, a0 + V(0, 0, 0.03), 0.58, 0.28, 0.42), [q.blob(a0 + V(a * 0.4, b * 0.17, 0.03), (0.05, 0.05, 0.035), seg=8, rings=5) for a in (-1, 1) for b in (-1, 1)]))
    t = part('bath', 'enamel', f)
    anchor(T[1], a0 - Z * GAP, Z)
    scr(t, a0 + V(0.34, -0.29, 0.28), -Y, True)
    deco(t, 'water_b', Shape().box(a0 + V(-0.45, -0.2, 0.22), a0 + V(0.45, 0.2, 0.28), 0.05))
    deco(t, 'copper', Shape().tube(*K.flowing([a0 + V(-0.62, 0, 0.3), a0 + V(-0.66, 0, 0.5), a0 + V(-0.58, 0, 0.58), a0 + V(-0.5, 0, 0.54)], [0.02] * 4, 4), seg=7))
    q, d = K.thing(B, 'director', 'foam', a0 + V(0.2, 0, 0.2 + GAP), (0.17, 0.17), 0.6, lambda s: [s.blob(V(0.17 * math.cos(a), 0.17 * math.sin(a) - 0.05, 0.1), (0.075, 0.07, 0.055), seg=8, rings=6) for a in K.span(0, 5.5, 8)], t, -90, 0.0, (0, 0.03, 0.56), Z, GAP)
    H = human_on(q, a0 + V(0.22, 0, 0.22), -90, 'skin', None, 18, hair='hair_c', arms=((-0.17, -0.14, 0.2), (0.12, -0.03, 0.4)), size=1.0)
    ducky(lambda m, fn: deco(q, m, into(Shape(), fn, H)), 0.4, (0, 0.01, 0.485))
    deco(q, 'black', into(Shape(), lambda s: s.tube([V(0.09, -0.07, 0.35), V(0.115, -0.02, 0.4), V(0.09, 0.0, 0.46)], [0.022, 0.014, 0.022], seg=7), H))
    p, d = K.thing(B, 'director_desk', 'wood_b', V(-3.72, 1.58, z), (0.5, 0.19), 0.4, lambda q: q.box(V(-0.5, -0.19, 0.35), V(0.5, 0.19, 0.4), 0.01).box(V(-0.46, -0.16, 0), V(-0.2, 0.16, 0.36), 0.008).box(V(0.2, -0.16, 0), V(0.46, 0.16, 0.36), 0.008), T[1], 0, 0.0, (0, -0.08, 0.4), Z, GAP)
    d('copper', lambda q: q.box(V(-0.44, 0.08, 0.42), V(-0.14, 0.11, 0.8), 0.01))
    d('tile_d', lambda q: q.box(V(-0.41, 0.07, 0.45), V(-0.17, 0.085, 0.77), 0))
    d('duck', lambda q: q.blob(V(-0.29, 0.068, 0.53), (0.09, 0.01, 0.07), seg=12, rings=6).blob(V(-0.31, 0.066, 0.66), (0.055, 0.01, 0.055), seg=12, rings=6))
    d('beak', lambda q: q.blob(V(-0.37, 0.064, 0.655), (0.03, 0.008, 0.013), seg=8, rings=4))
    d('black', lambda q: q.blob(V(-0.32, 0.056, 0.675), (0.008, 0.004, 0.01), seg=5, rings=4).box(V(0.12, -0.02, 0.4), V(0.3, 0.12, 0.45), 0.02).tube([V(0.12, 0.05, 0.47), V(0.21, 0.05, 0.49), V(0.3, 0.05, 0.47)], [0.02, 0.014, 0.02], seg=7))

    def secretary(d, p, k):
        d('duck', lambda q: q.box(V(-0.17, -0.2, 0.18), V(-0.03, -0.16, 0.4), 0.012))
        d('white', lambda q: q.box(V(0.06, -0.22, 0.4), V(0.2, -0.205, 0.55), 0.002))
        d('black', lambda q: [K.torus(q, V(e * 0.031, -0.084, 0.635), 0.024, 0.005, axis=Y, seg=12, ring=5) for e in (-1, 1)])
    folk('secretary', 'c_pink', 'navy', -3.12, 0.72, -25, 0.7, 'hair', 'bun', ((-0.13, -0.17, 0.4), (0.13, -0.18, 0.44)), wear(secretary), T[1], FL[2])
    # the horn in the duck: somebody has to be the voice
    z = FL[3] + GAP
    p, d = K.thing(B, 'horn', 'steel', V(DX, DY - 0.32, z), (0.18, 0.18), 0.95, lambda q: q.cyl(V(0, 0, 0.02), 0.17, 0.04, seg=18).cyl(V(0, 0, 0.27), 0.025, 0.5, seg=8).cyl(V(0, 0.0, 0.52), 0.075, 0.05, seg=12), T[2], 0, 0.0, (0, 0.12, 0.62), V(0, 0.6, 0.8).normalized(), GAP)
    d('copper', lambda q: K.hoop(q, [(0.028, -0.42), (0.036, -0.42), (0.045, 0.0), (0.08, 0.16), (0.2, 0.32), (0.27, 0.36), (0.25, 0.37), (0.18, 0.33), (0.06, 0.16), (0.034, 0.0)], V(0, 0.05, 0.6), axis=V(0, -0.55, 0.83), seg=20))
    d('copper', lambda q: q.blob(V(0, 0.06, 0.58), (0.06, 0.07, 0.06), seg=10, rings=7))

    def puff(d, p, k):
        d('skin', lambda q: [q.blob(V(e * 0.055, -0.045, 0.6), (0.04, 0.04, 0.038), seg=9, rings=6) for e in (-1, 1)])
        muffs(d, p, k)
    folk('voice_of_the_duck', 'c_red', 'navy', DX, DY + 0.32, 0, 0.68, 'hair_c', 'short', ((-0.07, -0.2, 0.46), (0.07, -0.2, 0.46)), wear(puff), T[2], FL[3])
    p, d = K.thing(B, 'quack_clock', 'c_green', V(DX, DY + 0.98, z), (0.24, 0.165), 0.78, lambda q: q.box(V(-0.2, -0.12, 0), V(0.2, 0.12, 0.05), 0.01).box(V(-0.17, -0.1, 0.04), V(0.17, 0.1, 0.76), 0.02), T[2], 0, 0.0, None, Z, GAP)
    d('paint', lambda q: q.cyl(V(0, -0.105, 0.55), 0.13, 0.02, axis=Y, seg=26).box(V(-0.15, -0.11, 0.12), V(0.15, -0.098, 0.34), 0.004))
    d('black', lambda q: q.box(V(-0.008, -0.122, 0.55), V(0.008, -0.114, 0.65), 0).box(V(0, -0.122, 0.542), V(0.075, -0.114, 0.558), 0) and [K.letters(q, s_, facing(V(0, -0.111, zz), -Y), 0.05, 0.004, 0.002, curve=2) for s_, zz in (('8.00', 0.285), ('KWAK', 0.18))])
    # the window cleaner
    x = TX0 - GAP
    zc = FL[1] + 0.06
    ym = (TY + RY) / 2
    f = Fine()
    f.px.box(V(x - 0.4, ym - 0.56, zc), V(x, ym + 0.56, zc + 0.42), 0)

    def cradle(q):
        q.box(V(x - 0.4, ym - 0.56, zc), V(x, ym + 0.56, zc + 0.05), 0.008)
        for zz in (0.22, 0.39):
            q.box(V(x - 0.4, ym - 0.56, zc + zz), V(x - 0.37, ym + 0.56, zc + zz + 0.03), 0.004)
            for e in (-1, 1):
                q.box(V(x - 0.4, ym + e * 0.545 - 0.015, zc + zz), V(x, ym + e * 0.545 + 0.015, zc + zz + 0.03), 0.004)
        for e in (-1, 0, 1):
            q.box(V(x - 0.4, ym + e * 0.545 - 0.015, zc + 0.04), V(x - 0.37, ym + e * 0.545 + 0.015, zc + 0.42), 0.004)
        q.box(V(x - 0.41, ym - 0.13, zc + 0.05), V(x - 0.37, ym + 0.13, zc + 0.39), 0.006)
    f.look(cradle)
    c = part('cradle', 'steel', f)
    scr(c, V(x - 0.41, ym, zc + 0.22), -X, True)
    ro = Shape()
    for e in (-1, 1):
        ro.tube([V(x - 0.19, ym + e * 0.545, zc + 0.4), V(x - 0.19, ym + e * 0.545, 5.36)], [0.009, 0.009], seg=5)
    deco(c, 'wood', ro)

    def wash(d, p, k):
        cap('c_cream')(p, k)
        d('leather', lambda q: q.box(V(-0.2, -0.2, 0.62), V(-0.02, -0.17, 0.65), 0.004).cyl(V(-0.11, -0.16, 0.6), 0.012, 0.1, seg=6))
        d('metal', lambda q: q.cyl(V(0.2, 0.0, 0.1), 0.08, 0.14, r2=0.065, seg=14))
        d('foam', lambda q: [q.blob(V(0.2 + 0.035 * math.cos(a), 0.035 * math.sin(a), 0.175), (0.04, 0.04, 0.03), seg=7, rings=5) for a in (0, 2, 4)])
    folk('window_cleaner', 'c_blue', 'denim', x - 0.2, ym - 0.36, 90, 0.68, 'hair', 'short', ((-0.12, -0.16, 0.58), (0.16, -0.05, 0.4)), wear(wash), c, zc + 0.05)


# ===================================================================== behind the factory =====================================================================
def behind():
    x, y = -0.55, 2.92
    n = 34
    edge = lambda s_, zz: [V(1.08 * s_ * sq(360 * k / n, 2.4)[1], 0.56 * s_ * sq(360 * k / n, 2.4)[0], zz) for k in range(n)]
    p, d = stand('pond', 'water', x, y, (1.1, 0.56), 0.13, lambda q: K.loft(q, [edge(0.95, 0.0), edge(0.95, 0.09), edge(0.02, 0.095)]), at=(0.88, 0.0, 0.17))

    def rim(q, odd):
        for k in range(26):
            if k % 3 == odd:
                a = 360 * k / 26 + 4 * math.sin(k * 2.7)
                s_, c_ = sq(a, 2.4)
                q.blob(V(1.03 * c_, 0.53 * s_, 0.05), (0.12, 0.085, 0.07 + 0.02 * math.sin(k * 5)), seg=8, rings=5)
        if odd == 0:
            q.blob(V(0.9, 0.0, 0.08), (0.16, 0.16, 0.09), seg=10, rings=6)
    d('rock', lambda q: rim(q, 0))
    d('rock_b', lambda q: (rim(q, 1), rim(q, 2)))
    d('water_b', lambda q: [K.torus(q, V(a, b, 0.093), r, 0.005, seg=20, ring=4) for a, b, r in ((-0.55, 0.02, 0.25), (-0.55, 0.02, 0.33), (0.2, -0.1, 0.26))])
    d('leaf', lambda q: [q.tube([V(-0.9 + 0.06 * k, -0.38 + 0.04 * (k % 3), 0.05), V(-0.92 + 0.07 * k, -0.4 + 0.03 * (k % 2), 0.45 + 0.09 * (k % 3))], [0.012, 0.004], seg=5) for k in range(6)] + [q.cyl(V(0.55, 0.28, 0.096), 0.08, 0.008, seg=12), q.cyl(V(0.4, 0.33, 0.096), 0.06, 0.008, seg=12)])
    d('wood_b', lambda q: [q.cyl(V(-0.91 + 0.135 * k, -0.39, 0.52 + 0.05 * k), 0.022, 0.12, seg=7) for k in range(3)])
    d('c_pink', lambda q: [q.blob(V(0.55 + 0.03 * math.cos(a), 0.28 + 0.03 * math.sin(a), 0.125), (0.022, 0.022, 0.03), seg=6, rings=4) for a in (0, 1.6, 3.1, 4.7)])
    q, e = K.thing(B, 'pond_duck', 'hen', V(x - 0.55, y + 0.02, GZ + GAP + 0.13 + GAP), (0.17, 0.19), 0.36, lambda s: s.blob(V(0, 0.05, 0.08), (0.04, 0.04, 0.04), seg=6, rings=4), p, 200, 0.0, (0, 0.07, 0.21), Z, GAP)
    real_duck(e, 'hen', 1.0, (0, 0, -0.1), sit=True, look=30)
    q, e = K.thing(B, 'fed_duck', 'duck', V(x + 0.2, y - 0.1, GZ + GAP + 0.13 + GAP), (0.17, 0.17), 0.36, lambda s: s.blob(V(0, 0.03, 0.08), (0.04, 0.04, 0.04), seg=6, rings=4), p, 110, 0.0, None, Z, GAP)
    ducky(e, 0.95, (0, 0, -0.03))
    e('c_cream', lambda s: [s.box(V(-0.3 + 0.11 * k, -0.3 + 0.05 * (k % 2), -0.03), V(-0.26 + 0.11 * k, -0.26 + 0.05 * (k % 2), 0.0), 0.005) for k in range(6)])

    # she feeds the wrong one
    def bread(d, p, k):
        d('c_plum', lambda q: q.cyl(V(0, 0.01, 0.71), 0.12, 0.016, seg=18).cyl(V(0, 0.01, 0.745), 0.075, 0.07, r2=0.065, seg=16))
        d('c_cream', lambda q: q.box(V(0.08, -0.22, 0.4), V(0.18, -0.12, 0.52), 0.02).blob(V(-0.14, -0.23, 0.46), (0.03, 0.025, 0.02), seg=6, rings=4))
    folk('bread_lady', 'c_green', 'c_plum', 0.95, 2.52, 118, 0.68, 'hair_c', 'bun', ((-0.14, -0.21, 0.44), (0.13, -0.15, 0.42)), wear(bread))
    # on a day off
    p, d = stand('sun_bed', 'wood', -2.35, 2.95, (0.24, 0.48), 0.3, lambda q: [q.box(V(-0.22, -0.46 + 0.1 * k, 0.17), V(0.22, -0.38 + 0.1 * k, 0.2), 0.004) for k in range(6)] + [q.box(V(-0.22, 0, 0), V(0.22, 0.38, 0.025), 0.004, Matrix.Translation(V(0, 0.12, 0.18)) @ Matrix.Rotation(math.radians(38), 4, 'X'))] + [q.box(V(a * 0.19 - 0.015, b - 0.015, 0), V(a * 0.19 + 0.015, b + 0.015, 0.18), 0) for a in (-1, 1) for b in (-0.4, 0.12)], turn=205, at=False)
    q, d = K.thing(B, 'day_off', 'red', at_(V(-2.35, 2.95, GZ + GAP + 0.3 + GAP), 205) @ V(0, 0, 0), (0.17, 0.24), 0.34, lambda s: s.box(V(-0.19, -0.42, -0.11), V(0.19, 0.06, -0.095), 0), p, 205, 0.0, (0, 0.2, 0.33), Z, GAP)
    real_duck(d, 'drake', 1.0, fr=Matrix.Translation(V(0, 0.02, -0.02)) @ Matrix.Rotation(math.radians(-32), 4, 'X') @ Matrix.Translation(V(0, 0, -0.09)), sit=True)
    d('paint', lambda s: [s.box(V(-0.16 if e < 0 else 0.003, -0.012, 0), V(-0.003 if e < 0 else 0.16, 0, 0.2), 0, Matrix.Translation(V(0, -0.27, 0.06)) @ Matrix.Rotation(math.radians(-18 * e), 4, 'Z')) for e in (-1, 1)])
    d('black', lambda s: [K.letters(s, 'KWAKKRANT' if e < 0 else '70.000!', Matrix.Translation(V(0, -0.27, 0.06)) @ Matrix.Rotation(math.radians(-18 * e), 4, 'Z') @ facing(V(e * 0.08, -0.013, 0.15), -Y), 0.019 if e < 0 else 0.03, 0.003, 0.001, curve=1) for e in (-1, 1)], True)
    # the staff's houses: one for every ten thousand
    for i, (nm, hx) in enumerate((('40.000', 1.62), ('50.000', 2.32), ('60.000', 3.02), ('70.000', 3.72))):
        m = ('c_blue', 'c_pink', 'c_green', 'wood')[i]
        yy = 2.98
        fin = i < 3
        p, d = stand('duck_house', m, hx, yy, (0.27, 0.26), 0.66, lambda q: [q.box(V(-0.24, -0.22, 0.06), V(0.24, 0.24, 0.1), 0.004)] + [q.box(V(a, b, 0.1), V(a2, b2, 0.44 if fin else hh), 0.004) for a, b, a2, b2, hh in ((-0.24, -0.22, -0.21, 0.24, 0.44), (0.21, -0.22, 0.24, 0.24, 0.3), (-0.22, 0.21, 0.22, 0.24, 0.44), (-0.22, -0.22, -0.11, -0.19, 0.44), (0.11, -0.22, 0.22, -0.19, 0.3))] + ([q.prism([V(-0.24, yy_, 0.43), V(0.24, yy_, 0.43), V(0, yy_, 0.62)], Y * 0.03) for yy_ in (-0.22, 0.21)] + [q.box(V(-0.12, -0.22, 0.37), V(0.12, -0.19, 0.45), 0)] if fin else [q.box(V(-0.24, -0.02, 0.42), V(0.24, 0.02, 0.46), 0), q.cyl(V(0, 0, 0.53), 0.02, 0.2, seg=6)]), turn=180, mc=0.0 if i in (1, 3) else 0.0, at=(0, 0, 0.68 if fin else 0.63))
        d('wood_b', lambda q: [q.box(V(a * 0.2 - 0.025, b * 0.18 - 0.025, 0), V(a * 0.2 + 0.025, b * 0.18 + 0.025, 0.07), 0) for a in (-1, 1) for b in (-1, 1)] + [q.prism([V(-0.1, -0.22, 0.07), V(0.1, -0.22, 0.07), V(0.1, -0.36, 0.0), V(-0.1, -0.36, 0.0)], Z * 0.015)])
        if fin:
            d(('red', 'c_orange', 'c_red')[i], lambda q: [q.box(V(-0.31 if e < 0 else 0.0, -0.28, 0), V(0.0 if e < 0 else 0.31, 0.3, 0.03), 0.004, Matrix.Translation(V(0, 0, 0.645)) @ Matrix.Rotation(math.radians(38 * e), 4, 'Y')) for e in (-1, 1)] + [q.box(V(-0.06, -0.06, 0.61), V(0.06, 0.06, 0.68), 0.01)])
            real_duck(d, ('drake', 'white', 'hen')[i], 0.72, (0, -0.02, 0.1), look=(20, -25, 0)[i])
        d('paint', lambda q: q.box(V(-0.14, -0.235, 0.44 if fin else 0.12), V(0.14, -0.22, 0.52 if fin else 0.2), 0.003) if fin else q.box(V(-0.15, -0.37, 0.05), V(0.15, -0.355, 0.13), 0.003))
        d('black', lambda q: K.letters(q, nm, facing(V(0, -0.236 if fin else -0.371, 0.48 if fin else 0.09), -Y), 0.055, 0.005, 0.002, curve=2), True)

    def carpenter(d, p, k):
        cap('c_orange', False)(p, k)
        d('wood', lambda q: q.cyl(V(-0.15, -0.16, 0.5), 0.012, 0.22, axis=V(0, -1, 0.3), seg=6).box(V(0.1, -0.2, 0.0), V(0.16, -0.17, 0.62), 0))
        d('steel', lambda q: q.box(V(-0.2, -0.28, 0.51), V(-0.1, -0.24, 0.55), 0.004))
        d('leather', lambda q: K.torus(q, V(0, 0, 0.32), 0.115, 0.016, seg=16, ring=5).box(V(0.08, -0.12, 0.22), V(0.16, -0.06, 0.31), 0.01))
    folk('carpenter', 'c_red', 'denim', 4.4, 2.95, -100, 0.7, 'hair', 'short', ((-0.15, -0.16, 0.5), (0.13, -0.18, 0.42)), wear(carpenter))
    # a tree, with a nest box for rubber ones
    x, y = -4.1, 2.86
    lf, lf2, core = Shape(), Shape(), Shape()
    balls = [(V(0, 0, 1.62), (0.52, 0.5, 0.44)), (V(-0.3, 0.12, 1.4), (0.3, 0.3, 0.26)), (V(0.36, -0.08, 1.42), (0.32, 0.3, 0.28)), (V(0.05, 0.05, 1.98), (0.3, 0.3, 0.24))]
    p, d = stand('tree', 'wood_b', x, y, (0.2, 0.2), 1.15, lambda q: q.tube(*K.flowing([V(0, 0, 0), V(0.02, 0, 0.4), V(-0.03, 0.02, 0.85), V(0, 0, 1.5)], [0.14, 0.095, 0.08, 0.05], 4), seg=10).tube([V(-0.02, 0, 0.8), V(0.28, -0.05, 1.3)], [0.055, 0.03], seg=8).tube([V(-0.02, 0, 0.7), V(-0.28, 0.08, 1.25)], [0.05, 0.03], seg=8), at=False, mc=0.0)
    f = Fine()
    M = Matrix.Translation(V(x, y, GZ + GAP))
    f.px.box(M @ V(-0.42, -0.4, 1.157), M @ V(0.42, 0.4, 2.12), 0)
    K.foliage((lf, lf2), balls, 420, 0.075, random.Random(4), (0.6, 0.4), core=core)
    f.look(lambda q: into(q, lambda s: s.bm.from_mesh(_mesh(core)), M))
    t = part('tree_top', 'leaf', f)
    decal(deco(t, 'leaf', K.place(lf, M)))
    decal(deco(t, 'leaf_b', K.place(lf2, M)))
    anchor(p, V(x, y, GZ + GAP + 1.15), Z)
    scr(t, M @ V(0.05, 0.05, 2.22), Z, True)
    deco(t, 'red', into(Shape(), lambda q: [q.blob(V(0.5 * math.cos(a) * r_, 0.48 * math.sin(a) * r_, h_), (0.042, 0.042, 0.042), seg=8, rings=6) for a, r_, h_ in ((-1.2, 1.05, 1.5), (-0.4, 1.35, 1.35), (0.6, 1.05, 1.7), (1.4, 1.05, 1.45), (2.3, 1.05, 1.55), (3.6, 1.15, 1.35), (4.4, 0.98, 1.72))], M))


def _mesh(sh):
    me = bpy.data.meshes.new('tmp')
    sh.bm.to_mesh(me)
    sh.bm.free()
    return me


# ===================================================================== the shop in the cellar =====================================================================
def misfit(d, kind, at, k=1.0, turn=0.0):
    """What the FOUTJES shop sells: ducks that went wrong, each in its own way."""
    M = at_(at, turn, k)
    I = lambda fn: (lambda q: into(q, fn, M))
    eyes = lambda pts: d('black', I(lambda s: [s.blob(V(*e), (0.017, 0.012, 0.021), seg=6, rings=4) for e in pts]))
    if kind == 'square':
        d('duck', I(lambda s: s.box(V(-0.13, -0.12, 0), V(0.13, 0.17, 0.19), 0.02).box(V(-0.09, -0.17, 0.18), V(0.09, 0.02, 0.36), 0.02).box(V(-0.05, 0.15, 0.12), V(0.05, 0.21, 0.24), 0.01)))
        d('beak', I(lambda s: s.box(V(-0.05, -0.24, 0.23), V(0.05, -0.16, 0.26), 0.005)))
        eyes(((-0.045, -0.172, 0.3), (0.045, -0.172, 0.3)))
    elif kind == 'two':
        d('duck', I(lambda s: s.blob(V(0, 0.03, 0.105), (0.17, 0.17, 0.11), seg=14, rings=9)))
        for e in (-1, 1):
            d('duck', I(lambda s: s.blob(V(e * 0.11, -0.05, 0.3), (0.09, 0.094, 0.09), seg=12, rings=8).blob(V(e * 0.08, -0.03, 0.2), (0.06, 0.06, 0.06), seg=8, rings=5)))
            d('beak', I(lambda s: s.blob(V(e * 0.15, -0.14, 0.29), (0.045, 0.05, 0.02), seg=8, rings=5)))
            eyes(((e * 0.08, -0.133, 0.335), (e * 0.17, -0.115, 0.335)))
    elif kind == 'long':
        d('duck', I(lambda s: s.blob(V(0, 0.03, 0.105), (0.14, 0.18, 0.11), seg=14, rings=9).tube(*K.flowing([V(0, -0.05, 0.15), V(0, -0.1, 0.3), V(0, -0.03, 0.42), V(0, -0.06, 0.55)], [0.06, 0.045, 0.045, 0.05], 3), seg=9).blob(V(0, -0.07, 0.6), (0.08, 0.085, 0.08), seg=12, rings=8)))
        d('beak', I(lambda s: s.blob(V(0, -0.16, 0.59), (0.045, 0.05, 0.02), seg=8, rings=5)))
        eyes(((-0.04, -0.138, 0.63), (0.04, -0.138, 0.63)))
    elif kind == 'flamingo':
        d('c_pink', I(lambda s: s.blob(V(0, 0.03, 0.32), (0.12, 0.16, 0.095), seg=14, rings=9).tube(*K.flowing([V(0, -0.07, 0.34), V(0, -0.17, 0.42), V(0, -0.1, 0.52), V(0, -0.13, 0.6)], [0.045, 0.032, 0.03, 0.035], 3), seg=8).blob(V(0, -0.15, 0.62), (0.055, 0.06, 0.05), seg=10, rings=6)))
        d('c_red', I(lambda s: [s.cyl(V(-0.02, 0.0, 0.13), 0.013, 0.26, seg=6), s.tube([V(0.03, 0.02, 0.26), V(0.04, 0.1, 0.16), V(0.02, -0.0, 0.18)], [0.013] * 3, seg=5), s.cyl(V(0, 0, 0.012), 0.09, 0.024, seg=14)]))
        d('black', I(lambda s: s.blob(V(0, -0.22, 0.6), (0.022, 0.045, 0.02), seg=7, rings=5)))
        eyes(((-0.045, -0.18, 0.635), (0.045, -0.18, 0.635)))
    else:
        ducky(d, k, at, turn)
        if kind == 'tash':
            d('hair', I(lambda s: [s.tube([V(0, -0.215, 0.262), V(e * 0.05, -0.215, 0.255), V(e * 0.1, -0.19, 0.29)], [0.016, 0.018, 0.005], seg=6) for e in (-1, 1)]))
        if kind == 'hat':
            d('black', I(lambda s: s.cyl(V(0, -0.07, 0.4), 0.11, 0.014, seg=16).cyl(V(0, -0.07, 0.46), 0.07, 0.12, seg=16)))
        if kind == 'horns':
            d('red', I(lambda s: [s.cyl(V(e * 0.06, -0.06, 0.41), 0.022, 0.09, axis=V(e * 0.4, 0, 1), r2=0.002, seg=7) for e in (-1, 1)]))


def cellar():
    F = 'foundation'
    z = BZ + GAP
    zt = AZ0 - GAP
    # what holds up the yard
    for x, y in ((-4.6, -3.4), (-2.25, -3.4)):
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.17, z), V(x + 0.17, y + 0.17, zt), 0)
        f.look(lambda s: s.lathe([(0.17, z), (0.17, z + 0.07), (0.11, z + 0.1), (0.1, zt - 0.14), (0.16, zt - 0.08), (0.17, zt)], V(x, y, 0), seg=20))
        p = part('cellar_column', 'frame', f)
        deco(p, 'tile_d', Shape().cyl(V(x, y, z + 0.27), 0.113, 0.3, seg=20))
        anchor(S.at(x, y, F), V(x, y, BZ), Z)
        anchor(p, V(x, y, zt), Z)
    f = Fine()
    f.box(V(CX - 0.24, -3.3, z), V(CX + 0.1, CY - 0.012, zt), 0, step=0.4)
    p = part('cellar_wall', 'plaster', f)
    for y, mc in ((-2.8, 0), (-1.2, 0.3)):
        anchor(p, V(CX - 0.07, y, zt), Z, mc)
    anchor(S.at(CX - 0.07, -2.0, F), V(CX - 0.07, -2.0, BZ), Z)
    w = Shape()
    sb(w, CX - 0.248, CX - 0.238, -3.3, CY - 0.02, z, z + 0.4)
    decal(deco(p, 'tile', w))
    R.masonry(B, p, V(CX + 0.1, -3.3, z), Y, 2.6, X, z + 0.01, zt - 0.01, 0.24, 0.095, ('brick', 'brick_b'), 'brick_j', 1.0)
    text(p, 'red', 'TWEEDE KEUS, EERSTE LIEFDE', V(CX - 0.24, -1.95, z + 0.62), -X, 0.1, 0.012, 0.003, curve=1)
    # shelves full of them
    for i, (x, ks) in enumerate(((-4.02, ('tash', 'square', 'hat', 'horns', 'two', 'square')), (-2.72, ('two', 'horns', 'tash', 'square', 'hat', 'tash')))):
        p, d = stand('shelf', 'wood', x, -0.86, (0.55, 0.165), 0.72, lambda q: [q.box(V(-0.55, -0.15, h_), V(0.55, 0.15, h_ + 0.025), 0) for h_ in (0.04, 0.34, 0.695)] + [q.box(V(a - 0.012, -0.15, 0), V(a + 0.012, 0.15, 0.72), 0) for a in (-0.54, 0.0, 0.54)], S.at(x, -0.86, F), BZ, mc=0.0)
        for j, kd in enumerate(ks):
            u = (-0.4, -0.15, 0.14, 0.4)[j % 4] if j < 4 else (-0.28, 0.28)[j - 4]
            misfit(d, kd, (u, -0.02, 0.065 if j < 4 else 0.365), 0.62 if j >= 4 else 0.56, (15, -20, 0, 25, -10, 8)[j])
        d('red', lambda q: [q.box(V(u - 0.05, -0.16, h_), V(u + 0.05, -0.148, h_ + 0.045), 0) for u in (-0.27, 0.27) for h_ in (0.02, 0.32)])
    p, d = stand('till', 'c_orange', -1.0, -1.72, (0.36, 0.18), 0.52, lambda q: q.box(V(-0.36, -0.17, 0), V(0.36, 0.17, 0.33), 0.012), S.at(-1, -1.7, F), BZ, at=(-0.14, 0, 0.52))
    d('wood', lambda q: q.box(V(-0.38, -0.19, 0.32), V(0.38, 0.19, 0.36), 0.008))
    d('red', lambda q: q.box(V(-0.26, -0.1, 0.36), V(-0.02, 0.12, 0.44), 0.012).box(V(-0.24, 0.0, 0.43), V(-0.04, 0.12, 0.52), 0.012))
    d('paint', lambda q: [q.cyl(V(-0.21 + 0.046 * a, -0.09 + 0.045 * b, 0.445), 0.014, 0.012, seg=7) for a in range(4) for b in range(2)] and K.letters(q, 'KASSA', facing(V(0, -0.171, 0.17), -Y), 0.12, 0.012, 0.004))
    misfit(d, 'horns', (0.2, 0, 0.36), 0.5, 20)

    folk('shopkeeper', 'c_plum', 'navy', -1.0, -1.2, 0, 0.68, 'hair_c', 'short', ((-0.15, -0.15, 0.46), (0.17, -0.06, 0.4)), wear(badge, lambda d, p, k: d('hair_c', lambda q: [q.tube([V(0, -0.095, 0.59), V(e * 0.05, -0.09, 0.585)], [0.014, 0.006], seg=5) for e in (-1, 1)])), S.at(-1, -1.2, F), BZ)

    def hug(d, p, k):
        misfit(d, 'square', (0, -0.24, 0.3), 0.72, 8)
        d('red', lambda q: K.heart(q, facing(V(-0.17, -0.05, 0.72), -Y), 0.05, 0.02))
    folk('in_love', 'c_red', 'denim', -1.85, -2.35, 25, 0.68, 'hair_b', 'long', ((-0.13, -0.22, 0.42), (0.13, -0.22, 0.42)), wear(hug), S.at(-1.8, -2.3, F), BZ)
    # the fitting room
    p, d = stand('fitting_room', 'wood_b', -4.35, -2.0, (0.25, 0.25), 0.74, lambda q: q.box(V(-0.25, 0.22, 0), V(0.25, 0.25, 0.72), 0).box(V(-0.25, -0.25, 0), V(-0.22, 0.25, 0.72), 0).box(V(0.22, -0.25, 0), V(0.25, 0.25, 0.72), 0).box(V(-0.26, -0.26, 0.6), V(0.26, 0.26, 0.74), 0.008), S.at(-4.35, -2, F), BZ, turn=50)
    d('c_red', lambda q: K.sheet(q, [[V(-0.21 + 0.42 * a / 20, -0.225 + 0.018 * math.sin(a * 1.9), h_) for h_ in (0.16, 0.38, 0.6)] for a in range(21)], 0.01))
    d('paint', lambda q: K.letters(q, 'PASHOKJE', facing(V(0, -0.261, 0.67), -Y), 0.066, 0.01, 0.002, curve=2))
    d('beak', lambda q: [q.cyl(V(e * 0.06, -0.05, 0.12), 0.012, 0.24, seg=6) for e in (-1, 1)] + [q.blob(V(e * 0.06, -0.09, 0.015), (0.045, 0.07, 0.014), seg=8, rings=4) for e in (-1, 1)])
    # the window of the shop: the best of the worst
    p, d = stand('show_table', 'wood', -3.45, -2.95, (0.55, 0.24), 0.34, lambda q: q.box(V(-0.55, -0.24, 0.29), V(0.55, 0.24, 0.34), 0.01).box(V(-0.5, -0.2, 0), V(0.5, 0.2, 0.3), 0.008), S.at(-3.4, -2.9, F), BZ, at=(0.45, -0.24, 0.19), n=-Y)
    d('wood_b', lambda q: q.box(V(0.36, -0.24, 0.1), V(0.54, -0.19, 0.28), 0.01))
    d('c_red', lambda q: [q.box(V(e * 0.2 - 0.27, -0.206, 0.09), V(e * 0.2 + 0.09, -0.198, 0.23), 0) for e in (-1, 1)])
    d('paint', lambda q: [K.letters(q, t_, facing(V(e * 0.2 - 0.09, -0.207, 0.16), -Y), 0.075, 0.006, 0.002, curve=2) for e, t_ in ((-1, 'FOUTJE'), (1, '-50%'))], True)
    for u, kd, h_, m in ((-0.32, 'two', 0.34, 'duck'), (0.3, 'long', 0.4, 'duck')):
        q, e = K.thing(B, 'misfit', m, V(-3.45 + u, -2.95, z + 0.34 + GAP), (0.17, 0.17), h_, lambda s: s.blob(V(0, 0.03, 0.08), (0.04, 0.04, 0.04), seg=6, rings=4), p, (12, -10)[u > 0], 0.0, (0, 0.02, h_) if kd == 'two' else (0, -0.05, 0.4), Z, GAP)
        misfit(e, kd, (0, 0, 0), 0.85 if kd == 'two' else 0.59)
    p, d = stand('flamingo', 'c_pink', -2.62, -2.15, (0.17, 0.17), 0.66, lambda s: s.blob(V(0, 0.03, 0.32), (0.04, 0.04, 0.04), seg=6, rings=4), S.at(-2.6, -2.1, F), BZ, turn=-30, at=(0, 0.05, 0.42))
    misfit(d, 'flamingo', (0, 0, 0), 1.0)
    d('paint', lambda q: q.box(V(-0.12, -0.17, 0.02), V(0.12, -0.155, 0.12), 0.003))
    d('red', lambda q: K.letters(q, 'BIJNA', facing(V(0, -0.171, 0.07), -Y), 0.055, 0.005, 0.002, curve=2), True)
    p, d = stand('bargain_basket', 'straw', -0.62, -2.88, (0.24, 0.22), 0.44, lambda q: K.loft(q, [[V(0.23 * k_ * sq(18 * j)[1], 0.21 * k_ * sq(18 * j)[0], h_) for j in range(20)] for k_, h_ in ((0.75, 0.0), (0.95, 0.12), (1.03, 0.22), (0.9, 0.22), (0.8, 0.15))]), S.at(-0.6, -2.8, F), BZ, at=(0, 0, 0.44))
    for a, kd, h_ in ((0, 'plain', 0.1), (120, 'square', 0.12), (240, 'tash', 0.1)):
        misfit(d, kd, (0.1 * math.cos(math.radians(a)), 0.09 * math.sin(math.radians(a)), h_), 0.5, a)
    misfit(d, 'hat', (0, 0, 0.18), 0.5, 10)
    d('paint', lambda q: q.box(V(-0.13, -0.245, 0.06), V(0.13, -0.23, 0.16), 0.003))
    d('red', lambda q: K.letters(q, '3 HALEN', facing(V(0, -0.246, 0.11), -Y), 0.044, 0.005, 0.002, curve=2), True)


# ===================================================================== the drain =====================================================================
def drain():
    F = 'foundation'
    z0, z1 = BZ + GAP, 0.63
    XM = 2.55
    W = {}
    for i, (a, b) in enumerate(((CX + 0.11, XM - G), (XM + G, X1 - 0.02))):
        w = W[i] = part('water', 'water', bx(a, b, -YY + 0.02, CY - 0.012, z0, z1, step=0.3), bev=0.012, seg=1)
        for x, y in ((a + 0.55, -2.9), (b - 0.55, -1.2)):
            anchor(S.at(x, y, F), V(x, y, BZ), Z, 0 if y < -2 else 0.3)
        rp = Shape()
        rr = random.Random(i)
        for _ in range(16):
            x, y, r = rr.uniform(a + 0.2, b - 0.2), rr.uniform(-YY + 0.2, CY - 0.2), rr.uniform(0.08, 0.2)
            K.sheet(rp, [[V(x - r + 2 * r * k / 6, y + 0.02 * math.sin(k * 1.4) + e * 0.007 * math.sin(math.pi * (k + 0.2) / 6.4), z1 + 0.002) for e in (-1, 1)] for k in range(7)], 0.001)
        decal(deco(w, 'water_b', rp))
    at = lambda x: W[0] if x < XM else W[1]
    # the lanes
    for y in (-2.62, -1.72):
        for i, (a, b) in enumerate(((CX + 0.35, XM - 0.03), (XM + 0.03, 4.0))):
            r_, w_ = Shape(), Shape()
            n = round((b - a) / 0.13)
            for k in range(n):
                (r_ if k % 2 else w_).cyl(V(a + (k + 0.5) * (b - a) / n, y, z1 + 0.012), 0.022, 0.1, axis=X, seg=7)
            deco(W[i], 'red', r_)
            deco(W[i], 'paint', w_)
    zt = AZ0 - GAP
    for x, y in ((2.86, -3.36), (4.58, -3.36)):
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.17, z1 + GAP), V(x + 0.17, y + 0.17, zt), 0)
        f.look(lambda s: s.box(V(x - 0.17, y - 0.17, z1 + GAP), V(x + 0.17, y + 0.17, z1 + 0.08), 0.01).box(V(x - 0.13, y - 0.13, z1 + 0.07), V(x + 0.13, y + 0.13, zt - 0.06), 0.01).box(V(x - 0.17, y - 0.17, zt - 0.07), V(x + 0.17, y + 0.17, zt), 0.01))
        p = part('drain_pillar', 'brick', f)
        j = Shape()
        for k in range(1, 5):
            zz = z1 + 0.08 + k * 0.11
            sb(j, x - 0.132, x + 0.132, y - 0.132, y + 0.132, zz - 0.004, zz + 0.004)
        deco(p, 'brick_j', j)
        anchor(at(x), V(x, y, z1), Z)
        anchor(p, V(x, y, zt), Z)

    def frog(name, x, y, turn, base=0.0, k=0.82, **kw):
        return R.pet(B, name, 'frog', V(x, y, z1 + GAP), turn, k, at(x), base=base, **kw)
    # the jury
    p, d = frog('frog_judge', 0.82, -3.1, 22, 0.0, 0.86, arms=((-0.15, -0.1, 0.26), (0.16, -0.1, 0.5)))
    d('paint', lambda q: q.box(V(0.05, -0.16, 0.5), V(0.27, -0.145, 0.7), 0.004).cyl(V(0.16, -0.13, 0.46), 0.01, 0.12, seg=5))
    d('black', lambda q: K.letters(q, '9', facing(V(0.16, -0.161, 0.6), -Y), 0.15, 0.006, 0.006), True)
    d('leaf_b', lambda q: q.cyl(V(0, 0, 0.006), 0.21, 0.02, seg=20))
    d('black', lambda q: q.blob(V(0, -0.09, 0.345), (0.012, 0.012, 0.014), seg=6, rings=4).blob(V(-0.035, -0.088, 0.345), (0.03, 0.01, 0.022), seg=7, rings=4).blob(V(0.035, -0.088, 0.345), (0.03, 0.01, 0.022), seg=7, rings=4))
    p, d = frog('frog_with_stopwatch', 0.85, -1.2, 40, 0.0, 0.82, arms=((-0.13, -0.17, 0.32), (0.15, -0.1, 0.24)))
    d('leaf_b', lambda q: q.cyl(V(0, 0, 0.006), 0.21, 0.02, seg=20))
    d('metal', lambda q: q.cyl(V(-0.13, -0.22, 0.34), 0.05, 0.02, axis=Y, seg=16).cyl(V(-0.13, -0.22, 0.4), 0.012, 0.025, seg=6))
    d('paint', lambda q: q.cyl(V(-0.13, -0.231, 0.34), 0.04, 0.006, axis=Y, seg=16))
    d('red', lambda q: q.blob(V(0, -0.02, 0.58), (0.09, 0.08, 0.025), seg=12, rings=5))

    # what they test: does it float, does it carry a frog, does it win
    def duck_test(name, x, y, turn, k=1.0, rider=None, mc=0.0):
        q, d = K.thing(B, name, 'duck', V(x, y, z1 + GAP), (0.19, 0.2), 0.41 * k, lambda s: s.blob(V(0, 0.03, 0.08), (0.04, 0.04, 0.04), seg=6, rings=4), at(x), turn, mc, None if not rider else (0, 0.1, 0.52), Z, GAP)
        ducky(d, k, (0, 0, -0.02))
        d('water_b', lambda s: K.torus(s, V(0, 0.03, 0.004), 0.19 * k, 0.008, seg=20, ring=4))
        if rider:
            rider(d)
        return q, d
    duck_test('test_duck', 2.0, -2.2, -90)

    def lounging(d):
        M = Matrix.Translation(V(0, 0.09, 0.21)) @ Matrix.Rotation(math.radians(-58), 4, 'X') @ Matrix.Scale(0.62, 4) @ Matrix.Translation(V(0, 0, -0.1))
        body, bits, _ = R.critter('frog', arms=((-0.14, -0.02, 0.42), (0.17, -0.12, 0.32)), eyes='shades')
        dd = lambda m2, fn, paint_=False: d(m2, lambda q: into(q, fn, M), paint_)
        dd('frog', body)
        bits(dd)
        d('c_orange', lambda q: q.cyl(V(0.13, 0.02, 0.4), 0.03, 0.07, r2=0.04, seg=9))
    duck_test('lounging_frog', 1.75, -3.05, -62, 1.0, lounging)
    q, d = duck_test('test_duck', 3.05, -2.18, -90, 1.0)
    d('red', lambda s: K.torus(s, V(0, -0.045, 0.22), 0.09, 0.016, seg=16, ring=5))
    # this one sinks
    q, d = K.thing(B, 'sinking_duck', 'red', V(3.72, -2.98, z1 + GAP), (0.2, 0.18), 0.46, lambda s: K.torus(s, V(0, 0.0, 0.03), 0.17, 0.042, seg=22, ring=8), at(3.7), 12, 0.0, (0, 0.0, 0.24), Z, GAP)
    d('duck', lambda s: s.blob(V(0, 0.0, 0.08), (0.14, 0.16, 0.12), seg=14, rings=9, shape=lambda v: V(v.x, v.y, v.z)).blob(V(0, 0.15, 0.06), (0.05, 0.06, 0.05), seg=8, rings=5).cyl(V(0, 0, 0.22), 0.05, 0.04, seg=12))
    d('paint', lambda s: [K.torus(s, V(0, 0, 0.03), 0.17, 0.044, seg=6, ring=8, a0=a, a1=a + 28) for a in (0, 90, 180, 270)] + [s.box(V(-0.17, 0.19, 0.3), V(0.17, 0.205, 0.44), 0.004)])
    d('wood', lambda s: s.cyl(V(0, 0.215, 0.2), 0.012, 0.4, seg=6))
    d('red', lambda s: K.letters(s, 'ZINKT', facing(V(0, 0.189, 0.37), -Y), 0.085, 0.006, 0.003, curve=2), True)
    # and off the high board
    q, d = K.thing(B, 'diving_board', 'rock', V(4.1, -2.12, z1 + GAP), (0.2, 0.2), 0.15, lambda s: s.box(V(-0.2, -0.2, 0), V(0.2, 0.2, 0.12), 0.02), at(4.1), -90, 0.0, False, Z, GAP)
    d('c_blue', lambda s: s.box(V(-0.09, -0.5, 0.12), V(0.09, 0.18, 0.15), 0.006))
    p, d = R.pet(B, 'frog_diver', 'frog', V(4.1, -2.12, z1 + GAP + 0.15 + GAP), -90, 0.66, q, arms=((-0.12, -0.1, 0.4), (0.12, -0.1, 0.4)))
    d('c_red', lambda s: s.blob(V(0, 0.0, 0.14), (0.125, 0.11, 0.07), seg=14, rings=6))
    d('c_cream', lambda s: s.blob(V(0, 0.005, 0.5), (0.112, 0.1, 0.075), seg=14, rings=7))


# ===================================================================== the burrows =====================================================================
def burrows():
    zf = 0.6 + GAP
    y = YY - 0.24
    # an expert has been called in: these ducks come out of eggs
    p, g, d = R.in_den(B, SOIL['l'], 'mole_expert', 'mole', V(-3.72, y, zf), turn=180, k=0.86, look_=-28, arms=((-0.17, -0.18, 0.3), (0.13, -0.12, 0.3)))
    d('coat', lambda q: q.blob(V(0, 0.012, 0.2), (0.148, 0.142, 0.16), seg=14, rings=8))
    d('red', lambda q: q.box(V(-0.018, -0.142, 0.2), V(0.018, -0.115, 0.34), 0.004))
    d('metal', lambda q: K.torus(q, V(-0.19, -0.2, 0.41), 0.06, 0.011, axis=V(0.5, 1, 0), seg=18, ring=6))
    d('glass', lambda q: q.cyl(V(-0.19, -0.2, 0.41), 0.055, 0.01, axis=V(0.5, 1, 0), seg=16))
    d('wood', lambda q: q.cyl(V(-0.18, -0.19, 0.31), 0.013, 0.1, seg=6))
    p, g, d = K.den(B, SOIL['l'], 'egg_nest', 'straw', V(-2.72, y, zf), 0.32, 0.18, lambda q: K.torus(q, V(0, -0.0, 0.07), 0.2, 0.085, seg=22, ring=8, wobble=lambda a: 0.015 * math.sin(6 * a)).cyl(V(0, 0, 0.04), 0.2, 0.08, seg=18).blob(V(0, -0.15, 0.17), (0.06, 0.07, 0.05), seg=8, rings=5), 180, 0.44)
    d('white', lambda q: [q.blob(V(a, b, 0.17), (0.07, 0.07, 0.092), seg=12, rings=8) for a, b in ((-0.12, 0.06), (0.13, 0.08))])
    d('white', lambda q: K.hoop(q, [(0.0751, -0.005), (0.075, 0.03), (0.07, 0.03), (0.06, -0.04), (0.066, -0.04)], V(0, -0.02, 0.16), seg=14))
    ducky(d, 0.55, (0, -0.02, 0.15), 0)
    d('white', lambda q: q.blob(V(0, -0.055, 0.375), (0.045, 0.045, 0.025), seg=9, rings=5))
    p, g, d = K.den(B, SOIL['l'], 'mother_duck', 'hen', V(-1.62, y, zf), 0.22, 0.19, lambda q: q.blob(V(0, 0.05, 0.2), (0.05, 0.05, 0.05), seg=6, rings=4), 180, 0.54)
    real_duck(d, 'hen', 1.0, look=25)
    d('c_red', lambda q: K.torus(q, V(0, -0.125, 0.33), 0.058, 0.02, axis=V(0, -0.2, 1), seg=14, ring=6))
    d('c_blue', lambda q: q.blob(V(0.2, -0.1, 0.05), (0.055, 0.055, 0.05), seg=10, rings=7))
    d('duck', lambda q: q.blob(V(0.2, -0.1, 0.05), (0.03, 0.03, 0.03), seg=8, rings=5))
    # the mice have a duck of their own
    x = X1 - 0.24
    p, g, d = K.den(B, SOIL['r'], 'sardine_bath', 'metal', V(x, 1.02, zf), 0.36, 0.17, lambda q: K.looped(q, [[V(0.33 * k_ * sq(15 * j, 4)[1], 0.2 * k_ * sq(15 * j, 4)[0] - 0.05, h_) for j in range(24)] for k_, h_ in ((0.9, 0.0), (0.98, 0.03), (0.98, 0.2), (1.02, 0.21), (0.98, 0.225), (0.92, 0.21), (0.92, 0.05), (0.3, 0.04), (0.3, 0.0))], True).box(V(-0.06, -0.262, 0.1), V(0.06, -0.24, 0.23), 0.01), 90, 0.5)
    d('water_b', lambda q: q.box(V(-0.26, -0.19, 0.08), V(0.26, 0.09, 0.18), 0.03))
    d('foam', lambda q: [q.blob(V(-0.22 + 0.075 * k, -0.16 + 0.05 * (k % 3), 0.175), (0.05, 0.045, 0.035), seg=8, rings=5) for k in range(7)])
    d('red', lambda q: K.letters(q, 'SARDINES', facing(V(-0.165, -0.249, 0.1), -Y), 0.034, 0.006, 0.001, curve=1), True)
    body, bits, _ = R.critter('mouse', arms=((-0.16, -0.06, 0.4), (0.16, -0.06, 0.4)), eyes='shut')
    M = Matrix.Translation(V(-0.14, 0.02, 0.0)) @ Matrix.Scale(0.68, 4)
    dd = lambda m2, fn, paint_=False: d(m2, lambda q: into(q, fn, M), paint_)
    dd('mouse', body)
    bits(dd)
    ducky(d, 0.36, (0.14, -0.05, 0.16), 20)
    d('c_red', lambda q: q.blob(V(-0.14, 0.02, 0.385), (0.05, 0.05, 0.03), seg=9, rings=5))
    p, g, d = R.in_den(B, SOIL['r'], 'mouse_with_towel', 'mouse', V(x, 2.02, zf), turn=90, k=0.8, look_=30, arms=((-0.15, -0.17, 0.32), (0.15, -0.17, 0.32)))
    d('c_blue', lambda q: K.sheet(q, [[V(-0.16 + 0.32 * a / 8, -0.2 + 0.008 * math.sin(a * 2), h_) for h_ in (0.05, 0.2, 0.33)] for a in range(9)], 0.012))
    d('paint', lambda q: [q.box(V(-0.16, -0.218, h_), V(0.16, -0.205, h_ + 0.02), 0) for h_ in (0.09, 0.13)])



if __name__ == '__main__':
    foundation()
    soils()
    ground()
    hall()
    T = tower()
    giant_duck(T[2])
    chimneys(boiler_house())
    yard_belt()
    yard()
    forklift()
    truck()
    inside()
    boiler_inside()
    tub_racer()
    offices(T)
    behind()
    cellar()
    drain()
    burrows()
    if os.environ.get('PARTS'):
        print([o.name for o in bpy.context.scene.objects if o.parent is None])
    if os.environ.get('TRIS'):
        n = {}
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and not o.name.endswith('_proxy'):
                h = o
                while h.parent:
                    h = h.parent
                n.setdefault(h.name, []).append((sum(len(f.vertices) - 2 for f in o.data.polygons), o.name))
        for k, v in sorted(n.items(), key=lambda e: -sum(x[0] for x in e[1]))[:int(os.environ['TRIS'])]:
            print(k, sum(x[0] for x in v), [(a, b.split('-')[-1]) for a, b in sorted(v, reverse=True)[:4]])
        q = {}
        for v in n.values():
            for a, b in v:
                c = b.rstrip('0123456789').split('-')[-1] if '-' in b else 'BODY'
                q[c] = q.get(c, 0) + a
        print(sorted(((a, b) for b, a in q.items()), reverse=True)[:30], sum(q.values()))
    B.join()
    print('faces nobody sees:', K.cull_hidden() if os.environ.get('NOBAKE') is None else '-')
    if os.environ.get('NOBAKE') is None:
        K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.96, decal_ao=0.25, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'wood': ((9, 9, 1.5), 0.12)})
        print('meshes saved:', K.mix_colours(ROOT, 'duckfactory'))
    B.save(ROOT, 'duckfactory')
