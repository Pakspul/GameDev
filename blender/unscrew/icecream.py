"""The ice-cream cart for Unscrew: the Meeuw (gull). It's 37 degrees, and the penguins only took the job for its freezer.

A cargo tricycle with a rounded box, a striped canopy and a giant cone on top, on a slice of beach. In front of it queues whoever can still stand,
behind it the penguins queue for their turn in the freezer (with a man in a penguin suit among them), and in its shade somebody pays by the hour.
The box is two floors of penguin home. On the left is a dune with a thermometer that has run over, on the right the sea, which is too warm for the fish.
In the sand below crabs run a hotel, lugworms a spaghetti restaurant, and under the middle, in a vault of ice, sits the boss: the emperor penguin.
Nothing is static.

Builds the scene from scratch, saves blender/unscrew/icecream.blend and exports games/unscrew/real/icecream.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/icecream.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, or outwards and away from the middle, or down under the foundation; the tricycle is built in a
frame of its own (U), turned a little towards the front.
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
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(37)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'cart': ('#ee6a8b', 0.42), 'cart_b': ('#fff3de', 0.5), 'trim': ('#3fb0a0', 0.5), 'awn': ('#ee6a8b', 0.8), 'awn_b': ('#fffaf0', 0.8), 'hut': ('#4f9fd0', 0.75), 'hut_b': ('#fdf6e6', 0.75), 'towel': ('#f7a23b', 0.9),
    'sand': ('#f3d79c', 0.98), 'sand_b': ('#e4c081', 0.98), 'soil': ('#dcb377', 0.98), 'soil_b': ('#c9995d', 0.98), 'soil_c': ('#eacb93', 0.98), 'rock': ('#f6ead2', 0.8), 'rock_b': ('#e7a792', 0.8), 'foundation': ('#8d97a3', 0.9),
    'sea': ('#35b3bd', 0.16, 0.05), 'sea_b': ('#7fd6d3', 0.3), 'foam': ('#fbfdf8', 0.7), 'deep': ('#6fd0dd', 0.06, 0, 0, 0.16), 'ice': ('#cdeef7', 0.12, 0.05), 'ice_b': ('#a5dcee', 0.15, 0.05),
    'peng': ('#2f3547', 0.6), 'white': ('#fbf8ef', 0.7), 'orange': ('#f58a2c', 0.6), 'beak': ('#f7a531', 0.5), 'black': ('#26252d', 0.5), 'dark': ('#4d4a55', 0.7), 'rubber': ('#4a4650', 0.8), 'steel': ('#cdd4d9', 0.3, 0.5), 'iron': ('#7a828b', 0.5, 0.2), 'gold': ('#f0bb3d', 0.4),
    'waffle': ('#dc9a4e', 0.85), 'waffle_b': ('#b97733', 0.9), 'vanilla': ('#fbe6a6', 0.6), 'berry': ('#f58aa5', 0.6), 'choc': ('#7a4a32', 0.6), 'fishice': ('#9fc3d2', 0.6), 'pist': ('#b8d683', 0.6), 'cherry': ('#d3273f', 0.3),
    'wood': ('#d9ac70', 0.85), 'wood_b': ('#a9754a', 0.85), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f7e8c8', 0.85), 'red': ('#dc443c', 0.6), 'yellow': ('#fbd04a', 0.6), 'green': ('#58a45c', 0.8), 'grass': ('#a9b863', 0.95), 'grass_b': ('#8aa04e', 0.95), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a4ad', 0.75), 'navy': ('#2f3f66', 0.8), 'denim': ('#4d6d9a', 0.85), 'glass': ('#cfe9ec', 0.1, 0, 0, 0.26), 'lamp': ('#ffe2a0', 0.4, 0, 1.2),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a5704e', 0.75), 'burnt': ('#ee6b57', 0.75), 'hair': ('#7a4a2c', 0.9), 'blond': ('#eec863', 0.9), 'grey': ('#d5d0c8', 0.9), 'crab': ('#ee5b3f', 0.5), 'crab_b': ('#c93f2d', 0.55), 'pale': ('#f6ead6', 0.9), 'lobster': ('#d8372f', 0.45),
    'cat': ('#e39a4e', 0.9), 'mouse': ('#a9a4a0', 0.9), 'mole': ('#5d5560', 0.95), 'rabbit': ('#d9c7b0', 0.9), 'dog': ('#b98452', 0.9), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'icebear': ('#fdfbf4', 0.9), 'bear': ('#a8714a', 0.9), 'frog': ('#7dbb52', 0.7), 'raccoon': ('#9b9aa4', 0.9), 'mask': ('#4a4148', 0.9), 'piglet': ('#f0b3ac', 0.85),
    'gull': ('#fdfaf3', 0.7), 'gull_b': ('#a9b4c0', 0.75), 'duck': ('#ffd43c', 0.35), 'fish': ('#6f9fc4', 0.4), 'fish_b': ('#f28f5a', 0.45), 'octo': ('#b56fc0', 0.55), 'worm': ('#c9736b', 0.7), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7), 'car_b': ('#8a4a2e', 0.8), 'star': ('#f2803e', 0.8), 'bone': ('#f6efdc', 0.8), 'suit': ('#33343f', 0.85),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
GRAIN = {'sand': ((9, 9, 9), 0.1), 'sand_b': ((9, 9, 9), 0.1), 'soil': ((4, 4, 8), 0.16), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12), 'waffle': ((6, 6, 6), 0.12), 'foundation': ((4, 4, 4), 0.1)}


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
flat_letters, plain_box = K.letters, Shape.box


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


def mesh_of(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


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
        h.smooth = min((inv @ v.co).z for v in h.verts) < depth - 0.005         # what lies in the front stays flat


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




def fine(q, *b, step=0.3, bev=0.0):
    """A box for a look, cut into a grid for the shading."""
    t = bx(*b, step)
    t.px.bm.free()
    q.bm.from_mesh(mesh_of(t))
    return q




def lighter(ratio=0.45, face=0.0026):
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
    return n0 - n1




# ===================================================================== the plan =====================================================================
# -y is the front, z is up. The tricycle looks to the left (-x) and a little to the front; everything on it is drawn in its own frame U, where z is
# counted from the sand. The sea is on the right.
GX, GY = 4.75, 3.7                                      # half the ground
G0, G1, GR, GZ = 0.2, 0.45, 1.76, 1.95                  # the foundation, its top, the top of the packed sand, the top of the loose sand
YA, YB = -1.25, 1.25                                    # the seams of the ground
XA, XB = -1.6, 1.6
DX = 3.15                                               # the sea begins here
SEA = GZ - 0.07
U = at_(V(-0.65, -0.1, GZ), 9, 1.08)
U3 = U.to_3x3()
SOIL, GROUND, HOLES, FOUND, PARTS = {}, {}, {}, {}, {}
LOOSE = {'porter', 'landlord', 'grandpa', 'lobster', 'thief', 'fanner', 'staff', 'steps', 'number', 'hotfish', 'curlingstone', 'curler', 'sweeper', 'stock', 'coldmeter', 'guard', 'till', 'cones', 'sauces', 'hugger', 'knitter', 'crates', 'child', 'forsale', 'handtruck', 'deckchair'}   # these hide no screw, so that there are some left for the bottom


def ground(x, y):
    return R.host_at(GROUND, x, y)


def stand(name, m, x, y, half, h, look, turn=0.0, host=0, z=GZ, **k):
    """A thing on the beach."""
    return on(ground(x, y) if host == 0 else host, name, m, V(x, y, z + GAP), half, h, look, turn, **k)


def up(name, m, px, look, mc=0.0, bev=0.0, fr=None):
    """A part of the tricycle: px are its boxes for the screws (x0, x1, y0, y1, z0, z1) or a function(shape), look(shape) draws it, both in U."""
    fr = fr or U
    f = Fine()
    if callable(px):
        into(f.px, px, fr)
    else:
        for x0, x1, y0, y1, z0, z1 in px:
            f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0, fr)
    f.look(lambda q: into(q, look or (lambda s: boxes(s, *px, bev=0.03)), fr))
    p = part(name, m, f, mc, bev=bev)
    PARTS[name] = p

    def d(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d.fr = fr
    return p, d


def us(p, c, n, force=False, mc=0.0):
    scr(p, U @ V(*c), U3 @ Vector(n), force, mc)


def ua(p, c, n=Z, mc=0.0):
    anchor(p if not isinstance(p, str) else PARTS[p], U @ V(*c), U3 @ Vector(n), mc)


def uwords(p, m, s, o, n, h, **k):
    return words(p, m, s, U @ V(*o), U3 @ Vector(n), h, **k)


def wall(name, m, *b, look=None, **k):
    """A part that isn't on the tricycle: like up(), but in the world."""
    return up(name, m, [b] if not isinstance(b[0], tuple) else list(b), look, fr=Matrix.Identity(4), **k)


def txt(d, m, s, o, n, h, depth=0.008, fat=0.003, sp=1.05, tilt=0.0):
    """Lettering on something drawn with a deco(): through o, looking along n."""
    fr = facing(V(*o), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    return d(m, lambda q: K.letters(q, s, fr, h, depth, fat, sp), True)


def bl(q, c, r, seg=10, rings=7):
    return q.blob(V(*c), r if isinstance(r, tuple) else (r,) * 3, seg=seg, rings=rings)


def tb(q, pts, r, n=3, seg=6):
    """A soft line through points."""
    P, rr = K.flowing([V(*p) for p in pts], r, n)
    return rope(q, P, rr, seg)


def ngon(q, pts, h=0.0):
    """Flat paint: a polygon that looks up."""
    return R.quad(q, [V(*p) + Z * h for p in pts], Z)


# ===================================================================== who's on the beach =====================================================================
def being(name, m, c, turn, k, host, look, bits, top, half=(0.17, 0.165), at=None, n=Z, base=0.0, mc=0.0, more=()):
    """Somebody drawn by look(shape) in the part's own colour and by bits(d) for the rest, around the feet at size 1 and looking to -y."""
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    p, d = on(host, name, m, V(*c), (half[0] * k, half[1] * k), base + top * k, lambda q: into(q, look, M), turn, mc=mc,
              at=at if at is not None else (0, 0, base + top * k), n=n, more=more)

    def dk(m2, fn, paint=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint)
    bits(dk)
    dk.M = M
    return p, dk


def penguin(arms=((-0.17, -0.02, 0.17), (0.17, -0.02, 0.17)), eyes='open', turn=0.0, nod=0.0, feet=True, chick=False, king=False):
    """A penguin, 0.6 high, looking to -y: look(shape), bits(d) and the frame of its head."""
    hz = 0.47
    H = Matrix.Translation(V(0, -0.005, hz)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')

    def look(q):
        K.blend(q, [(V(0, 0.02, 0.19), (0.142, 0.13, 0.175)), (V(0, 0.005, 0.34), (0.1, 0.09, 0.11))], 0.04)
        into(q, lambda s: s.blob(V(0, 0, 0), (0.108, 0.1, 0.1), seg=14, rings=10), H)
        for e, a in zip((-1, 1), arms):
            u, v = V(e * 0.1, 0.0, 0.33), Vector(a)
            q.tube([u, u.lerp(v, 0.45), u.lerp(v, 0.8), v], [0.036, 0.05, 0.043, 0.016], seg=6)
        q.cyl(V(0, 0.15, 0.06), 0.045, 0.1, axis=V(0, 0.8, -0.35), r2=0.01, seg=6)

    def bits(d):
        h = lambda m, fn, *a: d(m, lambda q: into(q, fn, H), *a)  # noqa: E731
        d('white', lambda q: q.blob(V(0, -0.032, 0.195), (0.118, 0.102, 0.16), seg=14, rings=9))
        h('white', lambda q: [q.blob(V(e * 0.038, -0.035, -0.012), (0.05, 0.068, 0.062), seg=10, rings=7) for e in (-1, 1)])
        if king:
            h('gold', lambda q: [q.blob(V(e * 0.085, -0.015, -0.035), (0.03, 0.05, 0.05), seg=9, rings=6) for e in (-1, 1)])
            d('gold', lambda q: q.blob(V(0, -0.075, 0.335), (0.07, 0.035, 0.05), seg=10, rings=7))
        h('beak', lambda q: q.cyl(V(0, -0.128, -0.018), 0.027, 0.075, axis=V(0, -1, -0.12), r2=0.006, seg=8))
        if eyes == 'open':
            h('black', lambda q: [q.blob(V(e * 0.045, -0.096, 0.016), (0.0135, 0.01, 0.018), seg=7, rings=5) for e in (-1, 1)])
        elif eyes == 'shades':
            h('black', lambda q: [q.box(V(e * 0.045 - 0.036, -0.118, -0.006), V(e * 0.045 + 0.036, -0.1, 0.038), 0.008) for e in (-1, 1)] and q.box(V(-0.108, -0.106, 0.022), V(0.108, -0.1, 0.034)))
        else:
            h('black', lambda q: [q.box(V(e * 0.045 - 0.017, -0.108, 0.006), V(e * 0.045 + 0.017, -0.098, 0.013)) for e in (-1, 1)])
        if feet:
            d('orange', lambda q: [q.blob(V(e * 0.062, -0.055, 0.017), (0.047, 0.075, 0.019), seg=8, rings=5) for e in (-1, 1)])
    return look, bits, H


def peng(name, c, turn=0.0, k=1.0, host=None, at=None, n=Z, base=0.0, mc=0.0, half=(0.17, 0.165), look_=0.0, **kw):
    kw['turn'] = look_
    look, bits, H = penguin(**kw)
    p, d = being(name, 'peng', c, turn, k, host, look, bits, 0.585, half, at, n, base, mc)
    d.head = H
    return p, d


def more_penguin(d, M, m='peng', **kw):
    """Another penguin on a part, drawn in the frame M."""
    look, bits, H = penguin(**kw)
    d(m, lambda q: into(q, look, M))
    bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, M)))
    return lambda m2, fn: d(m2, lambda q: into(q, lambda s: into(s, fn, H), M))


def crab(claws=((-0.2, -0.1, 0.2), (0.2, -0.1, 0.2)), eyes='open', wide=1.0):
    """A crab, 0.3 high and 0.5 wide, looking to -y."""
    def look(q):
        q.blob(V(0, 0.01, 0.13), (0.165 * wide, 0.115, 0.082), seg=14, rings=9)
        for e, a in zip((-1, 1), claws):
            u, v = V(e * 0.13, -0.03, 0.13), Vector(a)
            q.tube([u, u.lerp(v, 0.5) + V(e * 0.035, 0, -0.01), v], [0.022, 0.02, 0.02], seg=6)
            w = (v - u).normalized()
            q.blob(v + w * 0.035, (0.05, 0.045, 0.055), seg=9, rings=7)
            for t in (-1, 1):
                q.cyl(v + w * 0.095 + V(t * 0.028, 0, 0.005), 0.021, 0.08, axis=w + V(-t * 0.25, 0, 0), r2=0.004, seg=6)
            for j in range(3):
                y = -0.03 + 0.05 * j
                q.tube([V(e * 0.13, y, 0.11), V(e * 0.215, y * 1.5, 0.125 - 0.01 * j), V(e * 0.25, y * 1.9, 0.0)], [0.016, 0.014, 0.005], seg=5)

    def bits(d):
        d('white', lambda q: [q.blob(V(e * 0.05, -0.055, 0.265), (0.032, 0.03, 0.034), seg=9, rings=6) for e in (-1, 1)])
        d('crab_b', lambda q: [q.cyl(V(e * 0.05, -0.05, 0.215), 0.01, 0.08, seg=6) for e in (-1, 1)] and q.tube([V(-0.05, -0.105, 0.125), V(0, -0.112, 0.108), V(0.05, -0.105, 0.125)], [0.006] * 3, seg=4))
        if eyes == 'open':
            d('black', lambda q: [q.blob(V(e * 0.05, -0.081, 0.267), (0.014, 0.008, 0.017), seg=7, rings=5) for e in (-1, 1)])
        else:
            d('crab_b', lambda q: [q.blob(V(e * 0.05, -0.057, 0.275), (0.035, 0.032, 0.03), seg=9, rings=6) for e in (-1, 1)])
    return look, bits


def crabby(name, c, turn=0.0, k=1.0, host=None, at=None, n=Z, base=0.0, m='crab', half=(0.18, 0.165), top=0.31, **kw):
    look, bits = crab(**kw)
    return being(name, m, c, turn, k, host, look, bits, top, half, at, n, base)


def gull_(wings=None, turn=0.0, nod=0.0, legs=True):
    """A gull, 0.42 high, looking to -y. wings: where their tips are, or folded."""
    H = Matrix.Translation(V(0, -0.1, 0.35)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')

    def look(q):
        K.blend(q, [(V(0, 0.03, 0.2), (0.09, 0.155, 0.085)), (V(0, -0.075, 0.27), (0.06, 0.065, 0.075))], 0.036)
        into(q, lambda s: s.blob(V(0, 0, 0), (0.066, 0.072, 0.064), seg=12, rings=8), H)

    def bits(d):
        h = lambda m, fn, *a: d(m, lambda q: into(q, fn, H), *a)  # noqa: E731
        if wings:
            for e, w in zip((-1, 1), wings):
                w = Vector(w)
                u = V(e * 0.06, 0, 0.25)
                mid = u.lerp(w, 0.5) + V(0, -0.05, 0.06)
                d('gull_b', lambda q: q.prism([u + Y * -0.07, mid + Y * -0.05, w, mid + Y * 0.1, u + Y * 0.12], Z * 0.02, 0.006))  # noqa: B023
                d('black', lambda q: q.prism([w.lerp(mid, 0.3) + V(0, -0.02, 0.0), w + V(e * 0.05, 0.02, 0.002), w.lerp(mid, 0.3) + V(0, 0.05, 0.0)], Z * 0.024))  # noqa: B023
        else:
            d('gull_b', lambda q: [q.blob(V(e * 0.082, 0.06, 0.215), (0.022, 0.145, 0.062), seg=10, rings=6) for e in (-1, 1)])
        d('black', lambda q: q.blob(V(0, 0.2, 0.205), (0.035, 0.06, 0.016), seg=8, rings=5))
        h('beak', lambda q: q.cyl(V(0, -0.1, -0.008), 0.02, 0.09, axis=V(0, -1, -0.16), r2=0.005, seg=7))
        h('black', lambda q: [q.blob(V(e * 0.045, -0.042, 0.016), (0.011, 0.01, 0.013), seg=6, rings=4) for e in (-1, 1)])
        if legs:
            d('beak', lambda q: [q.cyl(V(e * 0.035, 0.02, 0.07), 0.008, 0.14, seg=5).blob(V(e * 0.035, -0.005, 0.008), (0.026, 0.04, 0.008), seg=7, rings=4) for e in (-1, 1)])
    return look, bits, H


def gull(name, c, turn=0.0, k=1.0, host=None, at=(0, 0.06, 0.29), n=V(0, 0.3, 1), base=0.0, **kw):
    look, bits, H = gull_(**kw)
    at = tuple(Vector(at) * k + V(0, 0, base))
    p, d = being(name, 'gull', c, turn, k, host, look, bits, 0.42, (0.17, 0.165), at, n, base)
    d.head = H
    return p, d


def cone(d, o, s=1.0, scoops=('vanilla',), axis=V(0, 0, 1)):
    """An ice-cream cone with its point at o."""
    a = Vector(axis).normalized()
    o = V(*o)
    d('waffle', lambda q: q.cyl(o + a * 0.075 * s, 0.006 * s, 0.15 * s, axis=a, r2=0.05 * s, seg=9))
    for i, m in enumerate(scoops):
        d(m, lambda q: q.blob(o + a * (0.17 + 0.075 * i) * s, (0.056 * s,) * 3, seg=9, rings=6))  # noqa: B023


def star(d, m, o, n, r=0.1, turn=0.0, t=0.035):
    """A starfish on a face that looks along n."""
    fr = facing(V(*o), n) if abs(Vector(n).z) < 0.9 else Matrix.Translation(V(*o))
    fr = fr @ Matrix.Rotation(turn * D2R, 4, 'Z')
    d(m, lambda q: into(q, lambda s: [s.tube([V(0, 0, 0.004), V(math.cos(a), math.sin(a), 0) * r * 0.55, V(math.cos(a), math.sin(a), 0) * r], [r * 0.34, r * 0.24, r * 0.09], seg=6) for a in (PI / 2 + 2 * PI * j / 5 for j in range(5))], fr))


def man(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=0, z=GZ, mc=0.0, c=None):
    """Somebody who stands on the beach. extra(d) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    c = V(x, y, z + GAP)
    h_ = ground(x, y) if host == 0 else host

    def more(p, k):
        def d(m, fn, paint=False):
            o = deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))
            return decal(o) if paint else o
        extra(d)
    if h_ is not None and name not in LOOSE:
        anchor(h_, c - Z * GAP, Z)
    return K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, more if extra else None, mc)


# ===================================================================== the beach =====================================================================
E = 0.004
XS, YS = (-GX, XA, XB, GX), (-GY, YA, YB, GY)
V0, V1, DP = 0.63, 1.6, 0.84                            # the burrows: from here to there, so deep
# where nothing stands on the sand
FREE = {(0, 0): ((-2.0, -3.4, 0.1), (-4.4, -1.65, 0.2)), (1, 0): ((1.4, -2.62, 0), (1.18, -1.5, 0.2), (-0.1, -2.55, 0.2)), (2, 0): ((2.9, -2.55, 0.1), (1.85, -1.45, 0.2)), (0, 1): ((-4.45, -0.6, 0), (-3.7, -0.95, 0.2)), (1, 1): ((1.3, -0.8, 0.1),), (2, 1): ((2.08, -0.76, 0.1), (2.2, 1.05, 0.2)),
        (0, 2): ((-2.9, 3.38, 0.1), (-2.95, 1.5, 0.2)), (1, 2): ((0.1, 2.35, 0.1),), (2, 2): ((1.95, 1.55, 0.1), (2.85, 3.45, 0.2)), (3, 0): ((4.45, -1.5, 0.1),), (3, 1): ((4.45, 0.98, 0.1),), (3, 2): ((3.45, 3.35, 0.1),)}


def nook(i, name, m, u, half, h, look, turn=0, deep=0.42, **k):
    """A thing in burrow i of the sand: u along it, deep from its back wall. Its screw is in front."""
    fr, v0, t0 = HOLES[i]
    c = fr @ V(u, 0, deep)
    c.z = v0 + GAP + k.pop('z', 0.0)
    t = t0 + turn
    k.setdefault('at', (0, -half[1], 0.18))
    k.setdefault('n', -Y)
    p, d = on(None, name, m, c, half, h, look, t, **k)
    d.w = lambda m2, s, o, sz, **kw: words(p, m2, s, at_(c, t) @ Vector(o), at_(V(0, 0, 0), t).to_3x3() @ -Y, sz, **kw)
    d.c, d.t = c, t
    return p, d


def nook_being(i, name, m, u, look, bits, k=0.8, turn=0, deep=0.42, h=0.31, half=(0.18, 0.165), at=None, n=-Y, z=0.0):
    """Somebody in a burrow, drawn by look and bits around the feet at size 1."""
    M = Matrix.Scale(k, 4)
    p, d = nook(i, name, m, u, (half[0] * k, half[1] * k), h * k, lambda q: into(q, look, M), turn, deep, z=z, at=at or (0, -half[1] * k, 0.18), n=n)
    dk = lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint)  # noqa: E731
    bits(dk)
    dk.w, dk.c, dk.t, dk.raw = d.w, d.c, d.t, d
    return p, dk


def earth():
    for (x0, x1, y0, y1), p in R.slabs(B, 'foundation', (-GX, 0.0, GX), (-GY, 0.0, GY), G0, G1).items():
        FOUND[x0, x1, y0, y1] = p
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for u, w in ((1.62, 1.15), (1.62, -1.15), (-1.62, 1.2)):
            scr(p, V(xm + u, ym + w, G0), -Z, True)
        for s in p.children:
            if s.name.startswith('screw'):
                s['force'] = 1
        # seen from below: at last, some shade; and somebody has walked here in flip-flops
        loud = (x0 < 0) == (y0 < 0)
        for i, s in enumerate(('EINDELIJK', 'SCHADUW') if loud else ()):
            decal(deco(p, 'cream', K.letters(Shape(), s, K.frame(V(xm - 0.75, ym + (0.55 if i == 0 else -0.62), G0 - 0.052), X, -Y, -Z), 0.3, 0.02, 0.003, 1.05, curve=2)))
        q, r = Shape(), Shape()
        for k in range(4 if loud else 6):
            c = V(xm - 1.7 + 0.42 * k, ym + (0.05 if loud else 0.1 * (k % 3)) + 0.11 * (-1) ** k, G0 - 0.056)
            q.prism([c + V(0.15 * math.cos(t) * (1 + 0.12 * math.cos(t)), 0.062 * math.sin(t) * (1 + 0.25 * math.cos(t)), 0) for t in (2 * PI * j / 12 for j in range(12))], Z * 0.012)
            tb(r, [c + V(-0.01, -0.055, 0), c + V(0.075, 0, -0.012), c + V(-0.01, 0.055, 0)], 0.01, 2, 4)
        deco(p, 'towel', q)
        deco(p, 'cream', r)
    lo = G1 + 0.006
    for j in range(3):
        for i in range(3):
            if i == j == 1:
                continue
            a, b, c, d = XS[i] + E * (i > 0), XS[i + 1] - E * (i < 2), YS[j] + E * (j > 0), YS[j + 1] - E * (j < 2)
            f = Fine()
            side = {0: 0, 2: 2}.get(j, 3 if i == 0 else 1)
            L = (b - a) if side in (0, 2) else (d - c)
            fr = K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], side, lo, GR, 0.3, L - 0.3, V0, V1, DP, step=0.1, even=True)
            smooth_burrow(f, fr, (L - 0.6) / 2, (V1 - V0) / 2, DP)
            p = part('soil', 'soil', f)
            SOIL[i, j] = p
            HOLES[i, j] = (fr, V0, {0: 0, 1: 90, 2: 180, 3: -90}[side])
            for s2, o, ex, ln, n in ((0, V(a, c, 0), X, b - a, -Y), (1, V(b, c, 0), Y, d - c, X), (2, V(b, d, 0), -X, b - a, Y), (3, V(a, d, 0), -Y, d - c, -X)):
                if not {0: j == 0, 1: i == 2, 2: j == 2, 3: i == 0}[s2]:
                    continue
                sk = (lambda u, z, ln=ln: 0.2 < u < ln - 0.2) if s2 == side else None
                K.soil_face(B, p, o, ex, ln, n, lo, GR, RND, sk)
                if s2 != side:
                    for u, z, mc in ((0.7, 1.25, 0), (ln - 0.7, 0.95, 0.1)):
                        scr(p, o + ex * u + V(0, 0, z), n, not mc, mc)
                    buried(p, K.frame(o + ex * ln / 2 + V(0, 0, 1.12), ex, Z, ex.cross(Z)), (i, j))
                else:
                    for s in (-1, 1):           # beside the mouth of the burrow
                        o2 = fr @ V(s * (L / 2 - 0.16), 0, DP)
                        scr(p, V(o2.x, o2.y, 0.64 if s < 0 else 1.6), n, s < 0, 0.0 if s < 0 else 0.1)
            lights(p, fr, (L - 0.6) / 2)
            anchor(p, V((a + b) / 2 + (0.5 if i == 0 else -0.65 if i == 2 else 0), (c + d) / 2 + (0.35 if j < 2 else -0.35), GR), Z)
            h = R.host_at(FOUND, (a + b) / 2 + 0.3, (c + d) / 2 + 0.3)
            anchor(h, V((a + b) / 2 + 0.3, (c + d) / 2 + 0.3, G1), Z, 0.1)
    for j in range(3):
        cut = (-GX, XA, XB, DX, GX)
        for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
            a, b, c, d = x0 + E * (i > 0), x1 - E * (i < 3), YS[j] + E * (j > 0), YS[j + 1] - E * (j < 2)
            wet = i == 3
            z1 = SEA if wet else GZ
            f = bx(a, b, c, d, GR + GAP, z1, 0.3)
            if not wet:                         # it slopes to the water, and it's never quite flat
                for v in f.bm.verts:
                    if v.co.z > z1 - 0.01:
                        v.co.z -= 0.012 * (0.5 + 0.5 * math.sin(v.co.x * 5.1 + v.co.y * 2.3)) + (0.07 * K.soft((v.co.x - DX + 0.42) / 0.42) if i == 2 else 0)
            p = part('sea' if wet else 'ground', 'sea' if wet else 'sand', f, bev=0.02)
            GROUND[x0, x1, YS[j], YS[j + 1]] = p
            for u, w, mc in FREE.get((i, j), ()):
                scr(p, V(u, w, z1), Z, not mc, mc)


def lights(p, fr, hu):
    """Lamps along the back wall of a burrow, and shells in its roof."""
    P, _ = K.flowing([V(u, 0.36 - 0.06 * math.cos(3 * PI * u / hu), 0.06) for u in K.span(-hu * 0.72, hu * 0.72, 7)], 0.01, 2)
    deco(p, 'dark', into(Shape(), lambda q: q.tube(P, [0.008] * len(P), seg=4), fr))
    deco(p, 'lamp', into(Shape(), lambda q: [q.blob(V(u, 0.3 - 0.06 * math.cos(3 * PI * u / hu), 0.08), (0.028, 0.04, 0.028), seg=8, rings=6) for u in K.span(-hu * 0.6, hu * 0.6, 5)], fr))


def buried(p, fr, key):
    """What the sand keeps, on a face without a burrow: fr has x along the face, y up and z out."""
    d = lambda m, fn: deco(p, m, into(Shape(), fn, fr))  # noqa: E731
    if key == (0, 0):                           # flip-flops: the left ones, all three
        for x, y, t, m in ((-0.6, 0.12, 20, 'towel'), (0.0, -0.22, -35, 'teal'), (0.62, 0.1, 70, 'pink')):
            f2 = Matrix.Translation(V(x, y, 0)) @ Matrix.Rotation(t * D2R, 4, 'Z')
            d(m, lambda q: into(q, lambda s: s.prism([V(0.075 * math.sin(a) * (1 + 0.2 * math.cos(a)), 0.17 * math.cos(a), -0.02) for a in (2 * PI * j / 16 for j in range(16))], Z * 0.055), f2))  # noqa: B023
            d('cream', lambda q: into(q, lambda s: tb(s, [V(-0.07, -0.02, 0.03), V(0, 0.09, 0.06), V(0.07, -0.02, 0.03)], 0.012, 3, 5), f2))  # noqa: B023
    elif key == (0, 2):                         # a message in a bottle
        d('teal', lambda q: into(q, lambda s: K.turned(s, [(0.1, -0.3), (0.115, -0.2), (0.115, 0.06), (0.04, 0.18), (0.04, 0.3)], axis=Z), Matrix.Translation(V(-0.25, 0.06, 0)) @ Matrix.Rotation(1.15, 4, 'Z') @ Matrix.Rotation(-PI / 2, 4, 'X')))
        d('wood_b', lambda q: q.cyl(V(-0.54, 0.19, 0), 0.036, 0.09, axis=V(-0.9, 0.4, 0), seg=9))
        d('paper', lambda q: K.sb(q, 0.1, 0.78, -0.36, -0.06, -0.01, 0.012))
        for i, s in enumerate(('HET IS HIER', 'TE WARM')):
            decal(deco(p, 'black', K.letters(Shape(), s, fr @ Matrix.Translation(V(0.44, -0.15 - 0.12 * i, 0.012)), 0.08, 0.006, 0.002, 1.05, curve=2)))
    elif key == (2, 0):                         # an anchor
        d('iron', lambda q: K.bar(q, V(-0.12, 0.42, 0), V(0.05, -0.36, 0), 0.07, 0.07, side=Z).cyl(V(-0.09, 0.3, 0), 0.03, 0.42, axis=V(1, 0.2, 0), seg=8))
        d('iron', lambda q: tb(q, [V(-0.32, -0.16, 0), V(-0.2, -0.36, 0), V(0.05, -0.38, 0), V(0.28, -0.27, 0), V(0.36, -0.05, 0)], [0.012, 0.045, 0.055, 0.045, 0.012], 4, 7) and K.torus(q, V(-0.14, 0.5, 0), 0.075, 0.018, axis=Z, seg=16))
        d('star', lambda q: into(q, lambda s: [s.tube([V(0, 0, 0), V(math.cos(a), math.sin(a), 0) * 0.12], [0.04, 0.012], seg=6) for a in (0.3 + 2 * PI * j / 5 for j in range(5))], Matrix.Translation(V(0.62, 0.22, 0))))
    else:                                       # the skeleton of a fish, and the fork
        d('bone', lambda q: tb(q, [V(-0.5, 0.02, 0), V(-0.1, 0.07, 0), V(0.35, 0.0, 0)], 0.02, 4, 6) and [q.tube([V(x, 0.05 - abs(x + 0.1) * 0.08, 0), V(x - 0.05, 0.05 + s * h, 0.01)], [0.013, 0.006], seg=5) for x, h in ((-0.35, 0.1), (-0.22, 0.15), (-0.09, 0.17), (0.04, 0.15), (0.16, 0.11)) for s in (-1, 1)])
        d('bone', lambda q: q.blob(V(0.46, 0.0, 0), (0.14, 0.12, 0.05), seg=12, rings=8).prism([V(-0.48, 0.02, -0.02), V(-0.68, 0.17, -0.02), V(-0.62, 0.02, -0.02), V(-0.68, -0.13, -0.02)], Z * 0.04))
        d('black', lambda q: q.cyl(V(0.5, 0.035, 0.045), 0.025, 0.02, axis=Z, seg=10))
        d('steel', lambda q: K.sb(q, -0.2, 0.35, -0.35, -0.31, -0.01, 0.02) and [K.sb(q, 0.35, 0.52, -0.37 + 0.035 * k, -0.35 + 0.035 * k, -0.01, 0.02) for k in range(3)] and K.sb(q, 0.33, 0.37, -0.37, -0.28, -0.01, 0.02))


def shore():
    """Ripples, shells and prints of webbed feet in the sand; waves and foam on the sea."""
    r = random.Random(5)
    for (x0, x1, y0, y1), p in GROUND.items():
        if x0 == DX:
            q, w, f = Shape(), Shape(), Shape()
            for _ in range(15):
                a, b, s = r.uniform(x0 + 0.35, x1 - 0.35), r.uniform(y0 + 0.12, y1 - 0.12), r.uniform(0.12, 0.2)
                R.quad(q, [V(a + dx * s, b + dy * s * 1.5, SEA + 0.004) for dx, dy in ((-0.1, -1), (0.12, -0.5), (0.16, 0), (0.12, 0.5), (-0.1, 1), (0.05, 0.4), (0.08, 0), (0.05, -0.4))], Z)
            decal(deco(p, 'sea_b', q))
            n = max(6, round((y1 - y0) / 0.16))
            for k0, wd, sh, m in ((0.0, 0.17, w, 'foam'), (0.24, 0.05, f, 'foam')):          # foam along the beach
                A = []
                for k in range(n + 1):
                    y = y0 + 0.005 + (y1 - y0 - 0.01) * k / n
                    e = 0.045 * math.sin(y * 4.3) + 0.03 * math.sin(y * 9.7 + 1)
                    A.append((V(x0 + 0.004 + (k0 + e if k0 else 0), y, SEA + 0.008), V(x0 + k0 + wd + e + 0.02 * math.sin(y * 21), y, SEA + 0.008)))
                for (a, b), (c, d) in zip(A, A[1:]):
                    R.quad(sh, [a, b, d, c], Z)
                decal(deco(p, m, sh))
            q = Shape()                         # the edge of the slab: lighter water
            for a, b, c, d in (((x1, y0, x1, y1), 0, 0, 0),):
                N = 14
                P = [V(x1 + 0.004, y0 + (y1 - y0) * k / N, 0) for k in range(N + 1)]
                for k in range(N):
                    R.quad(q, [P[k] + Z * (GR + 0.05), P[k + 1] + Z * (GR + 0.05), P[k + 1] + Z * (GR + 0.085 + 0.012 * math.sin(P[k + 1].y * 7)), P[k] + Z * (GR + 0.085 + 0.012 * math.sin(P[k].y * 7))], X)
            decal(deco(p, 'sea_b', q))
            continue
        q = Shape()
        for _ in range(round((x1 - x0) * (y1 - y0) * 2.2)):              # ripples
            a, b, s, t = r.uniform(x0 + 0.3, x1 - 0.3), r.uniform(y0 + 0.2, y1 - 0.2), r.uniform(0.12, 0.26), r.uniform(-0.15, 0.15)
            c = [V(a + u * s, b + 0.022 * math.sin(u * 3 + a) + u * s * t, GZ + 0.002) for u in (-1, -0.5, 0, 0.5, 1)]
            R.quad(q, [c[0]] + [v + Y * 0.013 for v in c[1:4]] + [c[4]] + [v - Y * 0.011 for v in reversed(c[1:4])], Z)
        decal(deco(p, 'sand_b', q))
        sh = {'rock': Shape(), 'rock_b': Shape()}
        for k in range(7):
            a, b, s = r.uniform(x0 + 0.2, x1 - 0.2), r.uniform(y0 + 0.15, y1 - 0.15), r.uniform(0.026, 0.045)
            sh['rock' if k % 2 else 'rock_b'].blob(V(a, b, GZ + 0.004), (s, s * 0.8, s * 0.5), seg=8, rings=5)
        for m, s in sh.items():
            deco(p, m, s)
    # the feet of the penguins, from the sea to the staff entrance
    q = {}
    P, _ = K.flowing([V(3.0, 1.0, 0), V(2.4, 1.5, 0), V(1.5, 1.45, 0), V(0.6, 1.3, 0)], 0.1, 6)
    for k, (a, b) in enumerate(zip(P, P[1:])):
        t = (b - a).normalized()
        o = (a + b) / 2 + V(-t.y, t.x, 0) * (0.075 if k % 2 else -0.075)
        if not all(ground(o.x + u, o.y + v) is ground(o.x, o.y) for u in (-0.09, 0.09) for v in (-0.09, 0.09)):
            continue
        s = q.setdefault(ground(o.x, o.y), Shape())
        for e in (-0.5, 0, 0.5):
            c, z = math.cos(e), math.sin(e)
            w = V(t.x * c - t.y * z, t.x * z + t.y * c, 0)
            R.quad(s, [o - t * 0.03 + Z * (GZ + 0.004), o + w * 0.04 + V(-w.y, w.x, 0) * 0.016 + Z * (GZ + 0.004), o + w * 0.08 + Z * (GZ + 0.004), o + w * 0.04 - V(-w.y, w.x, 0) * 0.016 + Z * (GZ + 0.004)], Z)
    for p, s in q.items():
        decal(deco(p, 'soil_b', s))


# ===================================================================== the Meeuw 7 =====================================================================
RR, XE, XN = 1.02, 0.75, -1.55                          # the box: half its width, its back, the middle of its round nose
L1 = XE - XN
LN = PI * RR
LS = 2 * L1 + LN
LOW, HIGH = (0.79, 1.55), (1.557, 2.4)


def F(s, z, d=0.0):
    """The wall of the box: s along it from the back of the front side, round the nose, to the back of the other side."""
    if s <= L1:
        return V(XE - s, -RR - d, z), V(0, -1, 0)
    if s >= L1 + LN:
        return V(XN + s - L1 - LN, RR + d, z), V(0, 1, 0)
    a = (s - L1) / RR
    return V(XN - (RR + d) * math.sin(a), -(RR + d) * math.cos(a), z), V(-math.sin(a), -math.cos(a), 0)


def half(x, d=0.0):
    """How wide the box is at x."""
    return RR + d if x > XN else math.sqrt(max(0.0, (RR + d) ** 2 - (XN - x) ** 2))


def deckplate(q, x0, x1, z0, z1, d, nx=8, ny=6, smooth=False):
    """A floor in the shape of the box, d wider."""
    xs = K.span(x0, x1, nx) if x0 > XN - RR - d + 0.02 else [XN - (RR + d) * math.cos(t) for t in K.span(0.16, PI / 2, 7)] + ([x1] if nx < 3 else K.span(XN, x1, max(1, round((x1 - XN) / 0.3)))[1:])
    P = [[(x, -half(x, d) + 2 * half(x, d) * j / ny) for j in range(ny + 1)] for x in xs]
    K.slab_into(q.bm, [[V(x, y, z1) for x, y in r] for r in P], [[V(x, y, z0) for x, y in r] for r in P], smooth)
    return q


def panel(name, m, s0, s1, z0, z1, th=0.09, n=None, **k):
    n = n or max(1, math.ceil((s1 - s0) / 0.24))
    a, b = s0 + (0.004 if s0 > 0 else 0), s1 - (0.004 if s1 < LS else 0)
    return up(name, m, lambda q: K.strip(q, F, K.span(a, b, max(1, n)), lambda s: z0, lambda s: z1, 1, th), lambda q: K.strip(q, F, K.span(a, b, max(4, n)), lambda s: z0, lambda s: z1, 3, th), **k)


def band(d, m, s0, s1, z0, z1, lift=0.012, n=None, nz=1):
    """Paint on the box, a hair above it."""
    d(m, lambda q: K.skin(q, lambda s, z: F(s, z), (s0, s1), (z0, z1), (n or max(1, math.ceil((s1 - s0) / 0.16)), nz), lift), True)


def bead(d, m, s0, s1, z, r=0.022, lift=0.0):
    d(m, lambda q: rope(q, [F(s, z, lift)[0] for s in K.span(s0, s1, max(2, math.ceil((s1 - s0) / 0.16)))], r, 6))


def sw(p, s, z, force=False, mc=0.0, d=0.0):
    """A screw on the wall of the box."""
    a, n = F(s, z, d)
    us(p, a, n, force, mc)


def body():
    # the frame that carries it all, from the axle of the front wheels to the hub at the back
    p, d = up('frame', 'trim', [(-2.1, 0.72, -0.16, 0.16, 0.44, 0.6), (-1.43, -1.27, -1.12, 1.12, 0.46, 0.605), (0.72, 1.75, -0.1, 0.1, 0.44, 0.62)],
              lambda q: boxes(q, (-2.1, 0.75, -0.16, 0.16, 0.44, 0.6), (0.5, 0.62, -0.9, 0.9, 0.46, 0.606), (-1.42, -1.28, -1.12, 1.12, 0.46, 0.606), bev=0.03) and tb(q, [(0.7, 0, 0.53), (1.6, 0, 0.55)], 0.085, 2, 10))
    d('steel', lambda q: q.cyl(V(-1.35, 0, 0.72), 0.045, 2.62, axis=Y, seg=10))
    d('steel', lambda q: [K.torus(q, V(-1.35, s * (0.35 + 0.045 * k), 0.53), 0.1, 0.014, axis=Y, seg=14, ring=5) for s in (-1, 1) for k in range(7)])
    us(p, (0.95, -0.1, 0.53), -Y, True)
    us(p, (0.95, 0.1, 0.53), Y, False, 0.1)
    ua(p, (-0.7, 0, 0.605))
    ua(p, (0.3, 0, 0.605), mc=0.1)
    # its floor: a tray with a rim, and drip holes that drip
    p, d = up('tray', 'cart_b', lambda q: deckplate(q, XN - RR, XE, 0.6125, 0.78, 0.045, 2, 1), lambda q: deckplate(q, XN - RR, XE, 0.62, 0.78, 0.045))
    d('trim', lambda q: rope(q, [F(s, 0.70, 0.05)[0] for s in K.span(0, LS, 42)], 0.05, 6))
    for s, mc in ((LS / 2 - 0.72, 0), (LS / 2 + 0.72, 0.1)):
        a, n = F(s, 0.7, 0.1)
        us(p, a, n, not mc, mc)
    # the walls
    q1, q2 = L1 + LN / 2, L1 + LN
    ROWS = [('side', 0.0, L1), ('nose', L1, q1), ('nose', q1, q2), ('side', q2, LS)]
    for r, (z0, z1) in enumerate((LOW, HIGH)):
        for i, (nm, a, b) in enumerate(ROWS):
            m = 'cart'
            p, d = panel(f'{nm}{"low" if r == 0 else "high"}', m, a, b, z0, z1)
            WALL[r, i] = (p, d, a, b)
            if r == 0:
                bead(d, 'trim', a + 0.01, b - 0.01, z0 + 0.03, 0.03, 0.01)
                bead(d, 'cart_b', a + 0.01, b - 0.01, z1 - 0.035, 0.022, 0.004)
            else:
                band(d, 'cart_b', a + 0.004, b - 0.004, 1.68, 2.26)
                bead(d, 'trim', a + 0.01, b - 0.01, 1.675, 0.018, 0.006)
                bead(d, 'trim', a + 0.01, b - 0.01, 2.265, 0.018, 0.006)
    for r, (z0, z1) in enumerate((LOW, HIGH)):
        p, d = up('back' + ('low' if r == 0 else 'high'), 'cart', [(XE - 0.09, XE, -RR + 0.095, RR - 0.095, z0, z1)], lambda q: fine(q, XE - 0.09, XE, -RR + 0.095, RR - 0.095, z0, z1))  # noqa: B023
        WALL[r, 4] = (p, d, 0, 0)


WALL = {}


def wheel(name, c, r, w, axis=Y, seg=30):
    """A wheel with spokes and a slice of orange for a hub cap, on both sides. Returns the part, deco() and the frame of its outer face."""
    p, d = up(name, 'rubber', lambda q: q.cyl(V(*c), r, w, axis=axis, seg=16), lambda q: ring(q, c, r, w, axis, seg))
    d('cart_b', lambda q: K.hoop(q, [(r * 0.8, -w * 0.3), (r * 0.87, -w * 0.4), (r * 0.87, w * 0.4), (r * 0.8, w * 0.3)], V(*c), axis, seg))
    d('steel', lambda q: K.spokes(q, V(*c), axis, r * 0.84, 20, 0.014, 0.014))
    return p, d


def ring(q, c, r, w, axis, seg):
    return K.hoop(q, [(r * 0.86, -w * 0.4), (r * 0.94, -w / 2), (r, -w * 0.24), (r, w * 0.24), (r * 0.94, w / 2), (r * 0.86, w * 0.4)], V(*c), axis, seg)


def citrus(d, c, n, r, m='orange'):
    """A slice of orange on a hub: c the middle of its face, n outwards."""
    c, n = V(*c), Vector(n)
    fr = K.frame(c, n.cross(Z).normalized() if abs(n.z) < 0.9 else X, Z if abs(n.z) < 0.9 else Y, n)
    d(m, lambda q: q.cyl(c - n * 0.02, r, 0.05, axis=n, seg=22, bev=0.008))
    d('cart_b', lambda q: q.cyl(c + n * 0.004, r * 0.88, 0.014, axis=n, seg=22))
    d(m, lambda q: into(q, lambda s: [s.prism([V(math.cos(a + e) * r * rr, math.sin(a + e) * r * rr, 0.008) for e, rr in ((0, 0.12), (-0.3, 0.66), (-0.17, 0.79), (0.17, 0.79), (0.3, 0.66))], Z * 0.014) for a in (2 * PI * k / 8 for k in range(8))], fr))


def wheels():
    for s in (-1, 1):
        c = (-1.35, s * 1.26, 0.78)
        p, d = wheel('wheel', c, 0.78, 0.17)
        citrus(d, (-1.35, s * 1.36, 0.78), Y * s, 0.27)
        us(p, (-1.35, s * 1.345, 0.78), Y * s, True)
        PARTS['wheel', s] = p
        # mudguards
        p, d = up('mudguard', 'trim', lambda q: arc(q, c, 0.83, 0.88, 0.3, -20, 105, 8), lambda q: arc(q, c, 0.83, 0.88, 0.3, -20, 105, 20))  # noqa: B023
        d('cart_b', lambda q: arc(q, c, 0.875, 0.889, 0.07, -20, 105, 20), True)  # noqa: B023
        d('steel', lambda q: [K.bar(q, V(c[0] + 0.86 * math.sin(a), s * 1.13, c[2] + 0.86 * math.cos(a)), V(c[0], s * 1.13, c[2]), 0.016, 0.016) for a in (-0.3, 1.75)])  # noqa: B023
        us(p, (c[0], c[1], c[2] + 0.88), Z, True)
        us(p, (c[0] + 0.88 * math.sin(1.1), c[1], c[2] + 0.88 * math.cos(1.1)), (math.sin(1.1), 0, math.cos(1.1)), False, 0.2)
        PARTS['guard', s] = p
    c = (2.4, 0, 0.78)
    p, d = wheel('backwheel', c, 0.78, 0.15)
    for s in (-1, 1):
        citrus(d, (2.4, s * 0.1, 0.78), Y * s, 0.2, 'green')
    us(p, (2.4, -0.085, 0.78), -Y, True)
    PARTS['wheel', 0] = p
    # the frame of the bicycle behind it, with its rack, saddle, crank and chain
    tubes = [((0.8, 0, 1.2), (1.75, 0, 1.28), 0.05), ((0.8, 0, 0.72), (1.6, 0, 0.62), 0.055), ((1.6, 0, 0.62), (1.84, 0, 1.52), 0.045)]
    tubes += [((1.62, s * 0.03, 0.62), (2.4, s * 0.15, 0.78), 0.026) for s in (-1, 1)] + [((1.78, s * 0.03, 1.33), (2.4, s * 0.15, 0.78), 0.024) for s in (-1, 1)] + [((2.4, s * 0.15, 0.78), (2.72, s * 0.15, 1.66), 0.02) for s in (-1, 1)]
    p, d = up('bicycle', 'cart', [(0.77, 1.8, -0.06, 0.06, 1.15, 1.33), (1.54, 1.86, -0.055, 0.055, 0.56, 1.52), (0.77, 1.6, -0.06, 0.06, 0.58, 0.76), (1.85, 2.9, -0.2, 0.2, 1.62, 1.672)],
              lambda q: [K.bar(q, V(*a), V(*b), r * 2, r * 2, bev=r * 0.7) for a, b, r in tubes] and boxes(q, (1.95, 2.95, -0.2, 0.2, 1.635, 1.67), bev=0.012))
    d('steel', lambda q: K.hoop(q, [(0.12, -0.012), (0.2, -0.012), (0.2, 0.012), (0.12, 0.012)], V(1.6, -0.1, 0.62), Y, 22) and K.spokes(q, V(1.6, -0.1, 0.62), Y, 0.13, 6, 0.02, 0.02).cyl(V(1.6, 0, 0.62), 0.03, 0.42, axis=Y, seg=8))
    d('steel', lambda q: K.bar(q, V(1.6, -0.2, 0.62), V(1.6, -0.2, 0.86), 0.03, 0.03) and K.bar(q, V(1.6, 0.2, 0.62), V(1.6, 0.2, 0.38), 0.03, 0.03))
    d('black', lambda q: boxes(q, (1.5, 1.7, -0.42, -0.19, 0.845, 0.875), (1.5, 1.7, 0.19, 0.42, 0.365, 0.395), bev=0.01))
    d('dark', lambda q: tb(q, [(1.6, -0.1, 0.82), (2.4, -0.1, 0.87)], 0.012, 1, 4) and tb(q, [(1.6, -0.1, 0.42), (2.4, -0.1, 0.69)], 0.012, 1, 4) and K.hoop(q, [(0.06, -0.01), (0.09, -0.01), (0.09, 0.01), (0.06, 0.01)], V(2.4, -0.1, 0.78), Y, 14))
    us(p, (1.2, -0.06, 1.24), -Y, True)
    us(p, (1.2, 0.06, 1.24), Y, False, 0.2)
    ua(p, (2.6, 0, 1.672))
    ua(p, (1.84, 0, 1.52))
    p, d = up('saddle', 'black', [(1.6, 2.12, -0.17, 0.17, 1.53, 1.69)], lambda q: K.blend(q, [(V(1.98, 0, 1.63), (0.17, 0.17, 0.065)), (V(1.74, 0, 1.65), (0.15, 0.065, 0.045))], 0.05))
    d('steel', lambda q: K.torus(q, V(1.92, 0.08, 1.56), 0.035, 0.01, axis=Z, seg=10) and K.torus(q, V(1.92, -0.08, 1.56), 0.035, 0.01, axis=Z, seg=10))
    PARTS['saddle'] = p
    # the handlebar, on the back of the box
    p, d = up('handlebar', 'steel', [(0.757, 0.92, -0.165, 0.165, 1.62, 1.95), (1.06, 1.34, -0.6, 0.6, 1.82, 1.94)],
              lambda q: tb(q, [(0.77, 0, 1.79), (1.05, 0, 1.8), (1.12, 0, 1.88)], 0.04, 3, 8) and tb(q, [(1.36, -0.58, 1.9), (1.2, -0.42, 1.92), (1.12, -0.15, 1.88), (1.12, 0.15, 1.88), (1.2, 0.42, 1.92), (1.36, 0.58, 1.9)], 0.026, 4, 8))
    d('cart', lambda q: K.sb(q, 0.757, 0.8, -0.165, 0.165, 1.63, 1.94, 0.01))
    d('rubber', lambda q: [q.cyl(V(1.32, s * 0.54, 1.905), 0.038, 0.16, axis=V(0.75, s * 0.66, -0.06), seg=9) for s in (-1, 1)])
    d('gold', lambda q: q.lathe([(0.055, 0), (0.05, 0.025), (0.03, 0.045), (0.004, 0.05)], V(1.13, 0.3, 1.915), 14))
    us(p, (1.12, 0, 1.94), Z, True)
    PARTS['handlebar'] = p


def arc(q, c, r0, r1, w, a0, a1, n):
    """Part of a ring round c in the x-z plane, from a0 to a1 degrees from the top towards the back, w wide."""
    P = [(math.sin(a), math.cos(a)) for a in K.span(a0 * D2R, a1 * D2R, n)]
    c = V(*c)
    K.slab_into(q.bm, [[c + V(s * r1, y, k * r1) for y in (-w / 2, w / 2)] for s, k in P], [[c + V(s * r0, y, k * r0) for y in (-w / 2, w / 2)] for s, k in P], True)
    return q


# ----- above: the counter, the canopy and the cone -----
CZ = 2.56                                               # the top of the counter
AX, AW, AZ, AH = (-2.9, -1.72, -0.42, 0.98), 1.32, 3.6, 0.5         # the canopy: its seams, half its width, the height of its edge, the arch


def A(x, t, d=0.0):
    """The canopy: t from -1 to 1 across it, d above it."""
    a = t * 0.72
    r = AW / math.sin(0.72)
    k = AH / (1 - math.cos(0.72))
    n = V(0, math.sin(a) * k, math.cos(a) * r).normalized()
    return V(x, r * math.sin(a), AZ + AH - k * (1 - math.cos(a))) + n * d, n


def topside():
    ua('tray', (0, 0, 0.78))
    for i, (x0, x1) in enumerate(((XN - RR, -0.9), (-0.893, XE))):
        p, d = up('counter', 'wood', lambda q: deckplate(q, x0, x1, 2.407, CZ, 0.09, 2, 1), lambda q: deckplate(q, x0, x1, 2.407, CZ, 0.09, 6), bev=0.02)  # noqa: B023
        q0, q1_ = (L1 + XN + 0.9, LS - (L1 + XN + 0.9)) if i == 0 else (0, 0)
        if i == 0:
            d('trim', lambda q: rope(q, [F(s, 2.48, 0.09)[0] for s in K.span(XE + 0.905, LS - XE - 0.905, 34)], 0.03, 6))
        else:
            d('trim', lambda q: [rope(q, [F(s, 2.48, 0.09)[0] for s in ss], 0.03, 6) for ss in ((0.02, 0.8, 1.63), (LS - 1.63, LS - 0.8, LS - 0.02))])
        PARTS['counter', i] = p
    for i, (x, w) in enumerate(((-1.95, 0.84), (0.62, 0.93))):       # two bows on posts
        top = A(x, 0)[0].z - 0.185
        P = [(x, -w, CZ + 0.012), (x, -w, 3.38), (x, -w * 0.92, 3.6)] + [tuple(A(x, t, -0.18)[0]) for t in (-0.6, -0.3, 0, 0.3, 0.6)] + [(x, w * 0.92, 3.6), (x, w, 3.38), (x, w, CZ + 0.012)]
        p, d = up('post', 'cart_b', [(x - 0.045, x + 0.045, s * w - 0.045, s * w + 0.045, CZ + 0.008, 3.58) for s in (-1, 1)] + [(x - 0.045, x + 0.045, -0.5, 0.5, top - 0.06, top + 0.045), (x - 0.045, x + 0.045, -w, -0.4, 3.53, top), (x - 0.045, x + 0.045, 0.4, w, 3.53, top)],
                  lambda q: rope(q, K.flowing([V(*v) for v in P], 0.04, 3)[0], 0.04, 8))  # noqa: B023
        d('cart', lambda q: [K.torus(q, V(x, s * w, z), 0.042, 0.013, seg=10, ring=5) for s in (-1, 1) for z in K.span(CZ + 0.14, 3.3, 7)])  # noqa: B023
        d('trim', lambda q: [q.cyl(V(x, s * w, CZ + 0.03), 0.085, 0.045, seg=14) for s in (-1, 1)])  # noqa: B023
        for s in (-1, 1):
            us(p, (x, s * w + s * 0.045, 2.85), Y * s, s < 0, 0.0 if s < 0 else 0.1)
        ua(p, (x, 0, top + 0.045), mc=0.0)
        PARTS['post', i] = p
    for i, (x0, x1) in enumerate(zip(AX, AX[1:])):
        a, b = x0 + E * (i > 0), x1 - E * (i < 2)
        slabby = lambda q, nx, nt: K.slab_into(q.bm, [[A(x, t)[0] for t in K.span(-1, 1, nt)] for x in K.span(a, b, nx)], [[A(x, t, -0.13)[0] for t in K.span(-1, 1, nt)] for x in K.span(a, b, nx)], True)  # noqa: B023,E731
        p, d = up('canopy', 'awn_b', lambda q: slabby(q, 1, 8), lambda q: slabby(q, 5, 20))  # noqa: B023
        n = round((x1 - x0) / 0.236)
        w = (x1 - x0) / n
        for k in range(n):
            u0, u1 = x0 + w * k, x0 + w * (k + 1)
            u0, u1 = max(u0, a + 0.002), min(u1, b - 0.002)
            red = (k + {0: 0, 1: 1, 2: 0}[i]) % 2 == 0
            if red:
                d('awn', lambda q: K.skin(q, lambda t, x: A(x, t), (-1, 1), (u0, u1), (20, 1), 0.006), True)  # noqa: B023
                d('awn', lambda q: K.skin(q, lambda t, x: (A(x, t, -0.13)[0], -A(x, t)[1]), (-1, 1), (u0, u1), (12, 1), 0.006), True)  # noqa: B023
            for s in (-1, 1):                   # the scallops
                e = A(0, s)[0]
                xm, ry = (u0 + u1) / 2, (u1 - u0) / 2
                d('awn' if red else 'awn_b', lambda q: q.prism([V(u0, e.y - s * 0.012, e.z + 0.0), V(u0, e.y + s * 0.012, e.z - 0.1)] + [V(xm - ry * math.cos(t), e.y + s * 0.014, e.z - 0.1 - 0.07 * math.sin(t)) for t in K.span(0.3, PI - 0.3, 5)] + [V(u1, e.y + s * 0.012, e.z - 0.1), V(u1, e.y - s * 0.012, e.z)], Y * s * 0.018))  # noqa: B023
        if i != 1:                              # the ends, with a scalloped edge as well
            xx, sg = (x0, -1) if i == 0 else (x1, 1)
            ts = K.span(-1, 1, 13)
            for k, (t0, t1) in enumerate(zip(ts, ts[1:])):
                P = [A(xx, t0, -0.05)[0], A(xx, t1, -0.05)[0]]
                m_ = (P[0] + P[1]) / 2
                L = [V(xx, P[1].y, P[1].z - 0.1), V(xx, m_.y + (P[1].y - m_.y) * 0.6, m_.z - 0.16), V(xx, m_.y, m_.z - 0.175), V(xx, m_.y + (P[0].y - m_.y) * 0.6, m_.z - 0.16), V(xx, P[0].y, P[0].z - 0.1)]
                d('awn' if k % 2 == 0 else 'awn_b', lambda q: q.prism([P[0], P[1]] + L, X * sg * 0.018))  # noqa: B023
        for t, mc in ((-0.62, 0), (0.62, 0.1)):
            v, n_ = A((x0 + x1) / 2, t)
            us(p, v, n_, not mc, mc)
        PARTS['canopy', i] = p


def giant():
    """The cone on the roof, taller than two penguins, with somebody hiding in it from the sun."""
    ax = V(-0.13, -0.1, 1).normalized()
    o = V(-1.06, 0, A(0, 0)[0].z)
    T = Matrix.Translation(o) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(0.4, 4, 'Z') @ Matrix.Scale(0.87, 4)
    hoopy = lambda loop: (lambda q: into(q, lambda s: K.hoop(s, loop, seg=26), T))  # noqa: E731
    px = lambda q: (q.cyl(o + Z * 0.076, 0.37, 0.137, seg=14), K.hoop(q, [(0.25, o.z + 0.15), (0.35, o.z + 0.15), (0.32, o.z + 0.27), (0.25, o.z + 0.27)], V(o.x, o.y, 0), seg=14))  # noqa: E731
    p, d = up('coneholder', 'trim', px, hoopy([(0.2, 0.03), (0.4, 0.0), (0.42, 0.1), (0.36, 0.3), (0.3, 0.3), (0.2, 0.14)]))
    d('trim', lambda q: q.cyl(o + Z * 0.03, 0.42, 0.045, seg=24))
    for a in (0.9, 0.9 + PI):
        us(p, (o.x + 0.36 * math.cos(a) * 0, o.y + 0.36 * (1 if a > 2 else -1), o.z + 0.17), Y * (1 if a > 2 else -1), a < 2, 0.0 if a < 2 else 0.1)
    ua(PARTS['canopy', 1], tuple(o))
    PARTS['holder'] = p
    # the wafer: hollow, with its lattice
    h0, h1, r0, r1 = 0.16, 1.14, 0.2, 0.6
    rad = lambda z: r0 + (r1 - r0) * (z - h0) / (h1 - h0)  # noqa: E731
    loop = [(0.02, h0), (r0, h0), (r1, h1), (r1 + 0.05, h1 + 0.015), (r1 + 0.05, h1 + 0.13), (r1 - 0.05, h1 + 0.13), (r1 - 0.09, h1), (r0 - 0.05, h0 + 0.12), (0.02, h0 + 0.12)]
    f = Fine()
    f.px.cyl(T @ V(0, 0, (h0 + 0.54) / 2), r0 - 0.02, 0.46 - h0, axis=ax, r2=rad(0.5) - 0.02, seg=10)
    into(f.px, lambda s: K.hoop(s, [(rad(0.5) - 0.12, 0.49), (rad(0.5) - 0.02, 0.49), (r1 + 0.03, h1 + 0.13), (r1 - 0.09, h1 + 0.13)], seg=12), T)
    f.look(lambda q: into(q, lambda s: K.hoop(s, loop, seg=30), T))
    place_px(f, U)
    p = part('cone', 'waffle', f)
    d = lambda m, fn: deco(p, m, into(Shape(), lambda q: into(q, fn, T), U))  # noqa: E731
    q = lambda s: [rope(s, [V(math.cos(a + e * t * 1.25) * (rad(z) + 0.006), math.sin(a + e * t * 1.25) * (rad(z) + 0.006), z) for t, z in ((j / 7, 0.3 + 0.8 * j / 7) for j in range(8))], 0.013, 4) for a in (2 * PI * k / 12 for k in range(12)) for e in (-1, 1)]  # noqa: E731
    d('waffle_b', q)
    a = V(math.sin(0.5), -math.cos(0.5), 0)
    sc = T @ (a * rad(0.85) + Z * 0.85)
    us(p, tuple(sc), T.to_3x3() @ (a - Z * 0.39).normalized() * 1.0, True)
    us(p, tuple(T @ (-a * rad(0.85) + Z * 0.85)), T.to_3x3() @ (-a - Z * 0.39).normalized(), False, 0.2)
    PARTS['cone'] = p
    ua(PARTS['cone'], tuple(T @ V(0, 0, 0.5)), ax)
    # the scoops
    def scoop(name, m, c, r, h, drips, screwz, seed):
        c = V(*c)
        prof = [(r * 0.9, 0.0), (r * 1.06, 0.05), (r * 1.08, 0.12), (r, 0.2), (r * 0.985, h * 0.5), (r * 0.84, h * 0.74), (r * 0.55, h * 0.92), (r * 0.02, h)]

        def look(q):
            n0 = len(q.bm.verts)
            K.turned(q, prof, c, seg=28)
            q.bm.verts.ensure_lookup_table()
            for v in q.bm.verts[n0:]:           # a skirt, like a scoop has
                w = v.co - c
                if w.z < 0.16:
                    a = math.atan2(w.y, w.x)
                    k = 1 + 0.045 * math.sin(a * 9 + seed) + 0.03 * math.sin(a * 17 + seed * 2)
                    v.co = c + V(w.x * k, w.y * k, w.z + 0.03 * math.sin(a * 5 + seed) * (w.z > 0.03))
            for a, l in drips:
                b = V(math.cos(a), math.sin(a), 0)
                tb(q, [c + b * r * 0.98 + Z * 0.14, c + b * r * 1.09 + Z * 0.04, c + b * r * 1.04 - Z * l * 0.6, c + b * r * 0.99 - Z * l], [0.05, 0.05, 0.035, 0.05], 3, 8)
        f = Fine()
        into(f.px, lambda s: K.turned(s, [prof[0], prof[1], prof[3], prof[4], prof[5], prof[7]], c, seg=12), T)
        f.look(lambda q: into(q, look, T))
        place_px(f, U)
        p = part(name, m, f)
        d = lambda m2, fn: deco(p, m2, into(Shape(), lambda q: into(q, fn, T), U))  # noqa: E731
        PARTS[name] = p
        d.T = T
        return p, d
    p, d = scoop('scoop', 'berry', (0, 0, h1 + 0.137), 0.62, 0.62, ((0.3, 0.42), (2.2, 0.3), (3.7, 0.55), (4.4, 0.24), (5.3, 0.5)), 0, 1)
    d('cherry', lambda q: [q.blob(V(math.cos(a) * 0.62 * k, math.sin(a) * 0.62 * k, h1 + 0.137 + z), (0.035, 0.035, 0.035), seg=7, rings=5) for a, k, z in ((0.9, 0.98, 0.28), (3.2, 0.98, 0.3), (4.9, 0.97, 0.32), (5.9, 0.96, 0.34), (1.7, 0.95, 0.36), (4.2, 0.99, 0.2))])
    a = V(math.sin(-0.35), -math.cos(-0.35), 0)
    us(p, tuple(T @ (V(0, 0, h1 + 0.137 + 0.3) + a * 0.615)), T.to_3x3() @ (a + Z * 0.08).normalized(), True)
    z2 = h1 + 0.137 + 0.5
    ua(p, tuple(T @ V(0.02, 0, h1 + 0.137 + 0.618)), ax)
    p, d = scoop('scoop2', 'vanilla', (0.03, 0.02, z2 + 0.127), 0.5, 0.54, ((1.2, 0.2), (2.9, 0.3), (4.9, 0.32)), 0, 3)
    d('waffle_b', lambda q: [q.blob(V(0.03 + math.cos(k * 2.4) * 0.47 * w, 0.02 + math.sin(k * 2.4) * 0.47 * w, z2 + 0.127 + z), (0.012,) * 3, seg=5, rings=4) for k in range(14) for w, z in (((1.04, 0.24) if k % 2 else (0.98, 0.33)),)])
    a = V(math.sin(0.6), -math.cos(0.6), 0)
    us(p, tuple(T @ (V(0.03, 0.02, z2 + 0.127 + 0.26) + a * 0.495)), T.to_3x3() @ a, True)
    ua(p, tuple(T @ V(0.03, 0.02, z2 + 0.127 + 0.538)), ax)
    z3 = z2 + 0.127 + 0.43
    p, d = scoop('scoop3', 'choc', (-0.02, 0, z3 + 0.115), 0.4, 0.44, ((0.4, 0.18), (3.4, 0.26), (5.1, 0.2)), 0, 5)
    a = V(math.sin(-0.5), -math.cos(-0.5), 0)
    us(p, tuple(T @ (V(-0.02, 0, z3 + 0.115 + 0.22) + a * 0.396)), T.to_3x3() @ a, True)
    PARTS['T'] = T
    PARTS['top'] = T @ V(-0.02, 0, z3 + 0.115 + 0.44)


def place_px(f, m):
    """Moves a Fine that was drawn in the frame of the tricycle into the world."""
    K.place(f.px, m)
    K.place(f, m)


# ===================================================================== the crew =====================================================================
def cp(x, y, z):
    return U @ V(x, y, z + 0.0065)


def cart(host, name, m, x, y, z, half, h, look, turn=0.0, **k):
    """A thing on or in the tricycle."""
    h_ = PARTS[host] if isinstance(host, (str, tuple)) else host
    p, d = on(h_, name, m, cp(x, y, z), half, h, look, turn + 9, **k)
    d.w = lambda m2, s, o, sz, n=-Y, **kw: num(p, cp(x, y, z), turn + 9, s, o, sz, m2, n)
    return p, d


def cpeng(host, x, y, z, turn=0.0, k=1.0, name='penguin', **kw):
    h_ = PARTS[host] if isinstance(host, (str, tuple)) else host
    return peng(name, cp(x, y, z), turn + 9, k, None if name in LOOSE else h_, **kw)


def bow(d, m='red'):
    d(m, lambda q: [q.cyl(V(e * 0.024, -0.098, 0.375), 0.004, 0.045, axis=V(e, 0, 0), r2=0.024, seg=6) for e in (-1, 1)] and q.blob(V(0, -0.1, 0.375), (0.012,) * 3, seg=6, rings=4))


def icebag(d):
    hd(d, 'sea_b', lambda q: K.blend(q, [(V(0, 0, 0.115), (0.1, 0.095, 0.05)), (V(0, 0, 0.155), (0.055, 0.055, 0.04))], 0.035))
    hd(d, 'cart_b', lambda q: q.cyl(V(0, 0, 0.192), 0.03, 0.03, seg=9))


def cap(d, m='navy', peak='black', badge=True):
    hd(d, m, lambda q: q.cyl(V(0, 0.005, 0.105), 0.088, 0.045, seg=14).cyl(V(0, 0.005, 0.142), 0.115, 0.04, r2=0.1, seg=16))
    hd(d, peak, lambda q: q.blob(V(0, -0.095, 0.085), (0.075, 0.05, 0.012), seg=10, rings=5))
    if badge:
        hd(d, 'gold', lambda q: q.blob(V(0, -0.09, 0.115), (0.022, 0.012, 0.02), seg=7, rings=5))


def sunhat(d, m='towel', band='cart_b', w=0.19):
    hd(d, m, lambda q: q.cyl(V(0, 0.005, 0.08), w, 0.014, seg=18).lathe([(0.1, 0.08), (0.095, 0.13), (0.07, 0.165), (0.01, 0.175)], V(0, 0.005, 0), 14))
    hd(d, band, lambda q: q.cyl(V(0, 0.005, 0.1), 0.104, 0.028, seg=14))


def downstairs():
    """The lower floor of the box, behind the lower walls: the bathroom, the living room and the wardrobe."""
    z = 0.78
    p, d = up('mezzanine', 'wood', lambda q: deckplate(q, XN - RR, XE - 0.1, 1.537, 1.655, -0.105, 2, 1), lambda q: deckplate(q, XN - RR + 0.105, XE - 0.1, 1.537, 1.655, -0.105), bev=0.015)
    d('wood_b', lambda q: [R.quad(q, [V(-2.35 + 0.4 * (abs(y) > 0.55), y - 0.004, 1.6562), V(0.63, y - 0.004, 1.6562), V(0.63, y + 0.004, 1.6562), V(-2.35 + 0.4 * (abs(y) > 0.55), y + 0.004, 1.6562)], Z) for y in K.span(-0.75, 0.75, 6)], True)
    d('lamp', lambda q: [q.blob(V(x, 0, 1.53), (0.07, 0.07, 0.03), seg=10, rings=5) for x in (-1.8, -0.8, 0.2)])
    PARTS['mezz'] = p
    for x, y, mc in ((-2.28, 0.0, 0), (-0.92, -0.62, 0.1), (0.05, -0.74, 0.2)):
        us(p, (x, y, 1.655), Z, not mc, mc)
    # a bath of ice cubes
    p, d = cart('tray', 'icebath', 'cart_b', -1.85, 0.05, z, (0.37, 0.26), 0.3, lambda q: q.lathe([(0.24, 0.05), (0.3, 0.12), (0.34, 0.3), (0.37, 0.31), (0.37, 0.27), (0.33, 0.26)], seg=22) and [q.blob(V(sx * 0.2, sy * 0.15, 0.04), (0.035, 0.035, 0.045), seg=7, rings=5) for sx in (-1, 1) for sy in (-1, 1)], 70, at=(0, 0.02, 0.63))
    r = random.Random(3)
    d('ice', lambda q: [q.box(V(-0.055, -0.055, -0.05), V(0.055, 0.055, 0.05), 0.013, at_(V(math.cos(a) * w, math.sin(a) * w, 0.29 + r.uniform(0, 0.05)), r.uniform(0, 90)) @ Matrix.Rotation(r.uniform(-0.5, 0.5), 4, 'X')) for a, w in [(k * 0.9, 0.22 + 0.03 * (k % 2)) for k in range(7)] + [(k * 1.5 + 0.4, 0.13) for k in range(4)]])
    h = more_penguin(d, Matrix.Translation(V(0, 0.02, 0.06)) @ Matrix.Rotation(-0.15, 4, 'X'), eyes='shut', arms=((-0.24, -0.02, 0.27), (0.22, -0.12, 0.42)), feet=False)
    h('duck', lambda q: into(q, lambda s: K.blend(s, [(V(0, 0.0, 0.025), (0.035, 0.045, 0.028)), (V(0, -0.02, 0.066), (0.025, 0.025, 0.025))], 0.02), Matrix.Translation(V(0, 0, 0.085))))
    # the sofa, and the goldfish they watch
    p, d = cart('tray', 'sofa', 'trim', -0.62, 0.6, z, (0.4, 0.2), 0.42, lambda q: boxes(q, (-0.36, 0.36, -0.18, 0.18, 0.05, 0.17), (-0.38, 0.38, 0.1, 0.2, 0.05, 0.44), (-0.4, -0.31, -0.19, 0.19, 0.05, 0.28), (0.31, 0.4, -0.19, 0.19, 0.05, 0.28), bev=0.03), 0, at=(0.0, 0.15, 0.44))
    d('cart_b', lambda q: K.pillow(q, V(-0.22, 0.06, 0.25), (0.17, 0.17, 0.08), Matrix.Rotation(1.2, 4, 'X'), 6))
    for x, kw in ((-0.12, dict(eyes='open', arms=((-0.17, -0.06, 0.16), (0.12, -0.14, 0.24)))), (0.15, dict(eyes='open', arms=((-0.12, -0.14, 0.24), (0.17, -0.06, 0.16))))):
        more_penguin(d, Matrix.Translation(V(x, -0.03, 0.15)) @ Matrix.Rotation(-0.12, 4, 'X') @ Matrix.Scale(0.78, 4), **kw)
    d('red', lambda q: q.lathe([(0.055, 0), (0.075, 0.1)], V(0.015, -0.13, 0.2), 10))
    d('fish', lambda q: [q.blob(V(0.015 + 0.03 * math.cos(k * 1.3), -0.13 + 0.03 * math.sin(k * 1.3), 0.31), (0.018, 0.045, 0.02), seg=6, rings=5) for k in range(5)])
    p, d = cart('tray', 'fishtv', 'wood_b', -0.62, -0.38, z, (0.2, 0.17), 0.52, lambda q: boxes(q, (-0.2, 0.2, -0.15, 0.15, 0.0, 0.04), (-0.18, 0.18, -0.13, 0.13, 0.14, 0.18), bev=0.012) and [q.cyl(V(sx * 0.15, sy * 0.1, 0.08), 0.015, 0.16, seg=6) for sx in (-1, 1) for sy in (-1, 1)])
    d('glass', lambda q: q.lathe([(0.09, 0.182), (0.15, 0.24), (0.165, 0.33), (0.14, 0.43), (0.1, 0.48)], seg=18))
    d('foam', lambda q: K.torus(q, V(0, 0, 0.48), 0.1, 0.012, seg=16))
    d('fish_b', lambda q: q.blob(V(0.01, 0.02, 0.33), (0.07, 0.03, 0.042), seg=10, rings=7).prism([V(0.07, 0.02, 0.33), V(0.125, 0.025, 0.375), V(0.105, 0.02, 0.33), V(0.125, 0.015, 0.285)], Y * 0.01))
    d('black', lambda q: [q.blob(V(-0.035, 0.02 + e * 0.026, 0.34), (0.009,) * 3, seg=5, rings=4) for e in (-1, 1)])
    d('green', lambda q: [q.tube([V(x, -0.03, 0.2), V(x + 0.02, -0.03, 0.27), V(x - 0.01, -0.03, 0.35)], [0.012, 0.012, 0.003], seg=5) for x in (-0.07, 0.06)])
    d('steel', lambda q: q.cyl(V(0.06, 0.05, 0.57), 0.005, 0.2, axis=V(0.5, 0, 1), seg=5).cyl(V(-0.06, 0.05, 0.57), 0.005, 0.2, axis=V(-0.5, 0, 1), seg=5))
    # the wardrobe: seven times the same suit
    p, d = cart('tray', 'wardrobe', 'wood', 0.36, 0.6, z, (0.3, 0.17), 0.63, lambda q: boxes(q, (-0.3, 0.3, 0.12, 0.17, 0, 0.63), (-0.3, -0.26, -0.15, 0.17, 0, 0.63), (0.26, 0.3, -0.15, 0.17, 0, 0.63), (-0.32, 0.32, -0.17, 0.17, 0.59, 0.635), (-0.3, 0.3, -0.15, 0.17, 0.0, 0.05), bev=0.01))
    d('gold', lambda q: q.cyl(V(0, 0, 0.555), 0.01, 0.54, axis=X, seg=6))
    for j in range(5):
        x = -0.2 + 0.1 * j
        d('peng', lambda q: q.prism([V(x - 0.03, -0.1, 0.5), V(x - 0.03, 0.09, 0.5), V(x - 0.03, 0.1, 0.16), V(x - 0.03, 0.05, 0.12), V(x - 0.03, -0.11, 0.2)], X * 0.05))  # noqa: B023
        d('white', lambda q: q.prism([V(x - 0.034, -0.105, 0.49), V(x - 0.034, -0.02, 0.5), V(x - 0.034, -0.105, 0.3)], X * 0.058))  # noqa: B023
        d('steel', lambda q: q.cyl(V(x, 0, 0.53), 0.005, 0.06, seg=5))  # noqa: B023
    d('orange', lambda q: [q.blob(V(-0.17 + 0.085 * j, -0.06, 0.065), (0.035, 0.07, 0.018), seg=7, rings=5) for j in range(5)])
    # breakfast, lunch and dinner
    p, d = cart('tray', 'crates', 'wood_b', 0.34, -0.5, z, (0.24, 0.19), 0.5, lambda q: [boxes(q, (-0.23 + o, 0.23 + o, -0.17, 0.17, zz, zz + 0.03), (-0.23 + o, 0.23 + o, -0.17, -0.14, zz + 0.04, zz + 0.2), (-0.23 + o, 0.23 + o, 0.14, 0.17, zz + 0.04, zz + 0.2), (-0.23 + o, -0.2 + o, -0.17, 0.17, zz, zz + 0.21), (0.2 + o, 0.23 + o, -0.17, 0.17, zz, zz + 0.21), bev=0.0) for zz, o in ((0, 0), (0.215, 0.02))], -4, at=(0.02, 0, 0.5))
    d('fish', lambda q: [into(q, lambda s: s.blob(V(0, 0, 0), (0.1, 0.032, 0.042), seg=9, rings=6).prism([V(0.085, 0, 0), V(0.145, 0, 0.045), V(0.12, 0, 0), V(0.145, 0, -0.04)], Y * 0.012), at_(V(-0.02 + 0.05 * (k % 3), -0.09 + 0.06 * (k % 4), 0.4 + 0.012 * k), k * 47)) for k in range(6)])
    d('ice', lambda q: [q.box(V(-0.03, -0.03, -0.03), V(0.03, 0.03, 0.03), 0.006, at_(V(-0.12 + 0.05 * k, 0.1 - 0.07 * (k % 3), 0.415), 25 * k)) for k in range(6)])
    d.w('black', 'ONTBIJT', (0, -0.172, 0.12), 0.07)
    d.w('black', 'LUNCH', (0.02, -0.172, 0.335), 0.07)


def upstairs():
    """The upper floor: the bedroom, the nursery and the machine that everybody loves."""
    z = 1.655
    p, d = cart('mezz', 'bunk', 'trim', 0.2, 0.55, z, (0.44, 0.21), 0.62, lambda q: boxes(q, (-0.42, 0.42, -0.19, 0.19, 0.06, 0.12), (-0.42, 0.42, -0.19, 0.19, 0.37, 0.43), bev=0.012) and [q.cyl(V(sx * 0.42, sy * 0.19, 0.31), 0.022, 0.62, seg=8) for sx in (-1, 1) for sy in (-1, 1)] and [q.cyl(V(0.3 - 0.0, -0.215, 0.1 + 0.08 * k), 0.009, 0.16, axis=X, seg=5) for k in range(5)], 0, at=(-0.42, -0.19, 0.62))
    for zz, m in ((0.12, 'towel'), (0.43, 'cart')):
        d('cart_b', lambda q: K.sb(q, -0.4, 0.4, -0.17, 0.17, zz - 0.005, zz + 0.045, 0.012))  # noqa: B023
        more_penguin(d, Matrix.Translation(V(0.02, 0, zz + 0.12)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(-PI / 2, 4, 'X') @ Matrix.Scale(0.7, 4) @ Matrix.Translation(V(0, 0, 0)), eyes='shut', feet=True, arms=((-0.13, -0.1, 0.22), (0.13, -0.1, 0.22)))  # noqa: B023
        d(m, lambda q: q.blob(V(0.2, 0, zz + 0.1), (0.2, 0.17, 0.115), seg=14, rings=8))  # noqa: B023
    # the machine
    p, d = cart('mezz', 'compressor', 'ice_b', -1.4, 0.0, z, (0.27, 0.22), 0.56, lambda q: boxes(q, (-0.27, 0.27, -0.21, 0.21, 0.04, 0.56), bev=0.035), 0, at=(0.08, 0.0, 0.56))
    d('steel', lambda q: [K.sb(q, -0.2, 0.2, -0.222, -0.205, 0.32 + 0.045 * k, 0.345 + 0.045 * k) for k in range(4)] and K.torus(q, V(0.16, 0, 0.6), 0.07, 0.014, axis=Y, seg=12))
    d('white', lambda q: K.sb(q, -0.23, 0.23, -0.226, -0.205, 0.09, 0.28, 0.006))
    d.w('red', 'NIET', (0, -0.227, 0.225), 0.07)
    d.w('red', 'KNUFFELEN', (0, -0.227, 0.14), 0.062)
    d('foam', lambda q: [q.blob(V(x, -0.2, 0.55), (0.05, 0.03, 0.025), seg=7, rings=5) for x in (-0.2, -0.1, 0.02, 0.2)])
    p, d = cpeng('mezz', -1.86, 0.0, z, 90, 1.0, 'hugger', eyes='shut', arms=((-0.13, -0.2, 0.36), (0.13, -0.2, 0.33)))
    p, d = cpeng('mezz', -1.45, -0.55, z, 172, 0.95, 'hugger', eyes='shut', arms=((-0.2, -0.17, 0.34), (0.2, -0.17, 0.4)))
    p, d = cpeng('mezz', -1.4, 0.56, z, 5, 0.95, 'hugger', eyes='shut', arms=((-0.2, -0.17, 0.34), (0.2, -0.17, 0.4)))
    d('towel', lambda q: K.torus(q, V(0, 0, 0.37), 0.09, 0.026, seg=14))
    # an egg in a cone, and a parent who knits: it will be cold in there
    p, d = cart('mezz', 'nursery', 'waffle', -0.5, 0.42, z, (0.17, 0.17), 0.5, lambda q: q.lathe([(0.03, 0.06), (0.16, 0.3), (0.165, 0.34), (0.14, 0.34), (0.05, 0.1)], seg=16))
    d('wood_b', lambda q: [q.tube([V(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.0), V(math.cos(a) * 0.1, math.sin(a) * 0.1, 0.17)], [0.016, 0.016], seg=6) for a in (0.5, 2.6, 4.7)] and K.torus(q, V(0, 0, 0.165), 0.1, 0.014, seg=14))
    d('white', lambda q: q.blob(V(0, 0, 0.37), (0.115, 0.115, 0.14), seg=16, rings=10))
    d('red', lambda q: K.torus(q, V(0, 0, 0.43), 0.1, 0.02, seg=16) and q.blob(V(0, 0, 0.53), (0.03,) * 3, seg=8, rings=5).lathe([(0.105, 0.43), (0.09, 0.47), (0.045, 0.51), (0.01, 0.515)], seg=14))
    p, d = cpeng('mezz', -0.35, -0.42, z, 35, 1.0, 'knitter', eyes='open', nod=14, arms=((-0.07, -0.17, 0.27), (0.07, -0.17, 0.27)))
    d('steel', lambda q: q.cyl(V(-0.03, -0.18, 0.3), 0.006, 0.2, axis=V(1, -0.2, 0.5), seg=5).cyl(V(0.03, -0.18, 0.3), 0.006, 0.2, axis=V(-1, -0.2, 0.5), seg=5))
    d('red', lambda q: K.sheet(q, [[V(-0.06 + 0.12 * i / 3, -0.185 - 0.05 * math.sin(j * 0.9), 0.28 - 0.055 * j if j < 5 else 0.02) - Y * (0.04 * max(0, j - 4)) for j in range(9)] for i in range(4)], 0.014))
    d('red', lambda q: q.blob(V(0.13, -0.17, 0.05), (0.055,) * 3, seg=9, rings=6))
    hd(d, 'gold', lambda q: [K.torus(q, V(e * 0.045, -0.105, 0.016), 0.028, 0.005, axis=Y, seg=10) for e in (-1, 1)])
    # a chick on a block of ice, and one that slides
    p, d = cart('mezz', 'slide', 'ice', 0.32, -0.32, z, (0.27, 0.2), 0.5, lambda q: q.prism([V(-0.26, -0.13, 0), V(0.27, -0.13, 0), V(0.27, -0.13, 0.05), V(0.05, -0.13, 0.13), V(-0.12, -0.13, 0.26), V(-0.26, -0.13, 0.27)], Y * 0.26, 0.015), 0, at=(-0.18, 0, 0.53))
    more_penguin(d, Matrix.Translation(V(-0.18, 0, 0.27)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Scale(0.45, 4), 'mouse', arms=((-0.24, -0.04, 0.36), (0.24, -0.04, 0.36)))
    more_penguin(d, Matrix.Translation(V(0.06, 0, 0.16)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(1.15, 4, 'X') @ Matrix.Scale(0.45, 4) @ Matrix.Translation(V(0, 0.1, -0.2)), 'mouse', arms=((-0.24, 0.04, 0.3), (0.24, 0.04, 0.3)), nod=-50)


def shopcounter():
    """What you see from the beach: the tubs, the vendors, the till and the cones."""
    c0, c1 = PARTS['counter', 0], PARTS['counter', 1]
    z = CZ
    p, d = cart(c1, 'tubs', 'steel', -0.12, -0.62, z, (0.58, 0.2), 0.24, lambda q: boxes(q, (-0.58, 0.58, -0.2, 0.2, 0.0, 0.17), bev=0.02), 0, at=(0.52, 0.12, 0.17))
    tubs = (('vanilla', 'VANILLE'), ('berry', 'AARDBEI'), ('choc', 'CHOCO'), ('fishice', 'VIS'))
    for i, (m, s) in enumerate(tubs):
        x = -0.42 + 0.27 * i
        d('cart_b', lambda q: q.lathe([(0.115, 0.15), (0.122, 0.2), (0.122, 0.215), (0.105, 0.215)], V(x, 0, 0), 16))  # noqa: B023
        lvl = {0: 0.02, 1: 0.03, 2: 0.0, 3: 0.09}[i]
        d(m, lambda q: q.blob(V(x, 0, 0.2), (0.106, 0.106, 0.02 + lvl), seg=12, rings=6))  # noqa: B023
        if i != 1:
            fl = facing(V(x, 0.04, 0.0), -Y)
            d('wood', lambda q: q.cyl(V(x, 0.05, 0.31), 0.007, 0.24, seg=5))  # noqa: B023
            d('paper', lambda q: K.sb(q, x - 0.085, x + 0.085, 0.034, 0.042, 0.36, 0.47))  # noqa: B023
            d.w('black' if i == 3 else 'red', 'OP' if i != 3 else 'VIS', (x, 0.034, 0.415), 0.075)
    d('fish', lambda q: [q.prism([V(0.36 + 0.06 * k, 0.0, 0.27), V(0.33 + 0.06 * k, 0.0, 0.36), V(0.36 + 0.06 * k, 0.0, 0.335), V(0.4 + 0.06 * k, 0.0, 0.36)], Y * 0.012) for k in range(2)])
    d('trim', lambda q: K.sb(q, -0.59, 0.59, -0.207, -0.19, 0.02, 0.12, 0.004))
    d.w('cream', 'ZELF OPGEGETEN', (0, -0.208, 0.07), 0.066)
    h = more_penguin(d, Matrix.Translation(V(-0.15, 0.0, 0.13)) @ Matrix.Rotation(-0.1, 4, 'X') @ Matrix.Scale(0.72, 4), eyes='shut', arms=((-0.2, -0.05, 0.22), (0.2, -0.05, 0.22)), feet=False)
    h('cart', lambda q: q.lathe([(0.105, 0.04), (0.1, 0.09), (0.06, 0.125), (0.01, 0.13)], seg=12).cyl(V(0, 0, 0.05), 0.112, 0.02, seg=12))
    d('berry', lambda q: [q.blob(V(-0.15 + a, b, 0.24), (0.035, 0.035, 0.03), seg=7, rings=5) for a, b in ((-0.08, -0.05), (0.07, -0.07), (0.0, -0.1), (0.09, 0.03))])
    # the vendor, with a bag of ice on his head
    p, d = cpeng(c1, -0.5, -0.12, z, 0, 1.18, 'vendor', arms=((-0.23, -0.17, 0.36), (0.2, -0.16, 0.3)), base=0.02)
    icebag(d)
    d('cart_b', lambda q: q.blob(V(0, -0.045, 0.17), (0.125, 0.1, 0.14), seg=12, rings=8))
    d('cart', lambda q: K.sb(q, -0.05, 0.05, -0.155, -0.14, 0.15, 0.22, 0.01))
    bow(d)
    cone(d, (-0.24, -0.2, 0.3), 1.1, ('vanilla', 'berry', 'pist'))
    p, d = cpeng(c1, 0.08, 0.12, z, 180, 1.1, 'cashier', arms=((-0.18, -0.12, 0.2), (0.25, -0.1, 0.45)))
    hd(d, 'green', lambda q: q.blob(V(0, -0.08, 0.06), (0.11, 0.09, 0.014), seg=12, rings=5) and K.torus(q, V(0, 0, 0.055), 0.103, 0.014, seg=14))
    d('paper', lambda q: K.sb(q, 0.2, 0.31, -0.12, -0.112, 0.42, 0.55))
    # the till, at the staff side
    p, d = cart(c1, 'till', 'gold', 0.1, 0.62, z, (0.22, 0.18), 0.42, lambda q: boxes(q, (-0.22, 0.22, -0.18, 0.18, 0, 0.13), bev=0.015) and q.prism([V(-0.19, -0.16, 0.12), V(-0.19, 0.15, 0.12), V(-0.19, 0.15, 0.32), V(-0.19, 0.04, 0.32)], X * 0.38, 0.015) and boxes(q, (-0.17, 0.17, 0.05, 0.13, 0.31, 0.43), bev=0.012), 180)
    d('black', lambda q: K.sb(q, -0.14, 0.14, 0.04, 0.052, 0.335, 0.41))
    d.w('lamp', 'PAUZE', (0, 0.039, 0.372), 0.055)
    d('cart_b', lambda q: [q.cyl(V(-0.12 + 0.08 * i, -0.09 + 0.065 * j, 0.19 + 0.066 * j), 0.022, 0.03, axis=V(0, -0.75, 0.6), seg=8) for i in range(4) for j in range(3)])
    # stacks of cones, straws and the sauces
    p, d = cart(c0, 'cones', 'waffle', -1.42, -0.5, z, (0.27, 0.17), 0.52, lambda q: [q.lathe([(0.068, 0.0), (0.03, 0.17)], V(x, y, 0.045 + 0.055 * j), 12) for x, y, n in ((-0.17, 0.02, 5), (0.0, -0.03, 7), (0.17, 0.02, 4)) for j in range(n)], 4, at=(0, -0.03, 0.545))
    d('trim', lambda q: K.sb(q, -0.27, 0.27, -0.13, 0.12, 0.0, 0.045, 0.012))
    d('waffle_b', lambda q: [K.torus(q, V(x, y, 0.05 + 0.055 * j), 0.068, 0.007, seg=12) for x, y, n in ((-0.17, 0.02, 5), (0.0, -0.03, 7), (0.17, 0.02, 4)) for j in range(n)])
    p, d = cart(c0, 'sauces', 'trim', -2.15, -0.12, z, (0.17, 0.17), 0.38, lambda q: q.cyl(V(0, 0, 0.02), 0.2, 0.04, seg=20).cyl(V(0, 0, 0.2), 0.02, 0.36, seg=8).cyl(V(0, 0, 0.37), 0.06, 0.02, seg=12), -50)
    for k, (m, a) in enumerate((('cherry', 0.3), ('choc', 1.86), ('yellow', 3.4), ('pist', 5.0))):
        o = V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.04)
        d(m, lambda q: q.lathe([(0.055, 0), (0.06, 0.16), (0.045, 0.2), (0.022, 0.21), (0.006, 0.32)], o, 10))  # noqa: B023
        d('white', lambda q: q.cyl(o + Z * 0.21, 0.04, 0.03, seg=10))  # noqa: B023
    # somebody has found the coldest spot of the counter
    p, d = cart(c0, 'nap', 'ice', -1.45, 0.42, z, (0.36, 0.21), 0.42, lambda q: boxes(q, (-0.36, 0.36, -0.2, 0.2, 0.0, 0.17), bev=0.035), 172)
    h = more_penguin(d, Matrix.Translation(V(0.33, 0, 0.28)) @ Matrix.Rotation(-PI / 2, 4, 'Z') @ Matrix.Rotation(PI / 2, 4, 'X'), eyes='shut', arms=((-0.24, -0.08, 0.3), (0.24, -0.08, 0.3)))
    d('sea_b', lambda q: [q.blob(V(x, y, 0.012), (0.09, 0.05, 0.012), seg=9, rings=4) for x, y in ((-0.34, -0.17), (0.2, -0.21))])


def riders():
    """Two at the pedals, one for the bell."""
    wa = PARTS
    p, d = cpeng(None, 1.6, -0.32, 0.875, -90, 0.98, 'pedaller', arms=((-0.2, 0.06, 0.3), (0.2, -0.1, 0.36)))
    hd(d, 'cart', lambda q: K.torus(q, V(0, 0, 0.045), 0.104, 0.017, seg=16))
    d('sea_b', lambda q: [q.blob(V(e * 0.17, -0.03, 0.6 + 0.03 * e), (0.013, 0.013, 0.022), seg=6, rings=5) for e in (-1, 1)])
    p, d = cpeng(None, 1.6, 0.32, 0.395, -90, 0.98, 'pedaller', eyes='shut', nod=22, arms=((-0.17, -0.06, 0.16), (0.19, -0.02, 0.15)))
    hd(d, 'cart', lambda q: K.torus(q, V(0, 0, 0.045), 0.104, 0.017, seg=16))
    hd(d, 'pink', lambda q: q.blob(V(0, -0.115, -0.055), (0.018, 0.02, 0.03), seg=7, rings=5))
    p, d = cpeng('saddle', 1.9, 0, 1.69, -90, 1.0, 'captain', arms=((-0.14, -0.2, 0.36), (0.14, -0.2, 0.36)), feet=True)
    cap(d, 'white')
    d('gold', lambda q: q.cyl(V(0.14, -0.23, 0.4), 0.02, 0.12, axis=V(0, -1, 0.3), r2=0.045, seg=10))
    # the box of emergency ices, with the pennant
    p, d = cart('bicycle', 'emergency', 'cart_b', 2.56, 0, 1.672, (0.24, 0.24), 0.42, lambda q: boxes(q, (-0.24, 0.24, -0.23, 0.23, 0, 0.3), bev=0.025), 0, at=(0.05, 0, 0.42))
    d('red', lambda q: boxes(q, (-0.255, 0.255, -0.245, 0.245, 0.3, 0.39), bev=0.025) and tb(q, [(-0.12, 0, 0.38), (-0.08, 0, 0.45), (0.08, 0, 0.45), (0.12, 0, 0.38)], 0.014, 3, 6))
    for s in (-1, 1):
        d.w('red', 'NOOD', (0, s * 0.232, 0.205), 0.11, Y * s)
        d.w('red', 'IJS', (0, s * 0.232, 0.075), 0.11, Y * s)
    d('steel', lambda q: q.cyl(V(0.2, 0.2, 0.9), 0.012, 1.1, seg=6))
    d('awn', lambda q: q.prism([V(0.2, 0.2, 1.44), V(0.2, 0.2, 1.14), V(0.75, 0.24, 1.29)], Y * 0.016))
    d('cart_b', lambda q: q.cyl(V(0.34, 0.212, 1.29), 0.09, 0.034, axis=Y, seg=14))
    d.w('black', '7', (0.34, 0.193, 1.29), 0.13)
    d.w('black', '7', (0.34, 0.231, 1.29), 0.13, Y)


def onroof():
    """Gulls who think they're next, and who sits in the cone."""
    p, d = gull('gull', cp(-2.3, 0, A(0, 0)[0].z), -20 + 9, 1.15, PARTS['canopy', 0])
    d('white', lambda q: q.prism([V(-0.06, -0.125, 0.28), V(0.06, -0.125, 0.28), V(0.045, -0.155, 0.16), V(-0.045, -0.155, 0.16)], Y * 0.012))
    d('red', lambda q: K.torus(q, V(0, -0.085, 0.285), 0.055, 0.012, seg=12))
    d('steel', lambda q: q.cyl(V(-0.17, -0.12, 0.2), 0.008, 0.26, seg=5) and [q.cyl(V(-0.17 + 0.02 * k, -0.12, 0.34), 0.005, 0.09, seg=4) for k in (-1, 0, 1)] and q.blob(V(0.17, -0.12, 0.28), (0.02, 0.008, 0.08), seg=7, rings=5).cyl(V(0.17, -0.12, 0.15), 0.008, 0.16, seg=5))
    d('gull_b', lambda q: [q.blob(V(e * 0.13, -0.06, 0.2), (0.06, 0.07, 0.03), seg=8, rings=5) for e in (-1, 1)])
    p, d = gull('gull', cp(0.35, 0, A(0, 0)[0].z), 160, 1.1, PARTS['canopy', 2], wings=((-0.4, 0.02, 0.5), (0.4, 0.02, 0.5)), nod=-18)
    more = Matrix.Translation(V(0.3, 0.12, -0.045)) @ Matrix.Rotation(0.8, 4, 'Z') @ Matrix.Scale(0.62, 4)
    look, bits, H = gull_(nod=-30)
    d('grey', lambda q: into(q, look, more))
    bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, more)))
    # the stowaway
    T = PARTS['T']
    M = U @ T @ Matrix.Translation(V(0, 0, 0.51))
    look, bits, H = penguin(eyes='shut', arms=((-0.2, -0.06, 0.4), (0.17, -0.12, 0.33)), nod=-12)
    k = 0.92
    f = Fine()
    G = M @ Matrix.Scale(k, 4)
    f.px.box(V(-0.17, -0.165, 0), V(0.17, 0.165, 0.585), 0, G)
    f.look(lambda q: into(q, look, G))
    p = part('stowaway', 'peng', f)
    bits(lambda m2, fn, *a: deco(p, m2, into(Shape(), fn, G)))
    deco(p, 'berry', into(Shape(), lambda q: into(q, lambda s: s.blob(V(0, -0.1, -0.05), (0.05, 0.03, 0.025), seg=8, rings=5), H), G))
    deco(p, 'steel', into(Shape(), lambda q: q.cyl(V(-0.21, -0.1, 0.5), 0.008, 0.2, seg=5).blob(V(-0.21, -0.1, 0.61), (0.026, 0.012, 0.035), seg=7, rings=5), G))
    scr(p, G @ V(0, 0, 0.585), G.to_3x3() @ Z, True)


def walls():
    """What hangs on the box."""
    sgn = lambda x: XE - x                                                     # noqa: E731  x on the front side -> s
    p, d, a, b = WALL[1, 0]
    txt(d, 'navy', 'MEEUW 7', F(sgn(-0.41), 1.97, 0.012)[0], -Y, 0.365, 0.03, 0.006)
    sw(p, sgn(0.6), 1.97, True)
    sw(p, sgn(-1.36), 1.97, False, 0.1)
    p, d, a, b = WALL[1, 3]
    txt(d, 'navy', 'MEEUW 7', F(LS - sgn(-0.41), 1.97, 0.012)[0], Y, 0.365, 0.03, 0.006)
    sw(p, LS - sgn(0.6), 1.97, True)
    sw(p, LS - sgn(-1.36), 1.97, False, 0.1)
    mid = L1 + LN / 2
    for i, e in ((1, -1), (2, 1)):
        p, d, a, b = WALL[1, i]
        ua(p, tuple(F(mid + e * 0.16, 1.95)[0]), F(mid + e * 0.16, 0)[1])
        sw(p, mid + e * 1.27, 1.97, False, 0.1)
        s = 'IJS' if e < 0 else 'VERS'
        o, n = F(mid + e * 0.83, 1.97, 0.012)
        st = [Shape()]
        fr = facing(o, n)
        K.letters(st[0], s, fr, 0.36, 0.028, 0.006, 1.05, curve=2)
        inv = fr.inverted()

        def curl(v):                            # round the nose
            w = inv @ v
            q, m = F(mid + e * 0.83 - w.x, 1.97 + w.y, 0.012 + w.z)  # noqa: B023
            return q
        K.bend(st[0], curl)
        d('navy', lambda q: q.bm.from_mesh(mesh_of(st[0])), True)  # noqa: B023
        p, d, a, b = WALL[0, i]
        sw(p, mid + e * 0.35, 1.17, True)
        sw(p, mid + e * 1.1, 1.3, False, 0.2)
        d('cart_b', lambda q: [q.blob(F(mid + e * (0.72 + 0.34 * k), 1.12, 0.0)[0], (0.02, 0.02, 0.02), seg=6, rings=4) for k in range(3)])  # noqa: B023
    # the gull on the bow
    p, d = up('figurehead', 'gull', lambda q: K.strip(q, F, K.span(L1 + LN / 2 - 0.33, L1 + LN / 2 + 0.33, 4), lambda s: 1.68, lambda s: 2.2, 1, 0.242, 0.243), fig)
    d('gull_b', lambda q: [q.prism([V(-2.7, e * 0.08, 2.08), V(-2.62, e * 0.34, 2.22), V(-2.5, e * 0.62, 2.2), V(-2.58, e * 0.42, 2.04), V(-2.65, e * 0.1, 1.86)], V(-0.03, 0, 0), 0.006) for e in (-1, 1)])
    d('beak', lambda q: q.cyl(V(-2.89, 0, 2.14), 0.03, 0.14, axis=V(-1, 0, -0.2), r2=0.008, seg=8))
    d('black', lambda q: [q.blob(V(-2.81, e * 0.062, 2.18), (0.014, 0.01, 0.016), seg=6, rings=4) for e in (-1, 1)])
    d('gold', lambda q: q.cyl(V(-2.61, 0, 1.66), 0.13, 0.06, axis=X, seg=16))
    us(p, (-2.83, 0, 1.92), -X, True)
    PARTS['figurehead'] = p
    # low, on the queue's side: today's prices, and a hatch for the drips
    p, d, a, b = WALL[0, 0]
    sw(p, sgn(0.62), 1.34, True)
    q, d = cartplaque(p, 'price', 'paper', (0.12, -RR, 1.17), -Y, 0.62, 0.5, 0.13, lambda s: K.sb(s, -0.31, 0.31, -0.25, 0.25, 0, 0.125, 0.012))
    d('trim', lambda s: boxes(s, (-0.31, 0.31, 0.12, 0.25, 0.1, 0.134), bev=0.006))
    for s, y, h, m in (('VANDAAG', 0.185, 0.085, 'cream'), ('1 BOL', 0.055, 0.075, 'black'), ('OF', -0.05, 0.05, 'black'), ('GEEN BOL', -0.16, 0.075, 'black')):
        dtext(d, m, s, (0, y, 0.134 if y > 0.15 else 0.126), h)
    # the staff entrance, with somebody halfway in
    p, d, a, b = WALL[0, 3]
    sw(p, LS - sgn(-1.35), 1.17, False, 0.2)
    q, d = cartplaque(p, 'staffdoor', 'cart_b', (0.02, RR, 1.17), Y, 0.86, 0.68, 0.13, lambda s: boxes(s, (-0.43, 0.43, -0.34, 0.34, 0, 0.125), bev=0.012), screws=((-0.355, 0.0),), at=(0.1, 0))
    d0, d = d, lambda m, fn, *a: d0(m, lambda q: into(q, fn, Matrix.Translation(V(0, 0, 0.075))), *a)
    d('black', lambda s: K.sb(s, -0.25, 0.25, -0.32, 0.14, 0.04, 0.054))
    d('trim', lambda s: boxes(s, (-0.29, -0.25, -0.34, 0.17, 0.03, 0.08), (0.25, 0.29, -0.34, 0.17, 0.03, 0.08), (-0.29, 0.29, 0.14, 0.18, 0.03, 0.08), bev=0.008))
    dtext(d, 'black', 'PERSONEEL', (0, 0.255, 0.052), 0.095)
    for k in range(7):                          # the strips of a cold store
        d('ice' if k % 2 else 'ice_b', lambda s: K.sb(s, -0.245 + 0.07 * k, -0.18 + 0.07 * k, -0.3 + 0.16 * (2 < k < 6), 0.14, 0.056 + 0.006 * (k % 2), 0.066 + 0.006 * (k % 2)))  # noqa: B023
    d('peng', lambda s: K.blend(s, [(V(0.085, -0.18, 0.1), (0.13, 0.15, 0.12))], 0.04).cyl(V(0.085, -0.28, 0.21), 0.04, 0.1, axis=V(0, -0.35, 0.8), r2=0.01, seg=7))
    d('orange', lambda s: [s.blob(V(0.085 + e * 0.07, -0.33, 0.13), (0.04, 0.02, 0.065), seg=8, rings=5) for e in (-1, 1)])
    # the back: what the riders look at
    p, d, _, _ = WALL[1, 4]
    us(p, (XE, 0.74, 1.67), X, True)
    us(p, (XE, -0.74, 1.67), X, False, 0.1)
    d('cart_b', lambda q: K.sb(q, XE - 0.01, XE + 0.012, -0.5, 0.5, 2.0, 2.3, 0.004))
    txt(d, 'navy', 'NIET LIKKEN', (XE + 0.012, 0, 2.15), X, 0.13, 0.012)
    ua(p, (XE, 0.0, 1.79), X)
    p, d, _, _ = WALL[0, 4]
    us(p, (XE, 0.75, 0.95), X, True)
    us(p, (XE, -0.75, 0.95), X, False, 0.1)
    d('cart_b', lambda q: [q.cyl(V(XE, s * 0.45, 1.2), 0.17, 0.02, axis=X, seg=20) for s in (-1, 1)])
    d('red', lambda q: [K.hoop(q, [(0.145, -0.005), (0.17, -0.005), (0.17, 0.016), (0.145, 0.016)], V(XE + 0.006, s * 0.45, 1.2), X, 20) for s in (-1, 1)])
    txt(d, 'black', '7', (XE + 0.011, -0.45, 1.2), X, 0.19)
    txt(d, 'black', '-18', (XE + 0.011, 0.45, 1.2), X, 0.13)


def fig(q):
    K.blend(q, [(V(-2.68, 0, 1.95), (0.11, 0.12, 0.19)), (V(-2.75, 0, 2.17), (0.09, 0.08, 0.09))], 0.04)
    return q.cyl(V(-2.655, 0, 1.74), 0.02, 0.16, axis=V(-0.2, 0, 1), r2=0.08, seg=8)


def cartplaque(host, name, m, c, n, w, h, dd, look, **k):
    return plaque(host, name, m, U @ V(*c), (U3 @ Vector(n)).normalized(), w, h, dd, look, **k)


def dtext(d, m, s, o, h, depth=0.007):
    """Lettering on a plaque(): o in its frame."""
    return d(m, lambda q: K.letters(q, s, Matrix.Translation(V(*o)), h, depth, 0.002, 1.05, curve=2), True)


def shade():
    """Under the tricycle it's a degree cooler, and somebody sees business in that."""
    g = lambda x, y: ground(*(U @ V(x, y, 0)).xy)  # noqa: E731
    P = {}
    for k, (kind, x, y, t) in enumerate((('dog', -0.35, -0.42, 95), ('cat', -0.5, 0.42, 200), ('hedgehog', -1.75, 0.15, 60))):
        w = U @ V(x, y, 0)
        c = V(w.x, w.y, GZ + GAP)
        if kind == 'cat':
            K.cat(B, 'sleeper', c, t, pose='curl', size=1.15)
            anchor(g(x, y), V(w.x, w.y, GZ), Z)
            continue
        body, bits, H = R.critter(kind, ((-0.2, -0.02, 0.42), (0.2, -0.02, 0.42)), True, 'shut', 'pale')
        L = Matrix.Translation(V(0, 0.3, 0.12)) @ Matrix.Rotation(PI / 2, 4, 'X') @ Matrix.Scale(0.95 if kind == 'dog' else 0.75, 4)
        p, d = on(g(x, y), 'sleeper', kind, c, (0.2, 0.3), 0.26, lambda q: into(q, body, L), t, at=(0, 0.0, 0.25))
        bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, L)))
        d('towel' if kind == 'dog' else 'trim', lambda q: K.sb(q, -0.24, 0.24, -0.34, 0.34, 0.0, 0.014))
        P[kind] = d
    # rents by the hour
    w = U @ V(-0.2, -1.0, 0)
    p, d = crabby('landlord', V(w.x, w.y, GZ + GAP), 5, 1.05, g(-0.2, -1.0), claws=((-0.2, -0.12, 0.28), (0.22, -0.1, 0.16)))
    d('wood_b', lambda q: q.cyl(V(-0.22, -0.13, 0.36), 0.011, 0.44, seg=6))
    d('paper', lambda q: K.sb(q, -0.46, 0.02, -0.15, -0.135, 0.44, 0.69, 0.006))
    for s, zz, h in (('SCHADUW', 0.625, 0.075), ('1,- PER UUR', 0.52, 0.062)):
        num(p, V(w.x, w.y, GZ + GAP), 5, s, V(-0.22 * 1.05, -0.151 * 1.05, zz * 1.05), h * 1.05)


# ===================================================================== the front: who wants an ice =====================================================================
def shades(d, k=1.0, z=0.645, y=-0.083, m='black'):
    """Sunglasses on somebody of folk()."""
    d(m, lambda q: [q.box(V(e * 0.034 - 0.028, y - 0.012, z - 0.018), V(e * 0.034 + 0.028, y + 0.004, z + 0.018), 0.006) for e in (-1, 1)] and q.box(V(-0.085, y, z + 0.006), V(0.085, y + 0.006, z + 0.016)))


def towel(q, w, h, wave=0.012):
    """A towel on the sand."""
    P = [[V(-w / 2 + w * i / 6, -h / 2 + h * j / 8, 0.03 + wave * math.sin(j * 1.7 + i)) for j in range(9)] for i in range(7)]
    return K.sheet(q, P, 0.024, False)


def front():
    # the best customer: he's been waiting since the winter
    p, d = stand('snowman', 'foam', -0.42, -2.0, (0.24, 0.22), 0.86, lambda q: q.blob(V(0, 0, 0.17), (0.25, 0.23, 0.19), seg=18, rings=10).blob(V(0.02, 0, 0.44), (0.17, 0.165, 0.15), seg=16, rings=9).blob(V(0.045, -0.02, 0.66), (0.125, 0.12, 0.11), seg=14, rings=9), 178, at=(0.045, -0.02, 0.97))
    d('sea_b', lambda q: q.prism([V(math.cos(a) * 0.36 * (1 + 0.14 * math.sin(a * 5)), math.sin(a) * 0.31 * (1 + 0.14 * math.sin(a * 5)), 0.0) for a in (2 * PI * k / 26 for k in range(26))], Z * 0.014))
    d('peng', lambda q: q.cyl(V(0.05, -0.02, 0.77), 0.17, 0.02, seg=18).cyl(V(0.045, -0.02, 0.87), 0.1, 0.2, seg=16))
    d('red', lambda q: q.cyl(V(0.047, -0.02, 0.8), 0.104, 0.035, seg=16) and rope(q, K.flowing([V(0.13, -0.09, 0.56), V(0.16, -0.17, 0.44), V(0.15, -0.19, 0.27)], 0.03, 3)[0], 0.03, 7) and K.torus(q, V(0.035, -0.01, 0.56), 0.115, 0.035, seg=16))
    d('orange', lambda q: q.cyl(V(0.05, -0.19, 0.625), 0.024, 0.16, axis=V(0.1, -1, -0.45), r2=0.006, seg=8))
    d('black', lambda q: [q.box(V(0.05 + e * 0.052 - 0.044, -0.152, 0.66), V(0.05 + e * 0.052 + 0.044, -0.13, 0.715), 0.01) for e in (-1, 1)] and [q.blob(V(0.02, -0.165 + 0.004 * k, 0.5 - 0.075 * k), (0.018,) * 3, seg=6, rings=4) for k in range(3)])
    d('wood_b', lambda q: tb(q, [(-0.14, 0, 0.46), (-0.28, -0.08, 0.52), (-0.34, -0.14, 0.62)], 0.014, 2, 5) and tb(q, [(0.18, 0, 0.44), (0.29, -0.02, 0.33), (0.31, -0.05, 0.2)], 0.014, 2, 5))
    d('gold', lambda q: [q.cyl(V(-0.34 + 0.02 * k, -0.15, 0.65 + 0.016 * k), 0.03, 0.008, axis=V(0.2, -1, 0.1), seg=10) for k in range(2)])
    # the surfer has come from the airport, with the same board
    def surf(d):
        d('teal', lambda q: q.blob(V(0.26, 0.03, 0.5), (0.035, 0.14, 0.56), seg=16, rings=12))
        d('cream', lambda q: q.blob(V(0.262, 0.03, 0.5), (0.037, 0.05, 0.545), seg=10, rings=10))
        shades(d)
        d('towel', lambda q: q.blob(V(0, 0.0, 0.28), (0.125, 0.105, 0.11), seg=12, rings=7))
    man('surfer', 'plum', 'skin', 0.34, -2.02, 172, 0.92, 'blond', 'long', ((-0.18, -0.08, 0.4), (0.2, -0.05, 0.42)), surf)
    # a dog in four flip-flops: the sand is hot
    p, d = stand('flipflops', 'dog', 1.02, -1.98, (0.19, 0.3), 0.6, lambda q: K.blend(q, [(V(0, 0.04, 0.31), (0.115, 0.22, 0.105)), (V(0, -0.2, 0.45), (0.1, 0.105, 0.1)), (V(0, -0.29, 0.42), (0.05, 0.075, 0.045))], 0.045) and [q.tube([V(sx * 0.075, y, 0.27), V(sx * 0.085, y, 0.04)], [0.042, 0.032], seg=8) for sx in (-1, 1) for y in (-0.11, 0.18)] and [q.blob(V(e * 0.105, -0.17, 0.45), (0.022, 0.045, 0.085), seg=8, rings=6) for e in (-1, 1)] and q.tube([V(0, 0.24, 0.37), V(0.03, 0.33, 0.48), V(0.02, 0.33, 0.58)], [0.03, 0.022, 0.01], seg=7), 205, at=(0, 0.06, 0.42))
    for k, (sx, y) in enumerate(((-1, -0.11), (1, -0.11), (-1, 0.18), (1, 0.18))):
        d(('cart', 'trim')[k % 2], lambda q: q.prism([V(sx * 0.085 + 0.055 * math.sin(a), y - 0.03 + 0.095 * math.cos(a), 0.0) for a in (2 * PI * j / 12 for j in range(12))], Z * 0.03))  # noqa: B023
        d('cream', lambda q: tb(q, [(sx * 0.085 - 0.05, y - 0.03, 0.03), (sx * 0.085, y - 0.075, 0.06), (sx * 0.085 + 0.05, y - 0.03, 0.03)], 0.01, 3, 5))  # noqa: B023
    d('black', lambda q: q.blob(V(0, -0.365, 0.43), (0.022, 0.016, 0.017), seg=7, rings=5) and [q.blob(V(e * 0.042, -0.285, 0.48), (0.013,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('pink', lambda q: q.blob(V(0.01, -0.325, 0.365), (0.026, 0.02, 0.055), seg=8, rings=5))
    d('red', lambda q: K.torus(q, V(0, -0.14, 0.38), 0.1, 0.016, axis=V(0, -0.7, 0.6), seg=16))
    # a father, and a child who was allowed one ice cream
    def dad(d):
        d('towel', lambda q: q.blob(V(0, -0.0, 0.29), (0.125, 0.11, 0.12), seg=12, rings=7))
        d('paper', lambda q: q.cyl(V(0, 0.0, 0.7), 0.17, 0.016, seg=18).lathe([(0.09, 0.7), (0.085, 0.77), (0.03, 0.79)], seg=14))
        d('paper', lambda q: K.sheet(q, [[V(0.17 + 0.05 * i, -0.15 - 0.02 * math.sin(j), 0.41 - 0.05 * j) for j in range(8)] for i in range(3)], 0.006))
    man('father', 'hut', 'cream', 1.86, -2.1, 150, 1.0, 'hair', 'short', ((-0.17, -0.06, 0.2), (0.18, -0.14, 0.4)), dad)

    def tall(d):
        cone(d, (-0.03, -0.17, 0.38), 1.25, ('berry', 'vanilla', 'pist', 'choc', 'fishice', 'berry', 'vanilla'))
        d('cherry', lambda q: q.blob(V(-0.03, -0.17, 1.24), (0.035,) * 3, seg=8, rings=5))
    man('child', 'yellow', 'blue', 2.42, -2.0, -30, 0.62, 'hair', 'tails', ((-0.07, -0.17, 0.43), (0.05, -0.17, 0.42)), tall)
    # what there is
    p, d = stand('board', 'wood', -1.28, -2.62, (0.3, 0.17), 0.98, lambda q: q.prism([V(-0.29, -0.15, 0.0), V(-0.29, -0.11, 0.0), V(-0.29, 0.02, 0.96), V(-0.29, -0.02, 0.96)], X * 0.58, 0.008) and q.prism([V(-0.29, 0.15, 0.0), V(-0.29, 0.11, 0.0), V(-0.29, -0.0, 0.93), V(-0.29, 0.03, 0.93)], X * 0.58, 0.008), -14, at=(0, 0.0, 0.965))
    tilt = Matrix.Translation(V(0, -0.0905, 0.47)) @ Matrix.Rotation(-0.1343, 4, 'X') @ Matrix.Rotation(PI / 2, 4, 'X')
    d('peng', lambda q: into(q, lambda s: K.sb(s, -0.25, 0.25, -0.36, 0.42, 0.0, 0.012), tilt))
    for s, y, h, m in (('IJS', 0.33, 0.13, 'yellow'), ('VANILLE  OP', 0.18, 0.056, 'cream'), ('AARDBEI  OP', 0.06, 0.056, 'cream'), ('CHOCO  OP', -0.06, 0.056, 'cream'), ('VIS  7,-', -0.22, 0.1, 'sea_b')):
        d(m, lambda q: K.letters(q, s, tilt @ Matrix.Translation(V(0, y, 0.012)), h, 0.008, 0.002, 1.05, curve=2), True)  # noqa: B023
    # the towels: grandpa is done on this side, and so is his neighbour
    p, d = stand('grandpa', 'towel', -0.62, -3.12, (0.62, 0.26), 0.2, lambda q: towel(q, 1.24, 0.52), 4, at=(0.52, -0.16, 0.05))
    d('cart_b', lambda q: [K.sb(q, x - 0.035, x + 0.035, -0.258, 0.258, 0.035, 0.052) for x in (-0.5, -0.36, 0.36, 0.5)])
    G = Matrix.Translation(V(0.08, 0.02, 0.115)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(0.0, 4, 'X')
    K.human(B, p, at_(V(-0.62, -3.12, GZ + GAP), 4) @ G @ Matrix.Scale(1.15, 4), 'burnt', 'out', 78, 'navy', 'grey', 'burnt', ((-0.24, -0.1, 0.02), (0.24, -0.1, 0.02)), 'short', 'burnt')
    d('paper', lambda q: q.prism([V(-0.52, -0.1, 0.27), V(-0.36, -0.12, 0.3), V(-0.36, 0.14, 0.3), V(-0.52, 0.12, 0.27)], Z * 0.012))
    p, d = stand('lobster', 'cart_b', 0.72, -3.12, (0.55, 0.25), 0.2, lambda q: towel(q, 1.1, 0.5), -6, at=(0.52, -0.17, 0.05))
    d('trim', lambda q: [K.sb(q, x - 0.04, x + 0.04, -0.248, 0.248, 0.035, 0.052) for x in (-0.3, -0.1, 0.1, 0.3)])
    d('lobster', lambda q: q.blob(V(-0.1, 0, 0.12), (0.19, 0.1, 0.075), seg=14, rings=8) and [q.blob(V(0.1 + 0.07 * k, 0, 0.11 - 0.008 * k), (0.055, 0.085 - 0.008 * k, 0.062 - 0.006 * k), seg=10, rings=6) for k in range(4)] and [q.blob(V(0.37, e * 0.05, 0.085), (0.06, 0.045, 0.02), seg=8, rings=5) for e in (-1, 0, 1)])
    d('lobster', lambda q: [q.tube([V(-0.2, e * 0.07, 0.12), V(-0.28, e * 0.19, 0.12), V(-0.4, e * 0.19, 0.12)], [0.025, 0.02, 0.022], seg=6).blob(V(-0.47, e * 0.18, 0.12), (0.085, 0.055, 0.035), seg=9, rings=6) for e in (-1, 1)] and [q.tube([V(-0.12 + 0.07 * k, e * 0.09, 0.1), V(-0.12 + 0.08 * k, e * 0.17, 0.12), V(-0.12 + 0.085 * k, e * 0.21, 0.04)], [0.012, 0.01, 0.005], seg=5) for e in (-1, 1) for k in range(3)])
    d('black', lambda q: [q.box(V(-0.3, e * 0.045 - 0.032, 0.155), V(-0.24, e * 0.045 + 0.032, 0.18), 0.006) for e in (-1, 1)] and [tb(q, [(-0.28, e * 0.03, 0.14), (-0.42, e * 0.07, 0.24), (-0.6, e * 0.1, 0.22)], 0.007, 3, 4) for e in (-1, 1)])
    d('orange', lambda q: q.lathe([(0.035, 0.04), (0.045, 0.16)], V(0.2, -0.17, 0), 10))
    # father number two was tired, and that's dangerous at the beach
    p, d = stand('mermaid', 'sand_b', 2.2, -3.1, (0.6, 0.22), 0.27, lambda q: K.blend(q, [(V(-0.18, 0, 0.09), (0.24, 0.19, 0.17)), (V(0.12, 0.0, 0.09), (0.2, 0.17, 0.15)), (V(0.33, 0.04, 0.07), (0.17, 0.1, 0.1))], 0.05) and [q.blob(V(0.55, 0.05 + e * 0.12, 0.055), (0.13, 0.075, 0.045), seg=12, rings=7, shape=None) for e in (-1, 1)], 6, at=(0.05, 0.0, 0.245))
    d('rock_b', lambda q: [q.blob(V(-0.2, e * 0.085, 0.24), (0.055, 0.055, 0.022), seg=9, rings=5) for e in (-1, 1)])
    d('skin', lambda q: q.blob(V(-0.5, 0, 0.12), (0.1, 0.09, 0.095), seg=14, rings=9).blob(V(-0.5, 0, 0.215), (0.022, 0.02, 0.022), seg=7, rings=5))
    d('hair', lambda q: q.blob(V(-0.545, 0, 0.115), (0.085, 0.097, 0.09), seg=12, rings=7).blob(V(-0.45, 0, 0.2), (0.016, 0.05, 0.016), seg=8, rings=5))
    d('black', lambda q: [K.sb(q, -0.523, -0.515, e * 0.035 - 0.015, e * 0.035 + 0.015, 0.203, 0.211) for e in (-1, 1)])
    d('green', lambda q: q.blob(V(0.62, 0.05, 0.06), (0.03, 0.02, 0.02), seg=6, rings=4))
    # one gull is quicker than the queue
    p, d = gull('thief', V(-2.18, -2.62, GZ + GAP), -62, 1.2, ground(-2.18, -2.62), wings=((-0.3, 0.16, 0.42), (0.3, 0.16, 0.42)), nod=8)
    cone(d, (0.0, -0.17, 0.24), 0.8, ('berry', 'pist'), V(0.35, -0.25, 1))


def castle():
    """The hotel of the crabs, as you see it above the ground."""
    x, y = -3.72, -2.72
    h = ground(x, y)
    cren = lambda q, x0, x1, y0, y1, z: [q.box(V(a - 0.045, b - 0.045, z - 0.01), V(a + 0.045, b + 0.045, z + 0.075), 0.01) for a, b in [(u, v) for u in K.span(x0, x1, max(1, round((x1 - x0) / 0.19))) for v in (y0, y1)] + [(u, v) for u in (x0, x1) for v in K.span(y0, y1, max(1, round((y1 - y0) / 0.19)))[1:-1]]]  # noqa: E731
    p, d = stand('castle', 'sand_b', x, y, (0.62, 0.48), 0.52, lambda q: q.prism([V(-0.62, -0.48, 0), V(0.62, -0.48, 0), V(0.62, 0.48, 0), V(-0.62, 0.48, 0)], Z * 0.52, 0.03) and cren(q, -0.56, 0.56, -0.42, 0.42, 0.52), -24, at=(0.0, -0.18, 0.52))
    C = at_(V(x, y, GZ + GAP), -24)
    d('soil_b', lambda q: q.prism([V(0.13 * math.cos(a), -0.481, 0.17 + 0.13 * math.sin(a)) for a in K.span(0, PI, 8)] + [V(-0.13, -0.481, 0.0), V(0.13, -0.481, 0.0)], Y * -0.006))
    d('black', lambda q: [q.prism([V(sx * 0.42 + 0.045 * math.cos(a), -0.482, 0.3 + 0.045 * math.sin(a)) for a in K.span(0, PI, 6)] + [V(sx * 0.42 - 0.045, -0.482, 0.21), V(sx * 0.42 + 0.045, -0.482, 0.21)], Y * -0.006) for sx in (-1, 1)])
    d('rock', lambda q: [q.blob(V(-0.55 + 0.11 * k, -0.487, 0.455), (0.03, 0.016, 0.024), seg=7, rings=4) for k in range(11)])
    d('paper', lambda q: K.sb(q, -0.3, 0.3, -0.5, -0.482, 0.33, 0.43, 0.004))
    num(p, V(x, y, GZ + GAP), -24, 'HOTEL ZANDZICHT', (0, -0.501, 0.38), 0.054)
    for i, (sx, sy, r, hh) in enumerate(((-0.36, 0.16, 0.22, 0.66), (0.36, 0.16, 0.2, 0.48))):
        q0, d = on(p, 'tower', 'sand_b', C @ V(sx, sy, 0.52), (r * 0.85, r * 0.85), hh, lambda q: q.lathe([(r, 0.0), (r * 0.9, hh * 0.92), (r * 1.08, hh * 0.94), (r * 1.08, hh)], seg=20) and [q.box(V(-0.035, r * 1.08 - 0.07, hh - 0.01), V(0.035, r * 1.08, hh + 0.07), 0.008, Matrix.Rotation(a, 4, 'Z')) for a in (2 * PI * k / 8 for k in range(8))], -24)  # noqa: B023
        d('black', lambda q: [q.box(V(-0.03, -r * 0.97, zz - 0.05), V(0.03, -r * 0.9 + 0.03, zz + 0.05), 0.0) for zz in ((0.2, 0.42) if i == 0 else (0.24,))])  # noqa: B023
        d('wood_b', lambda q: q.cyl(V(0.1, 0.02, hh + 0.2), 0.009, 0.42, seg=5))  # noqa: B023
        d(('cart', 'trim')[i], lambda q: q.prism([V(0.1, 0.02, hh + 0.4), V(0.1, 0.02, hh + 0.24), V(0.34, 0.03, hh + 0.33)], Y * 0.012))  # noqa: B023
        d('rock_b', lambda q: [q.blob(V(math.sin(a) * r * 0.97, -math.cos(a) * r * 0.97, 0.07), (0.025,) * 3, seg=6, rings=4) for a in (2 * PI * k / 9 for k in range(9))])  # noqa: B023
    # the porter, and the guest who brings his own room
    c = V(-2.86, -3.28, GZ + GAP)
    p, d = crabby('porter', c, 28, 1.05, ground(c.x, c.y), claws=((-0.24, -0.02, 0.36), (0.24, -0.1, 0.14)))
    d('red', lambda q: q.cyl(V(0, -0.05, 0.325), 0.055, 0.05, seg=12))
    d('gold', lambda q: K.torus(q, V(0, -0.05, 0.305), 0.057, 0.008, seg=12))
    d('car_b', lambda q: boxes(q, (-0.36, -0.12, -0.08, 0.06, 0.46, 0.62), bev=0.02))
    d('gold', lambda q: boxes(q, (-0.32, -0.3, -0.085, 0.065, 0.455, 0.625), (-0.18, -0.16, -0.085, 0.065, 0.455, 0.625)))


# ===================================================================== the left: too hot for a thermometer =====================================================================
def left():
    # the dune, with grass that has given up, and somebody who lives there
    x, y = -3.88, 2.62

    def hill(q):
        n0 = 22
        rings = []
        for k in range(8):
            t = k / 7
            r = 1.0 - t * 0.94
            zz = 0.72 * K.soft(t ** 0.8) - 0.012 * (k == 0)
            rings.append([V(math.cos(a) * r * 0.82 * (1 + 0.06 * math.sin(3 * a)), math.sin(a) * r * 1.02 * (1 + 0.05 * math.sin(2 * a + 1)), max(0.0, zz + 0.03 * math.sin(a * 4 + k))) for a in (2 * PI * j / n0 for j in range(n0))])
        K.loft(q, rings, True, True)
    p, d = stand('dune', 'sand', x, y, (0.5, 0.49), 0.6, hill, 0, at=(0.64, 0.3, 0.13))
    r = random.Random(8)
    sp = [V(r.uniform(-0.5, 0.5), r.uniform(-0.6, 0.75), 0) for _ in range(26)]
    sp = [V(v.x, v.y, 0.66 * K.soft(max(0.0, 1 - math.hypot(v.x / 0.82, v.y / 1.02)) ** 0.8)) for v in sp]
    d('grass', lambda q: K.tufts(q, sp[::2], r, (0.22, 0.42), 9, 0.014, 0.07))
    d('grass_b', lambda q: K.tufts(q, sp[1::2], r, (0.18, 0.36), 9, 0.014, 0.07))
    d('paper', lambda q: K.sb(q, -0.5, 0.1, -0.985, -0.967, 0.17, 0.37, 0.005))
    d('wood_b', lambda q: [q.cyl(V(u, -0.955, 0.17), 0.016, 0.36, seg=6) for u in (-0.43, 0.03)])
    num(p, V(x, y, GZ + GAP), 0, 'KONIJN IS', (-0.2, -0.986, 0.315), 0.068)
    num(p, V(x, y, GZ + GAP), 0, 'AAN ZEE', (-0.2, -0.986, 0.225), 0.068)
    DUNE.append(p)
    # the thermometer: 37 is where the scale ends
    c = V(-4.2, 2.72, GZ + 0.62)
    T = at_(c, -24)
    hh = 2.75
    f = Fine()
    f.px.box(V(-0.33, -0.08, 0.16), V(0.33, 0.1, hh), 0, T)
    f.px.box(V(-0.36, -0.18, 0), V(0.36, 0.2, 0.2), 0, T)
    f.look(lambda q: into(q, lambda s: K.sb(s, -0.36, 0.36, -0.18, 0.2, -0.45, 0.14, 0.03), T))
    f.look(lambda q: into(q, lambda s: K.sb(s, -0.33, 0.33, -0.08, 0.1, -0.5, hh - 0.2, 0.04).cyl(V(0, 0.01, hh - 0.2), 0.33, 0.18, axis=Y, seg=26, bev=0.03), T))
    p = part('thermometer', 'paper', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, T)))  # noqa: E731
    d('trim', lambda q: boxes(q, (-0.37, -0.32, -0.095, 0.115, -0.5, hh - 0.2), (0.32, 0.37, -0.095, 0.115, -0.5, hh - 0.2), bev=0.015))
    d('black', lambda q: [K.sb(q, 0.09, 0.09 + (0.1 if k % 5 == 0 else 0.055), -0.086, -0.079, 0.5 + 0.075 * k, 0.512 + 0.075 * k) for k in range(25)], True)
    for t, z in (('10', 0.5), ('20', 0.875), ('30', 1.25), ('37', 1.625)):
        txt(d, 'red' if t == '37' else 'black', t, (0.245, -0.081, z + 0.01), -Y, 0.1)
    txt(d, 'red', 'OEI', (0, -0.081, hh - 0.12), -Y, 0.21, 0.012)
    txt(d, 'black', 'WARM', (0.05, 0.101, 1.9), Y, 0.13)
    txt(d, 'black', 'OOK HIER', (0.05, 0.101, 1.7), Y, 0.075)
    d('red', lambda q: tb(q, [(-0.26, 0.1, 2.12), (-0.25, 0.115, 1.5), (-0.22, 0.12, 0.9)], 0.028, 4, 7).blob(V(-0.22, 0.12, 0.87), (0.045, 0.04, 0.06), seg=9, rings=6))
    scr(p, T @ V(0.26, -0.08, 2.2), T.to_3x3() @ -Y, True)
    scr(p, T @ V(-0.22, 0.1, 2.2), T.to_3x3() @ Y, False, 0.1)
    anchor(DUNE[0], c + V(0, 0, -0.01), Z)
    g = Fine()
    g.px.box(V(-0.1, -0.235, 0.5), V(0.06, -0.087, 2.12), 0, T)
    g.px.box(V(-0.19, -0.24, 0.17), V(0.15, -0.087, 0.49), 0, T)
    g.look(lambda q: into(q, lambda s: s.blob(V(-0.02, -0.16, 0.27), (0.125, 0.09, 0.14), seg=16, rings=10).cyl(V(-0.02, -0.16, 1.15), 0.055, 1.75, seg=12).blob(V(-0.02, -0.16, 2.03), (0.08, 0.075, 0.07), seg=12, rings=7), T))
    p = part('mercury', 'red', g)
    d = lambda m, fn: deco(p, m, into(Shape(), fn, T))  # noqa: E731
    d('red', lambda q: tb(q, [(0.03, -0.2, 2.02), (0.08, -0.17, 1.8), (0.075, -0.13, 1.35)], 0.03, 4, 7) and tb(q, [(-0.09, -0.18, 2.02), (-0.14, -0.15, 1.75), (-0.13, -0.11, 1.1)], 0.026, 4, 7) and [q.blob(V(a, b, z), (0.04, 0.035, 0.055), seg=8, rings=6) for a, b, z in ((0.075, -0.13, 1.32), (-0.13, -0.11, 1.07))])
    d('cart_b', lambda q: [q.blob(V(-0.05, -0.215, z), (0.012, 0.012, 0.3), seg=6, rings=6) for z in (0.75, 1.5)])
    d('steel', lambda q: [K.sb(q, -0.11, 0.07, -0.2, -0.08, z, z + 0.06, 0.01) for z in (0.55, 1.15, 1.72)])
    scr(p, T @ V(-0.02, -0.25, 0.27), T.to_3x3() @ -Y, True)
    scr(p, T @ V(-0.02, -0.235, 1.95), T.to_3x3() @ -Y, False, 0.1)
    anchor(PARTS_T(), T @ V(-0.02, -0.08, 0.33), T.to_3x3() @ -Y)
    p, d = pet('rabbit', 'rabbit', V(-3.55, 1.95, GZ + 0.18), -10, 0.95, None, eyes='shades', arms=((-0.12, 0.02, 0.42), (0.17, -0.12, 0.3)))
    anchor(DUNE[0], V(-3.55, 1.95, GZ + 0.175), Z, 0.1)
    d('orange', lambda q: q.cyl(V(0.17, -0.15, 0.36), 0.03, 0.17, axis=V(0.2, -0.3, 1), r2=0.008, seg=8))
    # a parasol, and somebody who only went to get a towel
    p, d = stand('deckchair', 'wood', -4.08, 0.62, (0.24, 0.42), 0.4, lambda q: [K.bar(q, V(sx * 0.23, -0.4, 0.03), V(sx * 0.23, 0.42, 0.52), 0.035, 0.035) for sx in (-1, 1)] and [K.bar(q, V(sx * 0.2, 0.36, 0.02), V(sx * 0.2, -0.2, 0.34), 0.035, 0.035) for sx in (-1, 1)] and [q.cyl(V(0, yy, zz), 0.018, 0.48, axis=X, seg=7) for yy, zz in ((-0.38, 0.045), (0.4, 0.51), (0.34, 0.04))], -58, at=(0.0, -0.36, 0.1))
    d('towel', lambda q: K.sheet(q, [[V(-0.2 + 0.4 * i / 3, -0.38 + 0.78 * j / 8, 0.06 + 0.46 * j / 8 - 0.1 * math.sin(PI * j / 8)) for j in range(9)] for i in range(4)], 0.014))
    d('cart_b', lambda q: K.sheet(q, [[V(-0.06 + 0.12 * i, -0.37 + 0.76 * j / 8, 0.066 + 0.46 * j / 8 - 0.1 * math.sin(PI * j / 8)) for j in range(9)] for i in range(2)], 0.008))
    more_penguin(d, Matrix.Translation(V(0, -0.2, 0.16)) @ Matrix.Rotation(-1.02, 4, 'X') @ Matrix.Scale(0.95, 4), eyes='shut', arms=((-0.28, -0.02, 0.24), (0.28, 0.02, 0.2)), nod=-14)
    p, d = peng('fanner', V(-3.42, 0.86, GZ + GAP), 88, 1.0, ground(-3.42, 0.86), arms=((-0.17, -0.06, 0.16), (0.2, -0.16, 0.4)))
    d('green', lambda q: q.cyl(V(0.2, -0.18, 0.46), 0.012, 0.2, seg=6) and [K.leaf(q, V(0.2 + 0.1 * math.sin(a), -0.19, 0.58 + 0.12 * math.cos(a)), V(math.sin(a), 0, math.cos(a)) * 0.17, V(math.cos(a), 0, -math.sin(a)) * 0.045, 0.02, -Y) for a in K.span(-1.25, 1.25, 6)])
    bow(d)
    parasol(-4.3, 1.2)


DUNE = []


def PARTS_T():
    return next(o for o in bpy.context.scene.objects if o.name == 'thermometer')


def parasol(x, y):
    c = V(x, y, GZ + GAP)
    T = Matrix.Translation(c) @ Matrix.Rotation(-0.13, 4, 'X') @ Matrix.Rotation(0.1, 4, 'Y')
    f = Fine()
    f.px.cyl(c + V(0, 0, 0.09), 0.19, 0.18, seg=10)
    f.px.cyl(T @ V(0, 0, 1.0), 0.03, 1.7, axis=T.to_3x3() @ Z, seg=6)
    f.px.cyl(T @ V(0, 0, 1.8), 0.7, 0.2, axis=T.to_3x3() @ Z, r2=0.1, seg=12)
    f.look(lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.95), 0.022, 1.98, seg=8), T))
    p = part('parasol', 'wood', f)
    d = lambda m, fn: deco(p, m, into(Shape(), fn, T))  # noqa: E731
    d('sand_b', lambda q: q.lathe([(0.24, 0.0), (0.2, 0.09), (0.09, 0.17), (0.02, 0.19)], seg=16))
    n = 16
    for e, m in ((0, 'awn'), (1, 'awn_b')):
        def roof(q):
            for k in range(e, n, 2):  # noqa: B023
                a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
                P = []
                for a in K.span(a0, a1, 2):
                    P.append([V(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.02, 1.96), (0.3, 1.9), (0.56, 1.78), (0.75, 1.62), (0.765, 1.53 + 0.035 * abs(math.sin((a - a0) / (a1 - a0) * PI) - 1)))])
                K.slab_into(q.bm, P, [[v - Z * 0.02 for v in r] for r in P], False)
        d(m, roof)
    d('gold', lambda q: q.blob(V(0, 0, 1.99), (0.04, 0.04, 0.05), seg=9, rings=6))
    scr(p, T @ V(0, 0, 2.03), T.to_3x3() @ Z, True)
    anchor(ground(x, y), c - Z * GAP, Z)
    return p, d


# ===================================================================== the right: the sea =====================================================================
def boat(d, m, L, w, h):
    """A little hull along x, open at the top."""
    d(m, lambda q: K.slab_into(q.bm, *[[[V(L * u, (w - th) * (1 - abs(u) ** 2.6) ** 0.7 * v + 0.001 * v, h * (abs(v) ** 2.2) + 0.12 * h * abs(u) ** 3 + th) for v in K.span(-1, 1, 8)] for u in K.span(-0.985, 0.985, 12)] for th in (0.0, 0.03)]))


def swim(name, m, x, y, half, h, look, turn=0.0, **k):
    return stand(name, m, x, y, half, h, look, turn, z=SEA, **k)


def sea():
    # the biggest customer of the sea: she reads
    x, y, k = 3.98, -2.42, 2.35
    p, d = swim('bathduck', 'duck', x, y, (0.34, 0.42), 0.46, lambda q: into(q, lambda s: K.blend(s, [(V(0, 0.03, 0.12), (0.14, 0.17, 0.11)), (V(0, -0.07, 0.3), (0.095, 0.1, 0.095)), (V(0, 0.19, 0.2), (0.06, 0.06, 0.05))], 0.03), Matrix.Translation(V(0, 0, -0.06)) @ Matrix.Scale(k, 4)), -52, at=(0, -0.165, 0.87))
    f = Matrix.Translation(V(0, 0, -0.06)) @ Matrix.Scale(k, 4)
    d('beak', lambda q: into(q, lambda s: s.blob(V(0, -0.18, 0.285), (0.05, 0.06, 0.022), seg=14, rings=8), f))
    d('black', lambda q: into(q, lambda s: [s.box(V(e * 0.04 - 0.033, -0.175, 0.315), V(e * 0.04 + 0.033, -0.15, 0.355), 0.004) for e in (-1, 1)] and s.box(V(-0.098, -0.14, 0.343), V(0.098, -0.128, 0.354)), f))
    d('foam', lambda q: K.torus(q, V(0, 0.05, 0.006), 0.41, 0.022, seg=26, ring=4))
    p2, d = pet('reader', 'hedgehog', at_(V(x, y, SEA + GAP), -52) @ V(0, 0.26, 0.42), -52, 0.85, p, at=(0, -0.05, 0.6), arms=((-0.1, -0.2, 0.3), (0.1, -0.2, 0.3)), nod=12, look_=0)
    d('paper', lambda q: q.prism([V(-0.17, -0.2, 0.24), V(0, -0.23, 0.22), V(0.17, -0.2, 0.24), V(0.17, -0.24, 0.42), V(0, -0.27, 0.4), V(-0.17, -0.24, 0.42)], V(0, -0.012, 0)))
    hd(d, 'towel', lambda q: q.cyl(V(0, 0.01, 0.1), 0.15, 0.014, seg=16).lathe([(0.085, 0.1), (0.08, 0.15), (0.02, 0.165)], seg=12))
    # the shark would like one as well, please
    x, y = 4.02, 0.12
    p, d = swim('shark', 'gull_b', x, y, (0.2, 0.42), 0.4, lambda q: K.blend(q, [(V(0, 0.0, 0.13), (0.2, 0.36, 0.17)), (V(0, -0.3, 0.2), (0.17, 0.2, 0.15)), (V(0, 0.33, 0.06), (0.09, 0.22, 0.09))], 0.05) and q.prism([V(-0.02, 0.0, 0.26), V(-0.02, 0.24, 0.24), V(-0.02, 0.23, 0.5)], X * 0.04, 0.008) and q.prism([V(-0.018, 0.48, 0.06), V(-0.018, 0.6, 0.06), V(-0.018, 0.68, 0.36)], X * 0.036, 0.008) and [q.prism([V(e * 0.17, -0.12, 0.1), V(e * 0.17, 0.06, 0.1), V(e * 0.4, 0.04, 0.02)], Z * 0.03) for e in (-1, 1)], -80, at=(0, -0.2, 0.36))
    d('white', lambda q: q.blob(V(0, -0.33, 0.11), (0.145, 0.165, 0.09), seg=14, rings=8))
    d('black', lambda q: [q.blob(V(e * 0.135, -0.39, 0.23), (0.018,) * 3, seg=8, rings=5) for e in (-1, 1)] and q.tube([V(-0.1, -0.455, 0.15), V(0, -0.505, 0.125), V(0.1, -0.455, 0.15)], [0.009] * 3, seg=5))
    d('white', lambda q: [q.cyl(V(-0.075 + 0.03 * j, -0.487 + 0.006 * abs(j - 2.5) ** 1.3, 0.125 + 0.004 * abs(j - 2.5)), 0.011, 0.03, axis=-Z, r2=0.001, seg=4) for j in range(6)])
    d('foam', lambda q: K.torus(q, V(0, -0.02, 0.006), 0.36, 0.02, seg=24, ring=4))
    d('wood_b', lambda q: q.cyl(V(-0.3, -0.33, 0.32), 0.013, 0.64, seg=6))
    d('paper', lambda q: K.sb(q, -0.56, -0.04, -0.36, -0.342, 0.46, 0.76, 0.006))
    for s, z in (('1 BOL', 0.665), ('A.U.B.', 0.545)):
        num(p, V(x, y, SEA + GAP), -80, s, (-0.3, -0.361, z), 0.105)
    for s, z, h in (('ZONDER', 0.67, 0.085), ('SURFER', 0.545, 0.085)):          # what the bathers read
        num(p, V(x, y, SEA + GAP), -80, s, (-0.3, -0.341, z), h, 'red', Y)
    # the last floe: for sale
    x, y = 3.98, 2.38
    p, d = swim('floe', 'foam', x, y, (0.42, 0.5), 0.17, lambda q: q.prism([V(math.cos(a) * (0.55 + 0.06 * math.sin(a * 3)), math.sin(a) * (0.72 + 0.07 * math.sin(a * 5)), -0.02) for a in (2 * PI * j / 13 for j in range(13))], Z * 0.19, 0.04), 10, at=(0.05, -0.5, 0.17))
    d('ice_b', lambda q: q.prism([V(math.cos(a) * (0.62 + 0.06 * math.sin(a * 3)), math.sin(a) * (0.79 + 0.07 * math.sin(a * 5)), 0.0) for a in (2 * PI * j / 13 for j in range(13))], Z * 0.035))
    q2, d = on(p, 'forsale', 'paper', at_(V(x, y, SEA + GAP), 10) @ V(-0.16, 0.38, 0.17), (0.25, 0.165), 0.72, lambda q: boxes(q, (-0.27, 0.27, -0.03, 0.0, 0.36, 0.72), bev=0.01), -62, at=(0, -0.03, 0.54), n=-Y)
    d('red', lambda q: boxes(q, (-0.27, 0.27, -0.036, -0.02, 0.36, 0.385), (-0.27, 0.27, -0.036, -0.02, 0.695, 0.72)))
    d('wood_b', lambda q: [q.cyl(V(e * 0.19, 0.012, 0.35), 0.017, 0.7, seg=6) for e in (-1, 1)])
    c = at_(V(x, y, SEA + GAP), 10) @ V(-0.16, 0.38, 0.17 + GAP)
    num(q2, c, -62, 'TE KOOP', (0, -0.031, 0.635), 0.088, 'red')
    num(q2, c, -62, 'NU HET NOG KAN', (0, -0.031, 0.43), 0.041)
    num(q2, c, -62, 'OOK TE HUUR', (0, 0.001, 0.56), 0.058, 'black', Y)
    p2, d = peng('seller', at_(V(x, y, SEA + GAP), 10) @ V(0.1, -0.02, 0.17 + GAP), -70, 1.0, p, arms=((-0.2, -0.1, 0.2), (0.17, -0.1, 0.42)), eyes='shades')
    bow(d)
    d('car_b', lambda q: boxes(q, (-0.31, -0.13, -0.16, -0.02, 0.0, 0.16), bev=0.015) and K.torus(q, V(-0.22, -0.09, 0.17), 0.035, 0.009, axis=Y, seg=10))
    # too warm for the fish: they come out to cool their fins
    for i, (x, y, t, m) in enumerate(((2.86, -0.86, -65, 'fish_b'), (2.78, 1.52, -110, 'fish'))):
        def fish(q):
            K.blend(q, [(V(0, 0.02, 0.34), (0.105, 0.12, 0.17)), (V(0, 0.03, 0.17), (0.07, 0.08, 0.1))], 0.04)
            q.prism([V(-0.012, 0.09, 0.28), V(-0.012, 0.2, 0.42), V(-0.012, 0.1, 0.46)], X * 0.024)
            [q.prism([V(0, 0.05, 0.1), V(e * 0.15, 0.06, 0.02), V(e * 0.05, 0.06, 0.0), V(0, 0.05, 0.03)], Y * 0.02) for e in (-1, 1)]
            [q.tube([V(e * 0.09, 0, 0.3), V(e * 0.18, -0.06, 0.27), V(e * 0.12, -0.17, 0.33)], [0.02, 0.028, 0.02], seg=6) for e in (-1, 1)]
        p, d = stand('hotfish', m, x, y, (0.17, 0.165), 0.52, fish, t)
        d('white', lambda q: [q.blob(V(e * 0.05, -0.085, 0.4), (0.036, 0.024, 0.04), seg=10, rings=6) for e in (-1, 1)] and q.blob(V(0, -0.055, 0.24), (0.07, 0.06, 0.1), seg=10, rings=7))
        d('black', lambda q: [q.blob(V(e * 0.048, -0.142, 0.4), (0.015, 0.008, 0.019), seg=7, rings=4) for e in (-1, 1)])
        d('pink', lambda q: K.torus(q, V(0, -0.105, 0.325), 0.024, 0.01, axis=Y, seg=10))
        if i == 0:                              # with a basin of cold water
            d('trim', lambda q: q.lathe([(0.15, 0.0), (0.2, 0.09), (0.215, 0.095), (0.2, 0.075), (0.14, 0.02)], V(0, 0.0, 0), 20))
            d('sea_b', lambda q: q.cyl(V(0, 0, 0.06), 0.185, 0.012, seg=20))
            cone(d, (0, -0.18, 0.3), 0.85, ('vanilla',))
        else:                                   # with a fan that runs on hope
            d('steel', lambda q: q.cyl(V(0.12, -0.175, 0.33), 0.012, 0.2, seg=6))
            d('cart', lambda q: [q.blob(V(0.12 + 0.055 * math.sin(a), -0.185, 0.47 + 0.055 * math.cos(a)), (0.045, 0.01, 0.045), seg=8, rings=5) for a in (0.3, 2.4, 4.5)])
            d('paper', lambda q: q.cyl(V(0, 0.02, 0.51), 0.13, 0.012, seg=14).cyl(V(0, 0.02, 0.54), 0.075, 0.06, seg=12))


def tower():
    """The lifeguard, who has been watching the ice cream since nine o'clock."""
    x, y, t = 2.42, 2.72, -38
    c = V(x, y, GZ + GAP)
    T = at_(c, t)
    h = ground(x, y)
    p, d = stand('towerlegs', 'wood', x, y, (0.36, 0.34), 1.2, lambda q: [K.bar(q, V(sx * 0.42, sy * 0.4, 0), V(sx * 0.32, sy * 0.3, 1.2), 0.06, 0.06) for sx in (-1, 1) for sy in (-1, 1)] and [K.bar(q, V(-0.4, sy * 0.38, 0.25), V(0.34, sy * 0.32, 1.0), 0.035, 0.035) for sy in (-1, 1)] and [K.bar(q, V(0.4, sy * 0.38, 0.25), V(-0.34, sy * 0.32, 1.0), 0.035, 0.03) for sy in (-1, 1)] and boxes(q, (-0.34, 0.34, -0.33, -0.29, 1.08, 1.2), (-0.34, 0.34, 0.29, 0.33, 1.08, 1.2)), t, at=(0.36, 0, 0.62), n=X)
    legs = p
    def onto(host, name, m, o, half, hh, look, turn=0.0, **k):
        return on(host, name, m, T @ V(*o), half, hh, look, t + turn, **k)
    p, d = onto(legs, 'platform', 'hut_b', (0, 0, 1.2), (0.5, 0.5), 0.135, lambda q: fine(q, -0.5, 0.5, -0.5, 0.5, 0, 0.135, step=0.25), at=(0.36, -0.36, 0.135))
    plat = p
    d('wood_b', lambda q: [q.cyl(V(sx * 0.47, sy * 0.47, 0.26), 0.02, 0.36, seg=7) for sx, sy in ((-1, -1), (1, -1), (-1, 0.0), (1, 0.0))] and [K.bar(q, V(sx * 0.47, -0.47, 0.42), V(sx * 0.47, 0.02, 0.42), 0.03, 0.03) for sx in (-1, 1)])
    p, d = onto(plat, 'cabin', 'hut', (0, 0.27, 1.335), (0.4, 0.2), 0.74, lambda q: boxes(q, (-0.42, 0.42, 0.14, 0.2, 0, 0.78), (-0.42, -0.37, -0.12, 0.2, 0, 0.78), (0.37, 0.42, -0.12, 0.2, 0, 0.78), bev=0.012), at=(0, 0.2, 0.4), n=Y, more=())
    cab = p
    d('hut_b', lambda q: [K.sb(q, x_ - 0.05, x_ + 0.05, 0.196, 0.206, 0.02, 0.76) for x_ in (-0.3, -0.1, 0.1, 0.3)])
    d('cream', lambda q: K.sb(q, -0.34, 0.34, 0.2, 0.216, 0.5, 0.7, 0.004))
    d('cream', lambda q: K.sb(q, -0.4, 0.4, -0.15, -0.125, 0.62, 0.78, 0.004))
    cc = T @ V(0, 0.27, 1.335 + GAP)
    num(p, cc, t, 'REDDING 7', (0, -0.151, 0.7), 0.105, 'red')
    num(p, cc, t, 'REDDING 7', (0, 0.217, 0.6), 0.1, 'red', Y)
    p, d = onto(cab, 'towerroof', 'red', (0, 0.2, 2.12), (0.5, 0.42), 0.16, lambda q: q.prism([V(-0.52, -0.42, 0.0), V(-0.52, 0.12, 0.13), V(-0.52, 0.12, 0.17), V(-0.52, -0.42, 0.05)], X * 1.04, 0.01) and q.prism([V(-0.52, 0.12, 0.13), V(-0.52, 0.42, 0.0), V(-0.52, 0.42, 0.05), V(-0.52, 0.12, 0.17)], X * 1.04, 0.01), at=(0.3, 0.12, 0.17))
    d('cream', lambda q: [q.prism([V(x_ - 0.05, -0.425, 0.054), V(x_ - 0.05, 0.12, 0.175), V(x_ - 0.05, 0.425, 0.054)], X * 0.1) for x_ in (-0.4, -0.2, 0.0, 0.2, 0.4)])
    d('steel', lambda q: q.cyl(V(-0.4, 0.12, 0.42), 0.012, 0.56, seg=6))
    d('yellow', lambda q: K.sheet(q, [[V(-0.4 - 0.32 * i / 4, 0.12 + 0.03 * math.sin(i * 1.6), 0.5 + 0.18 * j) for j in range(2)] for i in range(5)], 0.012))
    d('red', lambda q: K.sheet(q, [[V(-0.4 - 0.32 * i / 4, 0.12 + 0.03 * math.sin(i * 1.6), 0.4 + 0.1 * j) for j in range(2)] for i in range(5)], 0.012))
    p, d = pet('lifeguard', 'raccoon', T @ V(0.0, -0.14, 1.335), t, 1.0, plat, arms=((-0.06, -0.19, 0.5), (0.06, -0.19, 0.5)), eyes=None, belly='red')
    hd(d, 'black', lambda q: [q.cyl(V(e * 0.04, -0.17, 0.03), 0.032, 0.12, axis=Y, seg=10) for e in (-1, 1)])
    hd(d, 'red', lambda q: q.cyl(V(0, 0.0, 0.1), 0.085, 0.04, seg=14).blob(V(0, -0.09, 0.09), (0.07, 0.06, 0.012), seg=10, rings=5))
    d('gold', lambda q: q.blob(V(0, -0.115, 0.27), (0.018, 0.012, 0.022), seg=7, rings=5))
    # the ring hangs on the side, the board says how warm the sea is, and the ladder has a customer
    q0, d = plaque(legs, 'seatemp', 'paper', T @ V(0, -0.35, 0.66), T.to_3x3() @ -Y, 0.62, 0.42, 0.13, lambda s: K.sb(s, -0.31, 0.31, -0.21, 0.21, 0.06, 0.125, 0.012), screws=((0.22, -0.12),), at=(0, 0))
    d('sea', lambda s: K.sb(s, -0.29, 0.29, -0.19, -0.16, 0.12, 0.129))
    dtext(d, 'black', 'ZEE', (0, 0.105, 0.126), 0.1)
    dtext(d, 'red', '29°', (-0.04, -0.045, 0.126), 0.17, 0.01)


def bathhut():
    """The bathing hut, with a colleague who'd like to stand in the other queue."""
    x, y, t = 0.98, 2.98, 6
    T = at_(V(x, y, GZ + GAP), t + 180)
    hx, hy, H = 0.6, 0.46, 1.32
    f = lambda name, m, bs, look=None, **k: up(name, m, bs, look, fr=T, **k)  # noqa: E731
    n = T.to_3x3()

    def s(p, c, d, force=True, mc=0.0):
        scr(p, T @ V(*c), n @ Vector(d), force, mc)
    p, d = f('hutfloor', 'wood', [(-hx, hx, -hy, hy, 0, 0.135)], lambda q: fine(q, -hx, hx, -hy, hy, 0, 0.135))
    fl = p
    s(p, (-0.345, 0.0, 0.135), Z, False, 0.2)
    for u in (-0.4, 0.4):
        anchor(ground(*(T @ V(u, 0.2, 0)).xy), T @ V(u, 0.2, -GAP), Z, 0.0 if u < 0 else 0.1)
    boards = lambda d, ax, a, b, w, z0, z1: d('hut_b', lambda q: [K.sb(q, *((u, u + 0.1, w - 0.004, w + 0.006) if ax == 'x' else (w - 0.004, w + 0.006, u, u + 0.1)), z0, z1) for u in K.span(a, b - 0.1, round((b - a - 0.1) / 0.2))], True)  # noqa: E731
    gable = lambda yy: [V(-hx, yy, 0.142), V(hx, yy, 0.142), V(hx, yy, H), V(0, yy, H + 0.42), V(-hx, yy, H)]  # noqa: E731
    p, d = up('hutback', 'hut', lambda q: q.prism(gable(hy - 0.07), Y * 0.07), lambda q: q.prism(gable(hy - 0.07), Y * 0.07), fr=T)
    d('hut_b', lambda q: [q.prism([V(u, hy + 0.006, 0.11), V(u + 0.1, hy + 0.006, 0.11), V(u + 0.1, hy + 0.006, H + 0.42 * (1 - abs(u + 0.1) / hx) - 0.01), V(u, hy + 0.006, H + 0.42 * (1 - abs(u) / hx) - 0.01)], Y * -0.01) for u in (-0.5, -0.3, -0.1, 0.1, 0.3)], True)
    d('cream', lambda q: q.cyl(V(0, hy, 1.12), 0.2, 0.03, axis=Y, seg=22))
    txt(d, 'black', '7', (0, hy + 0.015, 1.12), Y, 0.24)
    s(p, (0.36, hy, 0.5), Y)
    s(p, (-0.36, hy, 0.5), Y, False, 0.1)
    for e in (-1, 1):
        p, d = f('hutside', 'hut', [(min(e * hx, e * (hx - 0.07)), max(e * hx, e * (hx - 0.07)), -hy + 0.077, hy - 0.077, 0.142, H - 0.045)])
        boards(d, 'y', -hy + 0.1, hy - 0.1, e * hx - (0.002 if e < 0 else 0.0), 0.11, H - 0.05)
        s(p, (e * hx, 0.0, 0.62), X * e)
    # the front, with its door ajar
    fr_ = [(-hx, -0.3, -hy, -hy + 0.07, 0.142, H), (0.3, hx, -hy, -hy + 0.07, 0.142, H), (-0.3, 0.3, -hy, -hy + 0.07, 1.12, H)]
    p, d = up('hutfront', 'hut', lambda q: boxes(q, *fr_) and q.prism([V(-hx, -hy, H), V(hx, -hy, H), V(0, -hy, H + 0.42)], Y * 0.07), lambda q: boxes(q, *fr_) and q.prism([V(-hx, -hy, H), V(hx, -hy, H), V(0, -hy, H + 0.42)], Y * 0.07), fr=T)
    boards(d, 'x', -hx, -0.3, -hy - 0.002, 0.11, H)
    boards(d, 'x', 0.3, hx, -hy - 0.002, 0.11, H)
    d('cream', lambda q: K.sb(q, -0.36, 0.36, -hy - 0.022, -hy, 1.18, 1.4, 0.005))
    txt(d, 'navy', 'BADHOK', (0, -hy - 0.022, 1.335), -Y, 0.12)
    s(p, (0, -hy, 1.55), -Y)
    s(p, (-0.45, -hy, 0.95), -Y, False, 0.1)
    D = T @ Matrix.Translation(V(0.3, -hy - 0.012, 0)) @ Matrix.Rotation(1.15, 4, 'Z')
    p, d = up('hutdoor', 'cart_b', [(-0.58, 0.0, -0.05, 0.0, 0.12, 1.1)], None, fr=D)
    d('trim', lambda q: boxes(q, (-0.56, -0.02, -0.058, 0.008, 0.2, 0.27), (-0.56, -0.02, -0.058, 0.008, 0.9, 0.97), bev=0.004))
    d('black', lambda q: K.heart(q, facing(V(-0.29, -0.052, 0.72), -Y), 0.07, 0.008))
    d('black', lambda q: K.heart(q, facing(V(-0.29, 0.002, 0.72), Y), 0.07, 0.008))
    scr(p, D @ V(-0.29, -0.05, 0.48), D.to_3x3() @ -Y, True)
    # the roof
    for e in (-1, 1):
        a, b = V(e * (hx + 0.09), 0, H - 0.055), V(0, 0, H + 0.43)
        nn = V(e * 0.48, 0, 0.69).normalized()
        q3 = [a + nn * 0.02, b + nn * 0.02, b + nn * 0.085 + Z * 0.02, a + nn * 0.085]
        look = lambda q: q.prism([v + Y * (-hy - 0.09) + X * (0.004 * e) for v in q3], Y * (2 * hy + 0.18), 0.01)  # noqa: B023,E731
        p, d = up('hutroof', 'towel', lambda q: q.prism([v + Y * (-hy - 0.09) + X * (0.004 * e) for v in q3], Y * (2 * hy + 0.18)), look, fr=T)  # noqa: B023
        d('cart_b', lambda q: [q.prism([v + nn * 0.004 + Y * u + X * (0.004 * e) for v in (q3[3], q3[2])] + [v + nn * -0.01 + Y * u + X * (0.004 * e) for v in (q3[2], q3[3])], Y * 0.09) for u in (-0.4, -0.13, 0.14, 0.4)])  # noqa: B023
        s(p, tuple((q3[2] + q3[3]) / 2 + Y * 0.05), nn)
    # and the actor, with a moustache that would fool anybody
    c = T @ V(0.02, 0.08, 0.135)
    p, d = peng('disguise', c + Z * GAP, t + 180, 1.12, fl, arms=((-0.19, -0.1, 0.2), (0.14, -0.15, 0.38)), at=(0, 0, 0.78))
    d('cream', lambda q: q.lathe([(0.17, 0.06), (0.155, 0.2), (0.125, 0.33), (0.085, 0.4)], V(0, 0.01, 0), 18))
    d('car_b', lambda q: q.blob(V(0, -0.118, 0.24), (0.014, 0.05, 0.16), seg=6, rings=6) and [q.blob(V(e * 0.05, -0.16, 0.27), (0.013,) * 3, seg=6, rings=4) for e in (-1, 1)])
    hd(d, 'car_b', lambda q: q.cyl(V(0, 0.0, 0.085), 0.165, 0.014, seg=18).lathe([(0.1, 0.09), (0.095, 0.18), (0.08, 0.2), (0.02, 0.19)], seg=14))
    hd(d, 'black', lambda q: [q.tube([V(0, -0.125, -0.045), V(e * 0.035, -0.128, -0.05), V(e * 0.075, -0.115, -0.03)], [0.016, 0.018, 0.005], seg=6) for e in (-1, 1)])


# ===================================================================== the back: the queue that counts =====================================================================
def back():
    # the staff has its own queue. One of them is a little tall
    p, d = peng('staff', V(-1.12, 1.72, GZ + GAP), -8, 1.05, ground(-1.12, 1.72), eyes='open', nod=-14, arms=((-0.17, -0.06, 0.16), (0.24, -0.06, 0.46)))
    bow(d)
    d('paper', lambda q: K.sb(q, 0.2, 0.31, -0.09, -0.082, 0.43, 0.55))

    def suit(d):
        d('peng', lambda q: K.blend(q, [(V(0, 0.01, 0.2), (0.165, 0.135, 0.2)), (V(0, 0.005, 0.42), (0.125, 0.1, 0.15))], 0.045) and q.lathe([(0.115, 0.52), (0.112, 0.64), (0.09, 0.73), (0.03, 0.765)], V(0, 0.02, 0), 14) and [q.tube([V(e * 0.11, 0, 0.45), V(e * 0.2, 0.0, 0.32), V(e * 0.2, 0.01, 0.2)], [0.045, 0.05, 0.015], seg=6) for e in (-1, 1)])
        d('white', lambda q: q.blob(V(0, -0.045, 0.27), (0.125, 0.105, 0.2), seg=12, rings=8))
        d('skin', lambda q: q.blob(V(0, -0.055, 0.63), (0.075, 0.075, 0.075), seg=12, rings=8).blob(V(0, -0.13, 0.62), (0.016,) * 3, seg=6, rings=4))
        d('black', lambda q: [q.blob(V(e * 0.028, -0.123, 0.645), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)] and [q.tube([V(0, -0.13, 0.598), V(e * 0.045, -0.12, 0.59)], [0.011, 0.004], seg=5) for e in (-1, 1)])
        d('beak', lambda q: q.cyl(V(0, -0.1, 0.735), 0.05, 0.14, axis=V(0, -1, 0.08), r2=0.012, seg=9))
        d('steel', lambda q: [K.sb(q, -0.006, 0.006, 0.115, 0.15, 0.16 + 0.03 * k, 0.175 + 0.03 * k) for k in range(12)])
        d('orange', lambda q: [q.blob(V(e * 0.07, -0.05, 0.02), (0.06, 0.12, 0.024), seg=9, rings=5) for e in (-1, 1)])
        d('sea_b', lambda q: [q.blob(V(a, -0.12, b), (0.01, 0.01, 0.016), seg=6, rings=4) for a, b in ((0.06, 0.68), (-0.065, 0.66))])
    man('imposter', 'peng', 'peng', -0.62, 1.86, -4, 1.12, 'black', 'short', ((-0.17, -0.02, 0.2), (0.17, -0.02, 0.2)), suit)
    p, d = peng('staff', V(-0.08, 1.78, GZ + GAP), 28, 1.05, ground(-0.08, 1.78), eyes='open', look_=28, nod=-10, arms=((-0.14, -0.13, 0.3), (0.1, -0.15, 0.32)))
    d('paper', lambda q: K.sb(q, -0.1, 0.02, -0.17, -0.162, 0.26, 0.38))
    w = U @ V(0.02, 1.24, 0)
    p, d = on(ground(w.x, w.y), 'steps', 'wood', V(w.x, w.y, GZ + GAP), (0.24, 0.19), 0.6, lambda q: boxes(q, (-0.24, 0.24, -0.19, -0.05, 0.54, 0.6), (-0.24, 0.24, -0.1, 0.07, 0.34, 0.4), (-0.24, 0.24, 0.02, 0.2, 0.14, 0.2), bev=0.012) and [K.bar(q, V(e * 0.21, 0.19, 0.02), V(e * 0.21, -0.17, 0.57), 0.035, 0.09) for e in (-1, 1)] and [K.bar(q, V(e * 0.21, -0.17, 0.0), V(e * 0.21, -0.17, 0.57), 0.035, 0.035) for e in (-1, 1)], 9, at=(0, 0.1, 0.2))
    # take a number
    p, d = stand('number', 'trim', 0.62, 1.72, (0.17, 0.165), 1.0, lambda q: q.cyl(V(0, 0, 0.35), 0.03, 0.7, seg=8).cyl(V(0, 0, 0.02), 0.17, 0.04, seg=18) and boxes(q, (-0.24, 0.24, -0.06, 0.06, 0.62, 1.0), bev=0.025), 150)
    d('black', lambda q: boxes(q, (-0.2, 0.2, -0.066, 0.066, 0.66, 0.96)))
    for nn in (-1, 1):
        num(p, V(0.62, 1.72, GZ + GAP), 150, 'NU 7', (0, nn * 0.067, 0.87), 0.105, 'lamp', Y * nn)
        num(p, V(0.62, 1.72, GZ + GAP), 150, 'LAATSTE 937', (0, nn * 0.067, 0.73), 0.05, 'lamp', Y * nn)
    # a polar bear delivers the ice. He's allowed to keep the change
    x, y, t = -2.36, 2.28, 62
    c = V(x, y, GZ + GAP)
    k = 1.75
    body, bits, H = R.critter('bear', ((-0.1, -0.2, 0.3), (0.1, -0.2, 0.3)), True, 'open', 'white')
    p, d = being('icebear', 'icebear', c, t, k, ground(x, y), body, lambda dk: bits(dk), 0.585, (0.15, 0.13), at=(0, 0, 0.585 * k))
    d.head = H
    cap(d, 'hut', 'hut')
    d('sea_b', lambda q: [q.blob(V(e * 0.12, -0.09, 0.5 + 0.03 * e), (0.012, 0.012, 0.02), seg=6, rings=5) for e in (-1, 1)])
    g = at_(c, t) @ V(0.0, -0.72, 0)
    p, d = on(ground(g.x, g.y), 'handtruck', 'steel', g, (0.24, 0.24), 0.62, lambda q: boxes(q, (-0.22, 0.22, -0.26, 0.2, 0.03, 0.05)) and [q.tube([V(e * 0.18, 0.2, 0.04), V(e * 0.18, 0.24, 0.6), V(e * 0.17, 0.42, 0.62)], [0.016] * 3, seg=6) for e in (-1, 1)] and q.cyl(V(0, 0.24, 0.45), 0.014, 0.36, axis=X, seg=6), t)
    d('rubber', lambda q: [q.cyl(V(e * 0.2, 0.24, 0.09), 0.09, 0.05, axis=X, seg=16) for e in (-1, 1)])
    d('ice', lambda q: q.box(V(-0.2, -0.22, 0.055), V(0.2, 0.17, 0.36), 0.03).box(V(-0.18, -0.19, 0.365), V(0.18, 0.15, 0.62), 0.03))
    d('fish_b', lambda q: q.blob(V(0.02, -0.215, 0.21), (0.09, 0.012, 0.045), seg=9, rings=6).prism([V(0.1, -0.215, 0.21), V(0.16, -0.215, 0.26), V(0.16, -0.215, 0.16)], Y * 0.01))
    d('sea_b', lambda q: q.prism([V(math.cos(a) * 0.33 * (1 + 0.12 * math.sin(a * 4)), -0.05 + math.sin(a) * 0.36 * (1 + 0.12 * math.sin(a * 3)), 0.0) for a in (2 * PI * j / 20 for j in range(20))], Z * 0.012))
    # while they wait: curling, on what is left of the rink
    x, y = -0.72, 2.98
    p, d = stand('rink', 'ice', x, y, (0.68, 0.36), 0.15, lambda q: q.prism([V(0.74 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), 0.42 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)), 0.0) for a in (2 * PI * (j + 0.5) / 28 for j in range(28))], Z * 0.15, 0.02), 4, at=(0.1, -0.29, 0.15))
    rink = p
    d('sea_b', lambda q: q.prism([V(0.86 * math.cos(a) * (1 + 0.05 * math.sin(a * 7)), 0.53 * math.sin(a) * (1 + 0.06 * math.sin(a * 5)), 0.0) for a in (2 * PI * j / 30 for j in range(30))], Z * 0.014))
    d('red', lambda q: K.hoop(q, [(0.2, 0.15), (0.27, 0.15), (0.27, 0.156), (0.2, 0.156)], V(0.42, 0, 0), seg=24), True)
    d('blue', lambda q: q.cyl(V(0.42, 0, 0.152), 0.1, 0.008, seg=18), True)
    C = at_(V(x, y, GZ + GAP), 4)
    p, d = on(rink, 'curlingstone', 'berry', C @ V(-0.1, 0.05, 0.15), (0.165, 0.165), 0.14, lambda q: q.lathe([(0.12, 0.0), (0.165, 0.05), (0.165, 0.09), (0.12, 0.14)], seg=20), 0)
    d('waffle', lambda q: tb(q, [(-0.13, 0, 0.12), (-0.13, 0.0, 0.22), (-0.13, 0.08, 0.24)], 0.014, 3, 6))
    p, d = peng('curler', C @ V(-0.5, 0.05, 0.15 + GAP), 82, 0.9, rink, arms=((-0.14, -0.16, 0.14), (0.14, -0.14, 0.2)), nod=16)
    hd(d, 'trim', lambda q: q.lathe([(0.105, 0.04), (0.1, 0.09), (0.06, 0.125), (0.01, 0.13)], seg=12))
    p, d = peng('sweeper', C @ V(0.24, 0.13, 0.15 + GAP), -76, 0.9, rink, arms=((-0.06, -0.16, 0.34), (0.06, -0.18, 0.22)), nod=12)
    d('wood_b', lambda q: q.cyl(V(-0.02, -0.21, 0.24), 0.011, 0.5, axis=V(-0.16, 0.12, 1), seg=6))
    d('yellow', lambda q: K.sb(q, -0.08, 0.13, -0.27, -0.21, 0.0, 0.05, 0.01))
    hd(d, 'cart', lambda q: q.lathe([(0.105, 0.04), (0.1, 0.09), (0.06, 0.125), (0.01, 0.13)], seg=12))


# ===================================================================== under the beach =====================================================================
def shades_c(d):
    d('black', lambda q: [q.box(V(e * 0.05 - 0.036, -0.092, 0.247), V(e * 0.05 + 0.036, -0.075, 0.29), 0.006) for e in (-1, 1)] and q.box(V(-0.08, -0.088, 0.275), V(0.08, -0.08, 0.285)))


def wallsign(key, m, s, u, v, w, h, size, ink='black'):
    """A board on the back wall of a burrow. s may have several lines."""
    fr, _, _ = HOLES[key]
    p = SOIL[key]
    deco(p, m, into(Shape(), lambda q: K.sb(q, u - w / 2, u + w / 2, v - h / 2, v + h / 2, 0.0, 0.17, 0.008), fr))
    ls = s.split('\n')
    for i, t in enumerate(ls):
        decal(deco(p, ink, K.letters(Shape(), t, fr @ Matrix.Translation(V(u, v + ((len(ls) - 1) / 2 - i) * size * 1.4, 0.17)), size, 0.008, 0.002, 1.05, curve=2)))


def hotel():
    """Hotel Zandzicht: the lobby, the rooms and the pool."""
    k = (0, 0)
    fr, _, _ = HOLES[k]
    wd = lambda key, m, fn: deco(SOIL[key], m, into(Shape(), fn, HOLES[key][0]))  # noqa: E731
    wallsign(k, 'paper', 'RECEPTIE', -0.38, 0.2, 0.62, 0.15, 0.09)
    wd(k, 'star', lambda q: [q.tube([V(x, 0.05, 0.1), V(x + math.cos(a) * 0.055, 0.05 + math.sin(a) * 0.055, 0.1)], [0.022, 0.006], seg=5) for x in K.span(-0.68, -0.08, 4) for a in (PI / 2 + 2 * PI * j / 5 for j in range(5))])
    wd(k, 'wood_b', lambda q: K.sb(q, 0.12, 0.62, -0.12, 0.22, 0, 0.05, 0.008))
    wd(k, 'gold', lambda q: [q.cyl(V(0.2 + 0.085 * i, 0.12 - 0.1 * j, 0.07), 0.014, 0.05, axis=Y, seg=6) for i in range(5) for j in range(3) if (i + j) % 4])
    p, d = nook(k, 'desk', 'wood', -0.4, (0.42, 0.17), 0.36, lambda q: boxes(q, (-0.42, 0.42, -0.14, 0.15, 0, 0.32), (-0.45, 0.45, -0.17, 0.17, 0.32, 0.365), bev=0.018), 0, 0.42)
    d('cream', lambda q: [K.sb(q, x - 0.09, x + 0.09, -0.147, -0.135, 0.06, 0.27, 0.004) for x in (-0.28, 0.28)])
    d('gold', lambda q: q.lathe([(0.045, 0.365), (0.04, 0.395), (0.004, 0.41)], V(0.28, -0.08, 0), 12))
    look, bits = crab(((-0.24, -0.1, 0.24), (0.24, -0.13, 0.16)))
    M = Matrix.Translation(V(-0.08, -0.02, 0.365)) @ Matrix.Scale(0.88, 4)
    d('crab', lambda q: into(q, look, M))
    bits(lambda m, fn: d(m, lambda q: into(q, fn, M)))
    d('peng', lambda q: into(q, lambda s: [s.cyl(V(e * 0.022, -0.115, 0.1), 0.003, 0.04, axis=V(e, 0, 0), r2=0.024, seg=5) for e in (-1, 1)], M))
    # the hermit crab doesn't need a room, only a parking place
    p, d = nook(k, 'hermit', 'shell', 0.4, (0.2, 0.17), 0.52, lambda q: K.blend(q, [(V(0.03, 0.03, 0.2), (0.17, 0.15, 0.17)), (V(0.09, 0.05, 0.36), (0.1, 0.09, 0.1)), (V(0.13, 0.06, 0.47), (0.05, 0.05, 0.06))], 0.045), 20, 0.4)
    d('cream', lambda q: boxes(q, (-0.02, 0.1, -0.14, -0.105, 0.2, 0.32), bev=0.008))
    d('lamp', lambda q: boxes(q, (-0.005, 0.085, -0.146, -0.12, 0.215, 0.305)))
    d('cream', lambda q: boxes(q, (0.035, 0.045, -0.15, -0.14, 0.215, 0.305), (-0.005, 0.085, -0.15, -0.14, 0.255, 0.265)))
    d('red', lambda q: q.cyl(V(-0.04, 0.06, 0.42), 0.028, 0.12, seg=8))
    d('foam', lambda q: [q.blob(V(-0.045 + 0.02 * j, 0.06, 0.5 + 0.04 * j), (0.022 + 0.006 * j,) * 3, seg=7, rings=5) for j in range(3)])
    d('crab', lambda q: q.blob(V(-0.08, -0.13, 0.08), (0.085, 0.07, 0.06), seg=10, rings=7) and [q.tube([V(-0.08 + e * 0.05, -0.17, 0.07), V(-0.08 + e * 0.13, -0.22, 0.05), V(-0.08 + e * 0.1, -0.27, 0.09)], [0.02, 0.018, 0.03], seg=6) for e in (-1, 1)] and [q.cyl(V(-0.08 + e * 0.03, -0.17, 0.16), 0.008, 0.08, seg=5) for e in (-1, 1)])
    d('white', lambda q: [q.blob(V(-0.08 + e * 0.03, -0.175, 0.21), (0.022,) * 3, seg=8, rings=5) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.08 + e * 0.03, -0.193, 0.21), (0.01,) * 3, seg=6, rings=4) for e in (-1, 1)])
    p, d = nook(k, 'lift', 'trim', 1.0, (0.17, 0.165), 0.4, lambda q: K.hoop(q, [(0.1, 0.03), (0.13, 0.03), (0.165, 0.3), (0.135, 0.3)], seg=20) and q.cyl(V(0, 0, 0.04), 0.115, 0.03, seg=18), 0, 0.44)
    d('steel', lambda q: K.torus(q, V(0, 0, 0.3), 0.155, 0.014, seg=18) and tb(q, [(-0.15, 0, 0.3), (0, 0, 0.5), (0.15, 0, 0.3)], 0.01, 4, 5))
    d('wood', lambda q: q.cyl(V(0, 0, 0.7), 0.012, 0.42, seg=6))
    look2, bits2 = crab(((-0.17, -0.1, 0.33), (0.2, -0.08, 0.36)))
    M2 = Matrix.Translation(V(0, 0, 0.2)) @ Matrix.Scale(0.6, 4)
    d('crab', lambda q: into(q, look2, M2))
    bits2(lambda m, fn: d(m, lambda q: into(q, fn, M2)))
    d.w('cream', 'LIFT', (0, -0.158, 0.19), 0.08)
    # room 7: ten slippers beside the bed
    k = (1, 0)
    wallsign(k, 'paper', 'KAMER 7', -0.62, 0.22, 0.48, 0.13, 0.075)
    p, d = nook(k, 'crabbed', 'wood_b', -0.62, (0.46, 0.21), 0.42, lambda q: boxes(q, (-0.44, 0.44, -0.12, 0.2, 0.06, 0.13), (-0.46, -0.41, -0.13, 0.2, 0, 0.46), (0.41, 0.46, -0.13, 0.2, 0, 0.3), bev=0.012), 0, 0.42, at=(0.0, -0.13, 0.175))
    d('white', lambda q: boxes(q, (-0.41, 0.41, -0.11, 0.19, 0.13, 0.2), bev=0.025) and K.pillow(q, V(-0.29, 0.05, 0.24), (0.2, 0.26, 0.1), None, 6))
    look3, bits3 = crab(((-0.12, -0.13, 0.1), (0.12, -0.13, 0.1)), 'shut')
    M3 = Matrix.Translation(V(-0.2, 0.05, 0.19)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Scale(0.8, 4)
    d('crab', lambda q: into(q, look3, M3))
    bits3(lambda m, fn: d(m, lambda q: into(q, fn, M3)))
    d('towel', lambda q: q.blob(V(0.13, 0.04, 0.2), (0.27, 0.165, 0.1), seg=14, rings=8))
    for j in range(5):
        for e in (0, 1):
            x = -0.36 + 0.17 * j + 0.065 * e
            d(('cart', 'trim')[j % 2], lambda q: q.blob(V(x, -0.2, 0.025), (0.026, 0.05, 0.024), seg=7, rings=5))  # noqa: B023
            d('cream', lambda q: q.blob(V(x, -0.18, 0.034), (0.017, 0.026, 0.022), seg=6, rings=4))  # noqa: B023
    # room 8 has a hairdresser. The customer is a sea urchin
    wallsign(k, 'paper', 'KAPPER', 0.55, 0.22, 0.5, 0.13, 0.085, 'red')
    look, bits = crab(((-0.27, -0.06, 0.36), (0.24, -0.12, 0.2)))
    p, d = nook_being(k, 'barber', 'crab', 0.92, look, bits, 1.0, 38, 0.36)
    d('paper', lambda q: q.lathe([(0.055, 0.29), (0.06, 0.35), (0.075, 0.37), (0.05, 0.42), (0.01, 0.42)], V(0, -0.04, 0), 12))
    r = random.Random(9)
    p, d = nook(k, 'urchin', 'plum', 0.42, (0.17, 0.165), 0.46, lambda q: q.blob(V(0, 0, 0.27), (0.12, 0.12, 0.105), seg=14, rings=9), 0, 0.42, at=(0, -0.155, 0.18))
    spk = [V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.35, 0.8)).normalized() for _ in range(120)]
    d('plum', lambda q: [q.cyl(V(0, 0, 0.27) + v * 0.14, 0.012, 0.14, axis=v, r2=0.001, seg=4, smooth=False) for v in spk if not (v.x > 0.1 and v.z > 0.05) and not (v.y < -0.5 and v.z < 0.4)])
    d('steel', lambda q: q.cyl(V(0, 0, 0.08), 0.02, 0.16, seg=7).cyl(V(0, 0, 0.012), 0.11, 0.024, seg=16).cyl(V(0, 0, 0.16), 0.1, 0.03, seg=16))
    d('white', lambda q: [q.blob(V(e * 0.04, -0.105, 0.3), (0.024, 0.018, 0.026), seg=8, rings=5) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.04, -0.121, 0.3), (0.011, 0.007, 0.012), seg=6, rings=4) for e in (-1, 1)])
    d('plum', lambda q: [q.cyl(V(r.uniform(-0.2, 0.2), r.uniform(-0.22, 0.1), 0.01), 0.01, 0.1, axis=V(r.uniform(-1, 1), r.uniform(-1, 1), 0.05), r2=0.001, seg=4, smooth=False) for _ in range(14)])
    # the pool, and the star who asked for a room with a view
    k = (2, 0)
    wallsign(k, 'paper', 'WELLNESS', -0.5, 0.22, 0.6, 0.13, 0.08, 'trim')
    p, d = nook(k, 'pool', 'cart_b', -0.42, (0.52, 0.26), 0.2, oval, 0, 0.42, at=(0, -0.26, 0.18))
    d('sea_b', lambda q: q.prism([V(0.47 * math.cos(a), 0.215 * math.sin(a), 0.1) for a in (2 * PI * j / 26 for j in range(26))], Z * 0.035))
    look, bits = crab(((-0.24, -0.06, 0.19), (0.24, -0.06, 0.19)), 'open')
    M4 = Matrix.Translation(V(0.12, 0.02, 0.06)) @ Matrix.Rotation(0.35, 4, 'Z') @ Matrix.Scale(0.85, 4)
    d('crab', lambda q: into(q, look, M4))
    bits(lambda m, fn: d(m, lambda q: into(q, fn, M4)))
    d('duck', lambda q: K.torus(q, V(0.12, 0.02, 0.15), 0.15, 0.04, seg=20))
    into_duck = Matrix.Translation(V(-0.24, -0.02, 0.12)) @ Matrix.Rotation(0.8, 4, 'Z') @ Matrix.Scale(0.42, 4)
    d('duck', lambda q: into(q, lambda s: K.blend(s, [(V(0, 0.03, 0.12), (0.14, 0.17, 0.11)), (V(0, -0.07, 0.3), (0.095, 0.1, 0.095))], 0.05), into_duck))
    d('beak', lambda q: into(q, lambda s: s.blob(V(0, -0.18, 0.285), (0.05, 0.06, 0.022), seg=8, rings=5), into_duck))
    p, d = nook(k, 'starbed', 'trim', 0.46, (0.24, 0.2), 0.42, lambda q: K.sheet(q, [[V(-0.17 + 0.34 * i, -0.24 + 0.46 * j / 7, 0.1 + 0.3 * K.soft((j - 3) / 4)) for j in range(8)] for i in range(2)], 0.03) and [q.cyl(V(sx * 0.14, y, 0.05), 0.014, 0.1, seg=6) for sx in (-1, 1) for y in (-0.2, 0.08)], 0, 0.44, at=(0.0, -0.21, 0.18))
    d('star', lambda q: into(q, lambda s: s.blob(V(0, 0, 0.02), (0.075, 0.075, 0.035), seg=10, rings=6) and [s.tube([V(0, 0, 0.02), V(math.cos(a), math.sin(a), 0.1) * 0.12, V(math.cos(a), math.sin(a), 0.1) * 0.21], [0.05, 0.042, 0.016], seg=6) for a in (PI / 2 + 2 * PI * j / 5 for j in range(5))], Matrix.Translation(V(0, -0.0, 0.22)) @ Matrix.Rotation(0.75, 4, 'X')))
    d('green', lambda q: into(q, lambda s: [s.cyl(V(e * 0.032, 0.012, 0.058), 0.027, 0.01, seg=10) for e in (-1, 1)], Matrix.Translation(V(0, 0, 0.22)) @ Matrix.Rotation(0.75, 4, 'X')))
    look, bits = crab(((-0.22, -0.05, 0.4), (0.22, -0.12, 0.2)))
    p, d = nook_being(k, 'waiter', 'crab', 1.02, look, bits, 0.95, -20, 0.36)
    d('steel', lambda q: q.cyl(V(-0.25, -0.05, 0.52), 0.13, 0.014, seg=16))
    d('berry', lambda q: q.lathe([(0.03, 0.53), (0.055, 0.62), (0.05, 0.62), (0.01, 0.62)], V(-0.29, -0.05, 0), 10))
    d('vanilla', lambda q: q.lathe([(0.03, 0.53), (0.055, 0.62), (0.05, 0.62), (0.01, 0.62)], V(-0.19, -0.04, 0), 10))


def oval(q):
    L = [(1.0, 0.0), (1.0, 0.19), (0.9, 0.19), (0.9, 0.04)]
    rings = [[V(0.52 * s * math.cos(a), 0.26 * s * math.sin(a), z) for s, z in L] for a in (2 * PI * j / 30 for j in range(30))]
    return K.looped(q, rings, False)


def worm(d, pts, r=0.05, look=(0, -1), m='worm'):
    """A lugworm along a line; the last point is its head, looking along look (x, y)."""
    P, _ = K.flowing([V(*p) for p in pts], r, 5)
    n = len(P)
    d(m, lambda q: q.tube(P, [r * (0.45 if i == 0 else 0.8 if i == 1 else 1.0) * (1.0 if i % 2 else 0.84) for i in range(n)], seg=8).blob(P[-1], (r * 1.35, r * 1.3, r * 1.35), seg=11, rings=8))
    H = Matrix.Translation(P[-1]) @ Matrix.Rotation(math.atan2(look[0], -look[1]), 4, 'Z') @ Matrix.Scale(r / 0.05, 4)
    d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.025, -0.052, 0.022), (0.021, 0.014, 0.023), seg=8, rings=5) for e in (-1, 1)], H))
    d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.023, -0.065, 0.02), (0.01, 0.006, 0.012), seg=6, rings=4) for e in (-1, 1)], H))
    return lambda m2, fn: d(m2, lambda q: into(q, fn, H))


def spaghetti(q, c, r, n, seed):
    rr = random.Random(seed)
    for _ in range(n):
        a, b, w = rr.uniform(0, 6.28), rr.uniform(0.5, 1.0) * r, rr.uniform(0.2, 0.9)
        K.torus(q, V(*c) + V(rr.uniform(-0.3, 0.3) * r, rr.uniform(-0.3, 0.3) * r, rr.uniform(0, 0.6) * r), b, 0.011, axis=V(math.cos(a) * w, math.sin(a) * w, 1), seg=12, ring=4)
    return q


def trattoria():
    """The lugworms have made spaghetti of sand for a hundred million years. Somebody should open a restaurant."""
    k = (0, 1)
    wallsign(k, 'paper', 'DA WADPIER', 0.0, 0.22, 0.72, 0.14, 0.085, 'red')
    p, d = nook(k, 'dinner', 'red', 0.36, (0.4, 0.2), 0.3, lambda q: q.lathe([(0.27, 0.05), (0.235, 0.27), (0.235, 0.29)], seg=22), 0, 0.44, at=(0, -0.2, 0.18))
    d('white', lambda q: q.cyl(V(0, 0, 0.292), 0.2, 0.01, seg=20))
    d('sand_b', lambda q: spaghetti(q, (-0.05, -0.05, 0.31), 0.07, 7, 1) and spaghetti(q, (0.08, 0.05, 0.31), 0.06, 6, 2))
    d('steel', lambda q: q.cyl(V(0.02, 0.06, 0.36), 0.012, 0.14, seg=6))
    d('lamp', lambda q: q.blob(V(0.02, 0.06, 0.45), (0.014, 0.014, 0.028), seg=7, rings=5))
    h = worm(d, [(-0.36, 0.1, 0.02), (-0.38, -0.04, 0.03), (-0.34, 0.02, 0.2), (-0.3, 0.0, 0.42)], 0.05, (0.75, -0.65))
    h('white', lambda s: s.prism([V(-0.05, -0.06, -0.06), V(0.05, -0.06, -0.06), V(0.03, -0.085, -0.17), V(-0.03, -0.085, -0.17)], Y * 0.01))
    h2 = worm(d, [(0.37, 0.12, 0.02), (0.38, -0.02, 0.03), (0.34, 0.03, 0.22), (0.29, 0.0, 0.44)], 0.047, (-0.75, -0.65))
    d('sand_b', lambda q: tb(q, [(0.255, -0.05, 0.43), (0.2, -0.07, 0.4), (0.13, -0.04, 0.33)], 0.01, 3, 5))
    h2('cart', lambda s: s.cyl(V(0, 0, 0.055), 0.1, 0.012, seg=14).lathe([(0.055, 0.06), (0.05, 0.1), (0.01, 0.11)], seg=12))
    p, d = nook(k, 'chef', 'iron', -0.5, (0.26, 0.19), 0.44, lambda q: q.lathe([(0.15, 0.12), (0.17, 0.16), (0.17, 0.33), (0.185, 0.345), (0.16, 0.345), (0.15, 0.3)], seg=20) and [q.cyl(V(e * 0.2, 0, 0.27), 0.012, 0.07, axis=X, seg=6) for e in (-1, 1)], 0, 0.42, at=(0, -0.19, 0.22))
    d('lamp', lambda q: [q.blob(V(math.cos(a) * 0.08, math.sin(a) * 0.08, 0.06), (0.028, 0.028, 0.06), seg=7, rings=5) for a in (2 * PI * j / 6 for j in range(6))])
    d('wood_b', lambda q: [q.cyl(V(0, 0, 0.02), 0.03, 0.34, axis=V(math.cos(a), math.sin(a), 0), seg=7) for a in (0.3, 1.4, 2.4)])
    d('sand_b', lambda q: spaghetti(q, (0, 0, 0.34), 0.11, 9, 3))
    h = worm(d, [(0.26, 0.2, 0.02), (0.31, 0.06, 0.03), (0.27, 0.1, 0.25), (0.23, 0.06, 0.5), (0.18, 0.02, 0.58)], 0.052, (-0.5, -0.85))
    h('white', lambda s: s.cyl(V(0, 0.01, 0.075), 0.05, 0.05, seg=12) and K.blend(s, [(V(0.02, 0.01, 0.125), (0.06, 0.055, 0.04)), (V(-0.03, 0.01, 0.13), (0.05, 0.05, 0.04))], 0.03))
    h('black', lambda s: [s.tube([V(0, -0.068, -0.012), V(e * 0.03, -0.068, -0.008), V(e * 0.05, -0.055, 0.008)], [0.009, 0.008, 0.003], seg=5) for e in (-1, 1)])


def backyard():
    """What lies under the back of the beach: a pirate, the staff's dormitory and the diggers."""
    # he has found his treasure; it was a day off
    k = (0, 2)
    p, d = nook(k, 'pirate', 'towel', -0.3, (0.62, 0.22), 0.3, lambda q: into(q, lambda s: towel(s, 1.24, 0.46), Matrix.Identity(4)), 0, 0.4, at=(0.1, -0.21, 0.18))
    d('cart_b', lambda q: [K.sb(q, x - 0.03, x + 0.03, -0.225, 0.225, 0.032, 0.05) for x in (-0.52, 0.52)])
    d('bone', lambda q: q.blob(V(-0.42, 0.02, 0.2), (0.1, 0.095, 0.1), seg=14, rings=9).box(V(-0.47, -0.08, 0.09), V(-0.36, 0.03, 0.14), 0.015).cyl(V(-0.1, 0.03, 0.09), 0.02, 0.5, axis=V(1, 0, -0.1), seg=7))
    d('bone', lambda q: [K.torus(q, V(-0.24 + 0.06 * j, 0.03, 0.11), 0.085 - 0.006 * abs(j - 1), 0.012, axis=X, seg=14, ring=5) for j in range(5)])
    d('bone', lambda q: [q.tube([V(0.12, 0.03 + e * 0.05, 0.08), V(0.34, 0.03 + e * 0.07, 0.17 if e < 0 else 0.09), V(0.55, 0.03 + e * 0.05, 0.07)], [0.022, 0.02, 0.02], seg=6).blob(V(0.34, 0.03 + e * 0.07, 0.17 if e < 0 else 0.09), (0.03,) * 3, seg=7, rings=5) for e in (-1, 1)])
    d('bone', lambda q: q.tube([V(-0.27, -0.06, 0.12), V(-0.14, -0.17, 0.1), V(-0.05, -0.17, 0.24)], [0.017, 0.015, 0.017], seg=6))
    d('black', lambda q: q.box(V(-0.5, -0.085, 0.19), V(-0.35, -0.062, 0.245), 0.012))
    d('red', lambda q: q.blob(V(-0.44, 0.04, 0.265), (0.105, 0.1, 0.05), seg=14, rings=7).blob(V(-0.55, 0.08, 0.24), (0.035, 0.03, 0.025), seg=7, rings=5))
    d('berry', lambda q: q.lathe([(0.03, 0.24), (0.055, 0.34), (0.05, 0.345), (0.01, 0.345)], V(-0.05, -0.17, 0), 10))
    d('yellow', lambda q: q.cyl(V(-0.05, -0.17, 0.37), 0.075, 0.008, axis=V(0.2, -0.1, 1), seg=10))
    p, d = nook(k, 'treasure', 'wood_b', 0.78, (0.28, 0.2), 0.5, lambda q: boxes(q, (-0.27, 0.27, -0.17, 0.17, 0, 0.26), bev=0.015) and q.prism([V(-0.27, 0.13, 0.27), V(-0.27, 0.2, 0.26), V(-0.27, 0.34, 0.5), V(-0.27, 0.27, 0.56), V(-0.27, 0.16, 0.5)], X * 0.54, 0.012), -14, 0.36, at=(0, -0.17, 0.18))
    d('gold', lambda q: boxes(q, (-0.2, -0.15, -0.18, 0.18, -0.002, 0.265), (0.15, 0.2, -0.18, 0.18, -0.002, 0.265)))
    d('ice', lambda q: [q.box(V(-0.04, -0.04, -0.04), V(0.04, 0.04, 0.04), 0.01, at_(V(-0.2 + 0.08 * (j % 6), -0.1 + 0.1 * (j // 6), 0.28 + 0.01 * (j % 3)), 23 * j)) for j in range(15)])
    for j, m in enumerate(('berry', 'pist', 'choc', 'vanilla')):
        cone(d, (-0.16 + 0.1 * j, 0.02 - 0.04 * (j % 2), 0.24), 0.95, (m,), V(-0.25 + 0.15 * j, -0.2, 1))
    # packed like sardines, on purpose
    k = (1, 2)
    wallsign(k, 'paper', 'SLAAPZAAL', 0.0, 0.24, 0.64, 0.13, 0.08)
    p, d = nook(k, 'tin', 'steel', -0.1, (0.6, 0.24), 0.24, lambda q: tinny(q), 0, 0.42, at=(0.1, -0.245, 0.18))
    d('cart', lambda q: K.sb(q, -0.38, 0.0, -0.257, -0.238, 0.03, 0.14, 0.004))
    d.w('cream', 'VOL', (-0.19, -0.258, 0.085), 0.085)
    for j in range(5):
        x = -0.42 + 0.21 * j
        up_ = (Matrix.Translation(V(x, 0.0, 0.17)), Matrix.Translation(V(x, 0.0, 0.17)) @ Matrix.Rotation(PI, 4, 'Z'))[j == 3]
        d(('fish', 'gull_b')[j % 2], lambda q: into(q, lambda s: s.blob(V(0, 0, 0), (0.08, 0.2, 0.075), seg=12, rings=8), up_))  # noqa: B023
        d('towel', lambda q: into(q, lambda s: s.blob(V(0, -0.1, 0.012), (0.093, 0.13, 0.085), seg=10, rings=6), up_))  # noqa: B023
        d('black', lambda q: into(q, lambda s: [s.box(V(e * 0.032 - 0.012, 0.1, 0.064), V(e * 0.032 + 0.012, 0.108, 0.076)) for e in (-1, 1)], up_))  # noqa: B023
        if j in (0, 2, 4):
            d('cart_b', lambda q: into(q, lambda s: s.cyl(V(0, 0.19, 0.02), 0.075, 0.12, axis=V(0.3, 1, 0.1), r2=0.01, seg=9).blob(V(0.02, 0.26, 0.03), (0.022,) * 3, seg=6, rings=4), up_))  # noqa: B023
    p, d = nook(k, 'latecomer', 'fish', 0.88, (0.17, 0.165), 0.5, lambda q: K.blend(q, [(V(0, 0.02, 0.32), (0.1, 0.11, 0.16)), (V(0, 0.03, 0.16), (0.065, 0.075, 0.1))], 0.045) and [q.prism([V(0, 0.05, 0.1), V(e * 0.14, 0.06, 0.02), V(e * 0.05, 0.06, 0.0), V(0, 0.05, 0.03)], Y * 0.02) for e in (-1, 1)], -28, 0.38)
    d('white', lambda q: [q.blob(V(e * 0.045, -0.08, 0.38), (0.034, 0.022, 0.036), seg=9, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.043, -0.1, 0.375), (0.013, 0.007, 0.016), seg=6, rings=4) for e in (-1, 1)])
    d('cart_b', lambda q: q.blob(V(-0.13, -0.07, 0.22), (0.06, 0.055, 0.13), seg=10, rings=7).cyl(V(0, 0.02, 0.5), 0.085, 0.13, axis=V(0.25, 0.2, 1), r2=0.01, seg=10))
    # two moles go to the sea the only way they know
    k = (2, 2)
    wallsign(k, 'paper', '< NAAR ZEE', 0.0, 0.24, 0.74, 0.14, 0.09)
    for u, t, nm, arms in ((0.0, 60, 'digger', ((-0.12, -0.2, 0.3), (0.12, -0.2, 0.2))), (-0.72, 25, 'snorkeler', ((-0.17, -0.06, 0.2), (0.12, -0.12, 0.4)))):
        look, bits, H = R.critter('mole', arms, True, 'open', 'pale')
        p, d = nook_being(k, nm, 'mole', u, look, bits, 0.95, t, 0.4, 0.585)
        hd2 = lambda m, fn: d(m, lambda q: into(q, fn, H))  # noqa: B023,E731
        hd2('trim', lambda s: s.box(V(-0.085, -0.115, -0.002), V(0.085, -0.085, 0.055), 0.012))
        hd2('sea_b', lambda s: s.box(V(-0.07, -0.119, 0.01), V(0.07, -0.1, 0.045), 0.006))
        hd2('red', lambda s: tb(s, [(0.06, -0.12, -0.06), (0.12, -0.06, -0.02), (0.125, -0.01, 0.12), (0.125, 0, 0.22)], 0.014, 3, 6))
        if nm == 'digger':
            d('wood', lambda q: q.cyl(V(0, -0.21, 0.22), 0.012, 0.42, axis=V(-0.4, 0, 1), seg=6))
            d('steel', lambda q: q.prism([V(0.03, -0.215, 0.06), V(0.13, -0.215, 0.08), V(0.14, -0.215, -0.0), V(0.08, -0.215, -0.0)], Y * 0.012))
        else:
            d('duck', lambda q: K.torus(q, V(0, 0.0, 0.2), 0.15, 0.04, seg=18) and into(q, lambda s: K.blend(s, [(V(0, -0.18, 0.28), (0.04, 0.045, 0.045)), (V(0, -0.17, 0.23), (0.03, 0.03, 0.05))], 0.03), Matrix.Identity(4)))
            d('beak', lambda q: q.blob(V(0, -0.23, 0.275), (0.02, 0.025, 0.01), seg=7, rings=4))
    p, d = nook(k, 'heap', 'soil_b', 0.72, (0.3, 0.2), 0.34, lambda q: K.blend(q, [(V(0, 0.02, 0.05), (0.32, 0.2, 0.16)), (V(0.05, 0.05, 0.2), (0.17, 0.14, 0.14))], 0.05), 0, 0.42)
    d('trim', lambda q: q.lathe([(0.06, 0.0), (0.085, 0.13), (0.075, 0.13), (0.02, 0.1)], V(-0.22, -0.13, 0), 14))
    d('rock_b', lambda q: [q.blob(V(*v), (0.03, 0.03, 0.02), seg=7, rings=5) for v in ((0.1, -0.1, 0.22), (-0.03, -0.12, 0.16), (0.2, -0.08, 0.12))])


def tinny(q):
    sq = lambda s, z: [V(math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * 0.6 * s, math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * 0.245 * (s if s > 0.9 else 0.88), z) for a in (2 * PI * (j + 0.5) / 28 for j in range(28))]  # noqa: E731
    K.looped(q, [[p, r, s, t] for p, r, s, t in zip(sq(1.0, 0.0), sq(1.0, 0.2), sq(0.95, 0.2), sq(0.95, 0.05))])
    q.prism(sq(0.96, 0.04), Z * 0.03)
    # its lid, rolled up on the key
    K.sheet(q, [[V(-0.56 + 1.12 * i, 0.22 + 0.06 * math.cos(b) * (1 - b / 16) - 0.02, 0.27 + 0.06 * math.sin(b) * (1 - b / 16)) for b in K.span(-1.6, 7.2, 18)] for i in range(2)], 0.01)
    q.cyl(V(0.62, 0.2, 0.27), 0.012, 0.14, axis=X, seg=7)
    K.torus(q, V(0.72, 0.2, 0.27), 0.045, 0.012, axis=Y, seg=14)


def cave():
    """Under the sea: with eight arms you can have eight ice creams."""
    k = (2, 1)
    fr, _, t0 = HOLES[k]
    r3 = fr.to_3x3()
    wd = lambda m, fn: deco(SOIL[k], m, into(Shape(), fn, fr))  # noqa: E731
    wd('green', lambda q: [tb(q, [(x, -0.47, 0.3 + 0.1 * (j % 2)), (x + 0.05, -0.25, 0.32), (x - 0.03, -0.05, 0.3), (x + 0.04, 0.12 + 0.08 * (j % 3), 0.31)], [0.03, 0.032, 0.026, 0.006], 3, 5) for j, x in enumerate((-0.82, -0.72, 0.7, 0.8, 0.62))])
    wd('rock_b', lambda q: [q.blob(V(x, -0.47, z), (0.09, 0.05, 0.07), seg=9, rings=6) for x, z in ((-0.5, 0.2), (0.5, 0.25), (0.35, 0.65), (-0.75, 0.6))])
    p, d = nook(k, 'octopus', 'octo', 0.0, (0.34, 0.25), 0.62, lambda q: K.blend(q, [(V(0, 0.05, 0.42), (0.17, 0.15, 0.19)), (V(0, 0.02, 0.22), (0.14, 0.12, 0.11))], 0.045) and [rope(q, K.flowing([V(*v) for v in P], 0.04, 4)[0], [0.05 * (1 - 0.78 * j / (4 * (len(P) - 1))) for j in range(4 * (len(P) - 1) + 1)], 7) for P in ARMS], 0, 0.44, at=(0, -0.125, 0.23))
    d('white', lambda q: [q.blob(V(e * 0.065, -0.1, 0.42), (0.04, 0.03, 0.045), seg=10, rings=7) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.062, -0.126, 0.42), (0.018, 0.009, 0.02), seg=7, rings=5) for e in (-1, 1)] and q.tube([V(-0.045, -0.115, 0.315), V(0, -0.125, 0.3), V(0.045, -0.115, 0.315)], [0.008] * 3, seg=5))
    for P, sc in zip(ARMS, (('vanilla', 'berry'), ('choc',), ('pist', 'vanilla'), ('berry',), ('fishice',), ('choc', 'berry'), ('vanilla',), ('pist',))):
        o = P[-1]
        cone(d, (o[0], o[1] - 0.03, o[2] - 0.06), 0.85, sc)
    for u, m, z, t in ((-0.66, 'fish_b', 0.46, 40), (0.66, 'yellow', 0.6, -50)):
        p, d = nook(k, 'customer', m, u, (0.17, 0.165), 0.3, lambda q: q.blob(V(0, 0, 0.18), (0.06, 0.13, 0.095), seg=12, rings=8).prism([V(-0.01, 0.1, 0.18), V(-0.01, 0.22, 0.27), V(-0.01, 0.22, 0.09)], X * 0.02).prism([V(-0.01, -0.04, 0.26), V(-0.01, 0.08, 0.25), V(-0.01, 0.05, 0.33)], X * 0.02), t, 0.52, at=(0, -0.13, 0.18))
        d('white', lambda q: [q.blob(V(e * 0.048, -0.07, 0.21), (0.018, 0.024, 0.026), seg=8, rings=5) for e in (-1, 1)])
        d('black', lambda q: [q.blob(V(e * 0.062, -0.078, 0.21), (0.008, 0.012, 0.013), seg=6, rings=4) for e in (-1, 1)])
        d('foam', lambda q: [q.blob(V(0.03 * (-1) ** j, -0.14, 0.32 + 0.07 * j), (0.012 + 0.005 * j,) * 3, seg=7, rings=5) for j in range(3)])
        d('rock', lambda q: q.blob(V(0, 0, 0.03), (0.13, 0.12, 0.05), seg=10, rings=6))
    # the water stays in behind a pane
    g = fr @ Matrix.Translation(V(0, 0, DP + GAP))
    f = Fine()
    into(f.px, lambda s: s.prism([V(0.985 * math.copysign(abs(math.cos(a)) ** 0.66, math.cos(a)), 0.525 * math.copysign(abs(math.sin(a)) ** 0.66, math.sin(a)), 0.0) for a in (2 * PI * j / 20 for j in range(20))], Z * 0.05), g)
    f.look(lambda q: into(q, lambda s: s.prism([V(0.965 * math.copysign(abs(math.cos(a)) ** 0.66, math.cos(a)), 0.5 * math.copysign(abs(math.sin(a)) ** 0.66, math.sin(a)), 0.008) for a in (2 * PI * j / 44 for j in range(44))], Z * 0.03), g))
    p = part('pane', 'deep', f)
    sq = lambda s, z, j: V((0.965 + s) * math.copysign(abs(math.cos(2 * PI * j / 44)) ** 0.66, math.cos(2 * PI * j / 44)), (0.5 + s) * math.copysign(abs(math.sin(2 * PI * j / 44)) ** 0.66, math.sin(2 * PI * j / 44)), z)  # noqa: E731
    deco(p, 'gold', into(Shape(), lambda q: K.looped(q, [[sq(0.03, 0, j), sq(0.03, 0.055, j), sq(-0.03, 0.055, j), sq(-0.03, 0, j)] for j in range(44)], True), g))
    for x, y, mc in ((0.0, 0.5, 0), (0.0, -0.5, 0.0)):
        scr(p, g @ V(x, y, 0.055), r3 @ Z, y > 0, mc)


ARMS = [[(e * 0.09, -0.02, 0.17), (e * a, b, c), (e * f, g_, h)] for e in (-1, 1) for a, b, c, f, g_, h in ((0.24, -0.02, 0.1, 0.42, -0.1, 0.24), (0.27, 0.06, 0.3, 0.42, 0.02, 0.52), (0.14, -0.14, 0.06, 0.24, -0.2, 0.3), (0.22, 0.1, 0.5, 0.24, 0.05, 0.7))]


def vault():
    """In the middle of it all, behind walls of ice: the management."""
    z = G1 + 0.006
    p = part('vaultfloor', 'ice_b', bx(-1.59, 1.59, -1.24, 1.24, z, 0.58, 0.4), bev=0.015)
    fl = p
    for x, y, mc in ((-0.32, -0.86, 0), (0.32, -0.86, 0.1)):
        scr(p, V(x, y, 0.58), Z, not mc, mc)
    for (x0, x1, y0, y1), h in FOUND.items():
        sx, sy = (-1 if x0 < 0 else 1), (-1 if y0 < 0 else 1)
        anchor(h, V(sx * 1.22, sy * 0.3, G1), Z, 0.1)
    r = random.Random(2)
    for nm, (x0, x1, y0, y1), n in (('f', (-1.596, 1.596, -1.246, -1.1), -Y), ('b', (-1.596, 1.596, 1.1, 1.246), Y), ('l', (-1.596, -1.45, -1.093, 1.093), -X), ('r', (1.45, 1.596, -1.093, 1.093), X)):
        def look(q):
            a0, a1 = (x0, x1) if n.x == 0 else (y0, y1)  # noqa: B023
            for j in range(5):
                zz = 0.587 + 0.232 * j
                cuts = [a0] + [a0 + (a1 - a0) * (k + (0.5 if j % 2 else 0.0)) / 6 for k in range(7) if 0.05 < (k + (0.5 if j % 2 else 0)) / 6 < 0.95] + [a1]  # noqa: B023
                for u, v in zip(cuts, cuts[1:]):
                    dd = r.uniform(0, 0.012)
                    if n.x == 0:  # noqa: B023
                        K.sb(q, u + 0.003, v - 0.003, y0 + dd, y1 - dd, zz, zz + 0.226, 0.018)  # noqa: B023
                    else:
                        K.sb(q, x0 + dd, x1 - dd, u + 0.003, v - 0.003, zz, zz + 0.226, 0.018)  # noqa: B023
        f = Fine()
        f.px.box(V(x0, y0, 0.587), V(x1, y1, 1.745), 0)
        f.look(look)
        p = part('icewall', 'ice', f)
        c = V((x0 + x1) / 2, (y0 + y1) / 2, 1.15) + n * 0.073
        t = X if n.x == 0 else Y
        for s in (-1, 1):
            scr(p, c + t * s * (0.8 if n.x == 0 else 0.6), n, s < 0, 0.0 if s < 0 else 0.1)
    F0 = lambda x, y: V(x, y, 0.58 + GAP)  # noqa: E731
    p, d = on(fl, 'throne', 'ice', F0(0, 0.42), (0.42, 0.3), 0.3, lambda q: boxes(q, (-0.42, 0.42, -0.3, 0.32, 0, 0.12), (-0.34, 0.34, -0.12, 0.32, 0.125, 0.26), bev=0.025) and q.prism([V(-0.3, 0.2, 0.26), V(0.3, 0.2, 0.26), V(0.36, 0.2, 0.85), V(0.18, 0.2, 0.72), V(0.0, 0.2, 1.0), V(-0.18, 0.2, 0.72), V(-0.36, 0.2, 0.85)], Y * 0.12, 0.02), 0, at=(-0.27, -0.21, 0.12))
    d('gold', lambda q: [q.blob(V(x, 0.26, w), (0.045,) * 3, seg=9, rings=6) for x, w in ((-0.36, 0.88), (0, 1.03), (0.36, 0.88))])
    d('paper', lambda q: K.sb(q, -0.27, 0.27, -0.316, -0.298, 0.015, 0.105, 0.003))
    num(p, F0(0, 0.42), 0, 'DIRECTIE', (0, -0.317, 0.06), 0.068)
    c = F0(0, 0.36) + Z * 0.265
    p, d = peng('emperor', c, 0, 1.12, p, king=True, arms=((-0.19, -0.02, 0.14), (0.21, -0.13, 0.3)), at=(0, -0.13, 0.47), n=-Y)
    hd(d, 'gold', lambda q: q.lathe([(0.075, 0.08), (0.08, 0.115), (0.068, 0.115)], seg=14) and [q.cyl(V(math.cos(a) * 0.076, math.sin(a) * 0.076, 0.135), 0.02, 0.05, r2=0.003, seg=5) for a in (2 * PI * j / 7 for j in range(7))])
    d('red', lambda q: K.sheet(q, [[V((-0.16 + 0.32 * i / 6) * (1 + 0.5 * j / 6), 0.085 + 0.1 * math.cos((i - 3) * 0.5) * (0.6 + 0.6 * j / 6) - 0.03, 0.41 - 0.4 * j / 6) for j in range(7)] for i in range(7)], -0.016))
    d('white', lambda q: K.torus(q, V(0, 0.02, 0.4), 0.105, 0.03, seg=16))
    d('waffle', lambda q: q.cyl(V(0.23, -0.16, 0.3), 0.014, 0.62, axis=V(0.06, 0, 1), seg=7))
    d('cherry', lambda q: q.blob(V(0.252, -0.16, 0.66), (0.07, 0.035, 0.095), seg=12, rings=8))
    for e in (-1, 1):
        p, d = peng('guard', F0(e * 0.92, 0.28), e * 28, 1.08, fl, arms=((-0.19, -0.09, 0.27), (0.17, -0.02, 0.17)), eyes='open' if e < 0 else 'shut')
        hd(d, 'cherry', lambda q: q.lathe([(0.105, 0.03), (0.108, 0.1), (0.085, 0.17), (0.02, 0.19)], seg=14).lathe([(0.045, 0.18), (0.02, 0.26), (0.004, 0.3)], seg=8))
        d('steel', lambda q: q.cyl(V(-0.2, -0.11, 0.42), 0.012, 0.84, seg=6))
        d('waffle', lambda q: q.prism([V(-0.29, -0.11, 0.92), V(-0.11, -0.11, 0.92), V(-0.2, -0.11, 0.72)], Y * 0.03, 0.006))
        d('vanilla' if e < 0 else 'pist', lambda q: q.blob(V(-0.2, -0.095, 0.95), (0.09, 0.06, 0.065), seg=12, rings=7))  # noqa: B023
    p, d = on(fl, 'stock', 'wood', F0(-0.98, -0.42), (0.26, 0.24), 0.42, lambda q: boxes(q, (-0.26, 0.26, -0.24, -0.21, 0.02, 0.3), (-0.26, 0.26, 0.21, 0.24, 0.02, 0.3), (-0.26, -0.23, -0.24, 0.24, 0, 0.32), (0.23, 0.26, -0.24, 0.24, 0, 0.32), (-0.25, 0.25, -0.23, 0.23, 0.0, 0.04)), 10)
    for j in range(9):
        m = ('berry', 'vanilla', 'choc', 'pist', 'fishice')[j % 5]
        d(m, lambda q: q.box(V(-0.045, -0.02, 0), V(0.045, 0.02, 0.17), 0.015, Matrix.Translation(V(-0.16 + 0.16 * (j % 3), -0.14 + 0.14 * (j // 3), 0.24)) @ Matrix.Rotation(0.2 * ((j % 3) - 1), 4, 'Y')))  # noqa: B023
        d('wood', lambda q: q.box(V(-0.012, -0.006, 0.17), V(0.012, 0.006, 0.23), 0.0, Matrix.Translation(V(-0.16 + 0.16 * (j % 3), -0.14 + 0.14 * (j // 3), 0.24)) @ Matrix.Rotation(0.2 * ((j % 3) - 1), 4, 'Y')))  # noqa: B023
    num(p, F0(-0.98, -0.42), 10, 'VOORRAAD', (0, -0.241, 0.16), 0.072)
    p, d = on(fl, 'coldmeter', 'paper', F0(0.98, -0.42), (0.2, 0.17), 0.8, lambda q: boxes(q, (-0.13, 0.13, -0.02, 0.02, 0.1, 0.8), (-0.18, 0.18, -0.15, 0.15, 0, 0.06), bev=0.015), -14)
    d('sea', lambda q: q.cyl(V(0, -0.035, 0.29), 0.018, 0.16, seg=8).blob(V(0, -0.035, 0.2), (0.045, 0.03, 0.045), seg=10, rings=6))
    num(p, F0(0.98, -0.42), -14, 'FIJN', (0, -0.021, 0.68), 0.09, 'blue')
    num(p, F0(0.98, -0.42), -14, '-37°', (0, -0.021, 0.5), 0.1, 'blue')


def litter():
    """What always lies on a beach: a ball, a bucket, a rake, weed along the water line."""
    d = lambda x, y, m, fn, t=0.0: deco(ground(x, y), m, into(Shape(), fn, at_(V(x, y, GZ), t)))  # noqa: E731
    x, y = -3.0, -1.62                          # the ball, out of reach
    B2 = Matrix.Translation(V(0, 0, 0.17)) @ Matrix.Rotation(0.5, 4, 'X')
    for e, m in ((0, 'cart'), (1, 'cart_b')):
        def gore(q):
            for k in range(e, 8, 2):  # noqa: B023
                K.skin(q, lambda a, b: (V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) * 0.19, V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))), (2 * PI * k / 8, 2 * PI * (k + 1) / 8), (-PI / 2 + 0.05, PI / 2 - 0.05), (2, 7), 0.0)
            for f in q.bm.faces:
                f.smooth = True
        d(x, y, m, lambda q: into(q, gore, B2))
    x, y = -1.95, -3.02                         # the building site of the castle
    d(-3.05, -2.42, 'trim', lambda q: q.lathe([(0.07, 0.0), (0.1, 0.16), (0.11, 0.165), (0.09, 0.165), (0.065, 0.03)], seg=16))
    d(-3.05, -2.42, 'cart_b', lambda q: tb(q, [(-0.1, 0, 0.15), (-0.07, 0.07, 0.22), (0.03, 0.1, 0.22), (0.1, 0.03, 0.15)], 0.009, 3, 5))
    d(-4.3, -3.38, 'towel', lambda q: K.bar(q, V(-0.2, 0, 0.02), V(0.15, 0, 0.035), 0.03, 0.02) and q.blob(V(0.22, 0, 0.03), (0.09, 0.055, 0.014), seg=10, rings=5), 25)
    r = random.Random(12)
    for (x0, x1, y0, y1), p in list(GROUND.items()):
        if x1 != DX:
            continue
        w = Shape()
        for _ in range(7):                      # weed where the last wave stopped
            u, v = r.uniform(2.72, 2.92), r.uniform(y0 + 0.2, y1 - 0.2)
            tb(w, [(u, v - 0.11, GZ - 0.02), (u + r.uniform(-0.05, 0.05), v, GZ - 0.012), (u, v + 0.11, GZ - 0.03)], 0.016, 2, 4)
        deco(p, 'grass_b', w)
    for x, y, t, s in ((2.0, 0.62, 30, 1.0), (-4.35, -0.05, 100, 0.8), (1.35, 1.5, 0, 0.8), (0.2, -1.55, 60, 0.7), (-3.2, 3.42, 0, 0.9)):
        d(x, y, 'star', lambda q: [q.tube([V(0, 0, 0.012), V(math.cos(a), math.sin(a), 0) * 0.06 * s, V(math.cos(a), math.sin(a), 0) * 0.11 * s], [0.034 * s, 0.026 * s, 0.009 * s], seg=5) for a in (2 * PI * j / 5 for j in range(5))], t)  # noqa: B023


STEPS = [earth, shore, body, wheels, topside, giant, downstairs, upstairs, shopcounter, riders, onroof, walls, shade, front, castle, left, sea, tower, bathhut, back, hotel, trattoria, backyard, cave, vault, litter]


# ===================================================================== put it together =====================================================================
for step in STEPS:
    step()

K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('mask', 'dark'), ('gold', 'beak'), ('cream', 'pale')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.64, edge=0.13, grime=0.08, base=0.95, decal_ao=0.35, grain=GRAIN)
    print('meshes saved:', K.mix_colours(ROOT, 'icecream'))
B.save(ROOT, 'icecream')
