"""The treehouse for Unscrew: GEEN KINDEREN (no children). The parents have locked themselves in the treehouse, and the children are calling
them down to dinner. It's sprouts.

Nothing is static: garden, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/treehouse.blend and exports games/unscrew/real/treehouse.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/treehouse.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the crown first, then the roofs, the walls and who is behind them, the platforms, the trunk in panels round the squirrels'
flat, the garden, and at the very bottom the key.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: people > platform > trunk > garden > soil > foundation;
  * the panels of the trunk come off outwards, once the platform that rests on them is gone;
  * nothing in the garden points at the trunk.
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
from unscrew_kit import Shape, Fine, bx, sb, decal, facing, at_, into  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(11)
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
    'bark': ('#8d6244', 0.95), 'bark_b': ('#74503a', 0.95), 'core': ('#d9b27c', 0.85), 'leaf': ('#6fa84a', 0.9), 'leaf_b': ('#8dbd52', 0.9), 'leaf_c': ('#558f45', 0.9), 'grass': ('#82b056', 0.95), 'grass_b': ('#6b9a46', 0.95),
    'hut': ('#d9604a', 0.75), 'hut_b': ('#c4523e', 0.75), 'hut2': ('#3f8fa3', 0.75), 'hut2_b': ('#357c8e', 0.75), 'roof': ('#4b5f86', 0.8), 'roof_b': ('#3d4f72', 0.8), 'roof2': ('#e6a63a', 0.8), 'roof2_b': ('#d19430', 0.8), 'trim': ('#fbf5e6', 0.6),
    'deck': ('#c49460', 0.85), 'deck_b': ('#a87a4b', 0.85), 'plank': ('#e0c090', 0.85), 'sign': ('#f8f0dc', 0.7), 'slide': ('#f0b43c', 0.35), 'slide_b': ('#e2694a', 0.4), 'awning': ('#e2694a', 0.75), 'cloth': ('#fbf6ea', 0.85), 'cloth_b': ('#e06a5a', 0.85),
    'wood': ('#c0925c', 0.85), 'wood_b': ('#8f6540', 0.85), 'rope': ('#d9c08c', 0.95), 'straw': ('#e3c26c', 0.95), 'paint': ('#fbf6ea', 0.65), 'white': ('#fdfbf5', 0.7), 'black': ('#23262d', 0.6), 'rubber': ('#3a3f49', 0.9), 'metal': ('#b4bac1', 0.35, 0.5), 'steel': ('#77808b', 0.45, 0.4), 'copper': ('#c97f48', 0.35, 0.6), 'glass': ('#cdeef0', 0.06, 0.1, 0, 0.26), 'card': ('#cfa472', 0.9),
    'path': ('#cbbb9c', 0.95), 'path_b': ('#b3a281', 0.95), 'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95), 'rock': ('#9a948a', 0.95), 'rock_b': ('#7f7a72', 0.95), 'root': ('#a97e58', 0.95), 'concrete': ('#b9b2a4', 0.9), 'concrete_b': ('#9d9588', 0.9),
    'red': ('#d8443a', 0.5), 'yellow': ('#f5b935', 0.5), 'scooter': ('#3fa39a', 0.35, 0.1), 'c_red': ('#cf4a3f', 0.75), 'c_green': ('#3f9364', 0.75), 'c_plum': ('#8a4a86', 0.75), 'c_pink': ('#f08ca5', 0.7), 'c_blue': ('#3f78c0', 0.7), 'c_cream': ('#ecdfc2', 0.75), 'c_orange': ('#ec8336', 0.75), 'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'grey': ('#8e939c', 0.85), 'news': ('#ece8dc', 0.9),
    'skin': ('#e3ab84', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c3c0ba', 0.85), 'hair_d': ('#b5532f', 0.85), 'leather': ('#9a6238', 0.65),
    'duck': ('#ffcf33', 0.38), 'beak': ('#f2812b', 0.45), 'squirrel': ('#c9662f', 0.9), 'squirrel_b': ('#a84f22', 0.9), 'pale': ('#f6e8cf', 0.85), 'dog': ('#c98f52', 0.9), 'cat': ('#8e8a94', 0.9), 'rabbit': ('#b9a48e', 0.9), 'mole': ('#4b4650', 0.9), 'mouse': ('#a19ea8', 0.9), 'pink': ('#f2a29a', 0.7), 'mask': ('#3a3d44', 0.9), 'nut': ('#a8692f', 0.6), 'nut_b': ('#7a4a22', 0.8), 'sprout': ('#7fb23c', 0.6), 'gold': ('#ffce4a', 0.25, 0.6),
    'lamp': ('#ffe9a8', 0.4, 0.0, 1.8), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'screen': ('#6fd0ff', 0.4, 0.0, 1.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: along the front; y: from the dinner table (front) through the tree to the sprouts (back); z: up.
X0, X1, YY = -4.7, 4.7, 3.5
BZ0, BZ = 0.2, 0.45                                      # the foundation
AZ0, GZ = 1.55, 1.8                                      # the garden: its underside, and what everything stands on
TX, TY = -0.35, 0.75                                     # the middle of the tree
FZ = 3.0                                                 # the squirrels' upper floor
PZ0, PZ = 4.0, 4.26                                      # the first platform: its underside and its boards
PX0, PX1, PY0, PY1 = -3.2, 2.35, -1.6, 2.3
QZ0, QZ = 5.3, 5.5                                       # the second one
QX0, QX1, QY0, QY1 = 0.42, 2.72, -0.35, 2.05
S = K.Site(B, GZ, GAP, G)
stand, folk = S.stand, S.folk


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


def wear(*fns):
    """extra() for folk(): every fn(d, p, k) draws with d = dp(p, k)."""
    def on_(p, k):
        d = dp(p, k)
        for f in fns:
            f(d, p, k)
    return on_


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


def human_on(host, c, turn, coat, legs='down', lean=0.0, trousers='denim', hair='hair', skin='skin', arms=((-0.16, -0.16, 0.12), (0.16, -0.16, 0.12)), style='short', nod=0.0, size=1.0, hat=None):
    """human() on a part, at c, with a cap if asked for: (material, peak)."""
    H = K.human(B, host, at_(c, turn, size), coat, legs, lean, trousers, hair, skin, arms, style, 'black', nod)
    if hat:
        deco(host, hat[0], into(Shape(), lambda q: (q.blob(V(0, 0.005, 0.445), (0.092, 0.09, 0.062), seg=14, rings=7), q.blob(V(0, -0.095, 0.44), (0.055, 0.05, 0.01), seg=9, rings=4) if hat[1] else None), H))
    return H


def on(fr, u, v, z=0.0):
    """A point on a wall, and its normal."""
    return fr @ V(u, v, z)


def nrm(fr):
    return fr.to_3x3() @ Z


def wall(name, m, o, n, w, h, t=0.13, ops=(), rise=None, tiles='hut_b', inner='plank', base=None, size=0.17, step=0.4, mc=0.0):
    """An upright wall whose outer face looks along n; o is the middle of that face's foot. To the screws it is a plain slab. ops: openings
    (u, sill, half width, height, kind), measured from o: kind 'w<cols>x<rows>' is a window, 'hole' stays open, 'door' gets a door.
    rise: the top above h, as [(u, height), ...] from left to right: a gable, a slope. tiles: the colour of some of its boards. Returns the part and its frame (x to the right as you
    look at it, y up, z out)."""
    fr = facing(V(*o), n)
    f = Fine()
    top = rise or [(-w / 2, 0), (w / 2, 0)]
    f.px.prism([fr @ V(-w / 2, 0, -t), fr @ V(w / 2, 0, -t)] + [fr @ V(u, h + v, -t) for u, v in reversed(top)], fr.to_3x3() @ (Z * t))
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
            q.prism([P(-w / 2, h - 0.003, -t), P(w / 2, h - 0.003, -t)] + [P(u, h + v, -t) for u, v in reversed(top) if v > 0], fr.to_3x3() @ (Z * t))
        bmesh.ops.remove_doubles(q.bm, verts=q.bm.verts, dist=1e-5)
    f.look(look)
    p = part(name, m, f, mc)
    line = lambda q, a, b, c, d, z=0.0026: quad(q, [P(a, c, z), P(b, c, z), P(b, d, z), P(a, d, z)])
    def slope(u):
        for (a, c), (b, d) in zip(top, top[1:]):
            if a <= u <= b:
                return h + c + (d - c) * (u - a) / (b - a)
        return h
    if tiles:                  # upright boards, some of them in another shade
        q, g = Shape(), 0.006
        cols = max(2, round(w / size))
        for i in range(cols):
            a, b = -w / 2 + i * w / cols, -w / 2 + (i + 1) * w / cols
            wide = i % 3 == 1 or i % 7 == 4
            u0, u1 = (a + g, b - g) if wide else (b - g, b + g)
            if not wide and i == cols - 1:
                continue
            cuts = [(s, s + hh) for x, s, hw, hh, _ in ops if x - hw < u1 and u0 < x + hw]
            hi = min(slope(u0), slope(u1))
            for c, d in spread(0, hi, cuts):
                line(q, u0, u1, c, d)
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
        if rise:
            q.bm.faces.new([q.bm.verts.new(P(u, h + v, -t - 0.003)) for u, v in [(-w / 2, 0)] + [(a, b) for a, b in top if b > 0] + [(w / 2, 0)]])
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
    for m2, q in (('trim', wf), ('glass', gl), ('deck_b', dr)):
        if q.bm.faces:
            deco(p, m2, q)
        else:
            q.bm.free()
    return p, fr


# ===================================================================== under the garden =====================================================================
BXS = (X0, -1.55, 1.55, X1)
SOIL = {}
VA = (-1.05, 1.2, -1.15)                                 # the hiding place between the roots: x from, x to, y from (to 0)


def foundation():
    for i, (p, a, b, c, d) in enumerate(S.slabs('foundation', [(-YY, 0.0, BXS), (0.0, YY, BXS)], BZ0, BZ, 'concrete', 0.03, 0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-1.05, -1.1, 0), (1.05, 1.1, 0), (0.0, 0.0, 0.4)):
            scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
        rb = Shape()
        for k in (-1.3, -0.45, 0.45, 1.3):
            sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, BZ0 + 0.02, 0.01)
        for u, v in ((-0.88, 1.2), (0.88, -1.2)):
            rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=14)
        deco(p, 'concrete_b', rb)
        # an old tree goes on where the garden ends: its roots have found the way out
        q, rr = Shape(), random.Random(i + 40)
        for _ in range(3):
            x, y = xm + rr.uniform(-1.1, 1.1), ym + rr.uniform(-1.3, 1.3)
            a_ = rr.uniform(0, 6.3)
            pts = [V(x + 0.24 * k * math.cos(a_ + 0.35 * k), y + 0.24 * k * math.sin(a_ + 0.35 * k), 0.2 - 0.05 * math.sin(k * 1.1) - 0.02 * k) for k in range(5)]
            q.tube(*K.flowing(pts, [0.05, 0.045, 0.035, 0.025, 0.008], 2), seg=6)
        deco(p, 'root', q)


def soils():
    zt = AZ0 - GAP
    xm = 0.1
    for key, (a, b, c, d), side, u0, u1 in (('front_l', (X0, xm - G, -YY, -G), 0, 0.55, 4.25), ('front_r', (xm + G, X1, -YY, -G), 0, 0.5, 4.1), ('right', (xm + G, X1, G, YY), 1, 0.4, 3.1), ('back', (X0, xm - G, G, YY), 2, 0.5, 4.2)):
        f = Fine()
        ol = [(a, c), (b, c), (b, d), (a, d)]
        if key == 'front_l':
            ol = [(a, c), (b, c), (b, VA[2]), (VA[0], VA[2]), (VA[0], d), (a, d)]
        elif key == 'front_r':
            ol = [(a, c), (b, c), (b, d), (VA[1], d), (VA[1], VA[2]), (a, VA[2])]
        K.hollow(f, ol, side, BZ + GAP, zt, u0, u1, 0.6, 1.42, 0.85, step=0.075, even=True)
        p = SOIL[key] = part('soil', 'soil', f)
        for n, o, ex, ln in ((-Y, V(a, c, 0), X, b - a), (X, V(b, c, 0), Y, d - c), (Y, V(b, d, 0), -X, b - a), (-X, V(a, d, 0), -Y, d - c)):
            face = {0: -Y, 1: X, 2: Y}[side]
            if n == face:
                K.soil_face(B, p, o, ex, ln, n, BZ, zt, RND, lambda u, z, u0=u0, u1=u1: u0 - 0.12 < u < u1 + 0.12)
            elif (n.x and abs(o.x) > 4) or (n.y and abs(o.y) > 3):
                K.soil_face(B, p, o, ex, ln, n, BZ, zt, RND)
        x, y = (a + b) / 2, (c + d) / 2
        anchor(S.at(x, y, 'foundation'), V(x, y, BZ), Z)
        if key != 'right':
            for v, mc in ((-0.9, 0), (0.7, 0.3)):
                sx = -1 if a == X0 else 1
                scr(p, V(sx * X1, y + v, 1.0), X * sx, not mc, mc)
        else:
            for u, mc in ((-1.2, 0), (0.9, 0.3)):
                scr(p, V(x + u, d, 1.0), Y, not mc, mc)
        # roots in the burrow's mouth and out of its ceiling
        q, rr = Shape(), random.Random(ord(key[0]) + ord(key[-1]))
        fr = {0: Matrix.Translation(V(a, c, 0)), 1: Matrix.Translation(V(b, c, 0)) @ Matrix.Rotation(PI / 2, 4, 'Z'), 2: Matrix.Translation(V(b, d, 0)) @ Matrix.Rotation(PI, 4, 'Z')}[side]
        for k in range(6):
            u = u0 + (u1 - u0) * (k + 0.5) / 6 + rr.uniform(-0.1, 0.1)
            y0 = rr.uniform(0.15, 0.6)
            q.tube(*K.flowing([fr @ V(u, y0, 1.45), fr @ V(u + 0.05, y0, 1.33), fr @ V(u + rr.uniform(-0.12, 0.12), y0, 1.22 - 0.06 * (k % 2))], [0.035, 0.022, 0.006], 2), seg=6)
        deco(p, 'root', q)


# ===================================================================== the garden =====================================================================
def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, -0.95, (X0, -1.55, 1.55, X1)), (-0.95, 1.95, (X0, -2.0, 1.4, X1)), (1.95, YY, (X0, -1.55, 1.55, X1))]
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, 'grass')):
        xm, ym = (a + b) / 2, (c + d) / 2
        for s, y in ((-1, c), (1, d)):
            if abs(y) == YY:
                for u, mc in ((-1.1, 0), (1.1, 0.3)):
                    scr(p, V(xm + u, y, zm), Y * s, not mc, mc)
        for s, x in ((-1, a), (1, b)):
            if abs(x) == X1:
                for v, mc in ((-0.55, 0), (0.6, 0.45)):
                    scr(p, V(x, ym + v, zm), X * s, 3 <= i <= 5 and not mc, mc)
        q = Shape()
        for y in (c, d):
            if abs(y) == YY:
                sb(q, a, b, y - 0.004, y + 0.004, AZ0, GZ - 0.08)
        for x in (a, b):
            if abs(x) == X1:
                sb(q, x - 0.004, x + 0.004, c, d, AZ0, GZ - 0.08)
        if q.bm.faces:
            decal(deco(p, 'soil', q))
        else:
            q.bm.free()
        t, w = Shape(), Shape()
        rr = random.Random(i + 9)
        K.tufts(t, [V(rr.uniform(a + 0.08, b - 0.08), rr.uniform(c + 0.05, d - 0.05), GZ) for _ in range(12)], rr, (0.05, 0.12), 4)
        decal(deco(p, 'grass_b', t))
        for _ in range(7):
            x, y = rr.uniform(a + 0.1, b - 0.1), rr.uniform(c + 0.1, d - 0.1)
            for k in range(5):
                aa = 2 * PI * k / 5
                quad(w, [V(x + 0.03 * math.cos(aa) + 0.017 * math.cos(aa + e), y + 0.03 * math.sin(aa) + 0.017 * math.sin(aa + e), GZ + 0.02) for e in (0, 1.6, 3.1, 4.7)])
        decal(deco(p, 'white', w))
    # stepping stones from the table to the tree, where they stop being welcome
    for x, y, r in ((-1.0, -0.72, 0.2), (-0.72, -1.2, 0.22), (-0.25, -1.55, 0.2), (0.25, -1.72, 0.22), (2.6, -0.4, 0.22), (2.25, -0.95, 0.2), (1.75, -1.35, 0.21)):
        q = Shape()
        f = [q.bm.verts.new(V(x + r * (1 + 0.08 * math.sin(3 * k)) * math.cos(2 * PI * k / 11), y + r * 0.85 * math.sin(2 * PI * k / 11), GZ + 0.004)) for k in range(11)]
        q.bm.faces.new(f)
        decal(deco(S.at(x, y), 'path', q))


# ===================================================================== the tree =====================================================================
TR = K.Curve([(0.0, 1.16), (0.25, 1.06), (0.8, 0.98), (1.5, 0.94), (2.0, 0.98), (2.3, 1.06)])
RI = 0.77


def trunk_at(z, t, d=0.0):
    """The bark at height z, t degrees round (-90 is the front), with ridges, and roots at the foot."""
    a = math.radians(t)
    h = z - GZ
    r = TR(h)[0] * (1 + 0.022 * math.sin(7 * a + 1.3 * h) + 0.012 * math.sin(17 * a + 2 * h)) + 0.42 * math.exp(-max(h, 0) / 0.2) * max(0, math.cos(2.5 * (a + 0.3))) ** 3
    return V(TX + (r + d) * math.cos(a), TY + (r + d) * math.sin(a), z)


def trunk():
    T = {}
    for lv, (z0, z1) in enumerate(((GZ + GAP, FZ + 0.06), (FZ + 0.06 + 2 * GAP, PZ0 - GAP))):
        for k, t0 in enumerate((-150, -30, 90)):
            f = Fine()
            K.shell(f, lambda z, t: trunk_at(z, t), lambda z, t: V(TX + RI * math.cos(math.radians(t)), TY + RI * math.sin(math.radians(t)), z), (z0, z1), (t0 + 0.12, t0 + 119.88), (8, 30), (2, 8))
            p = T[lv, k] = part('trunk', 'bark', f)
            zs = (z0 + 0.62, z0 + 0.85) if lv == 0 else (z0 + 0.5, z0 + 0.72)
            for t, z, mc in ((t0 + 24, zs[0], 0), (t0 + 98, zs[1], 0.35)):
                a = math.radians(t)
                scr(p, trunk_at(z, t), V(math.cos(a), math.sin(a), 0), not mc, mc)
            # grooves in the bark
            q, rr = Shape(), random.Random(10 * lv + k)
            for _ in range(9):
                t = t0 + rr.uniform(6, 112)
                z = rr.uniform(z0 + 0.15, z1 - 0.5)
                L = rr.uniform(0.25, 0.45)
                if any(abs(t - (t0 + u)) < 12 for u in (24, 98)) or (lv == 0 and k == 0 and -100 < t < -40) or (lv == 1 and k == 0 and -110 < t < -65):
                    continue
                pts = [trunk_at(z + L * j / 4, t + 3 * math.sin(j * 1.7 + t), 0.004) for j in range(5)]
                q.tube(pts, [0.004, 0.016, 0.02, 0.014, 0.004], seg=5)
            if q.bm.faces:
                deco(p, 'bark_b', q)
            else:
                q.bm.free()
    # the squirrels' front door, and their windows
    def on_bark(p, t, z, draw):
        a = math.radians(t)
        o = trunk_at(z, t, 0.0)
        fr = facing(V(o.x, o.y, z), V(math.cos(a), math.sin(a), 0))
        draw(lambda m, fn, paint=False: (decal if paint else (lambda o_: o_))(deco(p, m, into(Shape(), fn, fr))), fr)

    def door(d, fr):
        arch = lambda r, h: [V(-r, 0, 0), V(r, 0, 0)] + [V(r * math.cos(a), h + r * math.sin(a), 0) for a in K.span(0, PI, 10)]
        d('deck_b', lambda q: q.prism([v + V(0, -0.02, -0.12) for v in arch(0.19, 0.3)], Z * 0.18))
        d('hut2', lambda q: q.prism([v + V(0, -0.02, 0.0) for v in arch(0.145, 0.3)], Z * 0.075))
        d('gold', lambda q: q.blob(V(0.09, 0.2, 0.085), (0.018, 0.018, 0.018), seg=8, rings=5))
        d('glass', lambda q: q.cyl(V(0, 0.33, 0.076), 0.05, 0.01, axis=Z, seg=14))
        d('paint', lambda q: q.box(V(-0.075, 0.1, 0.07), V(0.075, 0.16, 0.085), 0.003))
        d('black', lambda q: K.letters(q, 'NR. 7', Matrix.Translation(V(0, 0.13, 0.086)), 0.04, 0.004, 0.001, curve=1), True)
        d('rock', lambda q: q.box(V(-0.2, -0.06, 0.0), V(0.2, -0.01, 0.24), 0.02))
    on_bark(T[0, 0], -70, GZ + 0.1, door)

    def window(d, fr):
        d('deck_b', lambda q: K.torus(q, V(0, 0, 0.0), 0.15, 0.035, seg=20, ring=7))
        d('lamp', lambda q: q.cyl(V(0, 0, -0.005), 0.145, 0.02, axis=Z, seg=20))
        d('deck_b', lambda q: q.box(V(-0.012, -0.14, 0), V(0.012, 0.14, 0.02), 0).box(V(-0.14, -0.012, 0), V(0.14, 0.012, 0.02), 0).box(V(-0.17, -0.2, -0.02), V(0.17, -0.165, 0.1), 0.006))
        d('c_red', lambda q: [q.blob(V(-0.11 + 0.055 * k, -0.135, 0.06), (0.03, 0.03, 0.03), seg=7, rings=5) for k in range(5)])
    on_bark(T[1, 0], -88, FZ + 0.52, window)
    on_bark(T[0, 1], 30, GZ + 0.68, window)
    on_bark(T[1, 1], 22, FZ + 0.6, window)
    on_bark(T[1, 2], 150, FZ + 0.55, window)
    # their upper floor
    f = K.solid(V(TX - 0.52, TY - 0.52, FZ - 0.14), V(TX + 0.52, TY + 0.52, FZ), lambda q: q.cyl(V(TX, TY, FZ - 0.07), RI - 0.02, 0.14, seg=30))
    fl = part('squirrel_floor', 'core', f)
    deco(fl, 'wood_b', K.hoop(Shape(), [(0.3, 0), (0.33, 0), (0.33, 0.004), (0.3, 0.004)], V(TX, TY, FZ), seg=26))
    deco(fl, 'wood_b', K.hoop(Shape(), [(0.55, 0), (0.575, 0), (0.575, 0.004), (0.55, 0.004)], V(TX, TY, FZ), seg=30))
    q = Shape().cyl(V(TX, TY, GZ + 0.004), RI - 0.02, 0.012, seg=30)
    decal(deco(S.at(TX, TY), 'core', q))
    # what stands on the first platform and carries the crown
    prev = None
    for i, (z0, z1, r0, r1) in enumerate(((PZ, 5.62, 0.4, 0.33), (5.62, 7.0, 0.33, 0.24))):
        f = Fine()
        rad = lambda z, a: (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) * (1 + 0.04 * math.sin(6 * a + z))
        f.px.cyl(V(TX, TY, (z0 + z1) / 2 + GAP / 2), r0, z1 - z0 - GAP, seg=12, r2=r1)
        f.look(lambda q: K.loft(q, [[V(TX + rad(z, 2 * PI * k / 20) * math.cos(2 * PI * k / 20), TY + rad(z, 2 * PI * k / 20) * math.sin(2 * PI * k / 20), z) for k in range(20)] for z in K.span(z0 + GAP, z1, 5)]))
        p = part('upper_trunk', 'bark', f)
        q, rr = Shape(), random.Random(i + 70)
        for _ in range(7):
            a, z = rr.uniform(0, 6.3), rr.uniform(z0 + 0.1, z1 - 0.45)
            q.tube([V(TX + (rad(z + 0.09 * j, a) + 0.003) * math.cos(a), TY + (rad(z + 0.09 * j, a) + 0.003) * math.sin(a), z + 0.09 * j) for j in range(5)], [0.003, 0.012, 0.015, 0.01, 0.003], seg=5)
        deco(p, 'bark_b', q)
        T['up', i] = p
        if prev:
            anchor(prev, V(TX, TY, z0), Z)
        for z, a, mc in (((4.85, -112, 0), (5.2, 68, 0.3)) if i == 0 else ((6.3, 175, 0), (6.45, 80, 0.3))):
            n = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
            scr(p, V(TX, TY, z) + n * rad(z, math.radians(a)), n, not mc, mc)
        prev = p
    return T


# ===================================================================== the platforms =====================================================================
P1 = {}


def host1(x, y):
    """The part of the first platform under a point."""
    return P1[x > 0.4, y > -0.4]


def planks(p, a, b, c, d, z):
    """Boards along x on a deck: the joints, and every now and then a paler one."""
    q, w = Shape(), Shape()
    n = round((d - c) / 0.17)
    for k in range(1, n):
        y = c + k * (d - c) / n
        sb(q, a, b, y - 0.005, y + 0.005, z - 0.002, z + 0.002)
        if k % 4 == 2:
            sb(w, a + 0.02, b - 0.02, y + 0.005, y + (d - c) / n - 0.005, z - 0.002, z + 0.0022)
    decal(deco(p, 'deck_b', q))
    decal(deco(p, 'plank', w))


def platforms(T):
    for i, (a, b) in enumerate(((PX0, 0.4 - G), (0.4 + G, PX1))):
        for j, (c, d) in enumerate(((PY0, -0.4 - G), (-0.4 + G, PY1))):
            p = P1[i == 1, j == 1] = part('platform', 'deck', bx(a, b, c, d, PZ0, PZ, step=0.45), bev=0.015)
            planks(p, a, b, c, d, PZ)
            q = Shape()
            for x in K.span(a + 0.14, b - 0.14, 3 if i == 0 else 2):
                sb(q, x - 0.05, x + 0.05, c + 0.06, d - 0.06, PZ0 - 0.09, PZ0 + 0.01, 0.006)
            y = c + 0.08 if j == 0 else d - 0.08
            x = -2.7 if i == 0 else 1.95
            foot = trunk_at(3.35, math.degrees(math.atan2(y - TY, x - TX)))
            K.bar(q, V(x, y, PZ0 - 0.04), foot + V(0, 0, 0.0), 0.1)
            deco(p, 'deck_b', q)
    # bolts in the edges; the front ones are behind the sign
    zm = (PZ0 + PZ) / 2
    for h, q, n, mc in (((0, 0), (-2.86, PY0), -Y, 0), ((0, 0), (-0.02, PY0), -Y, 0.3), ((0, 0), (PX0, -0.62), -X, 0.45), ((0, 1), (PX0, 0.7), -X, 0), ((0, 1), (-2.3, PY1), Y, 0.3), ((0, 1), (-0.3, PY1), Y, 0.45),
                        ((1, 0), (0.78, PY0), -Y, 0), ((1, 0), (PX1, -0.66), X, 0.3), ((1, 1), (PX1, 0.3), X, 0), ((1, 1), (PX1, 1.6), X, 0.45), ((1, 1), (1.3, PY1), Y, 0.3)):
        scr(P1[bool(h[0]), bool(h[1])], V(*q, zm), n, not mc, mc)
    for k in range(3):
        a = math.radians((-90, 62, 150)[k])
        anchor(T[1, k], V(TX + 0.92 * math.cos(a), TY + 0.92 * math.sin(a), PZ0 - GAP), Z)


def hut_roof(name, m, pts, y0, y1, n_up, screws, th=0.13, rows=7):
    """A roof slab over an edge from pts[0] (eaves) to pts[1] (ridge) in the x-z plane, with shingles. Returns the part."""
    a, b = pts
    d = V(b[0] - a[0], 0, b[1] - a[1])
    L = d.length
    ex = d / L
    n = V(-ex.z, 0, ex.x)
    if n.z < 0:
        n = -n
    fr = K.frame(V(a[0], (y0 + y1) / 2, a[1]), ex, n.cross(ex), n)
    h = (y1 - y0) / 2
    f = Fine()
    f.box(V(0, -h, 0), V(L, h, th), 0.0, fr, step=0.4)
    p = part(name, m, f, bev=0.012, seg=1)
    sh = [Shape(), Shape()]
    for r in range(rows):
        u0 = L * r / rows - (0.03 if r == 0 else 0)
        cols = round(2 * h / 0.24)
        for k in range(cols):
            v0 = -h + 2 * h * k / cols
            q = sh[(k * 5 + r * 3) % 4 == 0]
            v1 = v0 + 2 * h / cols
            u1 = L * (r + 1) / rows
            P = lambda u, v, z: fr @ V(u, v, z)
            vs = [q.bm.verts.new(P(*c)) for c in ((u0, v0 + 0.008, th - 0.004), (u0, v1 - 0.008, th - 0.004), (u1, v1 - 0.008, th - 0.004), (u1, v0 + 0.008, th - 0.004), (u0, v0 + 0.008, th + 0.034), (u0, v1 - 0.008, th + 0.034), (u1, v1 - 0.008, th + 0.004), (u1, v0 + 0.008, th + 0.004))]
            for idx in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (0, 3, 2, 1), (2, 3, 7, 6)):
                q.bm.faces.new([vs[t] for t in idx])
    deco(p, m, sh[0])
    deco(p, m + '_b', sh[1])
    tr = Shape()
    for e in (-1, 1):
        tr.box(V(-0.03, e * h - 0.025, -0.03), V(L, e * h + 0.025, th + 0.02), 0.006, fr)
    deco(p, 'trim', tr)
    for u, v, mc in screws:
        scr(p, fr @ V(u * L, v * h, th + 0.02), n, not mc, mc)
    return p, fr


AX0, AX1, AY0, AY1 = -3.1, -0.94, -0.72, 2.2             # the hut on the left
AH, AR = 1.12, 0.95
BX0, BX1, BY0, BY1 = 0.52, 2.58, -0.3, 1.92              # the one on the right, a floor higher
BH, BR = 1.0, 0.42


def huts():
    H = {}
    # the living room
    z, t = PZ + GAP, 0.13
    xm, ym, w, wd = (AX0 + AX1) / 2, (AY0 + AY1) / 2, AX1 - AX0, AY1 - AY0 - 2 * t - 2 * G
    gable = [(-w / 2, 0), (0, AR), (w / 2, 0)]
    p, fr = wall('hut_wall', 'hut', V(xm, AY0, z), -Y, w, AH, t, [(-0.56, 0.0, 0.27, 0.95, 'door'), (0.5, 0.32, 0.38, 0.62, 'w2x2')], gable)
    H['a_front'] = p, fr
    scr(p, on(fr, 0.0, 0.75), -Y, True)
    scr(p, on(fr, -0.28, 1.45), -Y, False, 0.3)
    p, fr = wall('hut_wall', 'hut', V(xm, AY1, z), Y, w, AH, t, [(0, 0.35, 0.42, 0.62, 'w3x2')], gable)
    H['a_back'] = p, fr
    scr(p, on(fr, -0.75, 0.6), Y, True)
    scr(p, on(fr, 0.3, 1.4), Y, False, 0.3)
    p, fr = wall('hut_wall', 'hut', V(AX0, ym, z), -X, wd, AH, t, [(-0.65, 0.35, 0.36, 0.6, 'w2x2'), (0.6, 0.35, 0.36, 0.6, 'w2x2')])
    H['a_left'] = p, fr
    scr(p, on(fr, -0.02, 0.6), -X, True)
    p, fr = wall('hut_wall', 'hut', V(AX1, ym, z), X, wd, AH, t, [(-0.7, 0.0, 0.0, 0.0, 'hole')][:0])
    H['a_right'] = p, fr
    for u, mc in ((-1.08, 0), (1.08, 0.3)):
        scr(p, on(fr, u, 0.72), X, not mc, mc)
    s = AR / (w / 2)
    e0 = 0.012
    ea = lambda x: z + AH + e0 + s * (min(x - AX0, AX1 - x))
    H['a_roof_l'], _ = hut_roof('hut_roof', 'roof', ((AX0 - 0.2, ea(AX0 - 0.2)), (xm - 0.004, ea(xm))), AY0 - 0.28, AY1 + 0.2, Z, ((0.5, -0.45, 0), (0.62, 0.55, 0.0)))
    H['a_roof_r'], fr = hut_roof('hut_roof', 'roof', ((AX1 + 0.13, ea(AX1 + 0.13)), (xm + 0.004, ea(xm))), AY0 - 0.28, AY1 + 0.2, Z, ((0.55, -0.5, 0), (0.62, 0.5, 0.0)))
    # the platform under the second hut, on its posts
    for x, y in ((2.12, -0.72), (2.12, 1.86)):
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.17, PZ + GAP), V(x + 0.17, y + 0.17, QZ0 - GAP), 0)
        f.look(lambda q: q.cyl(V(x, y, (PZ + QZ0) / 2), 0.075, QZ0 - PZ - 2 * GAP, seg=12).box(V(x - 0.13, y - 0.13, PZ + GAP), V(x + 0.13, y + 0.13, PZ + 0.07), 0.01).box(V(x - 0.14, y - 0.14, QZ0 - 0.09), V(x + 0.14, y + 0.14, QZ0 - GAP), 0.01))
        p = part('post', 'bark', f)
        anchor(host1(x, y), V(x, y, PZ), Z)
        anchor(p, V(x, y, QZ0 - GAP), Z)
        rp = Shape()
        for k in range(4):
            K.torus(rp, V(x, y, PZ + 0.75 + 0.035 * k), 0.08, 0.018, seg=14, ring=6)
        deco(p, 'rope', rp)
    q0 = H['q'] = part('platform', 'deck', bx(BX0 - 0.1, BX1 + 0.12, -0.98, BY1 + 0.12, QZ0, QZ, step=0.45), bev=0.015)
    planks(q0, BX0 - 0.1, BX1 + 0.12, -0.98, BY1 + 0.12, QZ)
    q = Shape()
    for x in (0.62, 1.55, 2.5):
        sb(q, x - 0.05, x + 0.05, -0.92, BY1 + 0.06, QZ0 - 0.08, QZ0 + 0.01, 0.006)
    deco(q0, 'deck_b', q)
    for q, n, mc in (((BX0 - 0.1, 0.0), -X, 0.3), ((0.95, -0.98), -Y, 0), ((BX1 + 0.12, 0.3), X, 0), ((BX1 + 0.12, 1.5), X, 0.3), ((1.0, BY1 + 0.12), Y, 0.3)):
        scr(q0, V(*q, (QZ0 + QZ) / 2), n, not mc, mc)
    z = QZ + GAP
    xm, ym, w, wd = (BX0 + BX1) / 2, (BY0 + BY1) / 2, BX1 - BX0, BY1 - BY0 - 2 * t - 2 * G
    up = [(-w / 2, BR), (w / 2, 0)]
    p, fr = wall('upper_wall', 'hut2', V(xm, BY0, z), -Y, w, BH, t, [(0.52, 0.0, 0.26, 0.88, 'door'), (-0.4, 0.3, 0.42, 0.58, 'w3x2')], up, tiles='hut2_b')
    H['b_front'] = p, fr
    scr(p, on(fr, 0.15, 0.62), -Y, True)
    scr(p, on(fr, -0.75, 1.15), -Y, False, 0.3)
    p, fr = wall('upper_wall', 'hut2', V(xm, BY1, z), Y, w, BH, t, [(0.0, 0.3, 0.36, 0.58, 'w2x2')], [(-w / 2, 0), (w / 2, BR)], tiles='hut2_b')
    H['b_back'] = p, fr
    scr(p, on(fr, -0.68, 0.5), Y, True)
    scr(p, on(fr, 0.7, 0.62), Y, False, 0.3)
    p, fr = wall('upper_wall', 'hut2', V(BX1, ym, z), X, wd, BH, t, [(0.0, 0.3, 0.42, 0.58, 'w3x2')], tiles='hut2_b')
    H['b_right'] = p, fr
    scr(p, on(fr, -0.68, 0.5), X, True)
    scr(p, on(fr, 0.68, 0.6), X, False, 0.3)
    p, fr = wall('upper_wall', 'hut2', V(BX0, ym, z), -X, wd, BH + BR - 0.02 - t * BR / w, t, [], tiles='hut2_b')
    H['b_left'] = p, fr
    for u, mc in ((0.72, 0), (-0.75, 0.3)):
        scr(p, on(fr, u, 0.85), -X, not mc, mc)
    s = BR / w
    eb = lambda x: z + BH + e0 + s * (BX1 - x)
    H['b_roof'], _ = hut_roof('upper_roof', 'roof2', ((BX1 + 0.2, eb(BX1 + 0.2)), (BX0 - 0.06, eb(BX0 - 0.06))), BY0 - 0.32, BY1 + 0.2, Z, ((0.3, -0.5, 0), (0.7, 0.5, 0)), rows=9)
    return H


# ===================================================================== the crown =====================================================================
def crown(T):
    rr = random.Random(5)
    trunk = T['up', 1]
    top = V(TX, TY, 6.7)
    for i, (c, r, n) in enumerate((
            ((-1.75, 1.5, 7.15), (0.92, 0.85, 0.62), (-0.7, -0.2, 0.7)),
            ((-0.62, 2.0, 6.55), (0.95, 0.66, 0.72), (-0.1, 1, 0.35)),
            ((0.98, 1.75, 7.75), (0.95, 0.85, 0.6), (0.25, 0.3, 1)),
            ((-0.75, -0.38, 7.2), (0.85, 0.66, 0.56), (-0.15, -0.75, 0.75)),
            ((2.35, 0.75, 7.62), (0.72, 0.8, 0.5), (0.8, -0.3, 0.6)),
            ((-3.05, 1.35, 6.8), (0.78, 0.95, 0.62), (-0.8, 0, 0.6)),
            ((TX, TY + 0.25, 8.05), (1.25, 1.15, 0.85), (0.1, -0.5, 1)))):
        c, n = V(*c), V(*n).normalized()
        balls = [(c, r)]
        for k in range(4):
            a = 2 * PI * k / 4 + i
            balls.append((c + V(0.62 * r[0] * math.cos(a), 0.62 * r[1] * math.sin(a), rr.uniform(-0.2, 0.25) * r[2]), tuple(x * rr.uniform(0.5, 0.62) for x in r)))
        sh, core = [Shape(), Shape(), Shape()], Shape()
        K.foliage(sh, balls, 620 if i == 6 else 440, 0.12, rr, (0.5, 0.3, 0.2), core=core)
        f = Fine()
        f.px.box(c - V(*r) * 0.66 if i < 6 else V(c.x - 0.8, c.y - 0.75, 7.0 + GAP), c + V(*r) * 0.66, 0)
        f.look(lambda q: q.bm.from_mesh(_mesh(core)))
        p = part('crown', 'leaf_c', f)
        for m, q in zip(('leaf', 'leaf_b', 'leaf_c'), sh):
            decal(deco(p, m, q))
        # out of its box along n, and as far as the leaves go
        t = min(0.66 * a / abs(b) for a, b in zip(r, n) if abs(b) > 1e-6)
        scr(p, c + n * (t + 0.1), n, True)
        q = Shape()
        if i == 6:
            anchor(trunk, V(TX, TY, 7.0), Z)
            deco(p, 'bark', q.cyl(V(TX, TY, 7.3), 0.2, 0.58, r2=0.1, seg=10))
            continue
        d = (c - top)
        q.tube(*K.flowing([top + d * 0.12, top + d * 0.45 - Z * 0.1, c - Z * r[2] * 0.4], [0.1, 0.085, 0.06], 3), seg=8)
        deco(p, 'bark', q)


def _mesh(sh):
    me = bpy.data.meshes.new('tmp')
    sh.bm.to_mesh(me)
    sh.bm.free()
    return me


# ===================================================================== on and at the platform =====================================================================
def rail(name, a, b, host_h=0.5, z=PZ, m='deck', out=-1):
    """A railing from a to b along x or y, with its screw in the middle post, pointing out."""
    a, b = V(*a, z + GAP), V(*b, z + GAP)
    d = b - a
    L = d.length
    ex = d / L
    n = V(ex.y, -ex.x, 0) * (1 if out < 0 else -1)
    f = Fine()
    fr = K.frame(a, ex, n, ex.cross(n))
    lo, hi = V(0, -0.05, 0), V(L, 0.05, host_h)
    if ex.cross(n).z < 0:
        lo, hi = V(0, -0.05, -host_h), V(L, 0.05, 0)
    sg = 1 if hi.z > 0 else -1
    f.px.box(lo, hi, 0, fr)

    def look(q):
        def bar(u0, u1, w0, w1, h0, h1):
            q.box(V(u0, w0, min(sg * h0, sg * h1)), V(u1, w1, max(sg * h0, sg * h1)), 0.006, fr)
        for u in K.span(0.035, L - 0.035, max(1, round(L / 0.62))):
            bar(u - 0.035, u + 0.035, -0.035, 0.035, 0, host_h)
        bar(0, L, -0.045, 0.045, host_h - 0.05, host_h)
        bar(0, L, -0.02, 0.02, host_h * 0.42, host_h * 0.42 + 0.04)
        bar(L / 2 - 0.09, L / 2 + 0.09, 0.0, 0.05, host_h * 0.36, host_h * 0.88)
    f.look(look)
    p = part(name, m, f)
    scr(p, fr @ V(L / 2, 0.05, sg * host_h * 0.62), n, True)
    return p


def balcony():
    rail('railing', (PX0 + 0.05, PY0 + 0.07), (-1.42, PY0 + 0.07))
    rail('railing', (-1.38, PY0 + 0.07), (0.37, PY0 + 0.07))
    rail('railing', (0.45, PY0 + 0.07), (PX1 - 0.13, PY0 + 0.07))
    rail('railing', (PX1 - 0.07, PY0 + 0.05), (PX1 - 0.07, -0.95))
    # the sign that says it all
    f = Fine()
    x0, x1, y, z0, z1 = -3.12, 0.22, PY0 - GAP, 3.8, 4.38
    f.px.box(V(x0, y - 0.13, z0), V(x1, y, z1), 0)

    def boards(q):
        for k, (a, b, e) in enumerate(((z0, z0 + 0.175, 0.03), (z0 + 0.18, z0 + 0.355, -0.02), (z0 + 0.36, z1, 0.01))):
            q.box(V(x0 + e, y - 0.12, a), V(x1 + e * 0.7, y - 0.05, b), 0.012)
        for x in (x0 + 0.5, x1 - 0.5):
            q.box(V(x - 0.05, y - 0.06, z0 + 0.03), V(x + 0.05, y, z1), 0)
    f.look(boards)
    p = part('no_children', 'sign', f)
    for x, mc in ((x0 + 0.13, 0), (x1 - 0.13, 0)):
        scr(p, V(x, y - 0.13, (z0 + z1) / 2), -Y, True)
    text(p, 'red', 'GEEN KINDEREN', V((x0 + x1) / 2, y - 0.12, (z0 + z1) / 2), -Y, 0.285, 0.03, 0.012, 1.06)


SL = [V(-3.2, -1.12, 4.24), V(-3.72, -1.2, 4.0), V(-4.12, -1.62, 3.45), V(-4.14, -2.2, 2.85), V(-3.82, -2.72, 2.36), V(-3.3, -2.95, 2.12), V(-3.05, -2.98, 2.1)]


def slide():
    out = []
    pts, _ = K.flowing(SL, [1.0] * len(SL), 5)
    n = len(pts)
    cut = (0, 15, n - 1)
    for i in range(2):
        ps = pts[cut[i]:cut[i + 1] + 1]

        def loop(j):
            m = j + cut[i]
            d = (pts[min(m + 1, n - 1)] - pts[max(m - 1, 0)]).normalized()
            s = d.cross(Z).normalized()
            u = s.cross(d).normalized()
            prof = [(-0.27, 0.2), (-0.21, 0.21), (-0.19, 0.06), (-0.1, 0.035), (0.1, 0.035), (0.19, 0.06), (0.21, 0.21), (0.27, 0.2), (0.24, 0.0), (0.12, -0.05), (-0.12, -0.05), (-0.24, 0.0)]
            q = ps[j]
            return [q + s * a + u * b for a, b in prof], d, s, u
        f = Fine()
        f.look(lambda q: K.loft(q, [loop(j)[0] for j in range(len(ps))]))
        for a, b in zip(range(0, len(ps) - 1, 5), range(5, len(ps) + 4, 5)):
            b = min(b, len(ps) - 1)
            m0, d, s, u = loop((a + b) // 2)
            c = (ps[a] + ps[b]) / 2
            h = (ps[b] - ps[a]).length / 2 - 0.01
            f.px.box(V(-h, -0.25, -0.05), V(h, 0.25, 0.1), 0, K.frame(c, (ps[b] - ps[a]).normalized(), -(ps[b] - ps[a]).normalized().cross(Z).normalized(), -(ps[b] - ps[a]).normalized().cross((ps[b] - ps[a]).normalized().cross(Z).normalized())))
        p = part('slide', 'slide', f)
        out.append(p)
        j = 5 if i == 0 else 7
        _, d, s, u = loop(j)
        o = ps[j] + s * (0.25)
        sg = 1 if (s.x < 0 or s.y < 0) else -1
        o = ps[j] + s * 0.25 * sg
        nn = V(s.x * sg, s.y * sg, 0).normalized()
        deco(p, 'slide_b', Shape().box(V(-0.11, -0.09, -0.06), V(0.11, 0.09, 0.03), 0.015, facing(o + V(0, 0, 0.06), nn)))
        scr(p, o + nn * 0.03 + V(0, 0, 0.06), nn, True)
        if i == 1:
            lg = Shape()
            for x, y, h in ((-4.02, -2.5, 0.7), (-3.35, -2.94, 0.3)):
                for e in (-1, 1):
                    lg.tube([V(x + 0.12 * e, y + 0.1 * e, GZ), V(x + 0.07 * e, y + 0.06 * e, GZ + h)], [0.022, 0.022], seg=6)
            deco(p, 'steel', lg)
    return out


# ===================================================================== who is there =====================================================================
IN = ((-0.13, -0.19, 0.42), (0.13, -0.19, 0.42))


def on1(x, y):
    """Where somebody on the first platform stands: for folk() and stand()."""
    return dict(host=host1(x, y), z=PZ)


def sprout(q, c, r=0.03):
    q.blob(V(*c), (r, r, r * 0.95), seg=7, rings=5)


def heap(d, c, r, n=9, k=0.03, m='sprout'):
    rr = random.Random(n)
    d(m, lambda q: [sprout(q, V(*c) + V(r * math.sqrt(rr.random()) * math.cos(a), r * math.sqrt(rr.random()) * math.sin(a), 0.012 * (j % 3)), k) for j, a in enumerate(K.span(0, 14, n))])


def plate(d, c, k=1.0, food=True):
    d('white', lambda q: q.lathe([(0.0, 0.004), (0.06 * k, 0.004), (0.085 * k, 0.018), (0.09 * k, 0.014), (0.06 * k, 0.0), (0, 0)], V(*c), seg=14))
    if food:
        heap(d, V(*c) + V(0, 0, 0.02), 0.04 * k, 6, 0.021 * k)


def paper_hat(d, p, k):
    """The captain's, from the bedroom."""
    d('news', lambda q: ([q.prism([V(-0.13, e * 0.045, 0.68), V(0.13, e * 0.045, 0.68), V(0, e * 0.012, 0.86)], V(0, -e * 0.02, 0)) for e in (-1, 1)], q.prism([V(-0.13, -0.075, 0.675), V(0.13, -0.075, 0.675), V(0.11, -0.06, 0.725), V(-0.11, -0.06, 0.725)], V(0, 0.15, 0))))
    d('black', lambda q: [q.box(V(-0.085, -0.078, 0.683 + 0.009 * j), V(0.085, -0.074, 0.686 + 0.009 * j), 0) for j in range(4)], True)


def sword(a, b, m='wood'):
    def on_(d, p, k):
        u, v = V(*a), V(*b)
        n = (v - u).normalized()
        d(m, lambda q: K.bar(q, u - n * 0.06, v, 0.03, 0.014))
        s_ = n.cross(Y).normalized()
        d('wood_b', lambda q: K.bar(q, u + n * 0.05 - s_ * 0.06, u + n * 0.05 + s_ * 0.06, 0.025, 0.025))
    return on_


def colander(d, p, k):
    d('metal', lambda q: q.lathe([(0.105, 0.665), (0.13, 0.668), (0.13, 0.675), (0.1, 0.68), (0.085, 0.735), (0.045, 0.765), (0.0, 0.772)], seg=16))
    d('black', lambda q: [q.blob(V(0.09 * math.cos(a), 0.09 * math.sin(a), 0.72), (0.007, 0.007, 0.007), seg=5, rings=3) for a in K.span(0, 5.8, 11)])


def napkin(m='c_red'):
    return lambda d, p, k: d(m, lambda q: q.prism([V(-0.085, -0.1, 0.5), V(0.085, -0.1, 0.5), V(0.0, -0.175, 0.32)], V(0, -0.012, 0)))


def specs(d, p, k):
    d('black', lambda q: [K.torus(q, V(e * 0.031, -0.084, 0.635), 0.024, 0.005, axis=Y, seg=12, ring=5) for e in (-1, 1)])


def tie_on_head(d, p, k):
    """The party started without the children."""
    d('c_red', lambda q: (K.torus(q, V(0, 0.005, 0.69), 0.086, 0.013, seg=18, ring=5), q.box(V(0.075, -0.03, 0.5), V(0.095, 0.02, 0.69), 0.004)))


def garden():
    # dinner is ready, and has been for a while
    tx, ty = 1.35, -2.62
    p, d = stand('dinner_table', 'wood', tx, ty, (0.95, 0.3), 0.42, lambda q: [q.box(V(-0.95, -0.3 + 0.12 * j, 0.375), V(0.95, -0.19 + 0.12 * j, 0.415), 0.008) for j in range(5)] + [q.box(V(e * 0.8 - 0.03, u * 0.22 - 0.03, 0), V(e * 0.8 + 0.03, u * 0.22 + 0.03, 0.38), 0) for e in (-1, 1) for u in (-1, 1)], at=(0.62, 0.0, 0.42))
    table = p
    d('cloth', lambda q: K.sheet(q, [[V(-0.98 + 1.96 * i / 24, y_, z_ + (0.012 * math.sin(i * 1.9) if z_ < 0.4 else 0)) for y_, z_ in ((-0.33, 0.3), (-0.315, 0.425), (0.315, 0.425), (0.33, 0.3))] for i in range(25)], 0.008))
    d('cloth_b', lambda q: [q.box(V(-0.95 + 0.158 * i, -0.314, 0.4295), V(-0.87 + 0.158 * i, 0.314, 0.4305), 0) for i in range(13)] + [q.box(V(-0.97, -0.27 + 0.15 * j, 0.4298), V(0.97, -0.2 + 0.15 * j, 0.4308), 0) for j in range(4)], True)
    for i, (x, y) in enumerate(((-0.72, -0.17), (-0.72, 0.18), (0.32, -0.17), (0.3, 0.18), (0.85, 0.0))):
        plate(d, (x, y, 0.431))
    d('steel', lambda q: [q.box(V(x + e * 0.11 - 0.005, y - 0.05, 0.431), V(x + e * 0.11 + 0.005, y + 0.05, 0.436), 0) for x, y in ((-0.72, -0.17), (-0.72, 0.18), (0.32, -0.17), (0.3, 0.18)) for e in (-1, 1)])
    d('glass', lambda q: [q.cyl(V(x, y, 0.475), 0.025, 0.085, seg=9) for x, y in ((-0.52, -0.2), (-0.52, 0.2), (0.14, 0.2), (0.5, -0.2))])
    q, d = K.thing(B, 'pan_of_sprouts', 'copper', V(tx - 0.22, ty, GZ + GAP + 0.431 + GAP), (0.2, 0.19), 0.3, lambda s: s.lathe([(0.0, 0.0), (0.175, 0.0), (0.185, 0.03), (0.185, 0.2), (0.2, 0.21), (0.17, 0.21), (0.17, 0.05), (0, 0.04)], seg=22), table, 0, 0.0, (0, 0, 0.33), Z, GAP)
    d('wood_b', lambda s: [s.box(V(e * 0.19 - 0.03, -0.05, 0.13), V(e * 0.19 + 0.05 * e, 0.05, 0.16), 0.008) for e in (-1, 1)])
    d('sprout', lambda s: s.blob(V(0, 0, 0.19), (0.165, 0.165, 0.08), seg=14, rings=6))
    heap(d, (0, 0, 0.235), 0.14, 26, 0.034)
    # the chairs of the grown-ups, who are missed
    for nm, x, y, t in (('PAPA', 0.8, -2.02, 0), ('MAMA', 1.55, -2.02, 0), ('OMA', 1.15, -3.2, 180)):
        p, d = stand('empty_chair', 'c_cream', x, y, (0.17, 0.17), 0.62, lambda q: [q.box(V(-0.15, -0.15, 0.24), V(0.15, 0.15, 0.275), 0.01), q.box(V(-0.15, 0.115, 0.4), V(0.15, 0.145, 0.6), 0.012)] + [q.box(V(e * 0.13 - 0.015, u * 0.13 - 0.015, 0), V(e * 0.13 + 0.015, u * 0.13 + 0.015, 0.25 if u < 0 else 0.6), 0) for e in (-1, 1) for u in (-1, 1)], turn=t, at=(0, 0.02, 0.62))
        d('c_red', lambda q: K.letters(q, nm, facing(V(0, 0.146, 0.5), Y), 0.075, 0.008, 0.004))
        d('c_red', lambda q: K.pillow(q, V(0, -0.01, 0.295), (0.26, 0.24, 0.05), n=8))

    def cook(d, p, k):
        d('white', lambda q: (q.cyl(V(0, 0.005, 0.735), 0.078, 0.07, seg=16), q.blob(V(0, 0.005, 0.82), (0.115, 0.11, 0.06), seg=14, rings=7)))
        bib(d, 'white')
        d('wood_b', lambda q: q.tube([V(0.17, -0.17, 0.42), V(0.24, -0.3, 0.62)], [0.012, 0.012], seg=6).blob(V(0.24, -0.3, 0.64), (0.03, 0.03, 0.03), seg=8, rings=5))
        d('sprout', lambda q: [sprout(q, (-0.05 + 0.05 * j, -0.17 - 0.004 * (j % 2), 0.2 + 0.04 * (j % 2)), 0.014) for j in range(3)])
    folk('cook', 'c_blue', 'denim', -0.42, -2.75, -40, 0.56, 'hair', 'short', ((-0.15, -0.12, 0.32), (0.17, -0.17, 0.42)), wear(cook))
    # the gong
    p, d = stand('gong', 'wood_b', -1.12, -3.02, (0.32, 0.17), 0.86, lambda q: [q.box(V(e * 0.29 - 0.03, -0.03, 0), V(e * 0.29 + 0.03, 0.03, 0.8), 0.006) for e in (-1, 1)] + [q.box(V(-0.36, -0.035, 0.76), V(0.36, 0.035, 0.83), 0.01)] + [q.box(V(e * 0.29 - 0.035, -0.16, 0), V(e * 0.29 + 0.035, 0.16, 0.05), 0.006) for e in (-1, 1)], turn=20)
    d('gold', lambda q: K.hoop(q, [(0.0, 0.035), (0.06, 0.03), (0.08, 0.018), (0.2, 0.012), (0.225, -0.015), (0.215, -0.025), (0.0, -0.005)], V(0, -0.0, 0.42), axis=-Y, seg=26))
    d('rope', lambda q: [q.cyl(V(e * 0.12, 0, 0.7), 0.008, 0.18, seg=5) for e in (-1, 1)])
    d('red', lambda q: K.letters(q, 'ETEN!', facing(V(0, -0.036, 0.795), -Y), 0.055, 0.008, 0.002))

    def shouter(d, p, k):
        fr = Matrix.Translation(V(0, -0.1, 0.6)) @ Matrix.Rotation(math.radians(-38), 4, 'X')
        d('yellow', lambda q: into(q, lambda s: K.hoop(s, [(0.028, 0.0), (0.038, 0.0), (0.125, 0.27), (0.115, 0.275)], V(0, 0, 0), axis=-Y, seg=18), fr))
        d('red', lambda q: into(q, lambda s: K.torus(s, V(0, -0.27, 0), 0.12, 0.012, axis=Y, seg=18, ring=6), fr))
    p, d = stand('crate', 'wood', -1.72, -1.72, (0.24, 0.2), 0.3, lambda q: [q.box(V(-0.24, -0.2, 0.02 + 0.095 * j), V(0.24, 0.2, 0.1 + 0.095 * j), 0.004) for j in range(3)] + [q.box(V(e * 0.2 - 0.03, -0.205, 0), V(e * 0.2 + 0.03, 0.205, 0.3), 0) for e in (-1, 1)], turn=12, at=False)
    d('red', lambda q: K.letters(q, 'NU!', facing(V(0, -0.206, 0.15), -Y), 0.11, 0.008, 0.004))
    K_ = dict(host=p, z=GZ + GAP + 0.3)
    folk('shouter', 'c_pink', 'c_plum', -1.72, -1.72, 165, 0.56, 'hair_b', 'tails', ((-0.09, -0.24, 0.62), (0.1, -0.2, 0.6)), wear(shouter), **K_)

    # the captain, on loan from the bedroom
    def captain(d, p, k):
        paper_hat(d, p, k)
        d('black', lambda q: [q.blob(V(e * 0.034, -0.082, 0.585), (0.044, 0.014, 0.012), seg=10, rings=5) for e in (-1, 1)] and q.cyl(V(-0.032, -0.083, 0.64), 0.026, 0.012, axis=Y, seg=12))
        d('red', lambda q: q.tube([V(-0.09, -0.06, 0.46), V(0, -0.105, 0.37), V(0.09, -0.08, 0.27)], [0.024] * 3, seg=6))
    folk('captain', 'c_blue', 'c_blue', 0.42, -1.62, 170, 0.56, 'hair', 'tails', ((-0.17, -0.12, 0.4), (0.14, -0.24, 0.6)), wear(captain, sword((0.14, -0.24, 0.6), (0.24, -0.5, 0.95))))
    # the siege engine: a wooden spoon on wheels, and what it throws
    p, d = stand('catapult', 'wood_b', 2.72, -1.42, (0.34, 0.26), 0.5, lambda q: [q.box(V(e * 0.2 - 0.035, -0.34, 0.1), V(e * 0.2 + 0.035, 0.34, 0.17), 0.006) for e in (-1, 1)] + [q.box(V(-0.2, u - 0.03, 0.1), V(0.2, u + 0.03, 0.17), 0.006) for u in (-0.3, 0.0, 0.3)] + [q.box(V(e * 0.2 - 0.03, 0.02, 0.15), V(e * 0.2 + 0.03, 0.08, 0.5), 0.006) for e in (-1, 1)] + [q.box(V(-0.23, 0.02, 0.44), V(0.23, 0.08, 0.5), 0.006)], turn=128, at=(0.0, 0.05, 0.5))
    d('wood', lambda q: q.tube([V(0, 0.02, 0.17), V(0, -0.36, 0.33)], [0.022, 0.02], seg=7).blob(V(0, -0.44, 0.36), (0.085, 0.11, 0.03), seg=12, rings=6))
    heap(d, (0, -0.44, 0.4), 0.05, 7, 0.032)
    d('slide_b', lambda q: [q.cyl(V(e * 0.27, u, 0.09), 0.09, 0.05, axis=X, seg=14) for e in (-1, 1) for u in (-0.24, 0.24)])
    d('rope', lambda q: [K.torus(q, V(0, 0.02 + 0.0 * j, 0.17 + 0.02 * j), 0.03, 0.009, seg=8, ring=5) for j in range(3)])

    def gunner(d, p, k):
        colander(d, p, k)
        heap(d, (0.0, -0.2, 0.42), 0.05, 6, 0.028)
    folk('gunner', 'c_green', 'denim', 3.3, -1.92, 128, 0.52, 'hair_d', 'short', ((-0.07, -0.18, 0.4), (0.07, -0.18, 0.4)), wear(gunner))
    p, d = stand('ammunition', 'metal', 3.62, -1.18, (0.17, 0.17), 0.3, lambda q: q.lathe([(0.0, 0.0), (0.12, 0.0), (0.155, 0.23), (0.165, 0.235), (0.145, 0.235), (0.115, 0.03), (0, 0.025)], seg=18), at=(0, 0, 0.32))
    d('sprout', lambda q: q.blob(V(0, 0, 0.22), (0.135, 0.135, 0.06), seg=12, rings=5))
    heap(d, (0, 0, 0.26), 0.1, 14, 0.033)

    # the smallest has started
    def baby(d, p, k):
        napkin('c_cream')(d, p, k)
        heap(d, (0.0, -0.09, 0.735), 0.05, 4, 0.03)
        d('steel', lambda q: K.bar(q, V(0.15, -0.18, 0.4), V(0.17, -0.22, 0.62), 0.012))
    p, d = stand('high_chair', 'wood', 2.62, -2.62, (0.19, 0.19), 0.92, lambda q: [K.bar(q, V(e * 0.18, u * 0.17, 0), V(e * 0.12, u * 0.11, 0.42), 0.035) for e in (-1, 1) for u in (-1, 1)] + [q.box(V(-0.15, -0.14, 0.4), V(0.15, 0.15, 0.44), 0.008), q.box(V(-0.15, 0.12, 0.43), V(0.15, 0.155, 0.72), 0.01), q.box(V(-0.19, -0.3, 0.55), V(0.19, -0.13, 0.575), 0.008)] + [q.box(V(e * 0.16 - 0.012, -0.28, 0.53), V(e * 0.16 + 0.012, 0.14, 0.56), 0) for e in (-1, 1)], turn=-90, at=(0, 0.02, 0.95))
    human_on(p, V(2.62, -2.62, GZ + GAP + 0.43), -90, 'c_orange', 'down', trousers='c_blue', hair='hair_b', arms=((-0.12, -0.2, 0.2), (0.16, -0.12, 0.42)), size=0.82)
    heap(d, (0.02, -0.21, 0.6), 0.06, 7, 0.024)
    heap(d, (0.0, 0.03, 0.835), 0.04, 3, 0.026)
    # the dog has read the menu
    p, d = pet_on('dog', 'dog', 2.05, -3.2, 178, 0.78, S.at(2.05, -3.2), GZ, look_=-20)
    d('c_red', lambda q: K.torus(q, V(0, 0, 0.36), 0.085, 0.016, seg=16, ring=6))

    # the banner
    def banner(q):
        for e in (-1, 1):
            q.cyl(V(e * 0.62, 0, 0.55), 0.02, 1.1, seg=8)
    p, d = stand('banner', 'wood_b', 3.85, -2.95, (0.64, 0.17), 1.1, banner, turn=-18, at=(-0.62, 0, 1.1))
    d('cloth', lambda q: K.sheet(q, [[V(-0.61 + 1.22 * i / 14, 0.02 * math.sin(i * 0.9), z_ - 0.03 * math.sin(PI * i / 14)) for z_ in (0.6, 0.85, 1.07)] for i in range(15)], 0.01))
    d('red', lambda q: [K.letters(q, c, facing(V(-0.4 + 0.2 * i, -0.024 + 0.02 * math.sin((3 + 2.1 * i) * 0.9), 0.815), -Y) @ Matrix.Rotation((-0.1, 0.08, -0.04, 0.1, 0)[i], 4, 'Z'), 0.24, 0.012, 0.01, curve=2) for i, c in enumerate('ETEN!')])
    d('red', lambda q: [K.letters(q, c, facing(V(0.22 - 0.22 * i, 0.03 + 0.02 * math.sin((7 - 2.4 * i) * 0.9), 0.815), Y), 0.24, 0.012, 0.01, curve=2) for i, c in enumerate('NU!')])
    d('c_blue', lambda q: [q.box(V(e * 0.62 - 0.05, -0.05, 0), V(e * 0.62 + 0.05, 0.05, 0.06), 0.01) for e in (-1, 1)])

    # one of them has brought the alarm clock
    def clock(d, p, k):
        o = V(0, -0.24, 0.44)
        d('red', lambda q: q.cyl(o, 0.09, 0.06, axis=Y, seg=20).blob(o + V(-0.06, 0, 0.1), (0.035, 0.035, 0.03), seg=8, rings=5).blob(o + V(0.06, 0, 0.1), (0.035, 0.035, 0.03), seg=8, rings=5))
        d('white', lambda q: q.cyl(o + V(0, -0.031, 0), 0.075, 0.006, axis=Y, seg=20))
        d('black', lambda q: q.box(o + V(-0.005, -0.04, 0), o + V(0.005, -0.033, 0.055), 0).box(o + V(0, -0.04, -0.005), o + V(0.04, -0.033, 0.005), 0))
    folk('alarm', 'c_plum', 'denim', -3.05, -2.15, 150, 0.5, 'hair', 'long', ((-0.1, -0.2, 0.44), (0.1, -0.2, 0.44)), wear(clock))


def pet_on(name, kind, x, y, turn, k, host, z, **kw):
    return R.pet(B, name, kind, V(x, y, z + GAP), turn, k, host, **kw)


def left_side():
    # the peace talks: what do they want for coming down?
    x, y = -3.62, 0.1
    p, d = stand('peace_table', 'wood', x, y, (0.26, 0.2), 0.4, lambda q: [q.box(V(-0.26, -0.2, 0.36), V(0.26, 0.2, 0.4), 0.01)] + [q.box(V(e * 0.2 - 0.02, u * 0.15 - 0.02, 0), V(e * 0.2 + 0.02, u * 0.15 + 0.02, 0.37), 0) for e in (-1, 1) for u in (-1, 1)], turn=90, at=(0.17, 0.08, 0.4))
    d('white', lambda q: q.box(V(-0.16, -0.14, 0.4), V(0.0, 0.08, 0.406), 0, Matrix.Rotation(0.15, 4, 'Z')))
    d('black', lambda q: [q.box(V(-0.13, -0.11 + 0.045 * j, 0.406), V(-0.03 - 0.02 * (j % 2), -0.1 + 0.045 * j, 0.408), 0, Matrix.Rotation(0.15, 4, 'Z')) for j in range(4)], True)
    d('wood_b', lambda q: q.box(V(0.02, 0.1, 0.4), V(0.24, 0.17, 0.46), 0.004))
    d('paint', lambda q: K.letters(q, 'VREDE', facing(V(0.13, 0.099, 0.43), -Y), 0.038, 0.004, 0.001, curve=2), True)

    def lawyer(d, p, k):
        specs(d, p, k)
        d('white', lambda q: q.prism([V(-0.04, -0.115, 0.5), V(0.04, -0.115, 0.5), V(0, -0.135, 0.38)], -Y * 0.01))
        d('red', lambda q: q.prism([V(-0.015, -0.13, 0.49), V(0.015, -0.13, 0.49), V(0.025, -0.165, 0.3), V(0, -0.17, 0.26), V(-0.025, -0.165, 0.3)], -Y * 0.008))
        d('leather', lambda q: q.box(V(0.1, -0.13, 0.12), V(0.17, 0.13, 0.32), 0.015).tube([V(0.135, -0.05, 0.31), V(0.135, -0.04, 0.36), V(0.135, 0.04, 0.36), V(0.135, 0.05, 0.31)], [0.01] * 4, seg=5))
    folk('negotiator', 'navy', 'navy', x, y - 0.62, 180, 0.54, 'hair_d', 'bun', ((-0.13, -0.2, 0.36), (0.14, -0.02, 0.34)), wear(lawyer))

    def envoy(d, p, k):
        d('wood_b', lambda q: q.cyl(V(-0.19, -0.13, 0.66), 0.012, 0.75, seg=6))
        d('white', lambda q: K.sheet(q, [[V(-0.19 - 0.03 * i, -0.13 + 0.018 * math.sin(i * 1.1), z_) for z_ in (0.8, 0.9, 1.02)] for i in range(10)], 0.008))
        d('c_cream', lambda q: [q.blob(V(e * 0.06, -0.05, 0.03), (0.058, 0.1, 0.045), seg=9, rings=6) for e in (-1, 1)])
        tie_on_head(d, p, k)
    folk('envoy', 'c_green', 'c_cream', x, y + 0.68, 0, 0.78, 'hair', 'short', ((-0.19, -0.13, 0.42), (0.12, -0.2, 0.36)), wear(envoy))
    # the tyre, which the cat got in the settlement
    c = V(-2.45, 1.35, 2.75)
    f = Fine()
    for a, b in (((-0.13, -0.43, -0.43), (0.13, 0.43, -0.24)), ((-0.12, -0.43, 0.24), (0.12, 0.43, 0.43)), ((-0.125, -0.43, -0.26), (0.125, -0.25, 0.26)), ((-0.125, 0.25, -0.26), (0.125, 0.43, 0.26))):
        f.px.box(c + V(*a), c + V(*b), 0)
    f.px.box(c + V(-0.05, -0.05, 0.4), V(c.x + 0.05, c.y + 0.05, PZ0 - 0.09 - GAP), 0)
    f.look(lambda q: K.torus(q, c, 0.33, 0.1, axis=X, seg=26, ring=10))
    t = part('tyre_swing', 'rubber', f)
    scr(t, c + V(-0.12, 0, 0.36), -X, True)
    deco(t, 'rope', Shape().cyl(V(c.x, c.y, (c.z + 0.3 + PZ0 - 0.09) / 2), 0.018, PZ0 - 0.09 - c.z - 0.3, seg=7).cyl(c + V(0, 0, 0.33), 0.118, 0.05, seg=10))
    deco(t, 'steel', Shape().box(c + V(-0.12, -0.05, 0.31), c + V(-0.07, 0.05, 0.41), 0.01))
    K.cat(B, 'cat', c + V(0, 0, -0.232), -90, 'cat', 'white', 'curl', 0.85)
    # headquarters
    x, y = -3.72, 2.5
    f = Fine()
    f.px.prism([V(x - 0.62, y - 0.55, GZ + GAP), V(x - 0.62, y + 0.55, GZ + GAP), V(x - 0.62, y, GZ + 1.02)], X * 1.24)

    def tent(q):
        for e in (-1, 1):
            K.sheet(q, [[V(x - 0.62 + 1.24 * i / 8, y + e * (0.55 * (1 - t) + 0.02 * math.sin(3 * t + i)) , GZ + GAP + 0.98 * t - 0.03 * math.sin(PI * i / 8) * t) for t in (0, 0.33, 0.66, 1.0)] for i in range(9)], 0.012)
    f.look(tent)
    p = part('headquarters', 'cloth', f)
    n = V(0, -0.98, 0.55).normalized()
    scr(p, V(x + 0.3, y - 0.275, GZ + 0.52), n, True)
    st = Shape()
    for e in (-1, 1):
        st.cyl(V(x + e * 0.63, y, GZ + 0.55), 0.018, 1.08, seg=6)
    deco(p, 'wood_b', st)
    tf = K.frame(V(x - 0.18, y - 0.275 - 0.012, GZ + 0.52), X, n.cross(X), n)
    decal(deco(p, 'red', K.letters(Shape(), 'HQ', tf, 0.26, 0.012, 0.012)))
    sp = Shape()
    for i in range(4):
        for e, t in ((1, 0.3), (1, 0.7)):
            u = x - 0.45 + 0.3 * i
            sp.cyl(V(u, y + 0.55 * (1 - t) + 0.012, GZ + 0.98 * t), 0.06, 0.05, axis=V(0, 0.98, 0.55), seg=14)
    decal(deco(p, 'c_blue', sp))

    # the line to the enemy
    def operator(d, p, k):
        d('metal', lambda q: q.cyl(V(0.1, -0.06, 0.63), 0.04, 0.09, axis=X, seg=12))
        d('white', lambda q: q.box(V(-0.22, -0.22, 0.36), V(-0.04, -0.2, 0.5), 0.002))
        d('c_blue', lambda q: q.box(V(-0.2, -0.224, 0.39), V(-0.06, -0.22, 0.4), 0).box(V(-0.2, -0.224, 0.43), V(-0.1, -0.22, 0.44), 0))
    folk('operator', 'c_red', 'denim', -0.68, -1.3, 150, 0.52, 'hair', 'short', ((-0.12, -0.2, 0.42), (0.11, -0.08, 0.6)), wear(operator))


def right_side():
    # number seven sprouts, seven times pizza: the courier's scooter is the Merel (blackbird)
    x, y = 3.95, 0.35
    p, d = stand('scooter', 'scooter', x, y, (0.2, 0.55), 0.5, lambda q: (q.box(V(-0.1, -0.12, 0.13), V(0.1, 0.42, 0.17), 0.02), q.blob(V(0, 0.3, 0.3), (0.13, 0.25, 0.13), seg=14, rings=8), K.sheet(q, [[V(0.17 * u, -0.27 - 0.05 * t + 0.05 * abs(u), 0.15 + 0.42 * t) for t in (0, 0.5, 1)] for u in (-1, -0.5, 0, 0.5, 1)], 0.02), q.blob(V(0, -0.42, 0.24), (0.06, 0.15, 0.05), seg=10, rings=6)), turn=16, at=(0, 0.1, 0.5))
    d('rubber', lambda q: [K.torus(q, V(0, u, 0.13), 0.1, 0.035, axis=X, seg=18, ring=8) for u in (-0.42, 0.4)])
    d('metal', lambda q: [q.cyl(V(0, u, 0.13), 0.07, 0.05, axis=X, seg=12) for u in (-0.42, 0.4)] + [q.tube([V(0, -0.42, 0.13), V(0, -0.33, 0.62)], [0.02, 0.018], seg=7), q.tube([V(-0.2, -0.27, 0.67), V(0, -0.33, 0.65), V(0.2, -0.27, 0.67)], [0.014] * 3, seg=6)])
    d('lamp', lambda q: q.cyl(V(0, -0.385, 0.57), 0.045, 0.03, axis=Y, seg=14))
    d('black', lambda q: q.box(V(-0.09, 0.02, 0.41), V(0.09, 0.34, 0.47), 0.025).blob(V(-0.21, -0.265, 0.67), (0.04, 0.018, 0.018), seg=7, rings=5).blob(V(0.21, -0.265, 0.67), (0.04, 0.018, 0.018), seg=7, rings=5))
    d('paint', lambda q: [K.letters(q, 'MEREL', facing(V(e * 0.131, 0.28, 0.315), X * e), 0.055, 0.006, 0.002) for e in (-1, 1)])
    g = at_(V(x, y, GZ + GAP), 16)
    q, d = K.thing(B, 'pizza_box', 'c_red', g @ V(0, 0.47, 0.47 + GAP), (0.18, 0.17), 0.3, lambda s: s.box(V(-0.18, -0.17, 0), V(0.18, 0.17, 0.3), 0.02), p, 16, 0.0, None, Z, GAP)
    d('paint', lambda s: [K.letters(s, 'PIZZA', facing(V(e * 0.181, 0, 0.17), X * e), 0.075, 0.007, 0.003) for e in (-1, 1)] + [K.letters(s, '7', facing(V(0, 0.171, 0.15), Y), 0.17, 0.007, 0.006)])

    def courier(d, p, k):
        d('red', lambda q: q.blob(V(0, 0.012, 0.67), (0.1, 0.1, 0.085), seg=16, rings=8))
        d('white', lambda q: q.box(V(-0.012, -0.09, 0.69), V(0.012, 0.115, 0.765), 0.004))
        d('card', lambda q: [q.box(V(-0.16 + 0.01 * (j % 2), -0.42, 0.36 + 0.043 * j), V(0.15 + 0.01 * (j % 2), -0.12, 0.396 + 0.043 * j), 0.004) for j in range(5)])
        d('c_red', lambda q: [q.box(V(-0.08, -0.424, 0.37 + 0.043 * j), V(0.08, -0.419, 0.385 + 0.043 * j), 0) for j in range(5)])
    folk('courier', 'scooter', 'navy', 3.42, 1.42, -105, 0.76, 'hair', 'short', ((-0.13, -0.24, 0.34), (0.13, -0.24, 0.34)), wear(courier))
    # room service: up go the pizzas
    c = V(2.98, 0.95, 3.15)
    f = Fine()
    f.px.box(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 0.42), 0)
    f.look(lambda q: q.lathe([(0.0, 0.0), (0.11, 0.0), (0.15, 0.2), (0.16, 0.205), (0.14, 0.205), (0.105, 0.03), (0, 0.025)], c, seg=18))
    p = part('bucket', 'c_blue', f)
    scr(p, c + V(0.155, 0, 0.13), X, True)
    deco(p, 'card', Shape().box(c + V(-0.1, -0.11, 0.12), c + V(0.1, 0.11, 0.3), 0.004, None))
    deco(p, 'c_red', Shape().box(c + V(-0.104, -0.114, 0.18), c + V(0.104, 0.114, 0.2), 0).box(c + V(-0.104, -0.114, 0.24), c + V(0.104, 0.114, 0.26), 0))
    deco(p, 'rope', Shape().tube([c + V(0, -0.15, 0.2), c + V(0, -0.08, 0.36), c + V(0, 0, 0.42), c + V(0, 0.08, 0.36), c + V(0, 0.15, 0.2)], [0.01] * 5, seg=5).cyl(V(c.x, c.y, (c.z + 0.42 + 5.32) / 2), 0.01, 5.32 - c.z - 0.42, seg=5))
    f = Fine()
    f.px.box(V(BX1 + 0.12 + GAP, c.y - 0.17, 5.22), V(3.12, c.y + 0.17, 5.56), 0)
    f.look(lambda q: q.box(V(BX1 + 0.12 + GAP, c.y - 0.05, 5.42), V(3.1, c.y + 0.05, 5.5), 0.008).box(V(BX1 + 0.12 + GAP, c.y - 0.12, 5.26), V(2.78, c.y + 0.12, 5.52), 0.008))
    h = part('hoist', 'wood_b', f)
    anchor(H2['q'], V(BX1 + 0.12, c.y, (QZ0 + QZ) / 2), X)
    scr(h, V(3.1, c.y, 5.46), X, True)
    deco(h, 'metal', Shape().cyl(V(c.x, c.y, 5.36), 0.055, 0.04, axis=Y, seg=16))
    # Oma has chosen a side, and is knitting it a ladder
    x, y = 4.1, 2.25
    p, d = stand('oma', 'wood_b', x, y, (0.24, 0.2), 0.86, lambda q: [q.box(V(-0.17, -0.17, 0.2), V(0.17, 0.15, 0.24), 0.01), q.box(V(-0.17, 0.12, 0.22), V(0.17, 0.155, 0.62), 0.02)] + [K.bar(q, V(e * 0.17, -0.2, 0.04), V(e * 0.17, 0.2, 0.04), 0.03) for e in (-1, 1)] + [K.bar(q, V(e * 0.17, u * 0.13, 0.04), V(e * 0.17, u * 0.13, 0.22 if u > 0 else 0.4), 0.025) for e in (-1, 1) for u in (-1, 1)] + [K.bar(q, V(e * 0.17, -0.14, 0.4), V(e * 0.17, 0.14, 0.42), 0.03) for e in (-1, 1)], turn=65, at=(0, 0.05, 0.8))
    human_on(p, V(x, y, GZ + GAP + 0.24), 65, 'c_plum', trousers='c_plum', hair='hair_c', style='bun', arms=((-0.06, -0.19, 0.18), (0.06, -0.19, 0.18)), nod=12)
    d('steel', lambda q: [K.bar(q, V(e * 0.09, -0.2, 0.46), V(-e * 0.03, -0.27, 0.38), 0.01) for e in (-1, 1)])
    d('c_pink', lambda q: [q.tube([V(e * 0.07, -0.21, 0.4), V(e * 0.075, -0.33, 0.25), V(e * 0.08, -0.36, 0.05), V(e * 0.08, -0.5, 0.02), V(e * 0.08, -0.95, 0.018)], [0.013] * 5, seg=5) for e in (-1, 1)] + [q.tube([V(-0.075, u, z_), V(0.075, u, z_)], [0.013] * 2, seg=5) for u, z_ in ((-0.26, 0.33), (-0.345, 0.2), (-0.365, 0.08), (-0.5, 0.025), (-0.62, 0.025), (-0.74, 0.025), (-0.86, 0.025), (-0.95, 0.025))])
    d('c_pink', lambda q: q.blob(V(0.27, -0.12, 0.09), (0.09, 0.09, 0.09), seg=12, rings=8))


def behind(H):
    # the vegetable garden: there's a choice of sprouts
    for i, x in enumerate((1.42, 3.23)):
        y = 2.95
        p, d = stand('vegetable_bed', 'wood_b', x, y, (0.64, 0.3), 0.2, lambda q: [q.box(V(-0.64, e * 0.28 - 0.025, 0), V(0.64, e * 0.28 + 0.025, 0.2), 0.008) for e in (-1, 1)] + [q.box(V(e * 0.615 - 0.025, -0.28, 0), V(e * 0.615 + 0.025, 0.28, 0.2), 0.008) for e in (-1, 1)], at=False)
        d('soil_b', lambda q: q.box(V(-0.6, -0.26, 0.02), V(0.6, 0.26, 0.17), 0.02))
        d('leaf', lambda q: [K.leaf(q, V(u, v, 0.17), V(math.cos(a), math.sin(a), 0.9) * 0.1, V(-math.sin(a), math.cos(a), 0) * 0.035, 0.01) for u, v in ((-0.02, 0.05), (0.03, -0.14), (-0.54, -0.12), (0.54, 0.1)) for a in K.span(0, 5.2, 5)])
        bed = p
        for j, u in enumerate((-0.31, 0.31)):
            hh = 0.62 + 0.06 * ((i + 2 * j) % 3)

            def plant(q):
                q.cyl(V(0, 0, hh / 2), 0.022, hh, seg=7)
            q, e = K.thing(B, 'sprout_plant', 'leaf_c', V(x + u, y, GZ + GAP + 0.2 + GAP), (0.17, 0.17), hh + 0.06, plant, bed, 30 * j + 50 * i, 0.0, None, Z, GAP)
            e('sprout', lambda s: [sprout(s, (0.05 * math.cos(a), 0.05 * math.sin(a), 0.1 + 0.022 * t), 0.03) for t, a in enumerate(K.span(0, 6.28 * 3.4, 17))])
            e('leaf_b', lambda s: [K.leaf(s, V(0, 0, hh - 0.02), V(math.cos(a), math.sin(a), 0.35) * 0.23, V(-math.sin(a), math.cos(a), 0) * 0.09, 0.02) for a in K.span(0, 5.5, 7)] + [s.blob(V(0, 0, hh), (0.07, 0.07, 0.055), seg=9, rings=5)])

    def rabbit_sign(d):
        d('wood_b', lambda q: q.cyl(V(0.17, -0.1, 0.42), 0.012, 0.75, seg=6))
        d('white', lambda q: q.box(V(-0.06, -0.125, 0.68), V(0.4, -0.108, 0.96), 0.004))
    p, d = pet_on('protest_rabbit', 'rabbit', 2.325, 3.05, 180, 0.95, S.at(2.325, 3.05), GZ, arms=((-0.12, -0.14, 0.24), (0.17, -0.1, 0.32)))
    rabbit_sign(d)
    d('red', lambda q: [K.letters(q, t, facing(V(0.17, -0.126, z_), -Y), 0.075, 0.007, 0.003) for t, z_ in (('MEER', 0.88), ('WORTEL', 0.76))])

    # the great escape, out of the bedroom window and down the sheets
    x, y = (AX0 + AX1) / 2, AY1 + 0.17
    f = Fine()
    f.px.box(V(x - 0.17, y - 0.1, 2.55), V(x + 0.17, y + 0.22, PZ - 0.3), 0)
    f.px.box(V(x - 0.1, y - 0.1, PZ - 0.32), V(x + 0.1, y + 0.1, PZ + 0.4), 0)

    def rope(q):
        zs = K.span(2.3, PZ + 0.42, 7)
        for j, (a, b) in enumerate(zip(zs, zs[1:])):
            q.tube([V(x, y, a), V(x + 0.02, y, a + 0.05), V(x, y, (a + b) / 2), V(x - 0.02, y, b - 0.05), V(x, y, b)], [0.025, 0.06, 0.05, 0.06, 0.025], seg=8)
            q.blob(V(x, y, b), (0.05, 0.05, 0.04), seg=8, rings=5)
        q.tube([V(x, y, PZ + 0.4), V(x, y - 0.12, PZ + 0.46), V(x, y - 0.3, PZ + 0.4)], [0.04, 0.045, 0.04], seg=7)
    f.look(rope)
    p = part('escape', 'cloth', f)
    deco(p, 'c_blue', Shape().tube([V(x, y, 2.98), V(x + 0.02, y, 3.03), V(x, y, 3.12), V(x - 0.02, y, 3.21), V(x, y, 3.24)], [0.03, 0.064, 0.055, 0.064, 0.03], seg=8))
    H3 = K.human(B, p, at_(V(x, y + 0.13, 3.05), 0, 1.05), 'c_orange', 'down', 8, 'navy', 'hair_b', 'skin', ((-0.03, -0.14, 0.42), (0.03, -0.14, 0.3)), 'short', 'c_cream', -30)
    into_h = lambda m, fn: deco(p, m, into(Shape(), fn, H3))
    into_h('c_red', lambda q: K.torus(q, V(0, 0.01, 0.425), 0.086, 0.013, seg=16, ring=5))
    scr(p, V(x, y + 0.235, 3.23), Y, True)

    # where somebody has been waiting for exactly this
    def torch(d, p, k):
        d('black', lambda q: q.cyl(V(0.12, -0.24, 0.5), 0.025, 0.12, axis=V(0, -1, 0.9), seg=9))
        d('lamp', lambda q: q.cyl(V(0.12, -0.295, 0.55), 0.036, 0.03, axis=V(0, -1, 0.9), seg=12))
        d('c_blue', lambda q: q.blob(V(0, 0.01, 0.675), (0.094, 0.092, 0.06), seg=14, rings=7).blob(V(0, -0.09, 0.665), (0.055, 0.055, 0.01), seg=9, rings=4))
    folk('guard', 'yellow', 'denim', x + 0.1, 3.12, 5, 0.5, 'hair_d', 'long', ((-0.15, -0.06, 0.28), (0.12, -0.2, 0.46)), wear(torch))
    # the rubber duck has stayed out of it
    p, d = stand('water_butt', 'wood', -0.72, 2.95, (0.2, 0.2), 0.62, lambda q: q.lathe([(0.0, 0.0), (0.16, 0.0), (0.2, 0.28), (0.17, 0.58), (0.15, 0.58), (0.16, 0.5), (0, 0.48)], seg=20))
    d('steel', lambda q: [K.torus(q, V(0, 0, z_), r_, 0.012, seg=22, ring=5) for z_, r_ in ((0.1, 0.182), (0.45, 0.192))])
    d('glass', lambda q: q.cyl(V(0, 0, 0.52), 0.155, 0.01, seg=18))
    ducky(d, 0.42, (0.03, 0.02, 0.5), 150)
    # the gnome is on the children's side, but sent
    p, d = stand('gnome', 'c_blue', 0.35, 3.12, (0.17, 0.17), 0.6, lambda q: q.lathe([(0.0, 0.0), (0.1, 0.0), (0.12, 0.1), (0.08, 0.26), (0.0, 0.28)], seg=14), turn=170, at=(0, 0.02, 0.6))
    d('skin', lambda q: q.blob(V(0, -0.01, 0.31), (0.07, 0.07, 0.07), seg=12, rings=7).blob(V(0, -0.085, 0.31), (0.02, 0.02, 0.02), seg=7, rings=5))
    d('white', lambda q: q.blob(V(0, -0.055, 0.235), (0.07, 0.05, 0.08), seg=10, rings=7))
    d('red', lambda q: q.cyl(V(0, 0.0, 0.46), 0.085, 0.24, r2=0.006, seg=14))
    d('black', lambda q: [q.blob(V(e * 0.028, -0.072, 0.33), (0.008, 0.006, 0.01), seg=5, rings=4) for e in (-1, 1)])


H2 = {}


def up_there():
    # this ladder is one size too small, and so is he
    x, y = -1.42, -0.86
    f = Fine()
    f.px.box(V(x - 0.2, y - 0.2, GZ + GAP), V(x + 0.2, y + 0.24, 3.5), 0)
    f.look(lambda q: [K.bar(q, V(x + e * 0.16, y - 0.16, GZ + GAP), V(x + e * 0.13, y + 0.26, 2.85), 0.04) for e in (-1, 1)] + [K.bar(q, V(x - 0.16, y - 0.16 + 0.42 * t, GZ + 1.05 * t), V(x + 0.16, y - 0.16 + 0.42 * t, GZ + 1.05 * t), 0.035) for t in (0.14, 0.32, 0.5, 0.68, 0.86)])
    p = part('short_ladder', 'wood', f)
    anchor(S.at(x, y), V(x, y, GZ), Z)
    scr(p, V(x, y - 0.2, GZ + 0.62), -Y, True)
    deco(p, 'c_blue', Shape().box(V(x - 0.1, y - 0.2, GZ + 0.53), V(x + 0.1, y + 0.1, GZ + 0.71), 0.015))
    M = at_(V(x, y + 0.14, 2.74), 180, 0.95)
    E_ = K.human(B, p, M, 'c_red', 'down', 0, 'denim', 'hair_b', 'skin', ((-0.06, -0.12, 0.62), (0.17, -0.06, 0.6)), 'short', 'black', -20)
    deco(p, 'c_plum', into(Shape(), lambda q: q.box(V(-0.08, 0.08, 0.08), V(0.08, 0.17, 0.28), 0.025), E_))
    # the owl works nights
    x, y, z = (AX0 + AX1) / 2, AY0 - 0.02, PZ + GAP + AH + AR + 0.18
    p, d = K.thing(B, 'owl', 'nut_b', V(x, y, z), (0.17, 0.17), 0.46, lambda q: q.blob(V(0, 0.02, 0.17), (0.13, 0.12, 0.17), seg=14, rings=9).blob(V(0, 0, 0.34), (0.12, 0.105, 0.1), seg=14, rings=8).blob(V(0, 0.12, 0.03), (0.06, 0.05, 0.1), seg=8, rings=5), None, 8, 0.0, None, Z, GAP)
    d('pale', lambda q: q.blob(V(0, -0.05, 0.15), (0.085, 0.07, 0.12), seg=11, rings=7).blob(V(-0.045, -0.08, 0.35), (0.045, 0.03, 0.045), seg=10, rings=6).blob(V(0.045, -0.08, 0.35), (0.045, 0.03, 0.045), seg=10, rings=6))
    d('black', lambda q: [q.box(V(e * 0.045 - 0.03, -0.116, 0.348), V(e * 0.045 + 0.03, -0.1, 0.356), 0) for e in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.11, 0.32), 0.016, 0.04, axis=V(0, -0.5, -1), r2=0.002, seg=6).blob(V(-0.05, -0.07, 0.01), (0.03, 0.04, 0.014), seg=7, rings=4).blob(V(0.05, -0.07, 0.01), (0.03, 0.04, 0.014), seg=7, rings=4))
    d('c_red', lambda q: (K.torus(q, V(0, 0.0, 0.345), 0.125, 0.011, axis=Y, seg=20, ring=5), q.cyl(V(-0.125, 0, 0.345), 0.05, 0.05, axis=X, seg=12), q.cyl(V(0.125, 0, 0.345), 0.05, 0.05, axis=X, seg=12)))
    # full, thanks to the parents
    c = V(TX - 0.02, TY - 0.36, 6.05)
    f = K.solid(c + V(-0.2, -0.36, 0), c + V(0.2, -0.03, 0.5), lambda q: q.box(c + V(-0.16, -0.3, 0.02), c + V(0.16, -0.03, 0.34), 0.01).prism([c + V(-0.16, -0.3, 0.33), c + V(0.16, -0.3, 0.33), c + V(0, -0.3, 0.47)], Y * 0.27))
    p = part('birdhouse', 'yellow', f)
    scr(p, c + V(0, -0.36, 0.08), -Y, True)
    deco(p, 'c_red', Shape().prism([c + V(-0.2, -0.35, 0.32), c + V(0, -0.35, 0.5), c + V(0, -0.35, 0.47), c + V(-0.2, -0.35, 0.29)], Y * 0.33).prism([c + V(0.2, -0.35, 0.32), c + V(0.2, -0.35, 0.29), c + V(0, -0.35, 0.47), c + V(0, -0.35, 0.5)], Y * 0.33))
    deco(p, 'black', Shape().cyl(c + V(0, -0.302, 0.3), 0.05, 0.01, axis=Y, seg=16))
    deco(p, 'wood_b', Shape().box(c + V(-0.13, -0.31, 0.16), c + V(0.13, -0.3, 0.235), 0.003).box(c + V(-0.06, -0.36, 0.03), c + V(0.06, -0.29, 0.13), 0.01))
    text(p, 'paint', 'VOL', c + V(0, -0.31, 0.198), -Y, 0.055, 0.005, 0.002)
    deco(p, 'c_blue', Shape().blob(c + V(0, -0.31, 0.3), (0.036, 0.04, 0.036), seg=9, rings=6))
    deco(p, 'beak', Shape().cyl(c + V(0, -0.36, 0.298), 0.012, 0.04, axis=-Y, r2=0.001, seg=6))
    # last summer's kite
    c = V(0.62, -0.62, 8.35)
    n = V(0.25, -1, 0.35).normalized()
    ex = Z.cross(n).normalized()
    fr = K.frame(c, ex, n.cross(ex), n) @ Matrix.Rotation(0.35, 4, 'Z')
    f = Fine()
    f.px.box(V(-0.3, -0.42, -0.05), V(0.3, 0.32, 0.06), 0, fr)
    f.look(lambda q: q.prism([fr @ V(*v) for v in ((0, -0.5, 0), (0.33, 0.08, 0), (0, 0.38, 0), (-0.33, 0.08, 0))], n * 0.02))
    p = part('kite', 'red', f)
    scr(p, fr @ V(0, 0.06, 0.06), n, True)
    decal(deco(p, 'yellow', Shape().prism([fr @ V(*v) for v in ((0, -0.5, 0.012), (0.33, 0.08, 0.012), (0, 0.08, 0.012))], n * 0.013).prism([fr @ V(*v) for v in ((0, 0.08, 0.012), (0, 0.38, 0.012), (-0.33, 0.08, 0.012))], n * 0.013)))
    deco(p, 'wood_b', Shape().box(V(-0.33, 0.07, 0.02), V(0.33, 0.09, 0.035), 0, fr).box(V(-0.01, -0.5, 0.02), V(0.01, 0.38, 0.035), 0, fr).box(V(-0.08, 0.0, 0.0), V(0.08, 0.13, 0.05), 0.01, fr))
    q = Shape().tube(*K.flowing([fr @ V(0, -0.5, 0.01), fr @ V(0.1, -0.7, 0.04), fr @ V(-0.02, -0.9, 0.1), fr @ V(0.12, -1.1, 0.08)], [0.008] * 4, 4), seg=5)
    deco(p, 'paint', q)
    deco(p, 'c_blue', Shape().blob(fr @ V(0.1, -0.7, 0.04), (0.06, 0.02, 0.03), seg=6, rings=4).blob(fr @ V(-0.02, -0.9, 0.1), (0.06, 0.02, 0.03), seg=6, rings=4).blob(fr @ V(0.12, -1.1, 0.08), (0.06, 0.02, 0.03), seg=6, rings=4))
    # the letterbox
    p, d = stand('letterbox', 'c_red', 4.35, -0.95, (0.17, 0.17), 0.78, lambda q: q.box(V(-0.12, -0.15, 0.48), V(0.12, 0.15, 0.68), 0.02).cyl(V(0, 0, 0.67), 0.12, 0.3, axis=Y, seg=18), turn=60)
    d('wood_b', lambda q: q.box(V(-0.035, -0.035, 0), V(0.035, 0.035, 0.5), 0))
    d('paint', lambda q: (K.letters(q, '7', facing(V(0, -0.152, 0.59), -Y), 0.16, 0.012, 0.008), [K.letters(q, 'GEEN FOLDERS', facing(V(e * 0.121, 0, 0.58), X * e), 0.03, 0.005, 0.001, curve=1) for e in (-1, 1)]))
    d('card', lambda q: [q.box(V(-0.09 + 0.05 * j, -0.21 - 0.02 * (j % 2), 0.7 + 0.012 * j), V(0.0 + 0.05 * j, -0.12, 0.712 + 0.012 * j), 0) for j in range(3)])


def on_deck():
    yf = -1.15

    # a father who fishes for something better
    def angler(d, p, k):
        d('wood_b', lambda q: q.tube(*K.flowing([V(0.1, -0.1, 0.36), V(0.06, -0.55, 0.8), V(0.0, -1.35, 1.18)], [0.016, 0.012, 0.006], 4), seg=6))
        d('paint', lambda q: q.cyl(V(0.0, -1.35, 0.03), 0.004, 2.3, seg=4))
        d('steel', lambda q: K.torus(q, V(0, -1.35, -1.12), 0.035, 0.008, axis=X, seg=10, ring=5, a1=250))
        d('sprout', lambda q: sprout(q, (0.0, -1.35, -1.18), 0.045))
        d('c_cream', lambda q: q.lathe([(0.17, 0.69), (0.165, 0.7), (0.095, 0.705), (0.085, 0.775), (0.0, 0.79)], seg=18))
    folk('angler', 'c_green', 'denim', 1.5, yf - 0.02, 0, 0.78, 'hair', 'short', ((-0.08, -0.2, 0.4), (0.1, -0.12, 0.36)), wear(angler), **on1(1.5, yf))

    # the lookout, armed from the kitchen
    def lookout(d, p, k):
        colander(d, p, k)
        d('black', lambda q: [q.cyl(V(e * 0.035, -0.13, 0.64), 0.03, 0.11, axis=Y, r2=0.022, seg=10) for e in (-1, 1)])
        d('steel', lambda q: q.cyl(V(-0.15, 0.03, 0.3), 0.09, 0.03, axis=X, seg=18).box(V(-0.17, 0.02, 0.36), V(-0.15, 0.05, 0.52), 0.004))
    folk('lookout', 'c_red', 'navy', -0.72, yf, 5, 0.76, 'hair_b', 'long', ((-0.06, -0.19, 0.62), (0.06, -0.19, 0.62)), wear(lookout), **on1(-0.72, yf))

    # the queue for the slide, with arm bands
    def bather(d, p, k):
        d('c_orange', lambda q: [K.torus(q, V(e * 0.155, -0.05, 0.42), 0.042, 0.03, axis=V(e * 0.3, -0.3, 1), seg=12, ring=7) for e in (-1, 1)])
        d('yellow', lambda q: K.torus(q, V(0, 0, 0.26), 0.2, 0.06, seg=20, ring=8))
        ducky(d, 0.5, (0, -0.24, 0.24), 0)
    folk('bather', 'c_blue', 'skin', -2.62, yf, -90, 0.77, 'hair_c', 'short', ((-0.16, -0.1, 0.4), (0.16, -0.1, 0.4)), wear(bather), **on1(-2.62, yf))
    # drawbridge up: the rope ladder, rolled
    p, d = K.thing(B, 'rope_ladder', 'rope', V(0.0, yf + 0.02, PZ + GAP), (0.24, 0.17), 0.3, lambda q: [K.torus(q, V(e * 0.19, 0, 0.14), 0.1, 0.022, axis=X, seg=18, ring=6) for e in (-1, 1)] + [K.torus(q, V(e * 0.19, 0, 0.14), 0.05, 0.02, axis=X, seg=14, ring=6) for e in (-1, 1)], host1(0, yf), 0, 0.0, (0, 0, 0.27), Z, GAP)
    d('wood_b', lambda q: [q.cyl(V(0, 0.1 * math.cos(a), 0.14 + 0.1 * math.sin(a)), 0.016, 0.46, axis=X, seg=6) for a in K.span(0, 5.3, 7)])
    # wellness, under the second hut
    c = V(1.42, 0.62, PZ + GAP)
    f = Fine()
    f.px.box(c + V(-0.65, -0.65, 0), c + V(0.65, 0.65, 0.15), 0)
    for a, b in (((-0.65, -0.65), (0.65, -0.46)), ((-0.65, 0.46), (0.65, 0.65)), ((-0.645, -0.47), (-0.46, 0.47)), ((0.46, -0.47), (0.645, 0.47))):
        f.px.box(c + V(*a, 0.13), c + V(*b, 0.33), 0)
    f.look(lambda q: [K.torus(q, c + V(0, 0, z_), 0.56, 0.085, seg=30, ring=8) for z_ in (0.24,)] + [q.cyl(c + V(0, 0, 0.045), 0.54, 0.09, seg=26)])
    p = part('paddling_pool', 'c_pink', f)
    anchor(host1(c.x, c.y), c - Z * GAP + V(0.0, 0.0, 0), Z)
    scr(p, c + V(0.0, -0.65, 0.22), -Y, True)
    q = Shape()
    K.torus(q, c + V(0, 0, 0.09), 0.56, 0.08, seg=30, ring=8)
    deco(p, 'c_cream', q)
    decal(deco(p, 'glass', Shape().cyl(c + V(0, 0, 0.2), 0.5, 0.06, seg=26)))
    for i, (u, v, t, m, hr) in enumerate(((-0.275, 0.08, 40, 'c_plum', 'hair'), (0.275, -0.06, -50, 'c_orange', 'hair_b'))):
        a = c + V(u, v, 0.15 + GAP)
        q, d = K.thing(B, 'cucumber_mask', m, a, (0.17, 0.17), 0.52, lambda s: s.blob(V(0, 0.02, 0.1), (0.05, 0.05, 0.05), seg=6, rings=4), p, t, 0.0, (0, 0.05, 0.53), Z, GAP)
        E_ = human_on(q, a - V(0, 0, 0.03), t, m, None, 14, hair=hr, style='bun', arms=((-0.17, -0.12, 0.2), (0.17, -0.1, 0.16)))
        dh = lambda m2, fn: deco(q, m2, into(Shape(), fn, E_))
        dh('sprout', lambda s: [s.cyl(V(e * 0.031, -0.084, 0.412), 0.026, 0.01, axis=V(0, -1, 0.15), seg=12) for e in (-1, 1)])
        dh('white', lambda s: K.torus(s, V(0, 0.01, 0.44), 0.08, 0.028, seg=16, ring=7))
    # the bar
    p, d = K.thing(B, 'fridge', 'white', V(1.02, 1.78, PZ + GAP), (0.2, 0.18), 0.72, lambda q: q.box(V(-0.2, -0.16, 0), V(0.2, 0.18, 0.72), 0.035), host1(1.02, 1.78), 160, 0.0, None, Z, GAP)
    d('steel', lambda q: q.box(V(-0.2, -0.166, 0.44), V(0.2, -0.158, 0.45), 0).box(V(0.13, -0.2, 0.5), V(0.155, -0.17, 0.64), 0.006).box(V(0.13, -0.2, 0.25), V(0.155, -0.17, 0.4), 0.006))
    d('red', lambda q: [K.letters(q, 'VAN ONS', facing(V(-0.045, -0.162, 0.57), -Y), 0.044, 0.006, 0.002), K.letters(q, 'AFBLIJVEN', facing(V(-0.045, -0.162, 0.33), -Y), 0.036, 0.006, 0.001)])

    # up top: the enemy is on the line
    def tin_can(d, p, k):
        d('metal', lambda q: q.cyl(V(-0.1, -0.06, 0.63), 0.04, 0.09, axis=X, seg=12))
        ear = at_(V(-0.68, -1.3, GZ + GAP), 150, 0.52 / 0.72) @ V(0.15, -0.06, 0.63)
        back = at_(V(0.86, -0.66, QZ + GAP), -20).inverted()          # folk() is drawn at the origin and then put down
        deco(p, 'paint', Shape().tube([V(-0.15, -0.06, 0.63) * k] + [back @ w for w in (V(0.56, -0.98, 6.04), V(0.3, -1.83, 4.3), ear)], [0.007] * 4, seg=4))
        tie_on_head(d, p, k)
        specs(d, p, k)
    folk('answering', 'c_plum', 'navy', 0.86, -0.66, -20, 0.76, 'hair_d', 'short', ((-0.11, -0.08, 0.6), (0.12, -0.2, 0.5)), wear(tin_can), host=H2['q'], z=QZ)
    rail('railing', (BX0 - 0.03, -0.92), (BX1 + 0.05, -0.92), z=QZ, m='deck')
    # and the answer
    p, d = K.thing(B, 'flag', 'wood_b', V(2.42, -0.62, QZ + GAP), (0.17, 0.17), 1.9, lambda q: q.cyl(V(0, 0, 0.95), 0.022, 1.9, seg=8).box(V(-0.09, -0.09, 0), V(0.09, 0.09, 0.05), 0.01), H2['q'], 0, 0.0, None, Z, GAP)
    wv = lambda u: 0.045 * math.sin(u * 7)
    d('c_red', lambda q: K.sheet(q, [[V(0.02 + u, wv(u), z_ - 0.05 * u) for z_ in (1.32, 1.6, 1.86)] for u in K.span(0, 0.9, 16)], 0.012))
    d('paint', lambda q: [K.letters(q, ch, Matrix.Translation(V(0.2 + 0.24 * i, wv(0.18 + 0.24 * i) - 0.008, 1.57)) @ facing(V(0, 0, 0), V(0.3 * math.cos((0.18 + 0.24 * i) * 7), -1, 0)), 0.26, 0.012, 0.012, curve=2) for i, ch in enumerate('NEE')])
    d('paint', lambda q: [K.letters(q, ch, Matrix.Translation(V(0.7 - 0.24 * i, wv(0.7 - 0.24 * i) + 0.012, 1.57)) @ facing(V(0, 0, 0), V(-0.3 * math.cos((0.7 - 0.24 * i) * 7), 1, 0)), 0.26, 0.012, 0.012, curve=2) for i, ch in enumerate('NEE')])
    # the grown-up who is having the time of his life, on the slide
    pts, _ = K.flowing(SL, [1.0] * len(SL), 5)
    j = 9
    dd = (pts[j + 1] - pts[j - 1]).normalized()
    s_ = dd.cross(Z).normalized()
    u = s_.cross(dd).normalized()
    fr = K.frame(pts[j] + u * 0.03, -s_, -dd, u) if (-s_).cross(-dd).dot(u) > 0 else K.frame(pts[j] + u * 0.03, s_, -dd, u)
    E_ = K.human(B, SLIDE[0], fr, 'c_plum', 'out', 18, 'navy', 'hair', 'skin', ((-0.2, -0.02, 0.5), (0.2, -0.02, 0.5)), 'short', 'black', -12)
    deco(SLIDE[0], 'c_red', into(Shape(), lambda q: K.torus(q, V(0, 0.01, 0.43), 0.086, 0.013, seg=16, ring=5), E_))


def in_the_huts(H):
    z = PZ + GAP
    # the sofa, and a game that has to be finished first
    x, y = -2.6, 0.55
    h = host1(x, y)
    p, d = K.thing(B, 'sofa', 'c_blue', V(x, y, z), (0.6, 0.25), 0.22, lambda q: (q.box(V(-0.6, -0.24, 0.05), V(0.6, 0.25, 0.22), 0.04), q.box(V(-0.6, 0.12, 0.1), V(0.6, 0.26, 0.52), 0.05), q.box(V(-0.64, -0.24, 0.05), V(-0.52, 0.25, 0.36), 0.04), q.box(V(0.52, -0.24, 0.05), V(0.64, 0.25, 0.36), 0.04)), h, 90, 0.0, False, Z, GAP)
    for v, m, hr, st, t in ((-0.285, 'c_orange', 'hair', 'short', 86), (0.285, 'c_green', 'hair_b', 'long', 98)):
        a = V(x + 0.02, y + v, z + 0.22 + GAP)
        q, d = K.thing(B, 'gamer', m, a, (0.17, 0.17), 0.5, lambda s: s.blob(V(0, 0.02, 0.1), (0.05, 0.05, 0.05), seg=6, rings=4), p, 90, 0.0, (0, 0.03, 0.5), Z, GAP)
        E_ = human_on(q, a, t, m, hair=hr, style=st, lean=-8, arms=((-0.05, -0.2, 0.17), (0.05, -0.2, 0.17)))
        deco(q, 'black', into(Shape(), lambda s: s.box(V(-0.06, -0.235, 0.16), V(0.06, -0.19, 0.19), 0.01), E_))
    p, d = K.thing(B, 'television', 'wood_b', V(-1.4, 0.55, z), (0.34, 0.17), 0.72, lambda q: q.box(V(-0.34, -0.15, 0.02), V(0.34, 0.15, 0.24), 0.015), h, -90, 0.0, (0, 0.05, 0.74), Z, GAP)
    d('black', lambda q: q.box(V(-0.33, -0.03, 0.28), V(0.33, 0.02, 0.72), 0.012).box(V(-0.06, -0.03, 0.23), V(0.06, 0.02, 0.3), 0))
    d('screen', lambda q: q.box(V(-0.3, -0.036, 0.31), V(0.3, -0.029, 0.69), 0))
    d('red', lambda q: q.box(V(-0.17, -0.042, 0.36), V(-0.05, -0.036, 0.42), 0).blob(V(-0.11, -0.04, 0.43), (0.03, 0.005, 0.025), seg=8, rings=4))
    d('duck', lambda q: q.box(V(0.05, -0.042, 0.36), V(0.17, -0.036, 0.42), 0).blob(V(0.11, -0.04, 0.44), (0.035, 0.005, 0.03), seg=8, rings=4))
    d('paint', lambda q: K.letters(q, 'LEVEL 7', facing(V(0, -0.037, 0.61), -Y), 0.06, 0.004, 0.002, curve=2), True)
    # how grown-ups live when nobody is looking
    decal(deco(h, 'c_red', Shape().cyl(V(-1.95, 0.62, PZ + 0.004), 0.42, 0.006, seg=30)))
    decal(deco(h, 'c_cream', K.hoop(Shape(), [(0.33, 0), (0.36, 0), (0.36, 0.003), (0.33, 0.003)], V(-1.95, 0.62, PZ + 0.008), seg=30)))
    q, w = Shape(), Shape()
    for j, (u, v, a) in enumerate(((-1.62, 1.18, 0.3), (-1.6, 1.2, 0.7), (-1.63, 1.19, 0.1))):
        q.box(V(-0.14, -0.14, 0.036 * j), V(0.14, 0.14, 0.036 * j + 0.03), 0.003, at_(V(u, v, PZ + 0.004), math.degrees(a)))
    w.cyl(V(-1.62, 1.19, PZ + 0.116), 0.09, 0.008, seg=16)
    w.cyl(V(-2.0, 0.95, PZ + 0.03), 0.028, 0.09, axis=V(1, 0.4, 0), seg=9)
    deco(h, 'card', q)
    deco(h, 'red', w)
    # and what the children had hung there
    rw, fr = H['a_right']
    pic, sun, house, tr = Shape(), Shape(), Shape(), Shape()
    for u, v in ((-0.35, 0.72), (0.12, 0.8), (0.5, 0.68)):
        M = fr @ Matrix.Translation(V(u, v, -0.13 - 0.006)) @ Matrix.Rotation(PI, 4, 'Y') @ Matrix.Rotation(0.06 * math.sin(9 * u), 4, 'Z')
        pic.box(V(-0.15, -0.11, 0), V(0.15, 0.11, 0.008), 0, M)
        sun.cyl(M @ V(0.09, 0.055, 0.009), 0.028, 0.004, axis=M.to_3x3() @ Z, seg=12)
        house.box(V(-0.09, -0.08, 0.008), V(0.0, 0.0, 0.012), 0, M).prism([M @ V(-0.105, 0.0, 0.008), M @ V(0.015, 0.0, 0.008), M @ V(-0.045, 0.055, 0.008)], M.to_3x3() @ Z * 0.004)
        tr.box(V(-0.15, -0.11, 0.008), V(0.15, -0.08, 0.011), 0, M).cyl(M @ V(0.07, -0.035, 0.01), 0.036, 0.004, axis=M.to_3x3() @ Z, seg=10)
    for m, o in (('white', pic), ('yellow', sun), ('red', house), ('leaf_c', tr)):
        decal(deco(rw, m, o))
    # the children's bunk, and how far it reaches
    p, d = K.thing(B, 'cot', 'wood', V(-2.02, 1.78, z), (0.58, 0.24), 0.2, lambda q: [q.box(V(-0.58, -0.22, 0.12), V(0.44, 0.24, 0.2), 0.01), q.box(V(-0.6, -0.24, 0), V(-0.55, 0.26, 0.5), 0.015), q.box(V(0.42, -0.24, 0), V(0.47, 0.26, 0.3), 0.015)], host1(-2.02, 1.78), 0, 0.0, False, Z, GAP)
    a = V(-2.02, 1.8, z + 0.2 + GAP)
    q, d = K.thing(B, 'sleeper', 'c_red', a, (0.42, 0.2), 0.27, lambda s: K.pillow(s, V(0.02, 0, 0.1), (0.72, 0.42, 0.22), n=10), p, 0, 0.0, (0.05, 0, 0.24), Z, GAP)
    d('white', lambda s: K.pillow(s, V(-0.4, 0, 0.07), (0.26, 0.38, 0.12), n=8))
    d('skin', lambda s: s.blob(V(-0.4, 0, 0.17), (0.09, 0.08, 0.08), seg=12, rings=8))
    d('hair', lambda s: s.blob(V(-0.44, 0.0, 0.18), (0.08, 0.09, 0.085), seg=12, rings=7))
    d('c_cream', lambda s: [s.tube([V(0.34, e * 0.07, 0.07), V(0.58, e * 0.07, 0.1), V(0.72, e * 0.09, 0.06)], [0.045, 0.04, 0.03], seg=8) for e in (-1, 1)])
    d('skin', lambda s: [s.blob(V(0.77, e * 0.09, 0.09), (0.03, 0.035, 0.065), seg=8, rings=6) for e in (-1, 1)])
    d('duck', lambda s: [s.blob(V(-0.15 + 0.17 * i, -0.1 + 0.2 * (i % 2), 0.205), (0.03, 0.03, 0.008), seg=6, rings=4) for i in range(4)])
    # they have taken the pudding with them
    p, d = K.thing(B, 'dessert', 'wood', V(-2.68, -0.32, z), (0.17, 0.17), 0.52, lambda q: q.cyl(V(0, 0, 0.27), 0.17, 0.03, seg=18).cyl(V(0, 0, 0.13), 0.03, 0.26, seg=8).cyl(V(0, 0, 0.015), 0.11, 0.03, seg=14), host1(-2.68, -0.32), 20, 0.0, (0, 0, 0.56), Z, GAP)
    d('white', lambda q: q.cyl(V(0, 0, 0.295), 0.15, 0.015, seg=18))
    d('c_cream', lambda q: q.lathe([(0.12, 0.3), (0.125, 0.33), (0.09, 0.46), (0.07, 0.475), (0, 0.48)], seg=18))
    d('c_red', lambda q: q.lathe([(0.128, 0.36), (0.1, 0.46), (0.075, 0.49), (0, 0.495)], seg=9).blob(V(0, 0, 0.52), (0.035, 0.035, 0.035), seg=8, rings=6))
    d('paint', lambda q: K.letters(q, 'TOETJE', facing(V(0, -0.172, 0.27), -Y), 0.03, 0.004, 0.001, curve=1))
    # the train set
    x, y = -1.75, -0.2
    p, d = K.thing(B, 'train_set', 'c_green', V(x, y, z), (0.5, 0.3), 0.2, lambda q: q.box(V(-0.5, -0.28, 0), V(0.5, 0.28, 0.03), 0.01), host1(x, y), 0, 0.0, (0.3, 0.0, 0.24), Z, GAP)
    ov = lambda r: [V(1.75 * r * math.cos(a), r * math.sin(a), 0.034) for a in K.span(0, 2 * PI, 28)]
    d('steel', lambda q: [q.tube(ov(r), [0.006] * 29, seg=4) for r in (0.19, 0.225)])
    d('wood_b', lambda q: [q.box(V(-0.012, -0.03, 0), V(0.012, 0.03, 0.008), 0, Matrix.Translation(V(1.75 * 0.207 * math.cos(a), 0.207 * math.sin(a), 0.028)) @ Matrix.Rotation(math.atan2(math.sin(a), 1.75 * math.cos(a)) + PI / 2, 4, 'Z')) for a in K.span(0, 6.0, 21)])
    for j, (a, m) in enumerate(((3.9, 'red'), (4.45, 'yellow'), (4.95, 'c_blue'))):
        M = Matrix.Translation(V(1.75 * 0.207 * math.cos(a), 0.207 * math.sin(a), 0.04)) @ Matrix.Rotation(math.atan2(math.cos(a), -1.75 * math.sin(a)), 4, 'Z')
        d(m, lambda q: into(q, lambda s: s.box(V(-0.065, -0.03, 0.01), V(0.065, 0.03, 0.06 if j else 0.045), 0.008).cyl(V(-0.045 if j == 0 else 0, 0, 0.07), 0.014, 0.04, seg=7), M))
    d('bark', lambda q: q.cyl(V(0.3, 0, 0.12), 0.025, 0.2, seg=7))
    d('leaf', lambda q: q.blob(V(0.3, 0, 0.17), (0.075, 0.075, 0.06), seg=9, rings=6))
    # what the meeting is about, one floor up
    z = QZ + GAP
    q0 = H['q']
    p, d = K.thing(B, 'flip_chart', 'wood_b', V(0.98, 1.5, z), (0.3, 0.17), 0.92, lambda q: [K.bar(q, V(e * 0.26, -0.08, 0), V(e * 0.08, 0, 0.92), 0.025) for e in (-1, 1)] + [K.bar(q, V(0, 0.16, 0), V(0, 0.02, 0.9), 0.025)], q0, 45, 0.0, None, Z, GAP)
    d('white', lambda q: q.box(V(-0.27, -0.065, 0.34), V(0.27, -0.045, 0.86), 0.004))
    d('red', lambda q: K.letters(q, 'BEDTIJD', facing(V(0, -0.066, 0.76), -Y), 0.09, 0.006, 0.003))
    d('black', lambda q: [K.letters(q, t, facing(V(0, -0.066, zz), -Y), 0.08, 0.006, 0.002, curve=2) for t, zz in (('20.00', 0.63), ('23.00', 0.44))])
    d('red', lambda q: q.box(V(-0.14, -0.072, 0.625), V(0.14, -0.066, 0.64), 0))

    def chairman(d, p, k):
        d('wood', lambda q: K.bar(q, V(0.15, -0.18, 0.44), V(0.24, -0.5, 0.56), 0.014))
        specs(d, p, k)
        napkin('c_blue')(d, p, k)
    folk('chairman', 'c_cream', 'c_cream', 1.55, 1.42, 25, 0.74, 'hair_c', 'short', ((-0.13, -0.12, 0.34), (0.15, -0.18, 0.44)), wear(chairman), host=q0, z=QZ)
    for i, (x, y, t, m, hr, st, up) in enumerate(((1.05, 0.62, 165, 'c_red', 'hair', 'short', True), (1.62, 0.5, 190, 'c_green', 'hair_b', 'long', True), (2.17, 0.78, 215, 'c_pink', 'hair_d', 'bun', False))):
        q, d = K.thing(B, 'voter', m, V(x, y, z), (0.17, 0.17), 0.72, lambda s: s.blob(V(0, 0, 0.3), (0.05, 0.05, 0.05), seg=6, rings=4), q0, t, 0.0, (0, 0.02, 0.68), Z, GAP)
        d('slide', lambda s: (s.cyl(V(0, 0, 0.17), 0.12, 0.03, seg=14), [s.cyl(V(0.08 * a, 0.08 * b, 0.08), 0.014, 0.16, seg=6) for a in (-1, 1) for b in (-1, 1)]))
        human_on(q, V(x, y, z + 0.185), t, m, hair=hr, style=st, arms=((-0.12, -0.16, 0.12), (0.17, -0.04, 0.55) if up else (0.12, -0.16, 0.12)), nod=0 if up else 22)
    p, d = K.thing(B, 'snacks', 'c_orange', V(2.14, 0.15, z), (0.17, 0.17), 0.36, lambda q: q.cyl(V(0, 0, 0.14), 0.15, 0.28, seg=16), q0, 0, 0.0, None, Z, GAP)
    d('white', lambda q: q.lathe([(0.05, 0.28), (0.12, 0.34), (0.125, 0.345), (0.06, 0.29), (0, 0.29)], seg=16))
    d('duck', lambda q: [q.box(V(0.06 * math.cos(a) - 0.03, 0.06 * math.sin(a) - 0.02, 0.32), V(0.06 * math.cos(a) + 0.03, 0.06 * math.sin(a) + 0.02, 0.33), 0, Matrix.Rotation(0.2 * math.sin(3 * a), 4, 'X')) for a in K.span(0, 5.5, 7)])


# ===================================================================== the squirrels =====================================================================
R.KINDS['squirrel'] = ('squirrel', 'point', (0.036, 0.036, 0.028), None)


def tail(d):
    d('squirrel_b', lambda q: q.tube(*K.flowing([V(0, 0.1, 0.06), V(0, 0.2, 0.1), V(0, 0.23, 0.26), V(0, 0.19, 0.42), V(0, 0.24, 0.52), V(0, 0.29, 0.48)], [0.035, 0.07, 0.085, 0.085, 0.06, 0.02], 3), seg=11))


def squirrels():
    g = S.at(TX, TY)
    # downstairs: soup, for once not of sprouts
    z = GZ + 0.01
    p, d = K.thing(B, 'nut_soup', 'wood', V(TX + 0.21, TY - 0.16, z + GAP), (0.2, 0.18), 0.4, lambda q: q.cyl(V(0, 0, 0.22), 0.19, 0.035, seg=20).cyl(V(0, 0, 0.1), 0.05, 0.2, seg=10), g, 0, 0.0, (0, 0, 0.42), Z, GAP)
    d('copper', lambda q: q.lathe([(0, 0.24), (0.07, 0.24), (0.1, 0.3), (0.09, 0.35), (0.08, 0.35), (0.08, 0.3), (0, 0.28)], seg=16))
    d('nut', lambda q: [q.blob(V(0.045 * math.cos(a), 0.045 * math.sin(a), 0.345), (0.026, 0.026, 0.03), seg=7, rings=5) for a in K.span(0, 5.2, 5)] + [q.blob(V(-0.13, 0.07, 0.255), (0.025, 0.025, 0.03), seg=7, rings=5)])
    p, d = R.pet(B, 'squirrel_cook', 'squirrel', V(TX - 0.36, TY - 0.12, z + GAP), 85, 0.86, g, arms=((-0.12, -0.17, 0.28), (0.14, -0.19, 0.34)))
    tail(d)
    d('white', lambda q: q.cyl(V(0, 0.0, 0.575), 0.06, 0.05, seg=12).blob(V(0, 0, 0.61), (0.08, 0.08, 0.035), seg=11, rings=6))
    d('wood_b', lambda q: q.cyl(V(0.15, -0.22, 0.4), 0.012, 0.2, axis=V(0.2, -0.5, 1), seg=6))
    p, d = R.pet(B, 'squirrel_child', 'squirrel', V(TX + 0.27, TY + 0.42, z + GAP), -10, 0.66, g, arms=((-0.1, -0.17, 0.3), (0.1, -0.17, 0.3)))
    tail(d)
    d('nut', lambda q: q.blob(V(0, -0.21, 0.31), (0.075, 0.07, 0.085), seg=10, rings=7))
    d('nut_b', lambda q: q.blob(V(0, -0.21, 0.36), (0.08, 0.075, 0.05), seg=10, rings=5))
    p, d = K.thing(B, 'larder', 'wood_b', V(TX - 0.31, TY + 0.46, z + GAP), (0.22, 0.165), 0.62, lambda q: [q.box(V(-0.22, -0.1, z_), V(0.22, 0.1, z_ + 0.025), 0) for z_ in (0, 0.2, 0.4, 0.595)] + [q.box(V(e * 0.21 - 0.012, -0.1, 0), V(e * 0.21 + 0.012, 0.1, 0.62), 0) for e in (-1, 1)], g, 0, 0.0, None, Z, GAP)
    d('nut', lambda q: [q.blob(V(-0.14 + 0.093 * i, -0.02, 0.07 + 0.2 * j), (0.038, 0.038, 0.045), seg=7, rings=5) for i in range(4) for j in range(3) if (i + j) % 4 != 3])
    d('paint', lambda q: K.letters(q, 'WINTER', facing(V(0, -0.101, 0.607), -Y), 0.035, 0.004, 0.001, curve=1), True)
    # upstairs: in a nutshell
    fl = next(o for o in bpy.data.objects if o.name.startswith('squirrel_floor') and o.parent is None)
    p, d = K.thing(B, 'nutshell_bed', 'nut_b', V(TX - 0.14, TY + 0.18, FZ + GAP), (0.3, 0.22), 0.36, lambda q: K.loft(q, [[V(0.3 * r * math.cos(a), 0.21 * r * math.sin(a), h_) for a in K.span(0, 2 * PI, 20)[:-1]] for r, h_ in ((0.3, 0.0), (0.75, 0.05), (1.0, 0.18), (0.92, 0.18), (0.6, 0.09), (0.05, 0.08))]), fl, 20, 0.0, (0.06, 0, 0.3), Z, GAP)
    d('c_red', lambda q: K.pillow(q, V(0.06, 0, 0.18), (0.4, 0.34, 0.2), n=9))
    d('squirrel', lambda q: q.blob(V(-0.17, 0, 0.24), (0.08, 0.08, 0.075), seg=11, rings=7).cyl(V(-0.18, -0.05, 0.31), 0.026, 0.05, r2=0.003, seg=6).cyl(V(-0.18, 0.05, 0.31), 0.026, 0.05, r2=0.003, seg=6))
    d('black', lambda q: [q.tube([V(-0.13, e * 0.035 - 0.012, 0.3), V(-0.12, e * 0.035, 0.293), V(-0.13, e * 0.035 + 0.012, 0.3)], [0.005] * 3, seg=4) for e in (-1, 1)])
    p, d = R.pet(B, 'squirrel_reader', 'squirrel', V(TX + 0.32, TY - 0.28, FZ + GAP), -130, 0.8, fl, arms=((-0.1, -0.19, 0.28), (0.1, -0.19, 0.28)), look_=10)
    tail(d)
    d('c_blue', lambda q: [q.box(V(min(0, e * 0.12), -0.235, 0.24), V(max(0, e * 0.12), -0.22, 0.39), 0.002, Matrix.Rotation(-0.25 * e, 4, 'Z')) for e in (-1, 1)])
    p, d = K.thing(B, 'acorn_lamp', 'nut', V(TX - 0.36, TY - 0.32, FZ + GAP), (0.165, 0.165), 0.42, lambda q: q.cyl(V(0, 0, 0.02), 0.08, 0.04, seg=12).cyl(V(0, 0, 0.15), 0.014, 0.26, seg=6), fl, 0, 0.0, None, Z, GAP)
    d('lamp', lambda q: q.blob(V(0, 0, 0.31), (0.075, 0.075, 0.075), seg=12, rings=8))
    d('nut_b', lambda q: q.blob(V(0, 0, 0.35), (0.09, 0.09, 0.05), seg=12, rings=6).cyl(V(0, 0, 0.405), 0.01, 0.04, seg=5))


# ===================================================================== down below =====================================================================
def burrows():
    zf = 0.6 + GAP
    y = -YY + 0.24
    # where the sprouts go that children say they have eaten
    p, g, d = R.in_den(B, SOIL['front_l'], 'sommelier', 'mole', V(-3.55, y, zf), k=0.86, look_=20, arms=((-0.15, -0.17, 0.3), (0.16, -0.15, 0.36)))
    d('white', lambda q: q.prism([V(-0.05, -0.105, 0.34), V(0.05, -0.105, 0.34), V(0, -0.14, 0.24)], -Y * 0.01).box(V(-0.21, -0.2, 0.16), V(-0.1, -0.15, 0.31), 0.006))
    d('black', lambda q: q.blob(V(-0.025, -0.13, 0.33), (0.025, 0.01, 0.016), seg=6, rings=4).blob(V(0.025, -0.13, 0.33), (0.025, 0.01, 0.016), seg=6, rings=4))
    d('glass', lambda q: q.lathe([(0.0, 0.36), (0.03, 0.362), (0.004, 0.37), (0.005, 0.42), (0.04, 0.46), (0.035, 0.52)], V(0.16, -0.18, 0), seg=12))
    d('sprout', lambda q: sprout(q, (0.16, -0.18, 0.47), 0.026))
    p, g, d = K.den(B, SOIL['front_l'], 'sprout_cellar', 'wood_b', V(-2.42, y, zf), 0.5, 0.2, lambda q: [q.box(V(-0.5, -0.1, h_), V(0.5, 0.16, h_ + 0.03), 0) for h_ in (0.0, 0.24, 0.48)] + [q.box(V(e - 0.015, -0.1, 0), V(e + 0.015, 0.16, 0.51), 0) for e in (-0.485, -0.16, 0.16, 0.485)] + [q.box(V(-0.07, -0.15, 0.13), V(0.07, -0.09, 0.27), 0.01)], h=0.54)
    d('copper', lambda q: [q.cyl(V(u, 0.0, h_), 0.085, 0.2, axis=Y, seg=16) for u in (-0.32, 0.32) for h_ in (0.12, 0.36)])
    d('paint', lambda q: [K.letters(q, t, facing(V(u, -0.101, h_), -Y), 0.05, 0.005, 0.002, curve=2) for u, h_, t in ((-0.32, 0.12, '1987'), (0.32, 0.12, '1994'), (-0.32, 0.36, '2007'), (0.32, 0.36, '2017'))])
    heap(d, (0, 0.0, 0.295), 0.09, 12, 0.032)
    p, g, d = R.in_den(B, SOIL['front_l'], 'taster', 'mole', V(-1.28, y, zf), k=0.84, look_=-15, eyes='shut', arms=((-0.14, -0.14, 0.22), (0.05, -0.19, 0.42)))
    d('c_red', lambda q: K.torus(q, V(0, 0, 0.36), 0.08, 0.022, seg=16, ring=6))
    d('sprout', lambda q: sprout(q, (0.05, -0.2, 0.46), 0.032))
    # the mice call their parents too
    p, g, d = K.den(B, SOIL['front_r'], 'mouse_table', 'nut_b', V(2.35, y, zf), 0.42, 0.2, lambda q: q.cyl(V(0, 0, 0.24), 0.3, 0.035, seg=24).cyl(V(0, 0, 0.12), 0.07, 0.24, seg=12).box(V(-0.06, -0.29, 0.13), V(0.06, -0.2, 0.25), 0.01), h=0.5)
    d('yellow', lambda q: q.prism([V(-0.11, 0.05, 0.26), V(0.12, 0.05, 0.26), V(0.12, -0.12, 0.26)], Z * 0.09))
    d('white', lambda q: [q.cyl(V(0.21 * math.cos(a), 0.21 * math.sin(a), 0.265), 0.05, 0.012, seg=12) for a in (2.6, 3.8, 5.6, 0.4)])
    p, g, d = R.in_den(B, SOIL['front_r'], 'mouse_with_bell', 'mouse', V(1.32, y, zf), k=0.86, look_=25, arms=((-0.14, -0.13, 0.24), (0.17, -0.13, 0.44)))
    d('gold', lambda q: q.lathe([(0.055, 0.44), (0.06, 0.445), (0.035, 0.5), (0.02, 0.53), (0, 0.535)], V(0.18, -0.15, 0), seg=12))
    d('c_pink', lambda q: q.blob(V(0, -0.02, 0.17), (0.1, 0.1, 0.1), seg=11, rings=7))
    p, g, d = R.in_den(B, SOIL['front_r'], 'mouse_on_strike', 'mouse', V(3.42, y, zf), k=0.8, look_=-40, eyes='shut', arms=((0.03, -0.14, 0.25), (-0.03, -0.15, 0.27)))
    d('c_blue', lambda q: q.blob(V(0, 0.0, 0.565), (0.09, 0.09, 0.03), seg=12, rings=6).blob(V(0, -0.08, 0.555), (0.05, 0.05, 0.009), seg=8, rings=4))
    # a hedgehog who wants none of this
    x = X1 - 0.24
    p, g, d = K.den(B, SOIL['right'], 'hedgehog_bed', 'c_blue', V(x, 0.95, zf), 0.36, 0.2, lambda q: K.pillow(q, V(0.06, -0.02, 0.17), (0.6, 0.46, 0.2), n=10), 90, 0.44)
    d('wood_b', lambda q: q.box(V(-0.38, -0.22, 0.0), V(-0.34, 0.2, 0.42), 0.012).box(V(-0.36, -0.22, 0.02), V(0.38, 0.2, 0.09), 0.01))
    d('white', lambda q: K.pillow(q, V(-0.25, -0.02, 0.17), (0.2, 0.34, 0.12), n=7))
    d('pale', lambda q: q.blob(V(-0.24, -0.04, 0.27), (0.07, 0.075, 0.065), seg=10, rings=7).blob(V(-0.22, -0.11, 0.26), (0.028, 0.05, 0.025), seg=8, rings=5))
    d('black', lambda q: q.blob(V(-0.215, -0.162, 0.262), (0.014, 0.012, 0.012), seg=6, rings=4))
    d('nut_b', lambda q: [q.cyl(V(-0.25, 0.0, 0.29) + n_ * 0.08, 0.014, 0.08, axis=n_, r2=0.001, seg=4, smooth=False) for n_ in (V(math.cos(a) * math.cos(b), abs(math.sin(a)) * math.cos(b) + 0.15, math.sin(b) + 0.1).normalized() for a in K.span(0.2, 2.9, 6) for b in (0.2, 0.7, 1.2))])
    p, g, d = K.den(B, SOIL['right'], 'do_not_disturb', 'wood', V(x, 1.95, zf), 0.2, 0.19, lambda q: q.box(V(-0.2, -0.16, 0.24), V(0.2, -0.13, 0.46), 0.008).cyl(V(0, -0.13, 0.15), 0.018, 0.3, seg=7).cyl(V(0, -0.1, 0.015), 0.1, 0.03, seg=14).box(V(-0.05, -0.19, 0.12), V(0.05, -0.12, 0.25), 0.008), 90, 0.5)
    d('red', lambda q: [K.letters(q, t, facing(V(0, -0.161, h_), -Y), 0.062, 0.006, 0.002, curve=2) for t, h_ in (('TOT', 0.415), ('MAART', 0.32))])
    # the rabbits have dug a way in, and are a little out
    y = YY - 0.24
    p, g, d = R.in_den(B, SOIL['back'], 'tunnel_rabbit', 'rabbit', V(-1.25, y, zf), turn=180, k=0.8, look_=20, arms=((-0.16, -0.16, 0.32), (0.16, -0.16, 0.32)))
    d('yellow', lambda q: q.blob(V(0, 0.0, 0.55), (0.095, 0.095, 0.045), seg=14, rings=7))
    d('white', lambda q: q.box(V(-0.19, -0.2, 0.2), V(0.19, -0.185, 0.42), 0.002))
    d('c_blue', lambda q: q.tube([V(-0.14, -0.203, 0.24), V(-0.05, -0.203, 0.33), V(0.04, -0.203, 0.28), V(0.13, -0.203, 0.38)], [0.007] * 4, seg=4))
    d('red', lambda q: q.box(V(0.1, -0.206, 0.365), V(0.16, -0.2, 0.38), 0, Matrix.Identity(4)).box(V(0.123, -0.206, 0.34), V(0.137, -0.2, 0.405), 0))
    p, g, d = K.den(B, SOIL['back'], 'cart_of_earth', 'c_green', V(-2.35, y, zf), 0.36, 0.2, lambda q: q.prism([V(-0.3, -0.19, 0.12), V(0.3, -0.19, 0.12), V(0.36, -0.22, 0.34), V(-0.36, -0.22, 0.34)], Y * 0.38).box(V(-0.06, -0.24, 0.13), V(0.06, -0.18, 0.27), 0.01), 180, 0.5)
    d('soil_c', lambda q: q.blob(V(0, -0.03, 0.34), (0.3, 0.16, 0.11), seg=12, rings=6))
    d('steel', lambda q: [q.cyl(V(e * 0.2, u, 0.08), 0.08, 0.04, axis=Y, seg=14) for e in (-1, 1) for u in (-0.18, 0.16)])
    d('paint', lambda q: [K.letters(q, 'LIJN 7', facing(V(e * 0.2, -0.214, 0.255), V(0, -1, -0.14)), 0.052, 0.006, 0.002, curve=2) for e in (-1, 1)])
    p, g, d = R.in_den(B, SOIL['back'], 'digger', 'rabbit', V(-3.45, y, zf), turn=180, k=0.8, look_=-25, arms=((-0.15, -0.16, 0.3), (0.15, -0.16, 0.36)))
    d('wood_b', lambda q: q.cyl(V(0.0, -0.19, 0.33), 0.013, 0.5, axis=V(1, 0, 0.35), seg=6))
    d('metal', lambda q: q.box(V(-0.32, -0.2, 0.16), V(-0.2, -0.18, 0.3), 0.01))
    d('yellow', lambda q: q.blob(V(0, 0.0, 0.55), (0.095, 0.095, 0.045), seg=14, rings=7))
    # what the squirrels hid between the roots, and forgot
    F = 'foundation'
    z = BZ + GAP
    p, d = K.thing(B, 'the_key', 'wood', V(-0.35, -0.58, z), (0.32, 0.24), 0.66, lambda q: (q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.16), 0.02), None), S.at(-0.35, -0.58, F), 0, 0.0, (0.0, 0.02, 0.68), Z, GAP)
    d('c_plum', lambda q: K.pillow(q, V(0, 0, 0.21), (0.54, 0.4, 0.17), n=10))
    d('gold', lambda q: (K.torus(q, V(0, 0, 0.55), 0.1, 0.03, axis=Y, seg=22, ring=8), q.cyl(V(0, 0, 0.38), 0.028, 0.28, seg=10), q.box(V(0, -0.02, 0.27), V(0.11, 0.02, 0.31), 0.004), q.box(V(0, -0.02, 0.34), V(0.085, 0.02, 0.38), 0.004)))
    d('sign', lambda q: q.box(V(-0.24, -0.236, 0.025), V(0.24, -0.215, 0.135), 0.004))
    d('red', lambda q: K.letters(q, 'BOOMHUT', facing(V(0, -0.237, 0.08), -Y), 0.055, 0.005, 0.002), True)
    p, d = K.thing(B, 'winter_store', 'nut', V(0.35, -0.75, z), (0.25, 0.22), 0.34, lambda q: [q.blob(V(*c_), (0.075, 0.075, 0.085), seg=8, rings=6) for c_ in ((-0.15, -0.1, 0.08), (0, -0.12, 0.08), (0.15, -0.09, 0.08), (-0.15, 0.08, 0.08), (0.0, 0.05, 0.08), (0.15, 0.08, 0.08), (-0.08, -0.03, 0.2), (0.08, -0.03, 0.2), (0, 0.08, 0.2), (0, -0.0, 0.3))], S.at(0.35, -0.75, F), 0, 0.0, (0, 0, 0.385), Z, GAP)
    d('nut_b', lambda q: [q.blob(V(c_[0], c_[1], c_[2] + 0.045), (0.08, 0.08, 0.045), seg=8, rings=5) for c_ in ((-0.15, -0.1, 0.08), (0.15, -0.09, 0.08), (0.0, 0.05, 0.08), (0.08, -0.03, 0.2), (0, -0.0, 0.3))])
    p, d = R.pet(B, 'squirrel_who_forgot', 'squirrel', V(0.88, -0.52, z), 40, 0.9, S.at(0.88, -0.52, F), arms=((-0.16, -0.05, 0.42), (0.09, -0.1, 0.42)), look_=15)
    tail(d)


if __name__ == '__main__':
    foundation()
    soils()
    ground()
    T = trunk()
    platforms(T)
    H2.update(huts())
    crown(T)
    balcony()
    SLIDE = slide()
    garden()
    left_side()
    right_side()
    behind(H2)
    on_deck()
    up_there()
    in_the_huts(H2)
    squirrels()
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
        K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.96, decal_ao=0.25, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'wood': ((9, 9, 1.5), 0.12), 'deck': ((1.5, 9, 9), 0.1)})
        print('meshes saved:', K.mix_colours(ROOT, 'treehouse'))
    B.save(ROOT, 'treehouse')
