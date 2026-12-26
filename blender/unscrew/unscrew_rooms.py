"""What the rooms share (livingroom.py, room.py): floors, walls with openings, windows, and animals that stand up straight.

A room is a corner of a house, cut out with the ground under it: two walls of two layers each, open to the front (-y) and the right (+x).
The inner layer is screwed on from outside, under the outer one, so a wall comes apart from the outside in. Everything takes the Build
(B) as its first argument, like the helpers in unscrew_kit.py that work with parts.
"""
import math
import random

from mathutils import Matrix, Vector

import unscrew_kit as K
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into

PI = math.pi
GAP = 0.007


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


# ===================================================================== flat paint =====================================================================
def quad(sh, pts, n):
    """A flat face through pts whose front is on the side of n."""
    f = sh.bm.faces.new([sh.bm.verts.new(v) for v in pts])
    f.normal_update()
    if f.normal.dot(n) < 0:
        f.normal_flip()
    return f


def clip(poly, x0, x1, y0, y1):
    """The part of a convex polygon [(x, y), ...] inside a rectangle."""
    for ax, lim, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = s * (a[ax] - lim), s * (b[ax] - lim)
            if da >= 0:
                out.append(a)
            if (da > 0 > db) or (da < 0 < db):
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def paint(B, host, shapes):
    """Adds {material: Shape} to host as paint, and drops the empty ones."""
    for m, q in shapes.items():
        if q.bm.faces:
            decal(B.deco(host, m, q))
        else:
            q.bm.free()


def herringbone(B, host, rect, z, mats, rng, ln=0.6, w=0.12, gap=0.006):
    """A parquet floor in fishbone, as paint on a floor whose own colour is the joints. It runs on over neighbouring parts."""
    q = {m: Shape() for m in mats}
    x0, x1, y0, y1 = rect
    c = math.sqrt(0.5)
    n = int(12 / w)
    for i in range(-n, n):
        for j in range(-int(12 / ln), int(12 / ln)):
            a, b = i * w + j * ln, i * w - j * ln
            for r in ((a, b, a + ln, b + w), (a, b + w, a + w, b + w + ln)):
                p = [(r[0] + gap / 2, r[1] + gap / 2), (r[2] - gap / 2, r[1] + gap / 2), (r[2] - gap / 2, r[3] - gap / 2), (r[0] + gap / 2, r[3] - gap / 2)]
                p = clip([(c * (u - v), c * (u + v)) for u, v in p], x0, x1, y0, y1)
                if len(p) > 2:
                    k = random.Random(i * 7919 + j * 104729 + (r[2] - r[0] > w * 1.5)).choice(mats)
                    quad(q[k], [V(u, v, z + 0.0025) for u, v in p], Z)
    paint(B, host, q)


def planks(B, host, rect, z, mats, w=0.2, gap=0.007, seed=1):
    """Floor boards along x, as paint on a floor whose own colour is the joints."""
    q = {m: Shape() for m in mats}
    x0, x1, y0, y1 = rect
    for j in range(math.floor(y0 / w), math.ceil(y1 / w)):
        r = random.Random(j * 31 + seed)
        a = -8.0 - r.random()
        while a < 8:
            b = a + r.uniform(0.9, 1.9)
            p = clip([(a + gap / 2, j * w + gap / 2), (b - gap / 2, j * w + gap / 2), (b - gap / 2, (j + 1) * w - gap / 2), (a + gap / 2, (j + 1) * w - gap / 2)], x0, x1, y0, y1)
            m = r.choice(mats)
            if len(p) > 2:     # cut up, so that the baked shading has something to hold on to
                u0, u1 = min(t[0] for t in p), max(t[0] for t in p)
                v0, v1 = min(t[1] for t in p), max(t[1] for t in p)
                k = max(1, round((u1 - u0) / 0.3))
                for i in range(k):
                    s, e = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
                    quad(q[m], [V(s, v0, z + 0.0025), V(e, v0, z + 0.0025), V(e, v1, z + 0.0025), V(s, v1, z + 0.0025)], Z)
            a = b
    paint(B, host, q)


def masonry(B, host, o, ex, ln, n, z0, z1, w, h, mats, mortar, share=0.3, skip=None, gap=0.008, seed=1):
    """Bricks or blocks as paint on a wall from o along ex: the joints in one colour, and a share of the bricks in others."""
    rng = random.Random(seed)
    J, C = Shape(), {m: Shape() for m in mats}

    def q(sh, a, b, c, d, lift):
        quad(sh, [o + ex * u + Z * (z - o.z) + n * lift for u, z in ((a, c), (b, c), (b, d), (a, d))], n)
    rows, nb = max(1, round((z1 - z0) / h)), max(1, round(ln / w))
    H, W = (z1 - z0) / rows, ln / nb
    for r in range(rows):
        za, zb = z0 + r * H, z0 + (r + 1) * H
        for k in range(nb + (r % 2)):
            a = (k - (0.5 if r % 2 else 0)) * W
            b, a = min(a + W, ln), max(a, 0)
            if skip and skip((a + b) / 2, (za + zb) / 2):
                continue
            if a > 0.01:
                q(J, a - gap / 2, a + gap / 2, za, zb, 0.003)
            if r:
                q(J, a, b, za - gap / 2, za + gap / 2, 0.003)
            if rng.random() < share and b - a > 0.03:
                q(C[rng.choice(mats)], a + gap / 2, b - gap / 2, za + gap / 2, zb - gap / 2, 0.002)
    paint(B, host, {mortar: J, **C})


# ===================================================================== walls =====================================================================
class Wall:
    """An upright wall as a place to put things: along x (its room side looks to -y) or along y (its room side looks to +x).
    at(u, d, z) is a point u along it, d into the room from its face."""

    def __init__(self, axis, face):
        self.axis, self.face = axis, face
        self.n = -Y if axis == 'x' else X
        self.ex = X if axis == 'x' else Y
        self.turn = 0 if axis == 'x' else 90      # for thing(): what stands against it looks into the room

    def at(self, u, d, z):
        return V(u, self.face - d, z) if self.axis == 'x' else V(self.face + d, u, z)

    def box(self, sh, u0, u1, d0, d1, z0, z1, bev=0.0, step=None):
        a, b = self.at(u0, d0, z0), self.at(u1, d1, z1)
        lo, hi = V(min(a.x, b.x), min(a.y, b.y), z0), V(max(a.x, b.x), max(a.y, b.y), z1)
        return sh.box(lo, hi, bev, step=step) if step else sh.box(lo, hi, bev)

    def slab(self, B, name, m, u0, u1, d0, d1, z0, z1, hole=None):
        """A piece of the wall as a part, in boxes that share no face round a hole (u0, u1, z0, z1), which may reach the floor."""
        f, e = Fine(), 0.0015
        if hole:
            a, b, c, d = hole
            low = c <= z0 + 0.02
            if not low:
                self.box(f, u0, u1, d0, d1, z0, c, step=0.4)
            self.box(f, u0, u1, d0, d1, d, z1, step=0.4)
            for p, q in ((u0, a), (b, u1)):
                self.box(f, p, q, d0, d1, z0 if low else c + e, d - e, step=0.4)
        else:
            self.box(f, u0, u1, d0, d1, z0, z1, step=0.4)
        return B.part(name, m, f)

    def stripes(self, B, host, m, u0, u1, z0, z1, w=0.09, every=0.26, hole=None, phase=0.0, d=0.0, back=False):
        """Striped wallpaper."""
        q, n = Shape(), -self.n if back else self.n
        lift = -0.002 if back else 0.002
        for k in range(math.floor(u0 / every) - 1, math.ceil(u1 / every) + 1):
            a, b = max(u0, k * every + phase), min(u1, k * every + phase + w)
            if b - a < 0.01:
                continue
            spans = [(z0, z1)]
            if hole and a < hole[1] and b > hole[0]:
                spans = [(z0, hole[2]), (hole[3], z1)]
            for s, e in spans:
                j = max(1, round((e - s) / 0.35))
                for i in range(j if e > s + 0.02 else 0):
                    c, t = s + (e - s) * i / j, s + (e - s) * (i + 1) / j
                    quad(q, [self.at(u, d + lift, z) for u, z in ((a, c), (b, c), (b, t), (a, t))], n)
        return decal(B.deco(host, m, q))

    def sprigs(self, B, host, m, u0, u1, z0, z1, draw, step=0.4, hole=None, lift=0.003):
        """A motif on the wallpaper, in a staggered pattern: draw(shape, centre, ex, n)."""
        q = Shape()
        for j in range(math.ceil((z1 - z0) / step)):
            for i in range(math.floor(u0 / step) - 1, math.ceil(u1 / step) + 1):
                u, z = (i + 0.5 * (j % 2)) * step, z0 + (j + 0.5) * step
                if u0 + 0.08 < u < u1 - 0.08 and z < z1 - 0.06 and not (hole and hole[0] - 0.1 < u < hole[1] + 0.1 and hole[2] - 0.1 < z < hole[3] + 0.1):
                    draw(q, self.at(u, lift, z), self.ex, self.n)
        return decal(B.deco(host, m, q))


def star(sh, c, ex, n, r=0.04, points=5, inner=0.42):
    """A flat star."""
    up = n.cross(ex)
    quad(sh, [c + (ex * math.sin(PI * k / points) + up * math.cos(PI * k / points)) * r * (inner if k % 2 else 1) for k in range(2 * points)], n)


def window(B, wall, hole, d_out, m='cream', glass='glass', sill='oak', lit=None, cols=2, rows=2, sash=0.0):
    """A window in a hole of a Wall: frame, bars, panes and two sills, d_out deep. sash: how far the lower half is pushed up (0 to 1).
    It has a screw on each side of its middle post, or of the upper half's lower bar when it's open."""
    a, b, c, d = hole
    zc = c + (d - c) * 0.5 * (1 if sash else 0)
    f = Fine()
    wall.box(f.px, a + 0.005, b - 0.005, -d_out + 0.01, -0.005, zc + 0.005, d - 0.005)
    q = Shape()
    t = 0.07
    for u0, u1, v0, v1 in ((a + 0.005, b - 0.005, d - t, d - 0.005), (a + 0.005, a + t, c + 0.005, d - t - 0.001), (b - t, b - 0.005, c + 0.005, d - t - 0.001)) + (() if sash else ((a + 0.005, b - 0.005, c + 0.005, c + t),)):
        wall.box(q, u0, u1, -d_out + 0.03, -0.02, v0, v1, 0.006)
    for k in range(1, cols):
        u = a + (b - a) * k / cols
        wall.box(q, u - 0.028, u + 0.028, -d_out * 0.72, -d_out * 0.28, zc + 0.02, d - t, 0.005)
    for k in range(1, rows):
        v = zc + (d - zc) * k / rows
        wall.box(q, a + t, b - t, -d_out * 0.7, -d_out * 0.3, v - 0.022, v + 0.022, 0.005)
    if sash:
        wall.box(q, a + t, b - t, -d_out * 0.78, -d_out * 0.22, zc + 0.005, zc + 0.075, 0.006)
    me = K.bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    f.bm.from_mesh(me)
    K.bpy.data.meshes.remove(me)
    p = B.part('window', m, f)
    decal(B.deco(p, glass, wall.box(Shape(), a + 0.05, b - 0.05, -d_out * 0.52, -d_out * 0.48, zc + 0.05, d - 0.05)))
    um = (a + b) / 2
    zs = zc + 0.17 if sash else (c + d) / 2
    B.scr(p, wall.at(um, -0.005, zs), wall.n, True)
    B.scr(p, wall.at(um, -d_out + 0.01, zs), -wall.n)
    pad = Shape()
    for s0, s1 in ((-d_out + 0.01, -d_out * 0.6), (-d_out * 0.4, -0.005)):
        wall.box(pad, um - 0.13, um + 0.13, s0, s1, zs - 0.07, zs + 0.07, 0.012)
    B.deco(p, m, pad)
    return p


def casing(B, host, wall, hole, m, d=0.0, w=0.08, sill=None, side=1):
    """The woodwork round an opening on one side of a wall, with a sill if there is one. side -1: on the outside, d away."""
    a, b, c, e = hole
    q = Shape()
    lo, hi = (d - 0.01, d + 0.028) if side > 0 else (d - 0.028, d + 0.01)
    z0 = c if sill else c + 0.01
    for u0, u1, v0, v1 in ((a - w, a + 0.002, z0, e + w), (b - 0.002, b + w, z0, e + w), (a, b, e - 0.002, e + w)):
        wall.box(q, u0, u1, lo, hi, v0, v1, 0.006)
    B.deco(host, m, q)
    if sill:
        lo, hi = (d - 0.03, d + 0.09) if side > 0 else (d - 0.09, d + 0.03)
        B.deco(host, sill, wall.box(Shape(), a - w - 0.03, b + w + 0.03, lo, hi, c - 0.05, c + 0.003, 0.012))


# ===================================================================== the ground =====================================================================
def slabs(B, m, xs, ys, z0, z1):
    """The foundation: a grid of slabs with their screws underneath."""
    out = {}
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            x0_, x1_, y0_, y1_ = x0 + 0.004 * (i > 0), x1 - 0.004 * (i < len(xs) - 2), y0 + 0.004 * (j > 0), y1 - 0.004 * (j < len(ys) - 2)
            p = B.part('foundation', m, bx(x0_, x1_, y0_, y1_, z0, z1, 0.7), bev=0.03)
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b, mc in ((xm + 0.8, ym + 0.8, 0), (xm - 0.8, ym - 0.7, 0), (xm + 0.8, ym - 0.8, 0.1), (xm - 0.8, ym + 0.75, 0.2), (xm - 1.45, ym, 0.3)):
                B.scr(p, V(a, b, z0), -Z, not mc, mc)
            q = Shape()      # ribs underneath
            for k in range(1, 4):
                u = x0_ + (x1_ - x0_) * k / 4
                if min(abs(u - xm - 0.8), abs(u - xm + 0.8)) > 0.24:
                    q.box(V(u - 0.05, y0_ + 0.15, z0 - 0.05), V(u + 0.05, y1_ - 0.15, z0 + 0.02), 0.01)
            zb = z0 - 0.045                                                  # a beam along every edge and across, on two piles
            for a, b in ((x0_ + 0.06, x0_ + 0.16), (x1_ - 0.16, x1_ - 0.06)):
                q.box(V(a, y0_ + 0.06, zb), V(b, y1_ - 0.06, z0 + 0.02), 0.01)
            for a, b in ((y0_ + 0.06, y0_ + 0.16), (y1_ - 0.16, y1_ - 0.06)):
                q.box(V(x0_ + 0.06, a, zb), V(x1_ - 0.06, b, z0 + 0.02), 0.01)
            q.box(V(xm, ym - 0.05, zb), V(x1_ - 0.1, ym + 0.05, z0 + 0.02), 0.01)
            for a in (xm, x1_ - 0.5):
                q.cyl(V(a, ym, z0 - 0.05), 0.2, 0.13, seg=20, bev=0.015)
            B.deco(p, m, q)
            out[(x0, x1, y0, y1)] = p
    return out


def host_at(reg, x, y):
    """The part of a register {(x0, x1, y0, y1): part} under a point."""
    for (x0, x1, y0, y1), p in reg.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return p
    raise ValueError((round(x, 2), round(y, 2)))


# ===================================================================== animals that stand up =====================================================================
# kind: colour, ears, snout (half width, length, half height), tail
KINDS = {
    'cat': ('cat', 'point', (0.036, 0.026, 0.026), 'long'),
    'dog': ('dog', 'flop', (0.05, 0.062, 0.042), 'short'),
    'rabbit': ('rabbit', 'long', (0.034, 0.024, 0.026), 'puff'),
    'mouse': ('mouse', 'round', (0.03, 0.045, 0.026), 'thin'),
    'raccoon': ('raccoon', 'point', (0.034, 0.05, 0.028), 'ring'),
    'hedgehog': ('hedgehog', 'small', (0.03, 0.055, 0.026), None),
    'mole': ('mole', None, (0.034, 0.065, 0.03), None),
    'bear': ('bear', 'round', (0.05, 0.035, 0.04), None),
    'frog': ('frog', 'eyes', (0.07, 0.02, 0.035), None),
    'pig': ('piglet', 'small', (0.05, 0.03, 0.045), None),
}


def critter(kind, arms=((-0.15, -0.09, 0.26), (0.15, -0.09, 0.26)), legs=True, eyes='open', belly='pale', turn=0.0, nod=0.0):
    """An animal on its hind legs, 0.6 high to the top of its head, looking to -y. Returns look(shape) for its body and bits(d) for
    the rest, for K.thing() and K.den(). eyes: 'open', 'shut', 'shades' or None. turn and nod move its head, in degrees.
    It needs 'black', 'pink', belly's colour, and 'mask' for a raccoon."""
    _, ears, (sw, sl, sh_), tail = KINDS[kind]
    head = V(0, -0.01, 0.47)
    H = Matrix.Translation(head) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X')

    def look(q):
        K.blend(q, [(V(0, 0.015, 0.19), (0.12, 0.105, 0.16)), (V(0, 0, 0.33), (0.085, 0.075, 0.09))], 0.036)
        into(q, lambda s: K.blend(s, [(V(0, 0, 0), (0.108, 0.097, 0.097)), (V(0, -0.07 - sl * 0.6, -0.027), (sw, sl + 0.02, sh_))], 0.034), H)
        for s, a in zip((-1, 1), arms):
            u, v = V(s * 0.075, 0, 0.35), Vector(a)
            q.tube([u, u.lerp(v, 0.5) - Z * 0.012, v], [0.036, 0.032, 0.03], seg=7).blob(v, (0.034,) * 3, seg=7, rings=5)
        if legs:
            for s in (-1, 1):
                q.blob(V(s * 0.065, -0.045, 0.026), (0.046, 0.08, 0.03), seg=9, rings=5)

        def ear(e):
            for s in (-1, 1):
                if ears == 'point':
                    e.cyl(V(s * 0.062, 0.005, 0.108), 0.04, 0.08, axis=V(s * 0.3, 0, 1), r2=0.004, seg=7)
                elif ears == 'flop':
                    e.blob(V(s * 0.112, 0.012, -0.005), (0.024, 0.05, 0.088), seg=8, rings=6)
                elif ears == 'long':
                    e.tube([V(s * 0.035, 0.01, 0.07), V(s * 0.055, 0.02, 0.19), V(s * 0.075, 0.01, 0.29)], [0.024, 0.034, 0.012], seg=7)
                elif ears == 'round':
                    e.cyl(V(s * 0.088, 0.01, 0.085), 0.062, 0.02, axis=V(0, -1, 0.15), seg=14)
                elif ears == 'eyes':
                    e.blob(V(s * 0.055, -0.025, 0.085), (0.036, 0.036, 0.036), seg=10, rings=7)
                elif ears == 'small':
                    e.blob(V(s * 0.075, 0.0, 0.075), (0.026, 0.014, 0.026), seg=7, rings=5)
        if ears:
            into(q, ear, H)
        if tail == 'long':
            q.tube(*K.flowing([V(0, 0.1, 0.07), V(0.04, 0.2, 0.05), V(0.12, 0.24, 0.12), V(0.13, 0.24, 0.26), V(0.17, 0.22, 0.32)], [0.026, 0.025, 0.023, 0.021, 0.012], 3), seg=7)
        elif tail == 'short':
            q.tube([V(0, 0.1, 0.12), V(0.02, 0.17, 0.18), V(0.03, 0.19, 0.26)], [0.026, 0.02, 0.008], seg=7)
        elif tail == 'puff':
            q.blob(V(0, 0.125, 0.11), (0.045,) * 3, seg=8, rings=6)
        elif tail == 'ring':
            q.tube([V(0, 0.1, 0.08), V(0.05, 0.2, 0.09), V(0.12, 0.27, 0.18), V(0.13, 0.28, 0.3)], [0.035, 0.046, 0.046, 0.012], seg=9)

    def bits(d):
        h = lambda m, fn, *a: d(m, lambda q: into(q, fn, H), *a)  # noqa: E731
        if belly:
            d(belly, lambda q: q.blob(V(0, -0.035, 0.2), (0.085, 0.082, 0.125), seg=12, rings=8))
            if kind in ('cat', 'dog', 'rabbit', 'bear'):
                h(belly, lambda q: q.blob(V(0, -0.075 - sl * 0.75, -0.032), (sw * 0.98, sl * 0.8 + 0.012, sh_ * 0.88), seg=10, rings=7))
        tip = -0.09 - sl * 1.55
        h('pink' if kind in ('cat', 'rabbit', 'mouse', 'mole', 'pig') else 'black', lambda q: q.blob(V(0, tip, -0.012), (0.016 if kind != 'mole' else 0.022, 0.013, 0.013), seg=7, rings=5))
        if kind == 'raccoon':
            h('mask', lambda q: [q.blob(V(s * 0.047, -0.072, 0.016), (0.04, 0.026, 0.026), seg=9, rings=6) for s in (-1, 1)])
            d('mask', lambda q: [q.blob(a, (0.05, 0.036, 0.03), seg=9, rings=5) for a in (V(0.05, 0.2, 0.095), V(0.112, 0.262, 0.17), V(0.13, 0.28, 0.25))])
        if kind == 'hedgehog':
            def spines(q):
                r = random.Random(5)
                for c, ra, k in ((V(0, 0.04, 0.22), V(0.13, 0.115, 0.17), 70), (head + V(0, 0.025, 0.01), V(0.112, 0.1, 0.105), 46)):
                    for _ in range(k):
                        n = V(r.gauss(0, 1), abs(r.gauss(0.3, 0.8)), r.gauss(0.2, 1)).normalized()
                        o = c + V(n.x * ra.x, n.y * ra.y, n.z * ra.z)
                        q.cyl(o, 0.013, 0.075, axis=(n + Y * 0.4), r2=0.001, seg=4, smooth=False)
            d('spine', spines)
        if kind == 'mouse':
            d('pink', lambda q: q.tube([V(0, 0.1, 0.04), V(0.08, 0.18, 0.03), V(0.16, 0.17, 0.06), V(0.2, 0.12, 0.14)], [0.012, 0.01, 0.009, 0.005], seg=5))
        if kind == 'frog':
            h('white', lambda q: [q.blob(V(s * 0.057, -0.045, 0.09), (0.026, 0.024, 0.027), seg=10, rings=7) for s in (-1, 1)])
            h('black', lambda q: [q.blob(V(s * 0.058, -0.064, 0.092), (0.012, 0.009, 0.015), seg=7, rings=5) for s in (-1, 1)] and
              q.tube([V(-0.07, -0.088, -0.018), V(0, -0.108, -0.034), V(0.07, -0.088, -0.018)], [0.005] * 3, seg=4))
        if ears in ('round', 'long'):
            h('pink', lambda q: [q.cyl(V(s * 0.088, 0.0, 0.0845), 0.04, 0.02, axis=V(0, -1, 0.15), seg=12) if ears == 'round' else
                                 q.tube([V(s * 0.042, -0.012, 0.1), V(s * 0.056, -0.006, 0.19), V(s * 0.068, -0.004, 0.25)], [0.01, 0.018, 0.006], seg=5) for s in (-1, 1)])
        if eyes == 'shades':
            h('black', lambda q: [q.box(V(s * 0.043 - 0.036, -0.112, 0.0), V(s * 0.043 + 0.036, -0.092, 0.046), 0.008) for s in (-1, 1)] and
              q.box(V(-0.105, -0.104, 0.03), V(0.105, -0.096, 0.042)))
        elif eyes == 'shut':
            h('black', lambda q: [q.tube([V(s * 0.03, -0.09, 0.03), V(s * 0.045, -0.092, 0.018), V(s * 0.06, -0.082, 0.028)], [0.005] * 3, seg=4) for s in (-1, 1)])
        elif eyes:
            h('black', lambda q: [q.blob(V(s * 0.043, -0.084 if kind != 'raccoon' else -0.094, 0.026), (0.0125, 0.01, 0.0165), seg=7, rings=5) for s in (-1, 1)])
    return look, bits, H


def pet(B, name, kind, c, turn=0.0, k=1.0, host=None, m=None, arms=((-0.15, -0.09, 0.26), (0.15, -0.09, 0.26)), mc=0.0, at=None, n=Z, eyes='open', belly='pale', look_=0.0, nod=0.0, gap=GAP, base=0.0):
    """A critter() as a part standing at c, k times as big, with its screw on its head (or at). base: how high it stands above c on something
    you draw yourself. Returns the part and deco(material, fn), both around its feet at k = 1."""
    body, bits, H = critter(kind, arms, True, eyes, belly, look_, nod)
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    p, d = K.thing(B, name, m or KINDS[kind][0], c, (0.17 * k, 0.165 * k), base + 0.585 * k, lambda q: into(q, body, M), host, turn, mc,
                   at if at is not None else (0, 0, base + 0.585 * k), n, gap)

    def dk(m2, fn, paint_=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint_)
    bits(dk)
    dk.head = H
    return p, dk


def in_den(B, host, name, kind, c, z=0.2, turn=0.0, k=0.8, m=None, hx=0.2, h=0.52, look_=0.0, **kw):
    """A critter in a burrow: K.den() with its screw on its belly."""
    body, bits, H = critter(kind, turn=look_, **kw)
    S = Matrix.Scale(k, 4)
    p, g, d = K.den(B, host, name, m or KINDS[kind][0], c, hx, z, lambda q: into(q, body, S), turn, h, GAP)

    def dk(m2, fn, paint_=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, S)), paint_)
    bits(dk)
    return p, g, dk


def hold(d, m, a, b, r=0.012):
    """A stick between two points."""
    d(m, lambda q: q.cyl((V(*a) + V(*b)) / 2, r, (V(*b) - V(*a)).length, axis=V(*b) - V(*a), seg=7))


def words(B, host, m, s, o, n, h, depth=0.01, fat=0.003, spacing=1.05, tilt=0.0, curve=2):
    """Lettering on an upright face through o that looks along n. tilt turns it in its plane, in degrees."""
    fr = facing(o, n) @ Matrix.Rotation(math.radians(tilt), 4, 'Z')
    return decal(B.deco(host, m, K.letters(Shape(), s, fr, h, depth, fat, spacing, curve=curve)))


def sign(d, B, p, g, s, m='white', ink='black', o=(0, -0.2, 0.3), w=0.4, h=0.14, size=0.07, post=None):
    """A board with lettering on a part of thing() that stands in the frame g, looking to its -y. s may have several lines."""
    o = V(*o)
    d(m, lambda q: q.box(o + V(-w / 2, 0, -h / 2), o + V(w / 2, 0.018, h / 2), 0.004))
    if post:
        d(post, lambda q: q.cyl(V(o.x, o.y + 0.03, (o.z + h / 2) / 2), 0.014, o.z + h / 2, seg=7))
    ls = s.split('\n')
    for i, t in enumerate(ls):
        fr = g @ facing(o + V(0, -0.001, ((len(ls) - 1) / 2 - i) * size * 1.35), -Y)
        decal(B.deco(p, ink, K.letters(Shape(), t, fr, size, 0.007, 0.002, 1.05, curve=2)))
