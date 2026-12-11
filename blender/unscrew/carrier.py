"""The alien carrier for Unscrew's realism mode: a big, curved warship of an alien fleet, an original design. A long
hull with a bulbous head, a pinched neck and a rounded stern, swept crescent wings with a cannon at each tip, a
dorsal crest, glowing seams and a crystal reactor. It's bigger than the corvette (about 14 x 11 units) so there's
room for more detail inside. It floats: there's no ground, and screws sit on every side, the bottom too.

Inside, from the bow: the bridge in the head (a commander's seat on a dais, two consoles, a holo projector), then
the fore section with barracks above (sleeping pods, an energy basin) and the armoury below (weapon racks, power
cells, a shield pylon). In the middle the hangar decks: blade fighters on launch cradles and attack skimmers on
racks upstairs, two twin-hull dropships downstairs over the gravity lift. At the back the reactor hall with its
crystal core and walkways, and the engine with three thrusters.

Builds the scene from scratch, saves blender/unscrew/carrier.blend and exports games/unscrew/real/carrier.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/carrier.py   (docs/UNSCREW-BLENDER.md)
In Blender: open the Scripting tab, open this file and press Run.

Once you shape carrier.blend by hand, the .blend is the source: export it with blender/unscrew/export.py instead
of running this again. Rules for parts, screws and proxies: unscrew_kit.py.

How it's built: the hull is a superellipse in cross-section whose size changes along the ship (PROF). It's split
into sections along the ship and each section into six curved armour panels (top, upper and lower sides, bottom).
Inside, a rib ring sits under the back of every section: the panels hide the ribs' screws. The wings, the crest,
the turrets, the keel lance and the thrusters sit on the panels and hide some of theirs. The decks follow the
curve of the hull; furniture and craft stand on them and hide the decks' screws, and the deck or panel above
blocks their own screws, so each deck empties from the top down.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
UP, DOWN = Vector((0, 0, 1)), Vector((0, 0, -1))
PX, NX, NY, PY = Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 1, 0))
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level).
M = {k: K.mat(k, *v) for k, v in {
    # painted armour: rough enough that the hull doesn't read as glossy plastic, a little metal for the worn edges
    'hull': ('#5d4290', 0.5, 0.3), 'hull_light': ('#7d62b3', 0.48, 0.3), 'hull_dark': ('#36265a', 0.55, 0.3),
    'trim': ('#b7a5e3', 0.3, 0.75), 'frame': ('#3a2f52', 0.55, 0.45), 'deck': ('#4b3f66', 0.7, 0.25),
    'deck_dark': ('#2e2742', 0.7, 0.25), 'metal': ('#9d94b8', 0.3, 0.8),
    'glow': ('#c47bff', 0.4, 0.0, 3.5), 'light': ('#6cf2ff', 0.35, 0.0, 2.8), 'reactor': ('#e6b3ff', 0.25, 0.0, 6.0),
    'holo': ('#58e4ff', 0.3, 0.0, 2.4), 'cell': ('#9dff6a', 0.4, 0.0, 3.0), 'plasma': ('#7dffcf', 0.3, 0.0, 4.0),
    'seat': ('#2a1f3e', 0.75, 0.2), 'cushion': ('#7a3f8f', 0.85), 'crate': ('#4f5f7a', 0.55, 0.4),
    'fighter': ('#6c50a6', 0.42, 0.35), 'fighter_b': ('#a58ddb', 0.42, 0.4),
    'skimmer': ('#4f6aa8', 0.42, 0.35), 'skimmer_b': ('#93b3e8', 0.42, 0.4),
    'dropship': ('#57418a', 0.45, 0.35), 'dropship_b': ('#8f78c7', 0.45, 0.4),
    'canopy': ('#1d1530', 0.1, 0.5),
}.items()}

# ===================================================================== the plan =====================================================================
# Blender axes: x across, -y the bow, z up; the camera starts at the bow. The hull's cross-section at y is a
# superellipse around (0, ZC): half-width W, height Ht above ZC and Hb below it, rounder on top (ET) than underneath
# (EB, a flatter belly). PROF gives W, Ht, Hb along the ship; between the points it's a smooth curve.
ZC, ET, EB = 2.5, 0.8, 0.55
PROF = [(-6.6, 0.42, 0.36, 0.3),
        (-6.0, 1.08, 0.86, 0.72),
        (-5.3, 1.46, 1.08, 0.9),
        (-4.6, 1.56, 1.12, 0.92),
        (-3.95, 1.44, 1.02, 0.86),   # the neck
        (-3.2, 1.72, 1.2, 1.0),
        (-1.8, 2.16, 1.45, 1.2),
        (0.3, 2.42, 1.6, 1.3),
        (2.4, 2.38, 1.56, 1.27),
        (4.0, 2.1, 1.4, 1.13),
        (5.4, 1.74, 1.18, 0.95),
        (6.4, 1.46, 1.0, 0.8),
        (7.1, 1.24, 0.84, 0.68)]
T = 0.18                          # armour thickness
BEV = 0.035                       # the rounded rim of every armour panel: with the gap between them, a groove
# Sections along the ship: each has its own panels; a rib ring sits 0.3 in front of the back of each section,
# so the panels cover the rib's screws whole.
SECTIONS = [('head', -6.02, -3.62), ('fore', -3.62, -1.32), ('mid', -1.32, 1.18), ('aft', 1.18, 3.58),
            ('stern', 3.58, 5.58), ('engine', 5.58, 7.0)]
RIB = {'head': -3.95, 'fore': -1.62, 'mid': 0.88, 'aft': 3.28, 'stern': 5.28}
P6 = [('top', 62, 118), ('upper_right', 18, 62), ('upper_left', 118, 162), ('lower_right', -42, 18),
      ('lower_left', 162, 222), ('bottom', 222, 318)]
P4 = [('top', 45, 135), ('right', -45, 45), ('left', 135, 225), ('bottom', 225, 315)]
YEND = 7.0                        # the back of the hull, closed by the engine plate
WZ = 2.36                         # height of the wing roots
WING_Y = (-0.95, 3.25)            # the wing root, front to back

NAMES = {}


def uname(base):
    NAMES[base] = NAMES.get(base, 0) + 1
    return base if NAMES[base] == 1 else f'{base}{NAMES[base]}'


def part(name, mat, shape, min_cx=0.0):
    o = shape.finish(uname(name), M[mat])
    return K.part(o, min_cx=min_cx)


def deco(host, mat, shape, min_cx=0.0):
    o = shape.finish(uname(f'{host.name}-{mat}'), M[mat])
    return K.decor(o, host, min_cx)


def scr(obj, p, n=UP, force=False, min_cx=0.0):
    e = K.screw(obj, Vector(p), Vector(n).normalized(), force)
    if min_cx:
        e['minCx'] = round(min_cx, 2)
    return e


def scr_on(obj, near, n, force=False, min_cx=0.0):
    """A screw where a ray along -n from just outside near meets obj (for round shapes)."""
    e = K.screw_on(obj, Vector(near), Vector(n), force)
    if e is None:
        print('! no surface for a screw on', obj.name, 'near', tuple(round(c, 2) for c in near))
    elif min_cx:
        e['minCx'] = round(min_cx, 2)
    return e


def anchor(host, p, n=UP, min_cx=0.0):
    return scr(host, p, n, True, min_cx)


def lerp(a, b, t):
    return a + (b - a) * t


# ----- the hull's shape -----
def _tangents(ys, vs):
    """Fritsch-Carlson: tangents for a monotone cubic, flat at every bump and dip (so the ribs sit where it's level)."""
    n = len(ys)
    d = [(vs[i + 1] - vs[i]) / (ys[i + 1] - ys[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        s = a * a + b * b
        if s > 9:
            k = 3 / math.sqrt(s)
            m[i], m[i + 1] = k * a * d[i], k * b * d[i]
    return m


_PY = [p[0] for p in PROF]
_PV = [[p[k] for p in PROF] for k in (1, 2, 3)]
_PM = [_tangents(_PY, vs) for vs in _PV]


def prof(y):
    """W, Ht, Hb of the hull at y."""
    y = min(max(y, _PY[0]), _PY[-1])
    i = max(0, min(len(_PY) - 2, max(k for k in range(len(_PY)) if _PY[k] <= y)))
    h = _PY[i + 1] - _PY[i]
    s = (y - _PY[i]) / h
    h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    return tuple(h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1] for vs, m in zip(_PV, _PM))


def cpt(y, t, off=0.0, py=None):
    """The hull's surface at y and angle t (radians; 0 is +x, pi/2 the top), shrunk by off (outwards when negative).
    py: take the cross-section at that y instead (a rib is a straight ring)."""
    W, Ht, Hb = prof(y if py is None else py)
    c, s = math.cos(t), math.sin(t)
    e, H = (ET, Ht) if s >= 0 else (EB, Hb)
    return V((W - off) * math.copysign(abs(c) ** e, c), y, ZC + (H - off) * math.copysign(abs(s) ** e, s))


def cnorm(y, t, off=0.0):
    """The outward normal of the hull's surface (it leans with the hull's taper along y)."""
    d = 1e-3
    a = cpt(y + d, t, off) - cpt(y - d, t, off)
    b = cpt(y, t + d, off) - cpt(y, t - d, off)
    n = a.cross(b).normalized()
    p = cpt(y, t, off)
    return n if n.dot(V(p.x, 0, p.z - ZC)) > 0 else -n


def hw(y, z, off=T):
    """Half-width of the hull's inside (shrunk by off) at height z."""
    W, Ht, Hb = prof(y)
    dz = z - ZC
    e, H = (ET, Ht - off) if dz >= 0 else (EB, Hb - off)
    q = abs(dz) / H
    return 0.0 if q >= 1 else (W - off) * (1 - q ** (2 / e)) ** (e / 2)


def ztop(y, x, off=0.0):
    """Height of the hull's top surface at x (|x| within the half-width)."""
    W, Ht, _ = prof(y)
    q = min(1.0, abs(x) / (W - off))
    return ZC + (Ht - off) * (1 - q ** (2 / ET)) ** (ET / 2)


def zbot(y, x, off=0.0):
    W, _, Hb = prof(y)
    q = min(1.0, abs(x) / (W - off))
    return ZC - (Hb - off) * (1 - q ** (2 / EB)) ** (EB / 2)


# ----- curved meshes -----
def grid_mesh(name, mat, outer, inner, smooth=True):
    """A closed slab between two grids of points (outer[i][j], inner[i][j]): its two faces smooth, its four walls flat."""
    return K.mesh_obj(name, K.slab_into(bmesh.new(), outer, inner, smooth), M[mat], smooth=False)


def steps(a, b, n):
    return [lerp(a, b, k / n) for k in range(n + 1)]


def grid(fa, fb, a0, a1, b0, b1, na, nb):
    A, B = steps(a0, a1, na), steps(b0, b1, nb)
    return [[fa(a, b) for b in B] for a in A], [[fb(a, b) for b in B] for a in A]


def hull_slab(name, mat, y0, y1, t0, t1, off_out=0.0, off_in=T, min_cx=0.0, dy=0.2, dt=4.0):
    """A curved piece of hull between angles t0 and t1 (degrees), from y0 to y1, between two offsets."""
    ny = max(2, math.ceil((y1 - y0) / dy))
    nt = max(2, math.ceil((t1 - t0) / dt))
    o, i = grid(lambda y, t: cpt(y, t * D2R, off_out), lambda y, t: cpt(y, t * D2R, off_in), y0, y1, t0, t1, ny, nt)
    return K.part(K.bevel(grid_mesh(uname(name), mat, o, i), BEV), min_cx=min_cx)


def hull_deco(host, mat, y0, y1, t0, t1, lift=0.012, thick=0.012, min_cx=0.0, dy=0.25, dt=4.0):
    """A thin strip lying on the hull (a glowing seam, a trim band)."""
    ny = max(1, math.ceil((y1 - y0) / dy))
    nt = max(1, math.ceil((t1 - t0) / dt))
    o, i = grid(lambda y, t: cpt(y, t * D2R, -lift - thick), lambda y, t: cpt(y, t * D2R, -lift + 0.004), y0, y1, t0, t1, ny, nt)
    ob = grid_mesh(uname(f'{host.name}-{mat}'), mat, o, i)
    return K.decor(ob, host, min_cx)


def hull_saddle(name, mat, y0, y1, t0, t1, h, min_cx=0.0):
    """A footing that follows the hull: from 0.012 under its surface to h above it (turret bases, the crest's foot)."""
    return hull_slab(name, mat, y0, y1, t0, t1, off_out=-h, off_in=0.012, min_cx=min_cx, dy=0.1, dt=1.5)


def hull_platform(name, mat, y0, y1, t0, t1, z, min_cx=0.0):
    """A footing on the hull's top with a level top at z (a turret on a sloping hull stands straight)."""
    def top(y, t):
        p = cpt(y, t * D2R)
        return V(p.x, p.y, z)
    o, i = grid(top, lambda y, t: cpt(y, t * D2R, 0.012), y0, y1, t0, t1, max(2, math.ceil((y1 - y0) / 0.1)), max(2, math.ceil((t1 - t0) / 1.5)))
    return K.part(K.bevel(grid_mesh(uname(name), mat, o, i), BEV), min_cx=min_cx)


def t_of_x(y, x, top=True):
    """The angle (degrees) at which the hull's top (or bottom) is at x."""
    W, _, _ = prof(y)
    e = ET if top else EB
    c = (abs(x) / W) ** (1 / e)
    a = math.degrees(math.acos(min(1.0, c)))
    if top:
        return a if x >= 0 else 180 - a
    return 360 - a if x >= 0 else 180 + a


def hull_screw(p, y, t, off=0.0, force=False, min_cx=0.0):
    """A screw on the hull's surface (shrunk by off) at y and angle t (degrees)."""
    return scr(p, cpt(y, t * D2R, off), cnorm(y, t * D2R, off), force, min_cx)


def ring_mesh(name, mat, y0, y1, py, off_out, off_in, n=72, t0=0.0, t1=360.0):
    """A rib: the hull's cross-section at py as a band between two offsets, from y0 to y1 (a full ring by default)."""
    full = (t1 - t0) >= 359.9
    ts = [lerp(t0, t1, k / n) * D2R for k in range(n if full else n + 1)]
    bm = bmesh.new()
    L = {}
    for key, y, off in (('o0', y0, off_out), ('o1', y1, off_out), ('i0', y0, off_in), ('i1', y1, off_in)):
        L[key] = [bm.verts.new(cpt(y, t, off, py=py)) for t in ts]
    m = len(ts)
    rng = range(m) if full else range(m - 1)
    for k in rng:
        k2 = (k + 1) % m
        bm.faces.new((L['o0'][k], L['o0'][k2], L['o1'][k2], L['o1'][k])).smooth = True
        bm.faces.new((L['i0'][k], L['i1'][k], L['i1'][k2], L['i0'][k2])).smooth = True
        bm.faces.new((L['o0'][k], L['i0'][k], L['i0'][k2], L['o0'][k2]))
        bm.faces.new((L['o1'][k], L['o1'][k2], L['i1'][k2], L['i1'][k]))
    if not full:
        for k in (0, m - 1):
            bm.faces.new((L['o0'][k], L['o1'][k], L['i1'][k], L['i0'][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(uname(name), bm, M[mat], smooth=False)


def ring_y(sh, c, r_in, r_out, length, seg=24):
    """A short tube along y (a ring wing, a thruster collar) added to a Shape: closed, with a hole through it."""
    bm = sh.bm
    c = Vector(c)
    L = {}
    for key, dy, r in (('o0', -length / 2, r_out), ('o1', length / 2, r_out), ('i0', -length / 2, r_in), ('i1', length / 2, r_in)):
        L[key] = [bm.verts.new(c + V(r * math.cos(2 * math.pi * k / seg), dy, r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
    for k in range(seg):
        k2 = (k + 1) % seg
        bm.faces.new((L['o0'][k], L['o0'][k2], L['o1'][k2], L['o1'][k])).smooth = True
        bm.faces.new((L['i0'][k], L['i1'][k], L['i1'][k2], L['i0'][k2])).smooth = True
        bm.faces.new((L['o0'][k], L['i0'][k], L['i0'][k2], L['o0'][k2]))
        bm.faces.new((L['o1'][k], L['o1'][k2], L['i1'][k2], L['i1'][k]))
    return sh


def lathe_y(sh, profile, c, seg=20):
    """A shape turned around a line along y: profile [(r, dy), ...] from back to front, closed at both ends."""
    bm = sh.bm
    c = Vector(c)
    rings = [[bm.verts.new(c + V(r * math.cos(2 * math.pi * k / seg), dy, r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
             for r, dy in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])).smooth = True
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return sh


# ===================================================================== the hull =====================================================================
PANELS = {}
SKIP = []   # (section, panel, test(y, t)): no open screws there (something stands in front of the panel)


def skip(sec, pn, y0, y1, t0, t1):
    SKIP.append((sec, pn, y0, y1, t0, t1))


def skipped(sec, pn, y, t):
    return any(s == sec and p == pn and a <= y <= b and c <= t <= d for s, p, a, b, c, d in SKIP)


def hull():
    """The armour panels of every section, with glowing seams and blisters as decoration."""
    for sec, y0, y1 in SECTIONS:
        y0, y1 = y0 + 0.008, y1 - 0.008
        pdefs = P4 if sec == 'engine' else P6
        for pn, t0, t1 in pdefs:
            g = 0.5
            mat = 'hull_light' if pn == 'top' and sec != 'engine' else 'hull_dark' if pn == 'bottom' else 'hull'
            p = hull_slab(f'{sec}_{pn}', mat, y0, y1, t0 + g, t1 - g)
            PANELS[sec, pn] = p
    # blisters: armour bulges on the upper sides
    for sec in ('fore', 'mid', 'aft', 'stern'):
        _, y0, y1 = next(s for s in SECTIONS if s[0] == sec)
        for pn, tm in (('upper_right', 40), ('upper_left', 140)):
            p = PANELS[sec, pn]
            ym = (y0 + y1) / 2
            c = cpt(ym, tm * D2R, -0.01)
            n = cnorm(ym, tm * D2R)
            b = Shape().blob(c - n * 0.03, (0.26, 0.5 * (y1 - y0) / 2.3, 0.26), seg=16, rings=8)
            # flatten it along its normal
            for v in b.bm.verts:
                d = v.co - c
                v.co = c + d - n * (d.dot(n) * 0.82)
            deco(p, 'hull_light', b)
    # the head's eyes: two long glowing viewports on its upper sides
    for pn, ta, tb in (('upper_right', 24, 46), ('upper_left', 134, 156)):
        hull_deco(PANELS['head', pn], 'light', -5.7, -4.35, ta, tb, thick=0.016)
        hull_deco(PANELS['head', pn], 'trim', -5.78, -4.27, ta - 3, ta - 1.2, thick=0.03)
        hull_deco(PANELS['head', pn], 'trim', -5.78, -4.27, tb + 1.2, tb + 3, thick=0.03)
    # windows: rows of slits along the fore and stern sections
    for sec in ('fore', 'stern'):
        _, y0, y1 = next(s for s in SECTIONS if s[0] == sec)
        for pn, tc in (('lower_right', 6), ('lower_left', 174)):
            yy = y0 + 0.35
            while yy < y1 - 0.4:
                hull_deco(PANELS[sec, pn], 'light', yy, yy + 0.16, tc - 2.2, tc + 2.2, thick=0.014)
                yy += 0.34


def hull_screws():
    """Open screws on every panel, where nothing stands in front of them."""
    for sec, y0, y1 in SECTIONS:
        pdefs = P4 if sec == 'engine' else P6
        L = y1 - y0
        ys = [y0 + 0.35, y1 - 0.35] if L < 2.1 else [y0 + 0.35, (y0 + y1) / 2, y1 - 0.35]
        for pn, t0, t1 in pdefs:
            p = PANELS[sec, pn]
            if pn in ('top', 'bottom') and sec != 'engine':
                fr = [0.27, 0.73] if pn == 'top' else [0.22, 0.5, 0.78]
            elif sec == 'engine':
                fr = [0.5]
            else:
                fr = [0.45] if pn.startswith('upper') else [0.3, 0.72]
            for k, y in enumerate(ys):
                for j, f in enumerate(fr):
                    t = lerp(t0, t1, f)
                    if sec == 'head' and y < -5.45:   # under the nose cap
                        continue
                    if skipped(sec, pn, y, t):
                        continue
                    # the middle row only on harder levels, so easy levels have fewer
                    mc = 0.9 if (len(ys) == 3 and k == 1 and len(fr) > 1 and j != len(fr) // 2) else 0.0
                    hull_screw(p, y, t, min_cx=mc)


def ribs():
    """A rib ring under the back of each section, hidden by its panels."""
    for sec, (y0, y1), in ((s[0], (s[1], s[2])) for s in SECTIONS if s[0] in RIB):
        yr = RIB[sec]
        r = ring_mesh(f'rib_{sec}', 'frame', yr - 0.06, yr + 0.06, yr, T - 0.012, T + 0.24)
        K.part(r)
        # studs along the ring
        g = Shape()
        for k in range(12):
            t = (k * 30 + 15) * D2R
            c = cpt(yr, t, T + 0.12, py=yr)
            g.box(c + V(-0.045, -0.07, -0.045), c + V(0.045, 0.07, 0.045), 0.012)
        deco(r, 'glow', g)
        for pn, t0, t1 in P6:
            tm = (t0 + t1) / 2
            if sec == 'head' and pn not in ('top', 'bottom'):   # the neck tapers too fast for the sides
                continue
            if pn == 'bottom':
                for t in (245, 295):
                    scr(r, cpt(yr, t * D2R, T - 0.012), cnorm(yr, t * D2R, T), True)
            else:
                scr(r, cpt(yr, tm * D2R, T - 0.012), cnorm(yr, tm * D2R, T), True)


def nose():
    """The nose cap: a thick cup over the front of the head, with a glowing lens in its tip."""
    y0, y1 = -6.6, -5.62
    o, i = grid(lambda y, t: cpt(y, t * D2R, -0.18), lambda y, t: cpt(y, t * D2R, 0.012), y0, y1, 0, 360, 8, 48)
    # close the ring: the last column is the first
    for rows in (o, i):
        for row in rows:
            row[-1] = row[0].copy()
    bm = bmesh.new()
    O = [[bm.verts.new(p) for p in row[:-1]] for row in o]
    I = [[bm.verts.new(p) for p in row[:-1]] for row in i]
    na, nb = len(O), len(O[0])
    for a in range(na - 1):
        for b in range(nb):
            b2 = (b + 1) % nb
            bm.faces.new((O[a][b], O[a + 1][b], O[a + 1][b2], O[a][b2])).smooth = True
            bm.faces.new((I[a][b], I[a][b2], I[a + 1][b2], I[a + 1][b])).smooth = True
    for b in range(nb):
        b2 = (b + 1) % nb
        bm.faces.new((O[0][b], O[0][b2], I[0][b2], I[0][b]))
        bm.faces.new((O[-1][b], I[-1][b], I[-1][b2], O[-1][b2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cap = K.part(K.bevel(K.mesh_obj(uname('nose_cap'), bm, M['hull_light'], smooth=False), BEV))
    deco(cap, 'light', Shape().blob(V(0, -6.6, ZC + 0.02), (0.36, 0.1, 0.3), seg=18, rings=8))
    deco(cap, 'trim', Shape().blob(V(0, -6.56, ZC + 0.02), (0.47, 0.06, 0.4), seg=18, rings=8))
    for t in (65, 115, 166, 14, 218, 270, 321):   # between the hidden screws under it
        hull_screw(cap, -6.22, t, -0.18)
    # under the cap: anchors on the head's panels
    for pn, t0, t1 in P6:
        tm = (t0 + t1) / 2
        for t in ((252, 288) if pn == 'bottom' else (tm,)):
            hull_screw(PANELS['head', pn], -5.84, t, 0.0, True)
    return cap


# ===================================================================== the engine =====================================================================
def engine():
    """The engine core inside the last section, and the back plate with three thrusters."""
    zc = ZC + 0.02
    sh = Shape().cyl(V(0, (5.42 + YEND) / 2, zc), 0.6, YEND - 5.42, axis=(0, 1, 0), seg=28)
    core = part('engine_core', 'frame', sh)
    rings = Shape()
    for y in (5.75, 6.15, 6.55):
        rings.cyl(V(0, y, zc), 0.615, 0.1, axis=(0, 1, 0), seg=28)
    deco(core, 'glow', rings)
    scr_on(core, V(0, 5.95, zc + 0.6), UP)
    for s in (-1, 1):
        scr_on(core, V(s * 0.6, 6.2, zc), V(s, 0, 0), min_cx=0.6)
    # the back plate: the hull's cross-section at the end, pushed back
    pts = [cpt(YEND, k / 48 * 2 * math.pi, 0.02) for k in range(48)]
    bp = part('engine_back', 'hull_dark', Shape().prism([V(p.x, YEND - 0.012, p.z) for p in pts], (0, 0.152, 0), bev=0.02))
    deco(bp, 'trim', Shape().prism([V(p.x * 0.96, YEND + 0.135, ZC + (p.z - ZC) * 0.96) for p in pts], (0, 0.03, 0)))
    yb = YEND + 0.14
    for x, z in ((0, zc), ):
        anchor(core, V(x - 0.3, YEND, z + 0.2), PY)
        anchor(core, V(x + 0.3, YEND, z - 0.2), PY)
    thr = [(0, ZC + 0.12, 0.44, 'thruster_main'), (-0.78, ZC - 0.26, 0.32, 'thruster_left'), (0.78, ZC - 0.26, 0.32, 'thruster_right')]
    for x, z, r, nm in thr:
        t = Shape()
        lathe_y(t, [(r, -0.012), (r * 1.02, 0.12), (r * 0.86, 0.2), (r * 0.9, 0.42), (r * 1.08, 0.62), (r * 1.04, 0.66)], V(x, yb, z), seg=28)
        tp = part(nm, 'metal', t)
        deco(tp, 'plasma', Shape().cyl(V(x, yb + 0.66, z), r * 0.9, 0.012, axis=(0, 1, 0), seg=28))
        deco(tp, 'hull_dark', Shape().cyl(V(x, yb + 0.3, z), r * 0.92, 0.08, axis=(0, 1, 0), seg=28))
        anchor(bp, V(x, yb, z), PY)
        scr_on(tp, V(x, yb + 0.48, z + r), UP)
        if x == 0:
            scr_on(tp, V(x, yb + 0.48, z - r), DOWN)
        else:
            scr_on(tp, V(x + (r if x > 0 else -r), yb + 0.48, z), V(1 if x > 0 else -1, 0, 0))
    for x, z in ((-0.62, ZC + 0.62), (0.62, ZC + 0.62), (-0.95, ZC + 0.18), (0.95, ZC + 0.18), (0, ZC - 0.48)):
        scr(bp, V(x, yb, z), PY)
    # vents on the back plate
    g = Shape()
    for s in (-1, 1):
        for k in range(3):
            g.box((s * 0.36 - 0.12, yb - 0.004, ZC + 0.78 - k * 0.09 - 0.02), (s * 0.36 + 0.12, yb + 0.012, ZC + 0.78 - k * 0.09 + 0.02), 0.0)
    deco(bp, 'glow', g)
    return core, bp


def tail_fins():
    """Two fins on the engine's top, leaning outwards."""
    for s, nm in ((-1, 'left'), (1, 'right')):
        x = s * 0.55
        y0, y1 = 5.85, 6.75
        tm = t_of_x(6.3, x, top=True)
        base = hull_saddle(f'tail_fin_{nm}', 'hull_light', y0, y1, tm - 9, tm + 9, 0.15, min_cx=0.3)
        # the blade, leaning out, swept back
        ym, zb = 6.3, ztop(6.3, x) + 0.138
        lean = V(s * math.sin(0.45), 0, math.cos(0.45))
        foot = [V(x, ym + dy, ztop(ym + dy, x) + 0.138) for dy in steps(-0.42, 0.45, 6)]
        outline = foot + [V(x, ym + dy, zb) + lean * h for dy, h in ((0.62, 0.78), (0.42, 0.82))]
        side = V(math.cos(0.45), 0, -s * math.sin(0.45)) * s
        bl = Shape().prism([p - side * 0.035 for p in outline], side * 0.07, bev=0.01)
        b2 = bl.finish('tmp_fin', M['hull_light'])
        # merge the blade into the base's mesh
        _merge(base, b2)
        deco(base, 'glow', Shape().prism([V(x, ym, zb) + V(0, dy, 0) + lean * h - side * 0.04 for dy, h in [(0.1, 0.25), (0.42, 0.25), (0.52, 0.7), (0.36, 0.72)]], side * 0.08), min_cx=0.3)
        anchor(PANELS['engine', 'top'], cpt(6.3, tm * D2R), cnorm(6.3, tm * D2R), min_cx=0.3)
        p = V(x, ym - 0.05, zb) + lean * 0.42 + side * 0.035
        scr(base, p, side, min_cx=0.3)
        skip('engine', 'top', y0 - 0.2, y1 + 0.2, tm - 14, tm + 14)


def _merge(host, other):
    """Join other's mesh into host's (one part, one mesh), keeping host's material."""
    bpy.context.view_layer.update()
    me = other.data
    me.transform(other.matrix_world)
    me.transform(host.matrix_world.inverted())
    bm = bmesh.new()
    bm.from_mesh(host.data)
    bm.from_mesh(me)
    bm.to_mesh(host.data)
    bm.free()
    bpy.data.objects.remove(other)
    bpy.data.meshes.remove(me)


# ===================================================================== the wings =====================================================================
def bez(p0, p1, p2, u):
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2


def wing_plan(s, u, v):
    """A point of the right (s=1) or left wing's outline: u along the span (0 at the root), v across the chord."""
    Vc = Vector
    L = bez(Vc((2.3, WING_Y[0])), Vc((4.7, -0.15)), Vc((5.45, 4.25)), u)
    Tr = bez(Vc((2.3, WING_Y[1])), Vc((3.95, 2.95)), Vc((5.3, 4.62)), u)
    p = L.lerp(Tr, v)
    # at the root, follow the hull's side exactly
    yr = lerp(WING_Y[0], WING_Y[1], v)
    root = Vc((prof(yr)[0] - 0.012, yr))
    k = (1 - u) ** 3
    p = p + (root - L.lerp(Tr, v)) * k
    return p.x * s, p.y


def wing_core_t(u):
    return 0.36 * (1 - u) + 0.12 * u


def wing_mid(u):
    return WZ - 0.42 * u * u   # the wings droop towards the tips


def wing_top_h(u, v):
    return 0.04 + 0.18 * (1 - 0.4 * u) * math.sin(math.pi * v) ** 0.6


def wing_bot_h(u, v):
    return 0.04 + 0.16 * (1 - 0.35 * u) * math.sin(math.pi * v) ** 0.6


def wpt(s, u, v, z):
    x, y = wing_plan(s, u, v)
    return V(x, y, z)


def w_core_top(u):
    return wing_mid(u) + wing_core_t(u) / 2


def w_core_bot(u):
    return wing_mid(u) - wing_core_t(u) / 2


def w_surf(s, u, v, which):
    """A point on the wing's top or bottom plate surface (or the core's), and its normal."""
    def f(uu, vv):
        if which == 'top':
            return wpt(s, uu, vv, w_core_top(uu) + wing_top_h(uu, vv))
        if which == 'bot':
            return wpt(s, uu, vv, w_core_bot(uu) - wing_bot_h(uu, vv))
        if which == 'core_top':
            return wpt(s, uu, vv, w_core_top(uu))
        return wpt(s, uu, vv, w_core_bot(uu))
    d = 1e-3
    p = f(u, v)
    a = f(u + d, v) - f(u - d, v)
    b = f(u, v + d) - f(u, v - d)
    n = a.cross(b).normalized()
    up = which in ('top', 'core_top')
    if (n.z > 0) != up:
        n = -n
    return p, n


def wing(s):
    nm = 'right' if s > 0 else 'left'
    segs = [(0.0, 0.46, 'inner'), (0.46, 1.0, 'outer')]
    out = {}
    for u0, u1, sg in segs:
        nu = 10 if sg == 'inner' else 12
        nv = 12
        # the core
        o, i = grid(lambda u, v: wpt(s, u, v, w_core_top(u)), lambda u, v: wpt(s, u, v, w_core_bot(u)), u0, u1, 0, 1, nu, nv)
        if s < 0:
            o, i = i, o
        core = K.part(K.bevel(grid_mesh(uname(f'wing_{nm}_{sg}_core'), 'hull_dark', o, i), BEV))
        # the plates
        o, i = grid(lambda u, v: wpt(s, u, v, w_core_top(u) + wing_top_h(u, v)), lambda u, v: wpt(s, u, v, w_core_top(u) - 0.012), u0, u1, 0, 1, nu, nv)
        if s < 0:
            o, i = i, o
        top = K.part(K.bevel(grid_mesh(uname(f'wing_{nm}_{sg}_top'), 'hull_light', o, i), BEV))
        o, i = grid(lambda u, v: wpt(s, u, v, w_core_bot(u) + 0.012), lambda u, v: wpt(s, u, v, w_core_bot(u) - wing_bot_h(u, v)), u0, u1, 0, 1, nu, nv)
        if s < 0:
            o, i = i, o
        bot = K.part(K.bevel(grid_mesh(uname(f'wing_{nm}_{sg}_bottom'), 'hull_dark', o, i), BEV))
        out[sg] = (core, top, bot)
    # anchors of the cores under their plates
    for (u, v), sg in (((0.2, 0.4), 'inner'), ((0.36, 0.62), 'inner'), ((0.56, 0.42), 'outer'), ((0.74, 0.6), 'outer')):
        core, top, bot = out[sg]
        p, n = w_surf(s, u, v, 'core_top')
        scr(core, p, n, True)
    for (u, v), sg in (((0.2, 0.5), 'inner'), ((0.64, 0.3), 'outer')):
        core, top, bot = out[sg]
        p, n = w_surf(s, u, v, 'core_bot')
        scr(core, p, n, True)
    # open screws on the plates
    for (u, v), sg in (((0.13, 0.2), 'inner'), ((0.2, 0.84), 'inner'), ((0.36, 0.22), 'inner'), ((0.36, 0.84), 'inner'),
                       ((0.22, 0.55), 'inner'), ((0.5, 0.2), 'outer'), ((0.5, 0.8), 'outer'), ((0.76, 0.22), 'outer')):
        p, n = w_surf(s, u, v, 'top')
        scr(out[sg][1], p, n, min_cx=0.9 if (u, v) == (0.22, 0.55) else 0.0)
    for (u, v), sg in (((0.13, 0.3), 'inner'), ((0.2, 0.8), 'inner'), ((0.42, 0.18), 'inner'), ((0.4, 0.82), 'inner'),
                       ((0.55, 0.3), 'outer'), ((0.55, 0.75), 'outer'), ((0.8, 0.5), 'outer')):
        p, n = w_surf(s, u, v, 'bot')
        scr(out[sg][2], p, n)
    # the hull's lower side panels get no open screws where the wing root stands in front of them
    pn = 'lower_right' if s > 0 else 'lower_left'
    for sec in ('mid', 'aft'):
        skip(sec, pn, WING_Y[0] - 0.4, WING_Y[1] + 0.4, -12 if s > 0 else 170, 10 if s > 0 else 192)
    return out


def wing_saddle(name, mat, s, u0, u1, v0, v1, h, which, min_cx=0.0):
    """A footing on a wing plate: from 0.012 under its surface to h above (or below) it."""
    def surf(u, v, d):
        p, n = w_surf(s, u, v, which)
        return p + n * d
    o, i = grid(lambda u, v: surf(u, v, h), lambda u, v: surf(u, v, -0.012), u0, u1, v0, v1, 4, 4)
    return K.part(K.bevel(grid_mesh(uname(name), mat, o, i), BEV), min_cx=min_cx)


def wing_guns(s, w):
    nm = 'right' if s > 0 else 'left'
    # a plasma cannon on each wing tip
    u, v = 0.87, 0.5
    cn = wing_saddle(f'tip_cannon_{nm}', 'metal', s, 0.82, 0.93, 0.08, 0.92, 0.15, 'top', min_cx=0.6)
    p, n = w_surf(s, u, v, 'top')
    g = Shape()
    lathe_y(g, [(0.0, 0.2), (0.11, 0.12), (0.13, -0.15), (0.1, -0.42), (0.06, -0.6), (0.0, -0.62)], p + n * 0.2, seg=16)
    deco(cn, 'hull_dark', g, min_cx=0.6)
    deco(cn, 'plasma', Shape().blob(p + n * 0.2 + V(0, -0.62, 0), (0.06, 0.06, 0.06), seg=10, rings=5), min_cx=0.6)
    anchor(w['outer'][1], p, n, min_cx=0.6)
    q, m = w_surf(s, 0.89, 0.8, 'top')
    scr(cn, q + m * 0.15, m, min_cx=0.6)
    # an engine pod under each inner wing
    u, v = 0.3, 0.5
    pd = wing_saddle(f'wing_pod_{nm}', 'hull', s, 0.24, 0.37, 0.28, 0.72, 0.15, 'bot', min_cx=0.4)
    p, n = w_surf(s, u, v, 'bot')
    g = Shape()
    lathe_y(g, [(0.0, 0.75), (0.16, 0.62), (0.2, 0.2), (0.18, -0.3), (0.1, -0.55), (0.0, -0.58)], p + n * 0.3, seg=18)
    deco(pd, 'hull_dark', g, min_cx=0.4)
    deco(pd, 'glow', Shape().cyl(p + n * 0.3 + V(0, 0.7, 0), 0.12, 0.08, axis=(0, 1, 0), seg=16), min_cx=0.4)
    anchor(w['inner'][2], p, n, min_cx=0.4)
    q, m = w_surf(s, 0.33, 0.33, 'bot')
    scr(pd, q + m * 0.15, m, min_cx=0.4)


# ===================================================================== on the hull =====================================================================
def crest():
    """The dorsal crest along the top of the mid and aft sections: a footing following the hull and a tall blade."""
    y0, y1 = -0.9, 3.25
    base = hull_saddle('dorsal_crest', 'hull_dark', y0, y1, 83, 97, 0.15)
    # the blade: rises to its peak behind the middle, glowing slits on both sides
    prof2 = []
    for k in range(13):
        y = lerp(y0 + 0.15, y1 - 0.1, k / 12)
        z = ztop(y, 0) + 0.138
        prof2.append((y, z))
    peak = []
    for k in range(13):
        y = lerp(y1 - 0.1, y0 + 0.15, k / 12)
        f = (y - y0) / (y1 - y0)
        hgt = 0.18 + 0.75 * math.sin(math.pi * min(1, f * 1.15)) ** 1.4
        peak.append((y + 0.25 * f, ztop(y, 0) + 0.138 + hgt))
    outline = [V(-0.05, y, z) for y, z in prof2 + peak]
    bl = Shape().prism(outline, (0.1, 0, 0), bev=0.01).finish('tmp_crest', M['hull_dark'])
    _merge(base, bl)
    g = Shape()
    for k in range(6):
        y = lerp(0.0, 2.7, k / 5)
        f = (y - y0) / (y1 - y0)
        hgt = 0.18 + 0.75 * math.sin(math.pi * min(1, f * 1.15)) ** 1.4
        z = ztop(y, 0) + 0.25
        g.box((-0.058, y - 0.05, z), (0.058, y + 0.05, z + hgt * 0.6), 0.0)
    deco(base, 'glow', g)
    for y, sec in ((-0.4, 'mid'), (0.5, 'mid'), (1.6, 'aft'), (2.65, 'aft')):
        hull_screw(PANELS[sec, 'top'], y, 90, 0.0, True)
    for y, s in ((0.05, 1), (1.05, -1), (2.15, 1)):   # on the blade's sides, low down, between the hidden screws
        scr(base, V(s * 0.05, y, ztop(y, 0) + 0.3), V(s, 0, 0))
    for sec in ('mid', 'aft'):
        skip(sec, 'top', y0 - 0.3, y1 + 0.3, 80, 100)
    return base


def turret(name, y, sec, min_cx=0.0):
    """A plasma turret: a footing on the hull's top, a dome gun with two prongs and a glowing emitter."""
    zt = max(ztop(yy, 0) for yy in steps(y - 0.36, y + 0.52, 8)) + 0.16
    base = hull_platform(f'{name}_base', 'hull_dark', y - 0.36, y + 0.52, 78, 102, zt, min_cx=min_cx)
    # the gun's mount (under the gun when it's there, from hard up) and a hatch behind it, so the platform isn't bare
    deco(base, 'metal', Shape().cyl(V(0, y, zt + 0.012), 0.19, 0.04, seg=24, bev=0.008), min_cx=min_cx)
    deco(base, 'frame', Shape().cyl(V(0, y, zt + 0.02), 0.12, 0.04, seg=20), min_cx=min_cx)
    deco(base, 'hull', Shape().box((-0.16, y + 0.2, zt - 0.01), (0.16, y + 0.3, zt + 0.012), 0.006), min_cx=min_cx)
    hull_screw(PANELS[sec, 'top'], y, 90, 0.0, True, min_cx=min_cx)
    scr(base, V(0, y + 0.42, zt), UP, min_cx=min_cx)
    mc = max(min_cx, 0.5)
    g = Shape().lathe([(0.24, zt - 0.012), (0.25, zt + 0.06), (0.22, zt + 0.16), (0.14, zt + 0.24), (0.05, zt + 0.27)], center=V(0, y, 0), seg=24)
    gun = part(f'{name}_gun', 'metal', g, min_cx=mc)
    pr = Shape()
    for s in (-1, 1):
        pr.tube([V(s * 0.1, y - 0.12, zt + 0.12), V(s * 0.12, y - 0.55, zt + 0.14), V(s * 0.07, y - 0.82, zt + 0.12)], [0.05, 0.04, 0.025], seg=10)
    deco(gun, 'metal', pr, min_cx=mc)
    deco(gun, 'plasma', Shape().blob(V(0, y - 0.62, zt + 0.13), (0.05, 0.12, 0.05), seg=10, rings=5), min_cx=mc)
    deco(gun, 'glow', Shape().blob(V(0, y - 0.2, zt + 0.18), (0.12, 0.05, 0.05), seg=10, rings=5), min_cx=mc)
    anchor(base, V(0, y, zt), UP, min_cx=mc)
    scr(gun, V(0, y + 0.04, zt + 0.27), UP, min_cx=mc)
    skip(sec, 'top', y - 0.65, y + 0.8, 70, 110)


def keel_lance():
    """The keel lance: a long blade under the head and the fore section, with a glowing lance along its edge."""
    y0, y1 = -5.4, -2.3
    base = hull_saddle('keel_lance', 'hull_dark', y0, y1, 266, 274, 0.15)
    top = [(y, zbot(y, 0) - 0.138) for y in steps(y0 + 0.1, y1 - 0.1, 10)]
    bot = [(y, zbot(y, 0) - 0.138 - 0.34 * math.sin(math.pi * (y - y0) / (y1 - y0)) ** 0.7 - 0.05) for y in steps(y1 - 0.1, y0 + 0.1, 10)]
    outline = [V(-0.06, y, z) for y, z in top + bot]
    _merge(base, Shape().prism(outline, (0.12, 0, 0), bev=0.01).finish('tmp_lance', M['hull_dark']))
    pts = [V(0, y, z - 0.03) for y, z in reversed(bot)]
    g = Shape().tube(pts[1:-1], [0.04] * (len(pts) - 2), seg=10)
    deco(base, 'plasma', g)
    for y, sec in ((-4.6, 'head'), (-2.9, 'fore')):
        hull_screw(PANELS[sec, 'bottom'], y, 270, 0.0, True)
    for y, s in ((-4.9, 1), (-3.9, -1), (-2.9, 1)):
        z = zbot(y, 0) - 0.3
        scr(base, V(s * 0.06, y, z), V(s, 0, 0))
    for sec in ('head', 'fore'):
        skip(sec, 'bottom', y0 - 0.3, y1 + 0.3, 258, 282)
    return base


def gravity_lift():
    """The gravity lift's emitter under the hangar: a ring with a glowing disc, where the dropships come and go."""
    y = 0.0
    ta, tb = t_of_x(y, -0.62, top=False), t_of_x(y, 0.62, top=False)
    base = hull_saddle('gravity_lift', 'metal', y - 0.62, y + 0.62, ta, tb, 0.15)
    zb = zbot(y, 0) - 0.15
    deco(base, 'glow', Shape().cyl(V(0, y, zb - 0.01), 0.42, 0.02, seg=32))
    deco(base, 'hull_dark', Shape().cyl(V(0, y, zb - 0.02), 0.52, 0.03, seg=32).cyl(V(0, y, zb - 0.025), 0.3, 0.03, seg=32))
    hull_screw(PANELS['mid', 'bottom'], y, 270, 0.0, True)
    for x, yy in ((-0.48, y - 0.48), (0.48, y + 0.48)):
        scr(base, V(x, yy, zbot(yy, x) - 0.15), DOWN)
    skip('mid', 'bottom', y - 0.9, y + 0.9, ta - 6, tb + 6)


def belly_cannons():
    """Two heavy cannons under the aft section."""
    for s, nm in ((-1, 'left'), (1, 'right')):
        x, y = s * 0.95, 2.35
        ta, tb = sorted((t_of_x(y, x - 0.3, top=False), t_of_x(y, x + 0.3, top=False)))
        base = hull_saddle(f'belly_cannon_{nm}', 'hull', y - 0.45, y + 0.45, ta, tb, 0.15, min_cx=0.7)
        zb = zbot(y, x) - 0.15
        g = Shape()
        lathe_y(g, [(0.0, 0.42), (0.15, 0.3), (0.16, -0.1), (0.1, -0.6), (0.06, -0.85), (0.0, -0.87)], V(x, y, zb - 0.08), seg=16)
        deco(base, 'metal', g, min_cx=0.7)
        deco(base, 'plasma', Shape().blob(V(x, y - 0.86, zb - 0.08), (0.05, 0.05, 0.05), seg=8, rings=4), min_cx=0.7)
        tm = t_of_x(y, x, top=False)
        hull_screw(PANELS['aft', 'bottom'], y, tm, 0.0, True, min_cx=0.7)
        scr(base, V(x - s * 0.18, y + 0.3, zbot(y + 0.3, x - s * 0.18) - 0.15), DOWN, min_cx=0.7)
        skip('aft', 'bottom', y - 0.75, y + 0.75, ta - 6, tb + 6)


def antennae():
    """A spray of sensor spines on the stern's top."""
    y = 4.98
    base = hull_saddle('sensor_spines', 'hull_dark', y - 0.32, y + 0.32, 80, 100, 0.15, min_cx=0.2)
    zt = ztop(y, 0) + 0.15
    g = Shape()
    for k, (dx, ln, lean) in enumerate(((-0.14, 0.55, -0.3), (0.0, 0.8, 0.0), (0.14, 0.62, 0.3))):
        g.tube([V(dx, y + 0.05, zt - 0.02), V(dx + lean * ln * 0.5, y + 0.15, zt + ln * 0.6), V(dx + lean * ln, y + 0.25, zt + ln)], [0.035, 0.025, 0.012], seg=8)
    _merge(base, g.finish('tmp_spines', M['hull_dark']))
    tips = Shape()
    for dx, ln, lean in ((-0.14, 0.55, -0.3), (0.0, 0.8, 0.0), (0.14, 0.62, 0.3)):
        tips.blob(V(dx + lean * ln, y + 0.25, zt + ln), (0.03, 0.03, 0.03), seg=8, rings=4)
    deco(base, 'light', tips, min_cx=0.2)
    hull_screw(PANELS['stern', 'top'], y, 90, 0.0, True, min_cx=0.2)
    scr(base, V(0, y - 0.22, zt), UP, min_cx=0.2)
    skip('stern', 'top', y - 0.6, y + 0.6, 72, 108)


# ===================================================================== the decks =====================================================================
def deck(name, mat, y0, y1, z0, z1, margin=0.05, n=8, min_cx=0.0, xmin=None, side=0):
    """A floor that follows the hull's curve: its edges stay just inside the armour at both heights.
    side=1 or -1: only the walkway on that side, from xmin outwards."""
    ys = steps(y0, y1, n)
    hws = [min(hw(y, z0), hw(y, z1)) - margin for y in ys]
    if side:
        pts = [(side * xmin, y) for y in ys] + [(side * h, y) for y, h in reversed(list(zip(ys, hws)))]
        if side < 0:
            pts = list(reversed(pts))
    else:
        pts = [(h, y) for y, h in zip(ys, hws)] + [(-h, y) for y, h in reversed(list(zip(ys, hws)))]
    sh = Shape().prism([V(x, y, z0) for x, y in pts], (0, 0, z1 - z0), bev=0.008)
    p = part(name, mat, sh, min_cx=min_cx)
    return p, pts


def deck_lines(host, z, y0, y1, x0, x1, mat='deck_dark', step=0.42):
    g = Shape()
    y = y0 + step
    while y < y1 - 0.1:
        g.box((x0, y - 0.008, z - 0.003), (x1, y + 0.008, z + 0.004), 0.0)
        y += step
    deco(host, mat, g)


def floor_screws(p, z, pts):
    for x, y in pts:
        scr(p, V(x, y, z), UP)


# levels: (floor bottom, floor top)
BR = (1.86, 1.98)                       # the bridge
FK, FM = (1.84, 1.96), (2.76, 2.88)     # fore: keel, middle deck
MK, MM = (1.58, 1.7), (2.68, 2.8)       # mid and aft: keel, middle deck
SK, SW = (1.64, 1.76), (2.74, 2.86)     # stern: floor and walkways


def room(sec):
    """The room inside a section: between the rib in front of it and its own rib."""
    names = [s[0] for s in SECTIONS]
    i = names.index(sec)
    y0 = RIB[names[i - 1]] + 0.062
    y1 = RIB[sec] - 0.062
    return y0, y1


# ===================================================================== the bridge =====================================================================
def bridge():
    y0, y1 = -5.72, RIB['head'] - 0.062
    fl, pts = deck('bridge_floor', 'deck', y0, y1, *BR, n=10)
    z = BR[1]
    deck_lines(fl, z, y0, y1, -0.6, 0.6)
    deco(fl, 'glow', Shape().box((-0.04, y0 + 0.2, z - 0.003), (0.04, y1 - 0.15, z + 0.005), 0.0))
    floor_screws(fl, z, [(-0.85, -4.25), (0.85, -4.25)])
    # the command dais and the commander's seat
    yd = -4.45
    dais = part('command_dais', 'frame', Shape().lathe([(0.5, z - 0.012), (0.52, z + 0.1), (0.47, z + 0.2)], center=V(0, yd, 0), seg=28))
    deco(dais, 'glow', Shape().lathe([(0.484, z + 0.19), (0.49, z + 0.198), (0.44, z + 0.204), (0.42, z + 0.204)], center=V(0, yd, 0), seg=28))
    anchor(fl, V(0, yd - 0.3, z))
    scr(dais, V(-0.3, yd - 0.22, z + 0.2))
    scr(dais, V(0.3, yd - 0.22, z + 0.2), min_cx=0.8)
    zs = z + 0.2
    yd += 0.12
    ch = Shape().box((-0.2, yd - 0.2, zs - 0.012), (0.2, yd + 0.18, zs + 0.24), 0.03)   # the seat
    ch.box((-0.24, yd - 0.24, zs + 0.22), (0.24, yd + 0.2, zs + 0.3), 0.04)
    # the backrest: a tall curved fan behind the seat
    for k in range(5):
        a = (k - 2) * 0.28
        ch.box((math.sin(a) * 0.18 - 0.06, yd + 0.14 + 0.05 * abs(k - 2), zs + 0.28),
               (math.sin(a) * 0.18 + 0.06, yd + 0.24 + 0.05 * abs(k - 2), zs + 0.78 - 0.08 * abs(k - 2)), 0.03)
    for s in (-1, 1):
        ch.box((s * 0.24 - 0.05, yd - 0.18, zs + 0.28), (s * 0.24 + 0.05, yd + 0.14, zs + 0.42), 0.02)
    seat = part('commander_seat', 'seat', ch)
    deco(seat, 'cushion', Shape().box((-0.2, yd - 0.2, zs + 0.29), (0.2, yd + 0.14, zs + 0.34), 0.03))
    deco(seat, 'glow', Shape().box((-0.03, yd + 0.215, zs + 0.4), (0.03, yd + 0.27, zs + 0.74), 0.0))
    anchor(dais, V(0, yd - 0.02, zs))
    scr(seat, V(0, yd - 0.04, zs + 0.34))
    # two consoles in front, with floating holo screens
    for s, nm in ((-1, 'left'), (1, 'right')):
        x, y = s * 0.55, -5.25
        c = Shape().box((x - 0.28, y - 0.21, z - 0.012), (x + 0.28, y + 0.21, z + 0.4), 0.02)
        c.prism([V(x - 0.3, y - 0.23, z + 0.38), V(x + 0.3, y - 0.23, z + 0.38), V(x + 0.3, y + 0.23, z + 0.5), V(x - 0.3, y + 0.23, z + 0.5)], (0, 0, 0.05), bev=0.015)
        cn = part(f'console_{nm}', 'frame', c)
        deco(cn, 'holo', Shape().box((x - 0.24, y - 0.16, z + 0.62), (x + 0.24, y - 0.14, z + 0.86), 0.0).box((x - 0.2, y - 0.1, z + 0.52), (x + 0.2, y + 0.1, z + 0.525), 0.0))
        deco(cn, 'light', Shape().box((x - 0.2, y + 0.16, z + 0.08), (x + 0.2, y + 0.165, z + 0.3), 0.0))
        anchor(fl, V(x, y, z))
        scr(cn, V(x + s * 0.12, y + 0.08, z + 0.5))
    # the holo projector between them: a pedestal, a glowing ring and a planet
    x, y = 0, -5.3
    h = part('holo_projector', 'metal', Shape().lathe([(0.25, z - 0.012), (0.25, z + 0.15), (0.12, z + 0.2), (0.06, z + 0.3), (0.13, z + 0.36), (0.13, z + 0.4)], center=V(x, y, 0), seg=20), min_cx=0.3)
    deco(h, 'holo', Shape().blob(V(x, y, z + 0.62), (0.13, 0.13, 0.13), seg=14, rings=7), min_cx=0.3)
    deco(h, 'glow', Shape().cyl(V(x, y, z + 0.405), 0.12, 0.012, seg=20), min_cx=0.3)
    anchor(fl, V(x, y, z), min_cx=0.3)
    scr(h, V(x, y + 0.06, z + 0.4), min_cx=0.3)
    return fl


# ===================================================================== the fore section =====================================================================
def fore():
    y0, y1 = room('fore')
    kl, kp = deck('fore_keel', 'deck_dark', y0, y1, *FK)
    m, mp = deck('fore_deck', 'deck', y0, y1, *FM)
    for host, z in ((kl, FK[1]), (m, FM[1])):
        deck_lines(host, z, y0, y1, -0.8, 0.8, 'frame' if host is kl else 'deck_dark')
    floor_screws(kl, FK[1], [(-0.45, -3.4), (0.45, -3.4)])
    floor_screws(m, FM[1], [(0, -3.25), (0, -1.86)])
    # upstairs: the barracks. Sleeping pods along both sides, an energy basin in the middle.
    z = FM[1]
    for s, nm in ((-1, 'left'), (1, 'right')):
        x = s * 0.8
        for yp, mc in ((-2.08, 0.0), (-3.08, 0.4)):
            sh = Shape().box((x - 0.22, yp - 0.42, z - 0.012), (x + 0.22, yp + 0.42, z + 0.15), 0.02)
            sh.box((x - 0.22, yp + 0.32, z + 0.1), (x + 0.22, yp + 0.42, z + 0.4), 0.02)
            pod = part(f'sleeping_pod_{nm}', 'frame', sh, min_cx=mc)
            caps = Shape()
            lathe_y(caps, [(0.0, -0.3), (0.1, -0.27), (0.14, -0.18), (0.14, 0.2), (0.1, 0.28), (0.0, 0.31)], V(x, yp - 0.02, z + 0.28), seg=16)
            deco(pod, 'hull_light', caps, min_cx=mc)
            deco(pod, 'glow', Shape().box((x - 0.02, yp - 0.2, z + 0.415), (x + 0.02, yp + 0.15, z + 0.425), 0.0), min_cx=mc)
            deco(pod, 'cushion', Shape().box((x - 0.18, yp + 0.08, z + 0.15), (x + 0.18, yp + 0.3, z + 0.19), 0.02), min_cx=mc)
            anchor(m, V(x, yp, z), min_cx=mc)
            scr(pod, V(x, yp - 0.3, z + 0.15), min_cx=mc)
    b = part('energy_basin', 'metal', Shape().lathe([(0.22, z - 0.012), (0.22, z + 0.15), (0.1, z + 0.19), (0.3, z + 0.24), (0.32, z + 0.3), (0.28, z + 0.3), (0.2, z + 0.26)], center=V(0, -2.3, 0), seg=24), min_cx=0.2)
    deco(b, 'plasma', Shape().cyl(V(0, -2.3, z + 0.27), 0.27, 0.02, seg=24), min_cx=0.2)
    anchor(m, V(0, -2.3, z), min_cx=0.2)
    scr(b, V(0, -2.04, z + 0.3), min_cx=0.2)
    # downstairs: the armoury. Weapon racks, power cells, a shield pylon.
    z = FK[1]
    for s, nm in ((-1, 'left'), (1, 'right')):
        x, yr = s * 0.78, -2.45
        sh = Shape().box((x - 0.18, yr - 0.55, z - 0.012), (x + 0.18, yr + 0.55, z + 0.15), 0.015)
        sh.box((x + s * 0.1 - 0.04, yr - 0.55, z + 0.14), (x + s * 0.1 + 0.04, yr + 0.55, z + 0.62), 0.01)
        sh.box((x - 0.12, yr - 0.55, z + 0.5), (x + 0.12, yr + 0.55, z + 0.55), 0.01)
        rk = part(f'weapon_rack_{nm}', 'frame', sh)
        g, gl = Shape(), Shape()
        for k in range(3):
            yy = yr - 0.34 + k * 0.34
            g.tube([V(x - s * 0.02, yy - 0.02, z + 0.1), V(x - s * 0.05, yy + 0.03, z + 0.3), V(x - s * 0.02, yy - 0.04, z + 0.48)], [0.035, 0.05, 0.03], seg=8)
            gl.blob(V(x - s * 0.07, yy + 0.03, z + 0.3), (0.02, 0.05, 0.07), seg=8, rings=4)
        deco(rk, 'metal', g)
        deco(rk, 'cell', gl)
        anchor(kl, V(x, yr, z))
        scr(rk, V(x, yr - 0.38, z + 0.55))
    for k_, (x, y, mc) in enumerate(((-0.36, -1.9, 0.0), (0.36, -1.9, 0.25), (0.0, -3.2, 0.5))):
        cr = part('power_cells', 'crate', Shape().box((x - 0.2, y - 0.17, z - 0.012), (x + 0.2, y + 0.17, z + 0.28), 0.03), min_cx=mc)
        g = Shape()
        for dx in (-0.1, 0.0, 0.1):
            g.cyl(V(x + dx, y, z + 0.32), 0.035, 0.1, seg=10)
        deco(cr, 'cell', g, min_cx=mc)
        deco(cr, 'hull_dark', Shape().box((x - 0.205, y - 0.04, z + 0.05), (x + 0.205, y + 0.04, z + 0.23), 0.0), min_cx=mc)
        anchor(kl, V(x, y, z), min_cx=mc)
        sx = -1 if x < 0 else 1
        scr(cr, V(x + sx * 0.13, y - 0.07, z + 0.28), min_cx=mc)
        scr(cr, V(x - sx * 0.13, y + 0.07, z + 0.28), min_cx=max(mc, 0.8))
    sp = part('shield_pylon', 'metal', Shape().lathe([(0.22, z - 0.012), (0.22, z + 0.15), (0.07, z + 0.2), (0.05, z + 0.55), (0.1, z + 0.6), (0.1, z + 0.64)], center=V(0, -2.3, 0), seg=18), min_cx=0.4)
    g = Shape()
    for zz in (z + 0.25, z + 0.4):
        g.cyl(V(0, -2.3, zz), 0.1, 0.03, seg=18)
    deco(sp, 'glow', g, min_cx=0.4)
    anchor(kl, V(0, -2.3, z), min_cx=0.4)
    scr(sp, V(0.0, -2.47, z + 0.15), min_cx=0.4)
    return kl, m


# ===================================================================== the craft =====================================================================
def blade_fighter(nm, x, y, z, host):
    """A blade fighter on its launch cradle: a teardrop pod inside a crescent wing whose horns point forward."""
    cr = Shape().box((x - 0.24, y - 0.74, z - 0.012), (x + 0.24, y + 0.5, z + 0.15), 0.02)
    cradle = part(f'cradle_{nm}', 'frame', cr)
    deco(cradle, 'light', Shape().box((x - 0.19, y - 0.48, z + 0.148), (x - 0.15, y + 0.48, z + 0.156), 0.0).box((x + 0.15, y - 0.48, z + 0.148), (x + 0.19, y + 0.48, z + 0.156), 0.0))
    anchor(host, V(x, y, z))
    scr(cradle, V(x, y - 0.64, z + 0.15))
    zc = z + 0.15
    # the pod: a flat pad on the cradle, the teardrop, an engine bulb behind
    b = Shape().box((x - 0.17, y - 0.2, zc - 0.012), (x + 0.17, y + 0.2, zc + 0.06), 0.02)
    b.blob(V(x, y - 0.02, zc + 0.15), (0.17, 0.44, 0.13), seg=18, rings=9,
           shape=lambda v: Vector((v.x * (1 - 0.35 * max(0, -v.y)), v.y, v.z * (1 - 0.3 * max(0, -v.y)))))
    b.blob(V(x, y + 0.36, zc + 0.15), (0.12, 0.12, 0.1), seg=14, rings=7)
    body = part(f'blade_fighter_{nm}', 'fighter', b)
    deco(body, 'canopy', Shape().blob(V(x, y - 0.18, zc + 0.24), (0.08, 0.16, 0.05), seg=12, rings=6))
    deco(body, 'light', Shape().blob(V(x, y - 0.18, zc + 0.27), (0.03, 0.1, 0.02), seg=8, rings=4))
    deco(body, 'plasma', Shape().cyl(V(x, y + 0.47, zc + 0.15), 0.07, 0.02, axis=(0, 1, 0), seg=14))
    anchor(cradle, V(x, y, zc))
    scr_on(body, V(x, y - 0.3, zc + 0.2), UP)
    # the crescent: between an outer circle and an inner one pushed forward, so its horns point to the bow
    R, r, off = 0.56, 0.44, 0.16
    outer = []
    for k in range(25):
        a = math.radians(210 - k * 240 / 24)   # from the left horn, round the back (+y), to the right horn
        outer.append((x + R * math.cos(a), y + 0.05 + R * math.sin(a)))
    inner = []
    for k in range(25):
        a = math.radians(-30 + k * 240 / 24)
        px, py = x + r * math.cos(a), y + 0.05 - off + r * math.sin(a)
        inner.append((px, py))
    # keep only the part of the inner circle inside the outer one: clip by distance
    inner = [(px, py) for px, py in inner if (px - x) ** 2 + (py - y - 0.05) ** 2 < (R - 0.03) ** 2]
    outline = [V(px, py, zc + 0.13) for px, py in outer + inner]
    wg = Shape().prism(outline, (0, 0, 0.05), bev=0.012)
    wings = part(f'blade_fighter_{nm}_wing', 'fighter_b', wg)
    tips = Shape()
    for px, py in (outer[0], outer[-1]):
        tips.blob(V(px, py, zc + 0.155), (0.04, 0.05, 0.03), seg=8, rings=4)
    deco(wings, 'glow', tips)
    for s in (-1, 1):
        scr(wings, V(x + s * 0.47, y + 0.12, zc + 0.18))
    return body


def skimmer(nm, x, y, z, host):
    """An attack skimmer on its rack: a slim pod with a dorsal fin and a ring wing round its tail."""
    rack = part(f'skimmer_rack_{nm}', 'frame', Shape().box((x - 0.42, y - 0.24, z - 0.012), (x + 0.42, y + 0.24, z + 0.16), 0.02))
    deco(rack, 'light', Shape().box((x - 0.425, y - 0.12, z + 0.1), (x + 0.425, y + 0.12, z + 0.12), 0.0))
    scr(rack, V(x + (-0.32 if x < 0 else 0.32), y - 0.08, z + 0.16), UP)
    zc = z + 0.16
    b = Shape().box((x - 0.12, y - 0.2, zc - 0.012), (x + 0.12, y + 0.2, zc + 0.06), 0.02)
    lathe_y(b, [(0.02, 0.62), (0.08, 0.58), (0.12, 0.35), (0.15, 0.0), (0.12, -0.3), (0.07, -0.5), (0.02, -0.56)], V(x, y, zc + 0.19), seg=16)
    body = part(f'skimmer_{nm}', 'skimmer', b)
    deco(body, 'skimmer', Shape().prism([V(x - 0.02, y + 0.05, zc + 0.29), V(x - 0.02, y + 0.55, zc + 0.23), V(x - 0.02, y + 0.62, zc + 0.53), V(x - 0.02, y + 0.42, zc + 0.53)], (0.04, 0, 0), bev=0.008))
    deco(body, 'canopy', Shape().blob(V(x, y - 0.2, zc + 0.29), (0.07, 0.16, 0.05), seg=12, rings=6))
    deco(body, 'glow', Shape().blob(V(x, y - 0.52, zc + 0.19), (0.05, 0.05, 0.05), seg=8, rings=4))
    scr_on(body, V(x, y - 0.05, zc + 0.5), UP)
    scr_on(body, V(x, y - 0.38, zc + 0.5), UP)
    ring = Shape()
    ring_y(ring, V(x, y + 0.42, zc + 0.19), 0.22, 0.27, 0.13, seg=24)
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))
        ring.tube([V(x + ca * 0.08, y + 0.42, zc + 0.19 + sa * 0.08), V(x + ca * 0.23, y + 0.42, zc + 0.19 + sa * 0.23)], [0.025, 0.025], seg=6)
    rw = part(f'skimmer_{nm}_ring', 'skimmer_b', ring)
    deco(rw, 'glow', Shape().cyl(V(x, y + 0.488, zc + 0.19), 0.245, 0.004, axis=(0, 1, 0), seg=24))
    scr(rw, V(x, y + 0.42, zc + 0.19 + 0.27))
    return body


def dropship(nm, x, y, z, host):
    """A twin-hull dropship: two long pods on sled pads, a cabin bridging them with a cockpit at the front."""
    sh = Shape()
    for s in (-1, 1):
        px = x + s * 0.36
        sh.box((px - 0.17, y - 0.45, z - 0.012), (px + 0.17, y + 0.45, z + 0.06), 0.02)   # sled pad
        lathe_y(sh, [(0.0, 0.78), (0.12, 0.72), (0.17, 0.5), (0.18, 0.0), (0.16, -0.45), (0.1, -0.68), (0.0, -0.74)], V(px, y, z + 0.2), seg=16)
    sh.box((x - 0.36, y - 0.2, z + 0.26), (x + 0.36, y + 0.2, z + 0.33), 0.015)
    pods = part(f'dropship_{nm}', 'dropship', sh)
    g = Shape()
    for s in (-1, 1):
        g.cyl(V(x + s * 0.36, y + 0.77, z + 0.2), 0.08, 0.02, axis=(0, 1, 0), seg=12)
    deco(pods, 'plasma', g)
    g = Shape()
    for s in (-1, 1):
        for k in range(4):
            g.box((x + s * (0.36 + 0.172) - 0.004, y - 0.36 + k * 0.2, z + 0.2), (x + s * (0.36 + 0.172) + 0.004, y - 0.28 + k * 0.2, z + 0.25), 0.0)
    deco(pods, 'light', g)
    for s in (-1, 1):
        anchor(host, V(x + s * 0.36, y, z))
        scr(pods, V(x + s * 0.36, y - 0.5, z + 0.36))
    # the cabin, resting on the cross beams
    zc = z + 0.33
    c = Shape().box((x - 0.24, y - 0.42, zc - 0.012), (x + 0.24, y + 0.48, zc + 0.16), 0.04)
    c.blob(V(x, y - 0.44, zc + 0.15), (0.2, 0.2, 0.12), seg=16, rings=8)
    cab = part(f'dropship_{nm}_cabin', 'dropship_b', c)
    arch = Shape()
    for dy in (0.05, 0.3):
        arch.tube([V(x - 0.23, y + dy, zc + 0.15), V(x, y + dy, zc + 0.32), V(x + 0.23, y + dy, zc + 0.15)], [0.03, 0.03, 0.03], seg=8)
    deco(cab, 'dropship_b', arch)
    deco(cab, 'canopy', Shape().blob(V(x, y - 0.52, zc + 0.16), (0.14, 0.12, 0.07), seg=12, rings=6))
    deco(cab, 'glow', Shape().box((x - 0.18, y - 0.1, zc + 0.155), (x + 0.18, y + 0.4, zc + 0.166), 0.0))
    anchor(pods, V(x, y - 0.02, z + 0.33))
    scr(cab, V(x, y + 0.42, zc + 0.16))
    scr(cab, V(x + 0.13, y - 0.18, zc + 0.16), min_cx=0.6)
    return pods


# ===================================================================== the hangar decks =====================================================================
def hangars():
    out = {}
    for sec, (kz, mz) in (('mid', (MK, MM)), ('aft', (MK, MM))):
        y0, y1 = room(sec)
        k, kp = deck(f'{sec}_keel', 'deck_dark', y0, y1, *kz)
        m, mp = deck(f'{sec}_deck', 'deck', y0, y1, *mz)
        for host, z in ((k, kz[1]), (m, mz[1])):
            deck_lines(host, z, y0, y1, -1.0, 1.0, 'frame' if host is k else 'deck_dark', step=0.5)
        out[sec] = (k, m, y0, y1)
    # mid, upstairs: blade fighters on their launch cradles; downstairs a dropship over the gravity lift
    k, m, y0, y1 = out['mid']
    ym = (y0 + y1) / 2
    blade_fighter('left', -0.78, ym - 0.05, MM[1], m)
    blade_fighter('right', 0.78, ym - 0.05, MM[1], m)
    floor_screws(m, MM[1], [(0, y0 + 0.35), (0, y1 - 0.35)])
    g = Shape()
    for s in (-1, 1):
        g.box((s * 0.78 - 0.02, y0 + 0.08, MM[1] - 0.002), (s * 0.78 + 0.02, ym - 0.6, MM[1] + 0.004), 0.0)
    deco(m, 'glow', g)
    deco(k, 'glow', Shape().cyl(V(0, 0.0, MK[1]), 0.48, 0.012, seg=32).cyl(V(0, 0.0, MK[1] + 0.002), 0.4, 0.012, seg=32))
    dropship('fore', 0, ym, MK[1], k)
    floor_screws(k, MK[1], [(-1.1, y0 + 0.35), (1.1, y1 - 0.4)])
    cr = part('hangar_crates', 'crate', Shape().box((0.82, y0 + 0.2, MK[1] - 0.012), (1.28, y0 + 0.62, MK[1] + 0.34), 0.03), min_cx=0.3)
    deco(cr, 'cell', Shape().box((0.86, y0 + 0.195, MK[1] + 0.12), (1.24, y0 + 0.2, MK[1] + 0.2), 0.0), min_cx=0.3)
    anchor(k, V(1.05, y0 + 0.41, MK[1]), min_cx=0.3)
    scr(cr, V(1.05, y0 + 0.41, MK[1] + 0.34), min_cx=0.3)
    # aft, upstairs: attack skimmers on racks and a maintenance arm; downstairs the second dropship
    k, m, y0, y1 = out['aft']
    ym = (y0 + y1) / 2
    skimmer('left', -0.8, ym - 0.1, MM[1], m)
    skimmer('right', 0.8, ym - 0.1, MM[1], m)
    floor_screws(m, MM[1], [(0, y0 + 0.35), (0, y1 - 0.35)])
    x, y = 0.0, ym - 0.05
    arm = Shape().lathe([(0.22, MM[1] - 0.012), (0.22, MM[1] + 0.15), (0.07, MM[1] + 0.2), (0.06, MM[1] + 0.5)], center=V(x, y, 0), seg=16)
    arm.tube([V(x, y, MM[1] + 0.48), V(x + 0.2, y - 0.15, MM[1] + 0.62), V(x + 0.38, y - 0.25, MM[1] + 0.5)], [0.045, 0.04, 0.03], seg=8)
    am = part('maintenance_arm', 'metal', arm, min_cx=0.5)
    deco(am, 'glow', Shape().blob(V(x + 0.4, y - 0.26, MM[1] + 0.47), (0.04, 0.04, 0.04), seg=8, rings=4), min_cx=0.5)
    anchor(m, V(x, y, MM[1]), min_cx=0.5)
    scr(am, V(x - 0.02, y + 0.16, MM[1] + 0.15), min_cx=0.5)
    dropship('aft', 0, ym, MK[1], k)
    floor_screws(k, MK[1], [(-1.1, y0 + 0.4), (1.1, y1 - 0.4)])
    for k_, (x, y, mc) in enumerate(((-1.05, y1 - 0.4, 0.2), (-1.05, y1 - 1.0, 0.65))):
        cl = part('fuel_cells', 'crate', Shape().box((x - 0.2, y - 0.2, MK[1] - 0.012), (x + 0.2, y + 0.2, MK[1] + 0.3), 0.03), min_cx=mc)
        g = Shape()
        for dx in (-0.08, 0.08):
            g.cyl(V(x + dx, y, MK[1] + 0.34), 0.05, 0.08, seg=10)
        deco(cl, 'plasma', g, min_cx=mc)
        anchor(k, V(x, y, MK[1]), min_cx=mc)
        scr(cl, V(x + 0.12, y + 0.12, MK[1] + 0.3), min_cx=mc)
        scr(cl, V(x - 0.12, y - 0.12, MK[1] + 0.3), min_cx=max(mc, 0.8))
    return out


# ===================================================================== the reactor hall =====================================================================
def reactor():
    y0, y1 = room('stern')
    fl, fp = deck('reactor_floor', 'deck_dark', y0, y1, *SK)
    z = SK[1]
    deck_lines(fl, z, y0, y1, -0.9, 0.9, 'frame')
    floor_screws(fl, z, [(-0.85, y0 + 0.4), (0.85, y1 - 0.4)])
    yc = (y0 + y1) / 2
    # the crystal core: a base ring, the crystal, and a clamp at the top
    base = part('reactor_base', 'metal', Shape().lathe([(0.5, z - 0.012), (0.52, z + 0.08), (0.42, z + 0.16), (0.36, z + 0.24)], center=V(0, yc, 0), seg=28))
    cr = Shape()
    n = 6
    zt = z + 1.55
    rings = []
    for zz, r in ((z + 0.15, 0.0), (z + 0.45, 0.26), (zt - 0.3, 0.26), (zt, 0.0)):
        rings.append([V(r * math.cos(2 * math.pi * k / n), yc + r * math.sin(2 * math.pi * k / n), zz) for k in range(n)])
    bm = cr.bm
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    deco(base, 'reactor', cr)
    g = Shape()
    for k in range(4):
        a = math.radians(45 + 90 * k)
        g.tube([V(0.44 * math.cos(a), yc + 0.44 * math.sin(a), z + 0.1), V(0.4 * math.cos(a), yc + 0.4 * math.sin(a), z + 0.9),
                V(0.34 * math.cos(a), yc + 0.34 * math.sin(a), zt - 0.3)], [0.035, 0.03, 0.03], seg=8)
    deco(base, 'trim', g)
    anchor(fl, V(0, yc, z))
    scr(base, V(0.42, yc - 0.18, z + 0.13), V(0.5, 0, 0.87))
    scr(base, V(-0.42, yc + 0.18, z + 0.13), V(-0.5, 0, 0.87), min_cx=0.6)
    cl = Shape()
    ring_y(cl, V(0, 0, 0), 0.22, 0.4, 0.14, seg=24)
    for v in cl.bm.verts:   # stand the ring up: along z instead of y
        v.co = V(v.co.x, yc + v.co.z, zt - 0.34 + v.co.y)
    clamp = part('reactor_clamp', 'metal', cl)
    deco(clamp, 'glow', Shape().cyl(V(0, yc, zt - 0.265), 0.38, 0.01, seg=24))
    scr(clamp, V(0, yc - 0.31, zt - 0.27))
    scr(clamp, V(0, yc + 0.31, zt - 0.27), min_cx=0.8)
    # walkways on both sides at the middle deck's height, and coolant tanks underneath
    for s, nm in ((-1, 'left'), (1, 'right')):
        w, wp = deck(f'walkway_{nm}', 'deck', y0, y1, *SW, xmin=0.72, side=s)
        rail = Shape()
        for yy in steps(y0 + 0.15, y1 - 0.15, 4):
            rail.box((s * 0.74 - 0.015, yy - 0.015, SW[1] - 0.005), (s * 0.74 + 0.015, yy + 0.015, SW[1] + 0.3), 0.004)
        rail.box((s * 0.74 - 0.02, y0 + 0.12, SW[1] + 0.29), (s * 0.74 + 0.02, y1 - 0.12, SW[1] + 0.32), 0.006)
        deco(w, 'trim', rail)
        xm = s * (0.72 + min(hw(yc, SW[0]), hw(yc, SW[1])) - 0.05) / 2
        scr(w, V(xm, y0 + 0.4, SW[1]))
        scr(w, V(xm, y1 - 0.4, SW[1]))
        x = s * 1.05
        tk = part(f'coolant_tank_{nm}', 'metal', Shape().lathe([(0.2, z - 0.012), (0.24, z + 0.08), (0.24, z + 0.62), (0.18, z + 0.72), (0.1, z + 0.75)], center=V(x, yc, 0), seg=18), min_cx=0.3)
        deco(tk, 'plasma', Shape().cyl(V(x, yc, z + 0.38), 0.245, 0.06, seg=18), min_cx=0.3)
        anchor(fl, V(x, yc, z), min_cx=0.3)
        scr(tk, V(x, yc, z + 0.75), min_cx=0.3)
    return fl


# ===================================================================== surface detail =====================================================================
# Hatches, vents and rows of small windows give the ship its size: without them it reads as a toy. They're decoration
# (they block no screws), batched per panel and material (K.Details), and kept clear of the screws and of whatever
# stands on a panel (the SKIP zones, the blisters, the eyes, the nose cap).
# Mostly the panel's own colour (a hatch shows by its relief and the shading baked around it), now and then a darker one.
HATCH = {'hull': ('hull', 'hull', 'hull', 'hull_dark'), 'hull_light': ('hull_light', 'hull_light', 'hull_light', 'hull'),
         'hull_dark': ('hull_dark', 'hull_dark', 'hull_dark', 'frame')}


def hull_surf(y, t):
    return cpt(y, t * D2R), cnorm(y, t * D2R)


def details():
    D = K.Details(seed=11)
    avoid = K.screw_points()
    secs = {s[0]: (s[1], s[2]) for s in SECTIONS}
    blisters = [(sec, (secs[sec][0] + secs[sec][1]) / 2) for sec in ('fore', 'mid', 'aft', 'stern')]
    for sec, (y0, y1) in secs.items():
        for pn, t0, t1 in (P4 if sec == 'engine' else P6):
            p = PANELS[sec, pn]
            ya, yb = y0 + 0.14, y1 - 0.14
            if sec == 'head':
                ya = max(ya, -5.5)            # the nose cap covers the front of the head
            _, sb = K.Details.scale(hull_surf, (ya + yb) / 2, (t0 + t1) / 2)
            ta, tb = t0 + 0.14 / sb, t1 - 0.14 / sb

            def keep(y, t, sec=sec, pn=pn):
                if skipped(sec, pn, y, t):
                    return False
                if sec == 'head' and pn.startswith('upper') and -5.85 < y < -4.15:
                    return False              # the eyes
                for bs, ym in blisters:
                    if bs == sec and abs(y - ym) < 0.75 and min(abs(t - 40), abs(t - 140)) < 13:
                        return False
                return True
            area = (yb - ya) * (tb - ta) * sb
            D.scatter(p, hull_surf, ya, yb, ta, tb, int(area / 0.9), HATCH[p.active_material.name],
                      avoid=avoid, keep=keep, vent_mats=('frame', 'metal'), clusters=1 + (area > 3))
    # two rows of small windows along each side: the decks inside
    for sec in ('fore', 'mid', 'aft', 'stern'):
        y0, y1 = secs[sec]
        for pn, t in (('upper_right', 26), ('upper_left', 154), ('lower_right', -33), ('lower_left', 213)):
            D.window_row(PANELS[sec, pn], M['light'], M['canopy'], hull_surf, y0 + 0.16, y1 - 0.16, t, avoid=avoid)
    # the wings: hatches, and a flap line along the trailing edge
    for s, nm in ((1, 'right'), (-1, 'left')):
        for sg, u0, u1 in (('inner', 0.0, 0.46), ('outer', 0.46, 1.0)):
            for which, pname in (('top', f'wing_{nm}_{sg}_top'), ('bot', f'wing_{nm}_{sg}_bottom')):
                host = bpy.data.objects[pname]

                def surf(u, v, s=s, which=which):
                    return w_surf(s, u, v, which)
                D.patch(host, M['hull_dark'], surf, u0 + 0.03, u1 - 0.03, 0.83, 0.845, thick=0.01, nb=1)
                D.scatter(host, surf, u0 + 0.04 + (0.06 if sg == 'inner' else 0), u1 - 0.04, 0.12, 0.78, 4,
                          HATCH[host.active_material.name], avoid=avoid, keep=lambda u, v: u < 0.8, vent_mats=('frame', 'metal'))
    D.flush()


# ===================================================================== build it =====================================================================
hull()
ribs()
nose()
core, back = engine()
w_r = wing(1)
w_l = wing(-1)
wing_guns(1, w_r)
wing_guns(-1, w_l)
crest()
turret('turret_fore', -2.95, 'fore')
turret('turret_stern', 3.95, 'stern')
antennae()
keel_lance()
gravity_lift()
belly_cannons()
tail_fins()
bridge()
fore()
hangars()
reactor()
hull_screws()
details()

bpy.context.view_layer.update()
K.bake_shading()
os.makedirs(os.path.join(ROOT, 'games', 'unscrew', 'real'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'unscrew', 'carrier.blend'), compress=True)
K.export_glb(os.path.join(ROOT, 'games', 'unscrew', 'real', 'carrier.glb'))
parts = [o for o in bpy.data.objects if o.parent is None]
slots = [o for o in bpy.data.objects if o.name.startswith('screw')]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print(f'carrier: built {len(parts)} parts, {len(slots)} screw slots, {tris} triangles')
