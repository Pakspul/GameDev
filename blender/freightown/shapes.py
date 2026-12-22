"""What Freightown's models are built with: the materials, and Model, which collects shapes per material.

A plan is a list of (x, y) points, anticlockwise seen from above, so walls and windows know their outside. Every model
has two sets of pieces: the ones that make its shape, and (inside `with m.fine():`) the small ones. The game leaves the
small ones out when you look from far away, so put frames, sills, railings and flowers there.
"""
import contextlib
import math
import os
import random
import sys

import bpy  # first: bmesh comes with it
import bmesh
from mathutils import Vector, noise  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'blender', 'unscrew'))
import unscrew_kit as K  # noqa: E402

K.reset_scene()
random.seed(11)

COLORS = {
    'paint': '#ffffff', 'window': '#5f8fb0', 'lamp': '#fff0c0', 'fire': '#ff8a2a',
    'cream': '#f3e7d0', 'white': '#f7f5ef', 'sand': '#dcc7a0', 'brick': '#cf785b', 'brickDark': '#b0604c', 'stone': '#b9b6ae', 'slate': '#7688a0',
    'terracotta': '#cf6a45', 'wood': '#b58250', 'woodDark': '#7a5433', 'log': '#a4713f', 'logEnd': '#e4c08c',
    'concrete': '#c9c7c0', 'concreteDark': '#b3b1a9', 'asphalt': '#54585f', 'steel': '#a5afb8', 'steelDark': '#6d7882', 'dark': '#2c3036',
    'lawn': '#86c05a', 'hedge': '#4f9440', 'leaf': '#62ad45', 'leaf2': '#86c24a', 'pine': '#3b7f49', 'bark': '#7a5638', 'soil': '#8f6a42', 'crop': '#e3bf4a', 'cropGreen': '#8fb63f',
    'red': '#d34b3a', 'yellow': '#f5bd35', 'orange': '#ef8433', 'blue': '#3f7fc4', 'teal': '#2f9c95', 'green': '#4c9a55', 'pink': '#e891ab', 'purple': '#7f5fb8',
    'water': '#6cc4de', 'ore': '#a8543f', 'rock': '#918c86', 'oil': '#23262c', 'pathway': '#e2d3b0', 'glass': '#8cc3dc', 'solar': '#26406e',
    'spandrel': '#7fa3b8', 'navy': '#34506b', 'gold': '#d9a441', 'copper': '#7dbba6', 'ochre': '#dba04d', 'blush': '#e3a68f', 'sage': '#a3b88f', 'dune': '#e6d3a1', 'pale': '#d9d6cc',
}
M = {k: K.mat(k, c, rough=0.7) for k, c in COLORS.items()}
X_AT = [0.0]
ALL = []


# ---- Plans: outlines seen from above -------------------------------------------------------------------------
def rect(w, d, r=0.0, n=3, cx=0.0, cy=0.0):
    """A rectangle, its corners rounded with radius r in n steps."""
    if r <= 0:
        return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
    out = []
    for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (d / 2 - r) + r * math.sin(a)))
    return out[-1:] + out[:-1]


def box2(x0, y0, x1, y1, r=0.0, n=3):
    return rect(x1 - x0, y1 - y0, r, n, (x0 + x1) / 2, (y0 + y1) / 2)


def ring(r, n=16, cx=0.0, cy=0.0, ry=None, a0=0.0):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + ry * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def squircle(w, d, n=24, p=3.2):
    """Between a rectangle and an ellipse: the soft plan of a modern tower."""
    out = []
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        out.append((w / 2 * math.copysign(abs(c) ** (2 / p), c), d / 2 * math.copysign(abs(s) ** (2 / p), s)))
    return out


def turn(pts, a, k=1.0, dx=0.0, dy=0.0):
    c, s = math.cos(a) * k, math.sin(a) * k
    return [(x * c - y * s + dx, x * s + y * c + dy) for x, y in pts]


def grow(pts, d):
    """The outline moved outwards by d (inwards when negative)."""
    n, out = len(pts), []
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        u, v = (b - a), (c - b)
        if u.length < 1e-6 or v.length < 1e-6:
            out.append(pts[i])
            continue
        u.normalize(), v.normalize()
        p, q = Vector((u.y, -u.x)), Vector((v.y, -v.x))
        m = p + q
        m = m / max(0.35, m.dot(p)) if m.length > 1e-6 else p
        out.append((b.x + m.x * d, b.y + m.y * d))
    return out


class Raw:
    """Faces that keep the side they were given (Shape works its own out, which a single pane has no way to tell)."""

    def __init__(self):
        self.bm = bmesh.new()

    def face(self, pts, smooth=False):
        f = self.bm.faces.new([self.bm.verts.new(Vector(p)) for p in pts])
        f.smooth = smooth
        return self

    def finish(self, name, material):
        return K.mesh_obj(name, self.bm, material, smooth=False)


class Model:
    """Collects shapes per material; done() makes the meshes. m['brick'].box(...)"""

    def __init__(self, name, width=6):
        X_AT[0] += width / 2 + 3
        self.root = bpy.data.objects.new(name, None)
        K.link(self.root)
        self.root.location = (X_AT[0], 0, 0)
        X_AT[0] += width / 2 + 3
        self.name, self.s, self.small = name, {}, False
        ALL.append(self)

    @contextlib.contextmanager
    def fine(self):
        was, self.small = self.small, True
        yield self
        self.small = was

    def _get(self, mat, kind):
        key = (mat, kind, self.small)
        if key not in self.s:
            self.s[key] = kind()
        return self.s[key]

    def __getitem__(self, mat):
        return self._get(mat, K.Shape)

    def raw(self, mat):
        return self._get(mat, Raw)

    def done(self):
        for k, ((mat, kind, small), s) in enumerate(self.s.items()):
            if not len(s.bm.faces):
                continue
            o = s.finish(f'{self.name}_{mat}{k}' + ('_fine' if small else ''), M[mat])
            o.parent = self.root
            o.matrix_parent_inverse.identity()

    # ---- Walls and roofs over a plan
    def wall(self, mat, pts, z0, z1, top=None, cap=True, capmat=None, soft=0.75):
        """Walls up from a plan (to another plan of as many points), and a flat top. Short pieces of a curve are smooth."""
        top = top or pts
        r, n = self.raw(mat), len(pts)
        for i in range(n):
            a, b, c, d = pts[i], pts[(i + 1) % n], top[(i + 1) % n], top[i]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 1e-5 and math.hypot(c[0] - d[0], c[1] - d[1]) < 1e-5:
                continue
            q = [(*a, z0), (*b, z0), (*c, z1), (*d, z1)]
            if math.hypot(c[0] - d[0], c[1] - d[1]) < 1e-5:
                q = q[:3]
            elif L < 1e-5:
                q = [q[0], q[2], q[3]]
            r.face(q, n > 7 and L < soft)
        if cap:
            self.raw(capmat or mat).face([(*p, z1) for p in top])
        return self

    def loft(self, mat, rows, cap=True, capmat=None, soft=0.75):
        """Walls through several plans: [(plan, z), ...]; the curve up the building is smooth too."""
        bm, n = self.raw(mat).bm, len(rows[0][0])
        vs = [[bm.verts.new((*p, z)) for p in pts] for pts, z in rows]
        for lo, hi in zip(vs, vs[1:]):
            for i in range(n):
                f = bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
                f.smooth = (lo[i].co - lo[(i + 1) % n].co).length < soft
        if cap:
            self.raw(capmat or mat).face([(*p, rows[-1][1]) for p in rows[-1][0]])
        return self

    def band(self, mat, pts, z, h=0.12, out=0.06):
        """A ledge round a plan: a cornice, a floor line, a stripe."""
        o, r, n = grow(pts, out), self.raw(mat), len(pts)
        for i in range(n):
            j = (i + 1) % n
            sm = n > 7 and math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]) < 0.75
            r.face([(*o[i], z), (*o[j], z), (*o[j], z + h), (*o[i], z + h)], sm)
            r.face([(*o[i], z + h), (*o[j], z + h), (*pts[j], z + h), (*pts[i], z + h)])
            r.face([(*pts[i], z), (*pts[j], z), (*o[j], z), (*o[i], z)])
        return self

    def flat(self, pts, z, wall='white', roof='concreteDark', h=0.18, t=0.12, out=0.05):
        """A flat roof with a rim round it."""
        o, q, n = grow(pts, out), grow(pts, -t), len(pts)
        r = self.raw(wall)
        for i in range(n):
            j = (i + 1) % n
            sm = n > 7 and math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]) < 0.75
            r.face([(*o[i], z - 0.04), (*o[j], z - 0.04), (*o[j], z + h), (*o[i], z + h)], sm)
            r.face([(*o[i], z + h), (*o[j], z + h), (*q[j], z + h), (*q[i], z + h)])
            r.face([(*q[j], z + 0.03), (*q[i], z + 0.03), (*q[i], z + h), (*q[j], z + h)], sm)
        self.raw(roof).face([(*p, z + 0.03) for p in q])
        return self

    def hip(self, mat, x0, y0, x1, y1, z, h, over=0.18, top=0.0, eave='white'):
        """A hipped roof; with top (0..1) its upper part is cut off, as a mansard's is."""
        X0, Y0, X1, Y1 = x0 - over, y0 - over, x1 + over, y1 + over
        w, d = X1 - X0, Y1 - Y0
        self.wall(eave, box2(X0, Y0, X1, Y1), z - 0.07, z + 0.02, cap=False)
        self.raw(eave).face([(X0, Y1, z - 0.07), (X1, Y1, z - 0.07), (X1, Y0, z - 0.07), (X0, Y0, z - 0.07)])
        k = min(w, d) / 2 * (1 - top)
        if top > 0:
            self.wall(mat, box2(X0, Y0, X1, Y1), z, z + h, box2(X0 + k, Y0 + k, X1 - k, Y1 - k))
            return self
        a, b, c, e = (X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)
        r = self.raw(mat)
        if w >= d:
            p, q = (X0 + k, (Y0 + Y1) / 2, z + h), (X1 - k, (Y0 + Y1) / 2, z + h)
            r.face([a, b, q, p]).face([c, e, p, q]).face([b, c, q]).face([e, a, p])
        else:
            p, q = ((X0 + X1) / 2, Y0 + k, z + h), ((X0 + X1) / 2, Y1 - k, z + h)
            r.face([b, c, q, p]).face([e, a, p, q]).face([a, b, p]).face([c, e, q])
        return self

    def vault(self, mat, x0, y0, x1, y1, z, h, along='x', n=8, end=None, thick=0.0):
        """A barrel roof along x or y over a box; end fills the round ends."""
        r = self.raw(mat)
        arc = []
        for k in range(n + 1):
            a = math.pi * k / n
            arc.append((math.cos(a), math.sin(a) * h))
        if along == 'x':
            yc, R = (y0 + y1) / 2, (y1 - y0) / 2
            P = lambda x, k: (x, yc - arc[k][0] * R, z + arc[k][1])
            for k in range(n):
                r.face([P(x0, k), P(x1, k), P(x1, k + 1), P(x0, k + 1)], True)
            if end:
                self.raw(end).face([P(x1, k) for k in range(n + 1)]).face([P(x0, k) for k in range(n, -1, -1)])
        else:
            xc, R = (x0 + x1) / 2, (x1 - x0) / 2
            P = lambda y, k: (xc + arc[k][0] * R, y, z + arc[k][1])
            for k in range(n):
                r.face([P(y0, k), P(y1, k), P(y1, k + 1), P(y0, k + 1)], True)
            if end:
                self.raw(end).face([P(y0, k) for k in range(n + 1)]).face([P(y1, k) for k in range(n, -1, -1)])
        return self

    def gable(self, mat, x0, x1, y0, y1, z, h, over=0.12, thick=0.12, along='x', wall=None):
        """A pitched roof of two slabs over a box, its ridge along x or y; wall fills the ends."""
        for sgn in (-1, 1):
            if along == 'x':
                ym, half = (y0 + y1) / 2, (y1 - y0) / 2
                k = (half + over) / half
                a, b = Vector((x0 - over, ym + sgn * half * k, z - h * (k - 1))), Vector((x0 - over, ym, z + h))
                n = Vector((0, sgn * h, half)).normalized() * thick
                self[mat].prism([a, b, b + Vector((0, 0, thick * 1.15)), a + n], (x1 - x0 + 2 * over, 0, 0))
            else:
                xm, half = (x0 + x1) / 2, (x1 - x0) / 2
                k = (half + over) / half
                a, b = Vector((xm + sgn * half * k, y0 - over, z - h * (k - 1))), Vector((xm, y0 - over, z + h))
                n = Vector((sgn * h, 0, half)).normalized() * thick
                self[mat].prism([a, b, b + Vector((0, 0, thick * 1.15)), a + n], (0, y1 - y0 + 2 * over, 0))
        if wall:
            if along == 'x':
                self[wall].prism([(x0, y0, z), (x0, y1, z), (x0, (y0 + y1) / 2, z + h)], (x1 - x0, 0, 0))
            else:
                self[wall].prism([(x0, y0, z), (x1, y0, z), ((x0 + x1) / 2, y0, z + h)], (0, y1 - y0, 0))

    def sawtooth(self, x0, x1, y0, y1, z, h, n, roof, glass='window'):
        """A factory's roof of n teeth, their glass facing the front."""
        d = (y1 - y0) / n
        for k in range(n):
            y = y0 + k * d
            self[roof].prism([(x0, y + 0.05, z), (x0, y + d, z), (x0, y + d * 0.35, z + h * 0.92), (x0, y + 0.05, z + h)], (x1 - x0, 0, 0))
            self[glass].box((x0 + 0.12, y + 0.0, z + 0.12), (x1 - 0.12, y + 0.06, z + h - 0.1), bev=0)

    def dome(self, mat, x, y, z, r, h, seg=14, rings=5, tip=None):
        pts = [(r * math.cos(math.pi / 2 * k / rings), h * math.sin(math.pi / 2 * k / rings)) for k in range(rings)] + [(0.02, h)]
        self[mat].lathe(pts, (x, y, z), seg)
        if tip:
            self[tip].cyl((x, y, z + h + 0.16), 0.05, 0.36, r2=0.01, seg=6)

    # ---- Windows
    def quad(self, mat, a, b, z0, z1, off=0.03, a2=None, b2=None):
        """An upright pane from a to b (its outside on the right as you go), a little off the wall."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L * off, -dx / L * off
        a2, b2 = a2 or a, b2 or b
        self.raw(mat).face([(a[0] + nx, a[1] + ny, z0), (b[0] + nx, b[1] + ny, z0), (b2[0] + nx, b2[1] + ny, z1), (a2[0] + nx, a2[1] + ny, z1)])

    def glaze(self, pts, z0, z1, top=None, mat='window', u=0.05, off=0.03, least=0.0, skip=()):
        """Glass over the whole length of every side of a plan: ribbons, and curtain walls floor by floor."""
        top, n = top or pts, len(pts)
        for i in range(n):
            if i in skip:
                continue
            a, b, c, d = pts[i], pts[(i + 1) % n], top[(i + 1) % n], top[i]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L <= max(least, 0.02):
                continue
            k = u if L < 0.9 else u * 0.9 / L
            f = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            self.quad(mat, f(a, b, k), f(a, b, 1 - k), z0, z1, off, f(d, c, k), f(d, c, 1 - k))

    def split(self, pts, w):
        """The same plan with its long sides cut in pieces of about w, so glass gets panes."""
        out, n = [], len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            k = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / w))
            out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
        return out

    def rows(self, pts, zs, w=0.4, h=0.5, gap=0.3, frame='white', sill='white', arch=False, sides=None, mat='window', curve=True):
        """Separate windows on every long side of a plan, evenly spaced; one on each piece of a curve."""
        n = len(pts)
        for i in range(n):
            if sides is not None and i not in sides:
                continue
            a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
            d = b - a
            L = d.length
            if L < 0.02:
                continue
            d /= L
            k = int((L - gap * 0.6) / (w + gap))
            ww = w
            if k < 1:
                if not curve or L < 0.12:
                    continue
                k, ww = 1, L * 0.8
            for j in range(k):
                c = a + d * (L * (j + 0.5) / k)
                p, q = c - d * ww / 2, c + d * ww / 2
                for z in zs:
                    self.window(p, q, z, h, frame, sill, arch, mat)

    def window(self, p, q, z, h, frame='white', sill='white', arch=False, mat='window'):
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        if arch:
            nrm, r = Vector((d.y, -d.x)), (q - p).length / 2
            c = (p + q) / 2
            arc = [(c + d * math.cos(math.pi * k / 6) * r, z + h - r + math.sin(math.pi * k / 6) * r) for k in range(7)]
            f = lambda o, e: [(*(p + nrm * o - d * e), z - e), (*(q + nrm * o + d * e), z - e)] + [(*(c + (v - c) * (1 + e / r) + nrm * o), (zz - (z + h - r)) * (1 + e / r) + z + h - r) for v, zz in arc]
            self.raw(mat).face(f(0.035, 0))
            if frame:
                with self.fine():
                    self.raw(frame).face(f(0.02, 0.055))
        else:
            self.quad(mat, p, q, z, z + h, 0.035)
            if frame:
                with self.fine():
                    self.quad(frame, p - d * 0.05, q + d * 0.05, z - 0.05, z + h + 0.05, 0.02)
        if sill:
            with self.fine():
                self.ledge(sill, p - d * 0.06, q + d * 0.06, z - 0.09, 0.05, 0.09)

    def ledge(self, mat, p, q, z, h, out):
        """A small slab sticking out of a wall, from p to q."""
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        n = Vector((d.y, -d.x)) * out
        a, b = p + n, q + n
        r = self.raw(mat)
        r.face([(*a, z), (*b, z), (*b, z + h), (*a, z + h)]).face([(*a, z + h), (*b, z + h), (*q, z + h), (*p, z + h)])
        r.face([(*p, z), (*a, z), (*a, z + h), (*p, z + h)]).face([(*b, z), (*q, z), (*q, z + h), (*b, z + h)]).face([(*p, z), (*q, z), (*b, z), (*a, z)])

    def balcony(self, p, q, z, out=0.35, rail='glass', slab='white', plants=None):
        """A balcony from p to q on a wall: a slab, a railing on its three open sides, and maybe plants."""
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        n = Vector((d.y, -d.x))
        self.ledge(slab, p, q, z, 0.06, out)
        with self.fine():
            a, b = p + n * out, q + n * out
            for u, v in ((p, a), (a, b), (b, q)):
                self.quad(rail, u, v, z + 0.06, z + 0.3, 0.0)
                self.quad(rail, v, u, z + 0.06, z + 0.3, 0.02)
        if plants:
            c = (p + q) / 2 + n * out * 0.62
            self[plants].blob((c.x, c.y, z + 0.2), ((q - p).length * 0.3, out * 0.34, 0.2), seg=6, rings=4)

    def windows(self, face, at, us, zs, w, h, mat='window', depth=0.03, frame='white'):
        """Panes on a straight wall: face 'f' front, 'b' back, 'l' left, 'r' right, at that wall's coordinate."""
        for u in us:
            for z in zs:
                self.pane(face, at, u, z, w, h, mat, depth, frame)

    def pane(self, face, at, u, z, w, h, mat='window', depth=0.03, frame='white'):
        p, q = {'f': ((u - w / 2, at), (u + w / 2, at)), 'b': ((u + w / 2, at), (u - w / 2, at)), 'l': ((at, u + w / 2), (at, u - w / 2)), 'r': ((at, u - w / 2), (at, u + w / 2))}[face]
        self.window(p, q, z, h, frame if mat == 'window' else None, None, False, mat)

    # ---- Pieces many buildings use
    def door(self, x, y, w=0.34, h=0.78, mat='woodDark', step='stone', arch=False, z=0.06):
        if arch:
            self.window((x - w / 2, y), (x + w / 2, y), z, h, 'white', None, True, mat)
        else:
            self.quad(mat, (x - w / 2, y), (x + w / 2, y), z, z + h, 0.04)
            with self.fine():
                self.quad('white', (x - w / 2 - 0.05, y), (x + w / 2 + 0.05, y), z, z + h + 0.06, 0.02)
        if step:
            self[step].box((x - w / 2 - 0.1, y - 0.24, 0), (x + w / 2 + 0.1, y, 0.1), bev=0)

    def awning(self, x0, x1, y, z, n, a='red', b='white', d=0.45, drop=0.2):
        """A striped awning, bent down at its front."""
        w = (x1 - x0) / n
        for k in range(n):
            r, u, v = self.raw(a if k % 2 == 0 else b), x0 + k * w, x0 + (k + 1) * w
            r.face([(u, y - d, z - drop), (v, y - d, z - drop), (v, y, z), (u, y, z)]).face([(u, y - d, z - drop - 0.1), (v, y - d, z - drop - 0.1), (v, y - d, z - drop), (u, y - d, z - drop)]).face([(u, y, z - 0.02), (v, y, z - 0.02), (v, y - d, z - drop - 0.02), (u, y - d, z - drop - 0.02)])

    def tree(self, x, y, h=1.5, mat='leaf', r=0.42, z=0.0):
        self['bark'].cyl((x, y, z + h * 0.2), 0.06, h * 0.4, seg=5)
        off = Vector((x * 3, y * 3, h))
        self[mat].blob((x, y, z + h * 0.62), (r, r, h * 0.4), seg=7, rings=5, shape=lambda p: p * (1 + 0.22 * noise.noise(p * 2 + off)))

    def bush(self, x, y, r=0.2, mat='hedge', z=0.0):
        self[mat].blob((x, y, z + r * 0.55), (r, r, r * 0.8), seg=6, rings=4)

    def flowers(self, spots, z=0.06):
        with self.fine():
            for k, (x, y) in enumerate(spots):
                self[('pink', 'yellow', 'red', 'white')[k % 4]].blob((x, y, z + 0.08), (0.1, 0.1, 0.09), seg=5, rings=3)

    def pots(self, x0, x1, y, z, n=3):
        """Flower boxes under a window or along a roof's edge."""
        with self.fine():
            self['woodDark'].box((x0, y - 0.09, z), (x1, y + 0.02, z + 0.1), bev=0)
            for k in range(n):
                self[('red', 'pink', 'yellow')[k % 3]].blob((x0 + (x1 - x0) * (k + 0.5) / n, y - 0.04, z + 0.14), ((x1 - x0) / n * 0.5, 0.09, 0.08), seg=5, rings=3)

    def chimney(self, x, y, h, r=0.22, mat='concrete', band='red'):
        self[mat].lathe([(r * 1.12, 0), (r, h * 0.12), (r * 0.76, h * 0.94), (r * 0.86, h * 0.95), (r * 0.86, h)], (x, y, 0), 12)
        if band:
            self[band].cyl((x, y, h * 0.86), r * 0.85, h * 0.08, seg=12)
            self[band].cyl((x, y, h * 0.7), r * 0.89, h * 0.08, seg=12)
        self['dark'].cyl((x, y, h + 0.005), r * 0.6, 0.02, seg=10)

    def stack(self, x, y, z, h=0.5, w=0.24, mat='brick'):
        """A house's chimney."""
        self[mat].box((x - w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z + h), bev=0)
        with self.fine():
            self['terracotta'].cyl((x, y, z + h + 0.06), w * 0.26, 0.14, seg=6)

    def plant(self, x, y, z, kind=0):
        """What stands on a flat roof: cooling, a tank, a hatch."""
        if kind == 0:
            self['steel'].box((x - 0.3, y - 0.22, z), (x + 0.3, y + 0.22, z + 0.3), bev=0.03)
            with self.fine():
                self['dark'].cyl((x, y, z + 0.31), 0.15, 0.03, seg=8)
        elif kind == 1:
            self['wood'].cyl((x, y, z + 0.5), 0.3, 0.5, seg=10)
            self['slate'].cyl((x, y, z + 0.84), 0.34, 0.2, r2=0.02, seg=10)
            self['steelDark'].box((x - 0.2, y - 0.2, z), (x + 0.2, y + 0.2, z + 0.25), bev=0)
        else:
            self['white'].box((x - 0.25, y - 0.3, z), (x + 0.25, y + 0.3, z + 0.45), bev=0.03)

    def crates(self, x, y, n=3, mat='wood', size=0.34):
        with self.fine():
            for k in range(n):
                a, b = (k % 2) * size * 1.12, (k // 2) * size * 1.08
                self[mat].box((x + a, y, b), (x + a + size, y + size, b + size), bev=0.02)

    def container(self, x, y, z, mat, along='x', l=1.5):
        w, h = 0.6, 0.6
        a, b = (l, w) if along == 'x' else (w, l)
        self[mat].box((x - a / 2, y - b / 2, z), (x + a / 2, y + b / 2, z + h), bev=0.03)

    def logs(self, x, y, l=1.6, along='x', rows=3, r=0.13):
        for j in range(rows):
            for i in range(rows - j):
                a, z = (i - (rows - j - 1) / 2) * r * 2.02, r + j * r * 1.76
                c = (x, y + a, z) if along == 'x' else (x + a, y, z)
                ax = (1, 0, 0) if along == 'x' else (0, 1, 0)
                self['log'].cyl(c, r, l, axis=ax, seg=8)
                with self.fine():
                    self['logEnd'].cyl(c, r * 0.8, l + 0.02, axis=ax, seg=8)

    def base(self, w, mat='concrete', h=0.06, d=None):
        """The ground of a lot, with soft corners."""
        self.wall(mat, rect(w, d or w, 0.22, 2), -0.05, h)

    def path(self, x0, y0, x1, y1, z=0.085, mat='pathway'):
        self.raw(mat).face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])


def pine(m, x, y, h, mat='pine'):
    m['bark'].cyl((x, y, h * 0.1), 0.09, h * 0.22, seg=5)
    for k in range(3):
        z = h * (0.2 + 0.25 * k)
        m[mat].cyl((x, y, z + h * 0.17), 0.62 * (1 - 0.27 * k) * h / 2.8, h * 0.36, r2=0.03, seg=7, smooth=False)
