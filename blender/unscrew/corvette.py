"""The corvette for Unscrew's realism mode: a small warship with a wide, flat bow like a hammerhead shark's head, a
long two-deck hull and an engine block with four thrusters. It floats: there's no ground, and screws sit on every
side, the bottom too (finalize() keeps screws facing down in realism mode). An original design.

Inside, from the bow: the bridge under a glass canopy (consoles, pilot seats, the captain's chair, a holo table),
a corridor through the neck, then two decks of three rooms each. Upper deck: crew quarters with a mess table, the
medbay, engineering. Lower deck: storage, the cargo hold over the loading ramp, and the hangar with two fighters
that leave through the hangar doors in the sides. At the back: the engine room with the reactor.

Builds the scene from scratch, saves blender/unscrew/corvette.blend and exports games/unscrew/real/corvette.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/corvette.py   (docs/UNSCREW-BLENDER.md)
In Blender: open the Scripting tab, open this file and press Run.

Once you shape corvette.blend by hand, the .blend is the source: export it with blender/unscrew/export.py instead
of running this again. Rules for parts, screws and proxies: unscrew_kit.py.

How it comes apart: turrets, pods, pads, fins and the mast sit on the hull plates and hide some of their screws.
The plates (top, sides, bottom) hide screws of the frame inside: the bulkheads, the deck edges, the keel. Every
room's furniture stands on its deck and hides the deck's screws, and the deck or the plate above blocks the
furniture's screws, so each deck empties from the top down, or from the side once the side plates are off.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(2187)
UP, DOWN = Vector((0, 0, 1)), Vector((0, 0, -1))
PX, NX, NY, PY = Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 1, 0))


def V(x, y, z):
    return Vector((x, y, z))


K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level).
M = {k: K.mat(k, *v) for k, v in {
    'hull': ('#cfd3d9', 0.45, 0.25), 'hull_dark': ('#8e959f', 0.5, 0.3), 'accent': ('#c2463b', 0.5, 0.1),
    'frame': ('#5f6772', 0.55, 0.4), 'deck': ('#79818c', 0.7, 0.2), 'deck_dark': ('#4e555f', 0.7, 0.2),
    'metal': ('#a9b0ba', 0.3, 0.8), 'gun': ('#3d434b', 0.4, 0.6), 'glass': ('#3a6b8a', 0.06, 0.35),
    'window': ('#bfeaff', 0.3, 0.0, 2.0), 'glow': ('#69d8ff', 0.4, 0.0, 4.0), 'reactor': ('#9ff6ff', 0.3, 0.0, 5.0),
    'nav_red': ('#ff4a3d', 0.4, 0.0, 3.0), 'nav_green': ('#4dff7a', 0.4, 0.0, 3.0), 'screen': ('#3ee6c4', 0.3, 0.0, 2.5),
    'hazard': ('#f2c230', 0.6, 0.1), 'rubber': ('#2b2e33', 0.9),
    'seat': ('#33465e', 0.8), 'bunk': ('#5b7a99', 0.9), 'linen': ('#eef2f5', 0.9), 'med': ('#f4f7f9', 0.4),
    'med_red': ('#d8433a', 0.6), 'crate': ('#c49a52', 0.7), 'crate_dark': ('#8e6c37', 0.75), 'barrel': ('#4f7d61', 0.55, 0.3),
    'container': ('#3f74b0', 0.55, 0.3), 'container_b': ('#d5822f', 0.55, 0.3), 'food': ('#e0a84f', 0.7),
    'plant': ('#5fae54', 0.8), 'pot': ('#c9764c', 0.7), 'fighter': ('#e8e4da', 0.45, 0.2), 'fighter_b': ('#e07a2f', 0.5, 0.2),
    'canopy': ('#24364d', 0.1, 0.4), 'droid': ('#f0f2f4', 0.35, 0.3), 'loader': ('#e9b632', 0.55, 0.3),
}.items()}

# ----- the plan (Blender axes: x across, -y the bow, z up; the camera starts at the bow's side) -----
# The midship: a long octagonal hull around a frame box (x within +-WI, z from Z_FB to Z_FT)
WO, WI, CH = 1.5, 1.33, 0.3      # outer half-width, frame half-width, chamfer of the octagon
ZB, ZTO = 0.9, 3.2               # bottom and top of the hull
Z_FB, Z_FT = 1.05, 3.04          # bottom and top of the frame box (keel underside, bulkhead tops)
KEEL = (1.05, 1.18)              # lower deck floor
MID = (2.08, 2.2)                # upper deck floor
RIBS = [-2.34, -0.73, 0.93, 2.54]          # bulkhead centres (0.12 thick)
SEAMS = [-2.4, -0.43, 1.23, 2.6]           # hull plate joints: 0.3 behind a bulkhead, so a plate covers it whole
ROOMS = [(RIBS[i] + 0.06, RIBS[i + 1] - 0.06) for i in range(3)]
# The engine block behind it: wider and taller
EY0, EY1 = 2.6, 4.32
EWO, EWI, ECH, EZB, EZTO, EZFB, EZFT = 1.8, 1.6, 0.35, 0.85, 3.25, 1.0, 3.09
EYW = 4.0                        # the back block the thrusters hang on, from here to EY1
# The bow: the hammer, and the neck between it and the midship
HY0, HY1 = -4.9, -3.6            # front and back of the hammer
HZ = (1.8, 2.5)                  # the hammer's core, between its bottom and top plates
NY0, NY1 = HY1, SEAMS[0]         # the neck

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


def xz(pts, y):
    return [V(x, y, z) for x, z in pts]


def xy(pts, z):
    return [V(x, y, z) for x, y in pts]


def clip_x(poly, x, keep_less):
    """Sutherland-Hodgman: the part of a 2D polygon [(x, y)] left (keep_less) or right of a vertical line."""
    out = []
    inside = (lambda p: p[0] <= x) if keep_less else (lambda p: p[0] >= x)
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        if inside(a):
            out.append(a)
        if inside(a) != inside(b):
            t = (x - a[0]) / (b[0] - a[0])
            out.append((x, a[1] + t * (b[1] - a[1])))
    return out


def strip(poly, x0, x1):
    return clip_x(clip_x(poly, x0, False), x1, True)


# ===================================================================== the hull =====================================================================
def section(tag, y0, y1, wo, wi, ch, zb, zto, zfb, zft, mat='hull'):
    """Hull plates around a frame box: a top and a bottom plate, and two side plates that wrap the chamfers.
    The plates reach 0.012 into the frame, so the frame's screws under them count as hidden."""
    wt = wo - ch
    top = part(f'{tag}_top', mat, Shape().box((-wt, y0, zft - 0.012), (wt, y1, zto), 0.02))
    bot = part(f'{tag}_bottom', mat, Shape().box((-wt, y0, zb), (wt, y1, zfb + 0.012), 0.02))
    sides = []
    for s in (-1, 1):
        poly = [(wt, zto), (wo, zto - ch), (wo, zb + ch), (wt, zb), (wt, zfb + 0.012), (wi - 0.012, zfb + 0.012),
                (wi - 0.012, zft - 0.012), (wt, zft - 0.012)]
        if s < 0:
            poly = [(-x, z) for x, z in reversed(poly)]
        sh = Shape().prism(xz(poly, y0), (0, y1 - y0, 0))
        sides.append(part(f'{tag}_side_{"left" if s < 0 else "right"}', mat, sh))
    return top, bot, sides


def plate_screws(p, pts, z, n):
    for x, y in pts:
        scr(p, V(x, y, z), n)


def side_screws(p, s, x, pts):
    for y, z in pts:
        scr(p, V(s * x, y, z), V(s, 0, 0))


def panel_lines(host, s_or_none, y0, y1, z0, z1, x=None, top=None, mat='hull_dark', step=0.55):
    """Thin grooves that split a plate into panels: across the plate every `step`."""
    g = Shape()
    y = y0 + step
    while y < y1 - 0.2:
        if top is not None:  # a horizontal plate at height top, from x -z0 to z0 (z0 is the half-width)
            g.box((-z0 + 0.05, y - 0.008, top - 0.004), (z0 - 0.05, y + 0.008, top + 0.004), 0.0)
        else:
            g.box((s_or_none * x - 0.004, y - 0.008, z0), (s_or_none * x + 0.004, y + 0.008, z1), 0.0)
        y += step
    return deco(host, mat, g)


def midship():
    """Three hull sections over the frame: the bulkheads, the decks and the keel, plus the plates."""
    secs = []
    wt = WO - CH
    for i in range(3):
        y0, y1 = SEAMS[i] + 0.002, SEAMS[i + 1] - 0.002
        top, bot, sides = section(f'hull{i}', y0, y1, WO, WI, CH, ZB, ZTO, Z_FB, Z_FT)
        secs.append((top, bot, sides))
        # top plate: a red band on the first one, grooves on all of them; screws near the corners
        panel_lines(top, None, y0, y1, wt, 0, top=ZTO, step=0.62)
        rails = Shape()
        for x in (-0.45, 0.45):
            rails.box((x - 0.06, y0 + 0.02, ZTO - 0.01), (x + 0.06, y1 - 0.02, ZTO + 0.045), 0.015)
        rails.box((-wt + 0.02, y1 - 0.09, ZTO - 0.01), (wt - 0.02, y1 - 0.01, ZTO + 0.03), 0.01)
        deco(top, 'hull_dark', rails)
        if i == 0:
            deco(top, 'accent', Shape().box((-wt + 0.12, y0 + 0.08, ZTO - 0.004), (wt - 0.12, y0 + 0.24, ZTO + 0.006), 0.0))
        ya, yb = y0 + 0.3, y1 - 0.3
        skip_mid = i in (0,)  # the dorsal turret sits in the middle of the first plate
        plate_screws(top, [(-0.85, ya), (0.85, ya), (-0.85, yb), (0.85, yb)] + ([] if skip_mid else [(0, (y0 + y1) / 2)]), ZTO, UP)
        for x in (-0.85, 0.85):  # more screws on the harder levels
            scr(top, V(x, (y0 + y1) / 2, ZTO), UP, min_cx=0.9)
        # bottom plate: screws facing down
        pts = [(-0.85, ya), (0.85, ya), (-0.85, yb), (0.85, yb)]
        if i == 1:
            pts.append((0, (y0 + y1) / 2))
        plate_screws(bot, pts, ZB, DOWN)
        for x in (-0.85, 0.85):
            scr(bot, V(x, (y0 + y1) / 2, ZB), DOWN, min_cx=0.9)
        # side plates: four screws on the flat, and lights
        for s, sp in zip((-1, 1), sides):
            side_screws(sp, s, WO, [(ya + 0.05, 1.5), (yb - 0.05, 1.5), (ya + 0.05, 2.6), (yb - 0.05, 2.6)])
            g = Shape()
            for zz in (1.2, 2.9):
                g.box((s * (WO - 0.004) - 0.004, y0 + 0.1, zz - 0.006), (s * (WO - 0.004) + 0.006, y1 - 0.1, zz + 0.006), 0.0)
            g.box((s * WO - 0.012, y1 - 0.09, 1.2), (s * WO + 0.02, y1 - 0.01, 2.9), 0.006)
            deco(sp, 'hull_dark', g)
            # portholes: a row for the upper deck, and one for the lower deck where there's no hangar door
            w = Shape()
            for zz, rows in ((2.62, True), (1.62, i < 2)):
                if not rows:
                    continue
                k = ya + 0.42
                while k < yb - 0.3:
                    w.cyl(V(s * WO, k, zz), 0.075, 0.03, axis=(1, 0, 0), seg=12)
                    k += 0.36
            deco(sp, 'window', w)
            if i == 2:  # the hangar doors, with hazard stripes around them
                d = Shape()
                d.box((s * WO - 0.008, y0 + 0.28, 1.27), (s * WO + 0.008, y1 - 0.28, 1.31), 0.0)
                d.box((s * WO - 0.008, y0 + 0.28, 1.95), (s * WO + 0.008, y1 - 0.28, 1.99), 0.0)
                d.box((s * WO - 0.008, y0 + 0.28, 1.27), (s * WO + 0.008, y0 + 0.32, 1.99), 0.0)
                d.box((s * WO - 0.008, y1 - 0.32, 1.27), (s * WO + 0.008, y1 - 0.28, 1.99), 0.0)
                deco(sp, 'hazard', d)
                dd = Shape()
                k = y0 + 0.5
                while k < y1 - 0.5:
                    dd.box((s * WO - 0.006, k - 0.006, 1.33), (s * WO + 0.006, k + 0.006, 1.93), 0.0)
                    k += 0.18
                deco(sp, 'hull_dark', dd)
            if i == 0:  # navigation lights at the front corners: red on the left, green on the right
                deco(sp, 'nav_red' if s < 0 else 'nav_green',
                     Shape().blob(V(s * 1.47, y0 + 0.12, 2.92), (0.05, 0.05, 0.05), seg=8, rings=4))
        if i == 1:  # the loading ramp under the cargo hold: ribbed, with two pistons
            r = Shape()
            k = y0 + 0.3
            while k < y1 - 0.25:
                r.box((-0.75, k - 0.025, ZB - 0.012), (0.75, k + 0.025, ZB + 0.004), 0.004)
                k += 0.16
            deco(bot, 'hull_dark', r)
            deco(bot, 'hazard', Shape().box((-0.8, y0 + 0.12, ZB - 0.006), (0.8, y0 + 0.2, ZB + 0.004), 0.0)
                 .box((-0.8, y1 - 0.2, ZB - 0.006), (0.8, y1 - 0.12, ZB + 0.004), 0.0))
    return secs


def bulkhead(i):
    """A wall across the frame, with a doorway on each deck."""
    y = RIBS[i]
    a, b = y - 0.06, y + 0.06
    sh = Shape()
    sh.box((-WI, a, Z_FB), (-0.34, b, Z_FT), 0.01)
    sh.box((0.34, a, Z_FB), (WI, b, Z_FT), 0.01)
    sh.box((-0.36, a + 0.003, Z_FB + 0.003), (0.36, b - 0.003, KEEL[1] + 0.005), 0.005)
    sh.box((-0.36, a + 0.003, KEEL[1] + 0.72), (0.36, b - 0.003, MID[1] + 0.005), 0.005)
    sh.box((-0.36, a + 0.003, MID[1] + 0.68), (0.36, b - 0.003, Z_FT - 0.003), 0.005)
    w = part(f'bulkhead{i}', 'frame', sh)
    # door frames in a darker metal
    df = Shape()
    for z0, z1 in ((KEEL[1], KEEL[1] + 0.72), (MID[1], MID[1] + 0.68)):
        for s in (-1, 1):
            df.box((s * 0.34 - 0.03, a - 0.012, z0), (s * 0.34 + 0.03, b + 0.012, z1), 0.004)
        df.box((-0.37, a - 0.012, z1 - 0.03), (0.37, b + 0.012, z1 + 0.03), 0.004)
    deco(w, 'deck_dark', df)
    if i in (1, 2):
        # under the plates: on the top, on both sides and underneath
        for x in (-0.85, 0.85):
            anchor(w, V(x, y, Z_FT))
            anchor(w, V(x, y, Z_FB), DOWN)
        for s in (-1, 1):
            anchor(w, V(s * WI, y, 1.6), V(s, 0, 0))
            anchor(w, V(s * WI, y, 2.65), V(s, 0, 0))
    elif i == 0:
        # the front bulkhead is the hull's face around the neck: open screws there
        for x in (-1.05, 1.05):
            scr(w, V(x, a, 1.4), NY)
            scr(w, V(x, a, 2.8), NY)
    else:
        # the back one faces the engine room
        for x in (-1.0, 1.0):
            scr(w, V(x, b, 1.55), PY)
            scr(w, V(x, b, 2.55), PY)
    return w


def decks():
    """Per room: the lower floor (on the keel) and the upper floor. Their screws sit under the plates and under the
    furniture."""
    lower, upper = [], []
    for i, (y0, y1) in enumerate(ROOMS):
        k = part(f'keel{i}', 'deck_dark', Shape().box((-WI, y0 + 0.002, KEEL[0]), (WI, y1 - 0.002, KEEL[1]), 0.01))
        m = part(f'deck{i}', 'deck', Shape().box((-WI, y0 + 0.002, MID[0]), (WI, y1 - 0.002, MID[1]), 0.01))
        for host, z1 in ((k, KEEL[1]), (m, MID[1])):
            g = Shape()
            x = -WI + 0.33
            while x < WI - 0.2:
                g.box((x - 0.006, y0 + 0.02, z1 - 0.003), (x + 0.006, y1 - 0.02, z1 + 0.003), 0.0)
                x += 0.33
            deco(host, 'deck_dark' if host is m else 'frame', g)
        ym = (y0 + y1) / 2
        # under the bottom plate (keel) and the side plates (decks)
        for x in (-0.45, 0.45):
            anchor(k, V(x, ym, KEEL[0]), DOWN)
        sy = {0: -1.5, 1: 0.3, 2: 1.9}[i]
        for s in (-1, 1):
            anchor(m, V(s * WI, sy, (MID[0] + MID[1]) / 2), V(s, 0, 0))
        lower.append(k)
        upper.append(m)
    return lower, upper


# ===================================================================== the bow =====================================================================
HAMMER = [(-0.9, HY0), (-2.45, HY0 + 0.1), (-2.8, HY0 + 0.4), (-2.8, HY1 - 0.3), (-2.5, HY1), (2.5, HY1), (2.8, HY1 - 0.3),
          (2.8, HY0 + 0.4), (2.45, HY0 + 0.1), (0.9, HY0)]


def hammer():
    """The wide, flat bow: a core on each side, with plates on top and underneath and a sensor pod at each tip;
    the bridge in the middle under its canopy."""
    cores = []
    for s, nm in ((-1, 'left'), (1, 'right')):
        poly = strip(HAMMER, 0.9, 3) if s > 0 else strip(HAMMER, -3, -0.9)
        # the polygon only covers y from HY0 to HY1 between the outline's points: close it along x = +-0.9
        poly = [p for p in poly]
        sh = Shape().prism(xy(poly, HZ[0]), (0, 0, HZ[1] - HZ[0]))
        c = part(f'hammer_{nm}', 'hull_dark', sh)
        # a row of lit windows along the front edge
        w = Shape()
        for k in range(5):
            x = s * (1.1 + k * 0.28)
            w.box((x - 0.08, HY0 + 0.1 * (abs(x) - 0.9) / 1.55 - 0.012, 2.12), (x + 0.08, HY0 + 0.1 * (abs(x) - 0.9) / 1.55 + 0.02, 2.2), 0.0)
        deco(c, 'window', w)
        cores.append(c)
        # under the top and bottom plates, and under the sensor pod at the tip
        for x in (1.35, 2.3):
            anchor(c, V(s * x, -4.25, HZ[1]))
            anchor(c, V(s * x, -4.25, HZ[0]), DOWN)
        anchor(c, V(s * 2.8, -4.25, 2.15), V(s, 0, 0))
        # top plates: inner and outer
        for k, (a, b) in enumerate(((0.9, 1.85), (1.85, 2.81))):
            pp = strip(HAMMER, a + 0.002, b) if s > 0 else strip(HAMMER, -b, -a - 0.002)
            tp = part(f'hammer_{nm}_top{k}', 'hull', Shape().prism(xy(pp, HZ[1] - 0.012), (0, 0, 0.162)))
            xm = s * (a + b) / 2
            if k == 1:
                deco(tp, 'accent', Shape().prism(xy(strip(HAMMER, 2.3, 2.6) if s > 0 else strip(HAMMER, -2.6, -2.3), HZ[1] + 0.146), (0, 0, 0.02)))
            scr(tp, V(xm, -4.6, HZ[1] + 0.15))
            scr(tp, V(xm, -3.9, HZ[1] + 0.15))
            if k == 1:  # on expert: a missile pod on each outer plate
                zt = HZ[1] + 0.15
                mp = Shape().box((xm - 0.26, -4.42, zt - 0.012), (xm + 0.26, -4.08, zt + 0.16), 0.03)
                mpp = part(f'missile_pod_{nm}', 'gun', mp, min_cx=1.0)
                tips = Shape()
                for dx in (-0.13, 0.13):
                    for dz in (0.05, 0.11):
                        tips.cyl(V(xm + dx, -4.43, zt + dz), 0.035, 0.05, axis=(0, 1, 0), seg=10, r2=0.0)
                deco(mpp, 'accent', tips, min_cx=1.0)
                scr(mpp, V(xm, -4.25, zt + 0.16), min_cx=1.0)
                anchor(tp, V(xm, -4.25, zt), min_cx=1.0)
        # the bottom plate of each side
        bp = part(f'hammer_{nm}_bottom', 'hull', Shape().prism(xy(strip(HAMMER, 0.902, 2.81) if s > 0 else strip(HAMMER, -2.81, -0.902), HZ[0] - 0.15), (0, 0, 0.162)))
        for x in (1.2, 1.85, 2.5):
            scr(bp, V(s * x, -4.5 if x != 1.85 else -3.95, HZ[0] - 0.15), DOWN)
        # the sensor pod: an eye at the tip
        pod = part(f'sensor_{nm}', 'hull_dark', Shape().blob(V(s * 2.92, -4.25, 2.15), (0.24, 0.5, 0.3), seg=18, rings=10))
        deco(pod, 'glow', Shape().blob(V(s * 3.12, -4.38, 2.17), (0.06, 0.16, 0.12), seg=12, rings=6))
        deco(pod, 'nav_red' if s < 0 else 'nav_green', Shape().blob(V(s * 2.98, -4.72, 2.15), (0.05, 0.05, 0.05), seg=8, rings=4))
        scr_on(pod, V(s * 3.2, -4.05, 2.22), V(s, 0, 0))
        scr_on(pod, V(s * 2.95, -3.9, 2.5), UP)
        scr_on(pod, V(s * 2.95, -3.9, 1.8), DOWN)
    return cores


def bridge():
    """The bridge in the middle of the hammer: floor, consoles, seats and a holo table, under a glass canopy."""
    zf = HZ[0] + 0.13
    fl = part('bridge_floor', 'deck', Shape().box((-0.898, HY0 + 0.002, HZ[0]), (0.898, HY1 - 0.002, zf), 0.01))
    anchor(fl, V(-0.45, -4.25, HZ[0]), DOWN)
    anchor(fl, V(0.45, -4.25, HZ[0]), DOWN)
    bp = part('bridge_bottom', 'hull', Shape().box((-0.898, HY0 + 0.002, HZ[0] - 0.15), (0.898, HY1 - 0.002, HZ[0] + 0.012), 0.02))
    deco(bp, 'accent', Shape().box((-0.5, HY0 + 0.1, HZ[0] - 0.156), (0.5, HY0 + 0.22, HZ[0] - 0.14), 0.0))
    scr(bp, V(-0.55, -3.85, HZ[0] - 0.15), DOWN)
    scr(bp, V(0.55, -3.85, HZ[0] - 0.15), DOWN)
    # the canopy: a glass shell from the hammer's front edge over the bridge, open at the sides (the cores close it)
    outer = [(HY1, HZ[1]), (HY1, 2.92), (-4.15, 2.97), (-4.66, 2.72), (HY0 - 0.02, 2.3), (HY0 - 0.02, zf - 0.004)]
    inner = [(HY0 + 0.07, zf - 0.004), (HY0 + 0.07, 2.27), (-4.62, 2.64), (-4.14, 2.89), (HY1 - 0.07, 2.85), (HY1 - 0.07, HZ[1])]
    prof = outer + inner
    can = Shape().prism([V(-0.898, y, z) for y, z in prof], (1.796, 0, 0))
    cp = part('canopy', 'glass', can)
    ribs = Shape()
    for x in (-0.87, -0.3, 0.3, 0.87):
        for (ya, za), (yb, zb) in zip(outer, outer[1:]):
            if za < zf + 0.05 and zb < zf + 0.05:
                continue
            n = Vector((0, zb - za, -(yb - ya))).normalized() * 0.02
            ribs.tube([V(x, ya, za) + n, V(x, yb, zb) + n], [0.03, 0.03], seg=8)
    deco(cp, 'hull', ribs)
    scr_on(cp, V(-0.62, -4.15, 3.1), UP)
    scr_on(cp, V(0.62, -4.15, 3.1), UP)
    scr_on(cp, V(0, -3.75, 3.1), UP)
    # inside: the console along the front, two pilot seats, the captain's chair and a holo table
    con = Shape().prism([V(x, y, zf - 0.012) for x, y in ((-0.82, -4.82), (0.82, -4.82), (0.82, -4.5), (-0.82, -4.5))], (0, 0, 0.3))
    cn = part('bridge_console', 'frame', con)
    deco(cn, 'screen', Shape().box((-0.7, -4.75, zf + 0.29), (-0.1, -4.56, zf + 0.296), 0.0).box((0.1, -4.75, zf + 0.29), (0.7, -4.56, zf + 0.296), 0.0))
    scr(cn, V(0, -4.6, zf + 0.288))
    anchor(fl, V(0, -4.66, zf))
    for x in (-0.45, 0.45):
        seat('pilot_seat', x, -4.25, zf, fl, 0.0)
    seat('captain_chair', 0, -3.9, zf, fl, 0.0, big=True)
    ht = Shape().lathe([(0.12, zf - 0.012), (0.08, zf + 0.25), (0.17, zf + 0.3), (0.17, zf + 0.34)], center=V(0.68, -3.85, 0), seg=18)
    h = part('holo_table', 'metal', ht, min_cx=0.3)
    deco(h, 'glow', Shape().cyl(V(0.68, -3.85, zf + 0.345), 0.13, 0.01, seg=18), min_cx=0.3)
    deco(h, 'screen', Shape().blob(V(0.68, -3.85, zf + 0.5), (0.09, 0.09, 0.09), seg=10, rings=6), min_cx=0.3)
    scr(h, V(0.72, -3.79, zf + 0.34), min_cx=0.3)
    return fl


def seat(name, x, y, z, host, min_cx, big=False):
    w = 0.17 if not big else 0.21
    sh = Shape().box((x - 0.17, y - 0.17, z - 0.012), (x + 0.17, y + 0.17, z + 0.24), 0.02)
    sh.box((x - w, y - w, z + 0.235), (x + w, y + w, z + 0.32), 0.03)
    sh.box((x - w, y + w - 0.08, z + 0.3), (x + w, y + w, z + (0.72 if big else 0.6)), 0.03)
    if big:
        for s in (-1, 1):
            sh.box((x + s * w - 0.05, y - w + 0.05, z + 0.3), (x + s * w + 0.03 * s, y + w - 0.05, z + 0.42), 0.02)
    st = part(name, 'seat', sh, min_cx=min_cx)
    deco(st, 'metal', Shape().box((x - 0.175, y - 0.175, z + 0.0), (x + 0.175, y + 0.175, z + 0.04), 0.01))
    scr(st, V(x, y - 0.06, z + 0.32))
    anchor(host, V(x, y, z))
    return st


def neck():
    """The corridor between the bridge and the midship, with a shell above and below."""
    zf = HZ[0] + 0.13
    y0, y1 = NY0 + 0.002, NY1 - 0.002
    sh = Shape().box((-0.6, y0, HZ[0]), (0.6, y1, zf), 0.01)
    for s in (-1, 1):
        sh.box((min(s * 0.5, s * 0.602), y0 + 0.003, HZ[0] + 0.003), (max(s * 0.5, s * 0.602), y1 - 0.003, 2.62), 0.01)
    core = part('neck', 'frame', sh)
    deco(core, 'deck_dark', Shape().box((-0.48, y0 + 0.05, zf - 0.003), (0.48, y1 - 0.05, zf + 0.004), 0.0))
    for s in (-1, 1):
        anchor(core, V(s * 0.53, (y0 + y1) / 2, 2.62))
        anchor(core, V(s * 0.3, (y0 + y1) / 2, HZ[0]), DOWN)
    scr(core, V(0, (y0 + y1) / 2, zf), min_cx=0.3)
    top_poly = [(-0.75, 2.608), (0.75, 2.608), (0.75, 2.72), (0.6, 2.84), (-0.6, 2.84), (-0.75, 2.72)]
    tp = part('neck_top', 'hull', Shape().prism(xz(top_poly, y0), (0, y1 - y0, 0)))
    deco(tp, 'accent', Shape().box((-0.3, y0 + 0.05, 2.836), (0.3, y1 - 0.05, 2.846), 0.0))
    scr(tp, V(-0.35, y0 + 0.3, 2.84))
    scr(tp, V(0.35, y1 - 0.3, 2.84))
    bpoly = [(-0.55, 1.63), (0.55, 1.63), (0.75, HZ[0] + 0.012), (-0.75, HZ[0] + 0.012)]
    bt = part('neck_bottom', 'hull', Shape().prism(xz(bpoly, y0), (0, y1 - y0, 0)))
    scr(bt, V(-0.3, y0 + 0.35, 1.63), DOWN)
    scr(bt, V(0.3, y1 - 0.35, 1.63), DOWN)
    # the sides of the corridor walls: plates
    for s in (-1, 1):
        sp = part(f'neck_side_{"left" if s < 0 else "right"}', 'hull',
                  Shape().box((s * 0.588 if s > 0 else -0.75, y0 + 0.004, HZ[0] + 0.02), (0.75 if s > 0 else -0.588, y1 - 0.004, 2.6), 0.015))
        scr(sp, V(s * 0.75, (y0 + y1) / 2, 2.2), V(s, 0, 0))
        deco(sp, 'window', Shape().box((s * 0.752 - 0.004, y0 + 0.15, 2.32), (s * 0.752 + 0.004, y0 + 0.42, 2.42), 0.0)
             .box((s * 0.752 - 0.004, y1 - 0.42, 2.32), (s * 0.752 + 0.004, y1 - 0.15, 2.42), 0.0))
        anchor(core, V(s * 0.6, (y0 + y1) / 2 + 0.3, 2.2), V(s, 0, 0))
    return core


# ===================================================================== the engine =====================================================================
THRUSTERS = [(-0.8, 1.55), (0.8, 1.55), (-0.8, 2.55), (0.8, 2.55)]


def engine():
    top, bot, sides = section('engine', EY0 + 0.002, EY1 - 0.002, EWO, EWI, ECH, EZB, EZTO, EZFB, EZFT, 'hull_dark')
    wt = EWO - ECH
    panel_lines(top, None, EY0, EY1, wt, 0, top=EZTO, step=0.43)
    plate_screws(top, [(-1.15, EY0 + 0.3), (1.15, EY0 + 0.3), (-1.15, EY1 - 0.3), (1.15, EY1 - 0.3)], EZTO, UP)
    plate_screws(bot, [(-0.4, EY0 + 0.3), (0.4, EY1 - 0.3), (-0.4, EY1 - 0.3), (0.4, EY0 + 0.3)], EZB, DOWN)
    deco(bot, 'hazard', Shape().box((-0.25, EY0 + 0.6, EZB - 0.006), (0.25, EY0 + 1.1, EZB + 0.004), 0.0))
    for s, sp in zip((-1, 1), sides):
        side_screws(sp, s, EWO, [(EY0 + 0.32, 1.35), (EY1 - 0.32, 1.35), (EY0 + 0.32, 2.75), (EY1 - 0.32, 2.75)])
        deco(sp, 'accent', Shape().box((s * EWO - 0.004, EY0 + 0.1, 2.0), (s * EWO + 0.006, EY1 - 0.1, 2.08), 0.0))
    # the floor and the back wall the thrusters hang on
    fl = part('engine_floor', 'deck_dark', Shape().box((-EWI, EY0 + 0.004, EZFB), (EWI, EYW - 0.002, EZFB + 0.13), 0.01))
    for x in (-0.6, 0.6):
        anchor(fl, V(x, 3.45, EZFB), DOWN)
    rw = Shape().box((-EWI, EYW, EZFB), (EWI, EY1 - 0.004, EZFT), 0.01)
    rear = part('engine_back', 'frame', rw)
    scr(rear, V(0, EY1 - 0.004, 2.05), PY)
    scr(rear, V(0, EY1 - 0.004, 1.25), PY)
    scr(rear, V(0, EY1 - 0.004, 2.85), PY)
    scr(rear, V(-1.45, EY1 - 0.004, 2.05), PY)
    scr(rear, V(1.45, EY1 - 0.004, 2.05), PY)
    ym = (EYW + EY1) / 2
    for s in (-1, 1):
        anchor(rear, V(s * EWI, ym, 1.5), V(s, 0, 0))
        anchor(rear, V(s * EWI, ym, 2.6), V(s, 0, 0))
    for x in (-0.9, 0.9):
        anchor(rear, V(x, ym, EZFT))
        anchor(rear, V(x, ym, EZFB), DOWN)
    # thrusters: a ring on the back wall, a bell, and a glowing mouth
    for k, (x, z) in enumerate(THRUSTERS):
        sh = Shape().cyl(V(x, EY1 + 0.14, z), 0.42, 0.28, axis=(0, 1, 0), seg=24)
        sh.cyl(V(x, EY1 + 0.45, z), 0.38, 0.36, axis=(0, 1, 0), seg=24, r2=0.44)
        t = part(f'thruster{k}', 'metal', sh)
        deco(t, 'glow', Shape().cyl(V(x, EY1 + 0.634, z), 0.34, 0.012, axis=(0, 1, 0), seg=24))
        deco(t, 'gun', Shape().cyl(V(x, EY1 + 0.29, z), 0.43, 0.05, axis=(0, 1, 0), seg=24))
        anchor(rear, V(x, EY1, z + 0.18), PY)
        upper = z > 2
        scr(t, V(x, EY1 + 0.2, z + (0.42 if upper else -0.42)), UP if upper else DOWN)
        scr(t, V(x + (0.42 if x > 0 else -0.42), EY1 + 0.2, z), V(1 if x > 0 else -1, 0, 0))
    # inside: the reactor and two generators
    zf = EZFB + 0.13
    re = Shape().lathe([(0.38, zf - 0.012), (0.42, zf + 0.12), (0.3, zf + 0.2), (0.3, 2.6), (0.42, 2.68), (0.38, 2.82)], center=V(0, 3.4, 0), seg=24)
    r = part('reactor', 'metal', re)
    rings = Shape()
    for zz in (1.55, 1.85, 2.15, 2.45):
        rings.cyl(V(0, 3.4, zz), 0.315, 0.1, seg=24)
    deco(r, 'reactor', rings)
    scr(r, V(0, 3.4, 2.82))
    scr_on(r, V(0, 2.9, 1.7), NY, min_cx=0.4)
    anchor(fl, V(0, 3.4, zf))
    for s in (-1, 1):
        x0, x1 = (0.72, 1.42) if s > 0 else (-1.42, -0.72)
        g = part(f'generator_{"left" if s < 0 else "right"}', 'frame', Shape().box((x0, 2.9, zf - 0.012), (x1, 3.95, zf + 0.75), 0.03))
        deco(g, 'glow', Shape().box((s * 1.07 - 0.15, 2.888, zf + 0.45), (s * 1.07 + 0.15, 2.9, zf + 0.6), 0.0))
        deco(g, 'hazard', Shape().box((x0 + 0.05, 2.885, zf + 0.1), (x1 - 0.05, 2.9, zf + 0.16), 0.0))
        scr(g, V(s * 1.07, 3.15, zf + 0.75))
        scr(g, V(s * 1.07, 3.7, zf + 0.75))
        scr(g, V(s * 1.42, 3.42, zf + 0.4), V(s, 0, 0))
        anchor(fl, V(s * 1.07, 3.42, zf))
    return top, bot, sides


# ===================================================================== on the hull =====================================================================
def turret(name, x, y, z, host, n):
    """A turret: a round base on a plate, and a gun with two barrels on the base. n is UP or DOWN."""
    d = n.z
    base = part(f'{name}_base', 'hull_dark', Shape().cyl(V(x, y, z + d * 0.07), 0.34, 0.15, seg=24))
    deco(base, 'accent', Shape().cyl(V(x, y, z + d * 0.145), 0.3, 0.012, seg=24))
    anchor(host, V(x, y, z), n)
    scr(base, V(x, y + 0.31, z + d * 0.145), n)
    zg = z + d * 0.145
    g = Shape().box((x - 0.16, y - 0.18, min(zg, zg + d * 0.22) - 0.012 * (d > 0)), (x + 0.16, y + 0.15, max(zg, zg + d * 0.22) + 0.012 * (d < 0)), 0.03)
    for s in (-1, 1):
        g.cyl(V(x + s * 0.1, y - 0.55, zg + d * 0.11), 0.035, 0.7, axis=(0, 1, 0), seg=10)
    gun = part(f'{name}_gun', 'gun', g)
    deco(gun, 'glow', Shape().box((x - 0.12, y - 0.185, zg + d * 0.12 - 0.03), (x + 0.12, y - 0.175, zg + d * 0.12 + 0.03), 0.0))
    scr(gun, V(x, y + 0.02, zg + d * 0.22), n)
    anchor(base, V(x, y - 0.015, zg), n)
    return base


def pad(name, x, y, z, host):
    """A landing pad folded under the hull: a foot on a short strut, screws facing down."""
    sh = Shape().box((x - 0.32, y - 0.32, z - 0.2), (x + 0.32, y + 0.32, z - 0.1), 0.03)
    sh.box((x - 0.2, y - 0.2, z - 0.105), (x + 0.2, y + 0.2, z + 0.012), 0.02)
    p = part(name, 'gun', sh)
    deco(p, 'hazard', Shape().box((x - 0.33, y - 0.05, z - 0.185), (x + 0.33, y + 0.05, z - 0.115), 0.0))
    anchor(host, V(x, y, z), DOWN)
    for dx in (-0.2, 0.2):
        scr(p, V(x + dx, y + dx, z - 0.2), DOWN)
    return p


def pod(name, s, y, z, host):
    """An escape pod docked on a side plate."""
    x0 = s * WO
    sh = Shape().cyl(V(x0 + s * 0.17, y, z), 0.26, 0.36, axis=(1, 0, 0), seg=20)
    sh.blob(V(x0 + s * 0.36, y, z), (0.12, 0.26, 0.26), seg=16, rings=8)
    p = part(name, 'hull', sh, min_cx=0.25)
    deco(p, 'accent', Shape().cyl(V(x0 + s * 0.2, y, z), 0.27, 0.05, axis=(1, 0, 0), seg=20))
    deco(p, 'window', Shape().blob(V(x0 + s * 0.46, y, z + 0.05), (0.02, 0.07, 0.05), seg=8, rings=4))
    anchor(host, V(x0, y, z), V(s, 0, 0), min_cx=0.25)
    scr_on(p, V(x0 + s * 0.3, y, z + 0.4), UP, min_cx=0.25)
    scr_on(p, V(x0 + s * 0.6, y - 0.1, z - 0.1), V(s, 0, 0), min_cx=0.25)
    return p


def fin(name, s, host):
    """A radiator fin on the side of the engine block."""
    x0 = s * EWO
    sh = Shape().box((min(x0, x0 + s * 0.2), 3.0, 1.88), (max(x0, x0 + s * 0.2), 4.0, 2.22), 0.02)
    sh.box((min(x0 + s * 0.19, x0 + s * 0.62), 3.05, 2.0), (max(x0 + s * 0.19, x0 + s * 0.62), 3.95, 2.1), 0.015)
    f = part(name, 'frame', sh)
    g = Shape()
    for k in range(5):
        yy = 3.15 + k * 0.17
        g.box((min(x0 + s * 0.22, x0 + s * 0.6), yy - 0.02, 2.098), (max(x0 + s * 0.22, x0 + s * 0.6), yy + 0.02, 2.106), 0.0)
    deco(f, 'glow', g)
    anchor(host, V(x0 - s * 0.0, 3.5, 2.05), V(s, 0, 0))
    scr(f, V(x0 + s * 0.45, 3.2, 2.1))
    scr(f, V(x0 + s * 0.45, 3.8, 2.0), DOWN)
    return f


def mast(host):
    x, y, z = -0.6, 2.95, EZTO
    sh = Shape().box((x - 0.2, y - 0.2, z - 0.012), (x + 0.2, y + 0.2, z + 0.14), 0.02)
    sh.cyl(V(x, y, z + 0.44), 0.045, 0.62, seg=10)
    sh.cyl(V(x, y, z + 0.6), 0.025, 0.4, axis=(1, 0, 0), seg=8)
    m = part('antenna', 'metal', sh, min_cx=0.2)
    deco(m, 'nav_red', Shape().blob(V(x, y, z + 0.77), (0.04, 0.04, 0.04), seg=8, rings=4))
    scr(m, V(x, y + 0.1, z + 0.14), min_cx=0.2)
    anchor(host, V(x, y, z), min_cx=0.2)
    x, y = 0.62, 2.98
    d = Shape().box((x - 0.2, y - 0.2, z - 0.012), (x + 0.2, y + 0.2, z + 0.14), 0.02)
    d.cyl(V(x, y, z + 0.2), 0.04, 0.14, seg=8)
    d.lathe([(0.04, z + 0.25), (0.2, z + 0.29), (0.3, z + 0.37), (0.28, z + 0.38), (0.05, z + 0.3)], center=V(x, y, 0), seg=20)
    dp = part('sensor_dish', 'hull', d, min_cx=0.2)
    scr(dp, V(x - 0.1, y + 0.1, z + 0.14), min_cx=0.2)
    anchor(host, V(x, y, z), min_cx=0.2)


# ===================================================================== the rooms =====================================================================
def box_part(name, mat, lo, hi, host, screws, bev=0.02, min_cx=0.0, anchor_at=None):
    lo, hi = Vector(lo), Vector(hi)
    p = part(name, mat, Shape().box((lo.x, lo.y, lo.z - 0.012), hi, bev), min_cx=min_cx)
    for x, y in screws:
        scr(p, V(x, y, hi.z), UP, min_cx=min_cx)
    if host is not None:
        a = anchor_at or ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2)
        anchor(host, V(a[0], a[1], lo.z), UP, min_cx=min_cx)
    return p


def crate(name, x, y, z, host, w=0.42, h=0.42, mat='crate', min_cx=0.0):
    p = box_part(name, mat, (x - w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z + h), host, [(x, y)], 0.025, min_cx)
    g = Shape()
    for s in (-1, 1):
        g.box((x - w / 2 - 0.006, y + s * (w / 2 - 0.05) - 0.02, z + 0.02), (x + w / 2 + 0.006, y + s * (w / 2 - 0.05) + 0.02, z + h - 0.02), 0.0)
    g.box((x - w / 2 - 0.006, y - w / 2 + 0.03, z + h / 2 - 0.02), (x + w / 2 + 0.006, y + w / 2 - 0.03, z + h / 2 + 0.02), 0.0)
    deco(p, 'crate_dark', g)
    return p


def barrel(name, x, y, z, host, r=0.19, h=0.5, min_cx=0.0):
    sh = Shape().lathe([(r * 0.9, z - 0.012), (r, z + 0.05), (r, z + h - 0.05), (r * 0.9, z + h)], center=V(x, y, 0), seg=16)
    p = part(name, 'barrel', sh, min_cx=min_cx)
    deco(p, 'hazard', Shape().cyl(V(x, y, z + h * 0.62), r + 0.004, 0.06, seg=16))
    scr(p, V(x, y, z + h), min_cx=min_cx)
    anchor(host, V(x, y, z), min_cx=min_cx)
    return p


def crew_quarters(z, fl):
    y0, y1 = ROOMS[0]
    # a bunk bed against the left side
    sh = Shape()
    for x in (-1.28, -0.58):
        for y in (y0 + 0.05, y0 + 0.95):
            sh.box((x - 0.035, y - 0.035, z - 0.012), (x + 0.035, y + 0.035, z + 0.6), 0.008)
    sh.box((-1.3, y0 + 0.02, z - 0.012), (-0.56, y0 + 0.98, z + 0.18), 0.015)
    sh.box((-1.3, y0 + 0.02, z + 0.2), (-0.56, y0 + 0.98, z + 0.26), 0.01)
    sh.box((-1.3, y0 + 0.02, z + 0.48), (-0.56, y0 + 0.98, z + 0.54), 0.01)
    bunk = part('bunk_bed', 'frame', sh)
    deco(bunk, 'bunk', Shape().box((-1.26, y0 + 0.06, z + 0.26), (-0.6, y0 + 0.94, z + 0.33), 0.03))
    deco(bunk, 'linen', Shape().blob(V(-0.93, y0 + 0.18, z + 0.36), (0.25, 0.09, 0.05), seg=10, rings=5))
    scr(bunk, V(-1.05, y0 + 0.62, z + 0.54))
    anchor(fl, V(-0.93, y0 + 0.5, z))
    bl = part('bunk_blanket', 'bunk', Shape().box((-1.26, y0 + 0.06, z + 0.528), (-0.6, y0 + 0.94, z + 0.68), 0.04), min_cx=0.2)
    deco(bl, 'linen', Shape().blob(V(-0.93, y0 + 0.18, z + 0.7), (0.25, 0.09, 0.05), seg=10, rings=5), min_cx=0.2)
    scr(bl, V(-0.85, y0 + 0.6, z + 0.68), min_cx=0.2)
    anchor(bunk, V(-0.8, y0 + 0.3, z + 0.54), min_cx=0.2)
    # lockers along the front wall, a mess table with two benches, a plant
    lk = box_part('lockers', 'frame', (0.15, y0 + 0.01, z), (1.3, y0 + 0.33, z + 0.66), fl, [(0.42, y0 + 0.17), (1.02, y0 + 0.17)])
    g = Shape()
    for k in range(4):
        xx = 0.3 + k * 0.29
        g.box((xx - 0.12, y0 + 0.328, z + 0.08), (xx + 0.12, y0 + 0.34, z + 0.6), 0.0)
    deco(lk, 'hull_dark', g)
    deco(lk, 'screen', Shape().box((0.33, y0 + 0.339, z + 0.45), (0.38, y0 + 0.345, z + 0.5), 0.0))
    t = Shape().box((0.1, y1 - 0.8, z + 0.38), (1.0, y1 - 0.4, z + 0.43), 0.02).cyl(V(0.55, y1 - 0.6, z + 0.19), 0.06, 0.4, seg=10)
    t.cyl(V(0.55, y1 - 0.6, z + 0.01), 0.2, 0.03, seg=14)
    tb = part('mess_table', 'metal', t)
    scr(tb, V(0.22, y1 - 0.6, z + 0.43))
    food = part('meal_trays', 'food', Shape().box((0.62, y1 - 0.78, z + 0.42), (0.92, y1 - 0.58, z + 0.46), 0.01), min_cx=0.35)
    deco(food, 'med_red', Shape().blob(V(0.77, y1 - 0.68, z + 0.48), (0.05, 0.05, 0.03), seg=8, rings=4), min_cx=0.35)
    scr(food, V(0.82, y1 - 0.68, z + 0.46), min_cx=0.35)
    for k, y in enumerate((y1 - 0.98, y1 - 0.2)):
        b = Shape().box((0.15, y - 0.1, z + 0.22), (0.95, y + 0.1, z + 0.27), 0.02).box((0.5, y - 0.04, z - 0.012), (0.6, y + 0.04, z + 0.23), 0.01)
        bp = part('mess_bench', 'seat', b)
        scr(bp, V(0.25 + 0.5 * k, y, z + 0.27))
    pl = part('plant', 'pot', Shape().lathe([(0.17, z - 0.012), (0.19, z + 0.22), (0.2, z + 0.24)], center=V(-0.25, y1 - 0.25, 0), seg=14), min_cx=0.4)
    leaves = Shape()
    for k in range(6):
        a = k * 1.05
        leaves.blob(V(-0.25 + 0.09 * math.cos(a), y1 - 0.25 + 0.09 * math.sin(a), z + 0.36 + 0.03 * (k % 2)), (0.09, 0.09, 0.12), seg=8, rings=5)
    deco(pl, 'plant', leaves, min_cx=0.4)
    scr(pl, V(-0.25, y1 - 0.38, z + 0.24), min_cx=0.4)
    anchor(fl, V(-0.25, y1 - 0.25, z), min_cx=0.4)


def medbay(z, fl):
    y0, y1 = ROOMS[1]
    for s in (-1, 1):
        x0, x1 = (0.6, 1.26) if s > 0 else (-1.24, -0.6)
        bed = Shape().box((x0, y0 + 0.15, z + 0.3), (x1, y1 - 0.3, z + 0.38), 0.02)
        bed.box(((x0 + x1) / 2 - 0.18, (y0 + y1) / 2 - 0.3, z - 0.012), ((x0 + x1) / 2 + 0.18, (y0 + y1) / 2 + 0.2, z + 0.31), 0.02)
        b = part(f'med_bed_{"left" if s < 0 else "right"}', 'med', bed)
        scr(b, V((x0 + x1) / 2, y1 - 0.33, z + 0.38))
        anchor(fl, V((x0 + x1) / 2, (y0 + y1) / 2 - 0.05, z))
        sheet = part(f'med_sheet_{"left" if s < 0 else "right"}', 'linen', Shape().box((x0 + 0.04, y0 + 0.4, z + 0.368), (x1 - 0.04, y1 - 0.56, z + 0.42), 0.02), min_cx=0.15)
        deco(sheet, 'linen', Shape().blob(V((x0 + x1) / 2, y0 + 0.28, z + 0.43), (0.25, 0.1, 0.05), seg=10, rings=5), min_cx=0.15)
        scr(sheet, V((x0 + x1) / 2, (y0 + y1) / 2 - 0.15, z + 0.42), min_cx=0.15)
    # a scanner arch over the left bed
    a = Shape()
    for x in (-1.29, -0.55):
        a.box((x - 0.035, -0.12, z - 0.012), (x + 0.035, 0.02, z + 0.64), 0.01)
    a.box((-1.33, -0.14, z + 0.58), (-0.51, 0.04, z + 0.64), 0.015)
    sc = part('scanner', 'med', a, min_cx=0.1)
    deco(sc, 'glow', Shape().box((-1.2, -0.11, z + 0.572), (-0.64, 0.01, z + 0.582), 0.0), min_cx=0.1)
    scr(sc, V(-0.92, -0.05, z + 0.64), min_cx=0.1)
    # a cabinet with a red cross against the back wall, and a little round med droid
    cb = box_part('med_cabinet', 'med', (-0.42, y1 - 0.36, z), (0.42, y1 - 0.02, z + 0.62), fl, [(-0.27, y1 - 0.19), (0.27, y1 - 0.19)])
    deco(cb, 'med_red', Shape().box((-0.04, y1 - 0.372, z + 0.3), (0.04, y1 - 0.36, z + 0.5), 0.0).box((-0.1, y1 - 0.372, z + 0.36), (0.1, y1 - 0.36, z + 0.44), 0.0))
    dr = Shape().blob(V(0, -0.1, z + 0.33), (0.17, 0.17, 0.18), seg=16, rings=8)
    dr.cyl(V(0, -0.1, z + 0.064), 0.18, 0.152, seg=16)
    d = part('med_droid', 'droid', dr, min_cx=0.3)
    deco(d, 'glow', Shape().blob(V(0, -0.26, z + 0.38), (0.03, 0.05, 0.04), seg=8, rings=4), min_cx=0.3)
    deco(d, 'med_red', Shape().blob(V(0, -0.1, z + 0.5), (0.06, 0.06, 0.03), seg=8, rings=4), min_cx=0.3)
    scr_on(d, V(0.05, -0.05, z + 0.6), UP, min_cx=0.3)
    anchor(fl, V(0, -0.1, z), min_cx=0.3)


def engineering(z, fl):
    y0, y1 = ROOMS[2]
    con = Shape().box((-1.0, y1 - 0.36, z - 0.012), (1.0, y1 - 0.01, z + 0.55), 0.02)
    con.prism([V(x, y, z + 0.54) for x, y in ((-1.0, y1 - 0.36), (1.0, y1 - 0.36), (1.0, y1 - 0.01), (-1.0, y1 - 0.01))], (0, 0, 0.11))
    c = part('engine_console', 'frame', con)
    g = Shape()
    for k in range(4):
        xx = -0.72 + k * 0.48
        g.box((xx - 0.18, y1 - 0.372, z + 0.3), (xx + 0.18, y1 - 0.36, z + 0.52), 0.0)
    deco(c, 'screen', g)
    scr(c, V(-0.5, y1 - 0.185, z + 0.65))
    scr(c, V(0.5, y1 - 0.185, z + 0.65))
    anchor(fl, V(0, y1 - 0.185, z))
    bench = Shape().box((-1.3, y0 + 0.15, z + 0.4), (-0.6, y0 + 0.85, z + 0.46), 0.015)
    for x in (-1.25, -0.65):
        for y in (y0 + 0.2, y0 + 0.8):
            bench.box((x - 0.03, y - 0.03, z - 0.012), (x + 0.03, y + 0.03, z + 0.41), 0.006)
    wb = part('work_bench', 'metal', bench)
    scr(wb, V(-0.75, y0 + 0.75, z + 0.46))
    tb = part('toolbox', 'med_red', Shape().box((-1.2, y0 + 0.2, z + 0.448), (-0.85, y0 + 0.55, z + 0.6), 0.02), min_cx=0.3)
    deco(tb, 'gun', Shape().box((-1.1, y0 + 0.36, z + 0.6), (-0.95, y0 + 0.39, z + 0.64), 0.005), min_cx=0.3)
    scr(tb, V(-1.03, y0 + 0.31, z + 0.6), min_cx=0.3)
    anchor(wb, V(-1.03, y0 + 0.37, z + 0.46), min_cx=0.3)
    crate('spare_parts', 0.85, y0 + 0.35, z, fl, 0.48, 0.42, 'container_b')
    crate('spare_parts', 0.85, y0 + 0.35, z + 0.42, None, 0.36, 0.22, 'container_b', min_cx=0.5)


def storage(z, fl):
    y0, y1 = ROOMS[0]
    sh = Shape()
    for y in (y0 + 0.08, y1 - 0.08):
        for x in (-1.28, -0.88):
            sh.box((x - 0.03, y - 0.03, z - 0.012), (x + 0.03, y + 0.03, z + 0.72), 0.006)
    for zz in (0.02, 0.36, 0.7):
        sh.box((-1.31, y0 + 0.05, z + zz), (-0.85, y1 - 0.05, z + zz + 0.04), 0.008)
    rack = part('shelf_rack', 'frame', sh)
    b = Shape()
    for k in range(4):
        yy = y0 + 0.28 + k * 0.32
        b.box((-1.26, yy - 0.12, z + 0.06), (-0.92, yy + 0.12, z + 0.3), 0.015)
        if k % 2 == 0:
            b.box((-1.24, yy - 0.1, z + 0.4), (-0.94, yy + 0.1, z + 0.6), 0.015)
    deco(rack, 'crate', b)
    scr(rack, V(-1.08, y0 + 0.4, z + 0.74))
    scr(rack, V(-1.08, y1 - 0.4, z + 0.74))
    barrel('fuel_barrel', 0.95, y0 + 0.25, z, fl)
    barrel('fuel_barrel', 0.95, y0 + 0.78, z, fl, min_cx=0.2)
    crate('crate', 0.05, y1 - 0.35, z, fl, 0.5, 0.45)
    crate('crate', 0.05, y1 - 0.35, z + 0.45, None, 0.4, 0.3, min_cx=0.35)
    crate('crate', 0.55, y1 - 0.28, z, fl, 0.4, 0.3, min_cx=0.15)


def cargo(z, fl):
    y0, y1 = ROOMS[1]
    for k, (x0, x1, mat) in enumerate(((-1.28, -0.3, 'container'), (-0.25, 0.6, 'container_b'))):
        ya, yb = (y0 + 0.08, y1 - 0.62) if k == 0 else (y0 + 0.62, y1 - 0.08)
        c = box_part('container', mat, (x0, ya, z), (x1, yb, z + 0.62), fl, [(x0 + 0.22, ya + 0.22), (x1 - 0.22, yb - 0.22)])
        g = Shape()
        xx = x0 + 0.1
        while xx < x1 - 0.05:
            g.box((xx - 0.015, ya - 0.008, z + 0.04), (xx + 0.015, yb + 0.008, z + 0.58), 0.0)
            xx += 0.12
        deco(c, 'hull_dark', g)
    # the loader: a small yellow lifter with its forks raised
    x, y = 0.9, y0 + 0.65
    body = Shape().box((x - 0.25, y - 0.2, z - 0.012), (x + 0.25, y + 0.35, z + 0.42), 0.04)
    body.box((x - 0.2, y + 0.05, z + 0.41), (x + 0.2, y + 0.3, z + 0.62), 0.03)
    for dx in (-0.2, 0.2):
        for dy in (-0.1, 0.25):
            body.cyl(V(x + dx, y + dy, z + 0.07), 0.08, 0.08, axis=(1, 0, 0), seg=12)
    ld = part('cargo_loader', 'loader', body)
    deco(ld, 'canopy', Shape().box((x - 0.16, y + 0.03, z + 0.45), (x + 0.16, y + 0.05, z + 0.58), 0.0))
    scr(ld, V(x, y + 0.2, z + 0.62))
    scr(ld, V(x, y + 0.35, z + 0.25), PY)
    anchor(fl, V(x, y + 0.08, z))
    forks = Shape().box((x - 0.24, y - 0.29, z + 0.05), (x + 0.24, y - 0.21, z + 0.72), 0.01)
    for dx in (-0.14, 0.14):
        forks.box((x + dx - 0.04, y - 0.62, z + 0.18), (x + dx + 0.04, y - 0.25, z + 0.22), 0.005)
    fk = part('loader_forks', 'gun', forks, min_cx=0.2)
    scr(fk, V(x, y - 0.25, z + 0.72), min_cx=0.2)


def fighter(name, s, y, z, host):
    """A small fighter in the hangar, its nose to the hangar door on its side: a fuselage and a pair of wings."""
    x0, x1 = s * 0.18, s * 1.12   # tail and nose
    lo, hi = min(x0, x1), max(x0, x1)
    fu = Shape().prism([V(x, y + w, z + 0.06) for x, w in ((x0, -0.2), (x1 - s * 0.25, -0.17), (x1, -0.04), (x1, 0.04), (x1 - s * 0.25, 0.17), (x0, 0.2))]
                       if s > 0 else [V(x, y + w, z + 0.06) for x, w in ((x0, 0.2), (x1 - s * 0.25, 0.17), (x1, 0.04), (x1, -0.04), (x1 - s * 0.25, -0.17), (x0, -0.2))],
                       (0, 0, 0.24), bev=0.03)
    fu.box((min(s * 0.28, s * 0.87), y - 0.19, z - 0.012), (max(s * 0.28, s * 0.87), y + 0.19, z + 0.07), 0.01)  # the belly, on its skids
    f = part(f'{name}', 'fighter', fu)
    deco(f, 'canopy', Shape().blob(V(s * 0.78, y, z + 0.3), (0.2, 0.1, 0.08), seg=14, rings=7))
    deco(f, 'glow', Shape().box((x0 - s * 0.012, y - 0.1, z + 0.12), (x0 + s * 0.004, y + 0.1, z + 0.22), 0.0))
    deco(f, 'fighter_b', Shape().box((s * 0.98 - 0.04, y - 0.1, z + 0.297), (s * 0.98 + 0.04, y + 0.1, z + 0.305), 0.0))
    scr(f, V(s * 0.45, y, z + 0.3))
    scr(f, V(x1, y, z + 0.18), V(s, 0, 0))
    anchor(host, V(s * 0.55, y, z))
    wg = Shape().prism([V(s * x, y + w, z + 0.14) for x, w in ((0.3, -0.58), (0.62, -0.58), (0.78, -0.12), (0.78, 0.12), (0.62, 0.58), (0.3, 0.58))], (0, 0, 0.05))
    for w in (-0.58, 0.58):
        wg.cyl(V(s * 0.56, y + w, z + 0.165), 0.035, 0.5, axis=(1, 0, 0), seg=8)
    wp = part(f'{name}_wings', 'fighter_b', wg)
    scr(wp, V(s * 0.46, y - 0.4, z + 0.19))
    scr(wp, V(s * 0.46, y + 0.4, z + 0.19))
    return f


def hangar(z, fl):
    y0, y1 = ROOMS[2]
    ym = (y0 + y1) / 2
    fighter('fighter_left', -1, ym, z, fl)
    fighter('fighter_right', 1, ym, z, fl)
    # guide lines on the floor
    g = Shape()
    for s in (-1, 1):
        g.box((s * 0.2 if s > 0 else -1.3, ym - 0.66, z - 0.002), (1.3 if s > 0 else -0.2, ym - 0.62, z + 0.004), 0.0)
        g.box((s * 0.2 if s > 0 else -1.3, ym + 0.62, z - 0.002), (1.3 if s > 0 else -0.2, ym + 0.66, z + 0.004), 0.0)
    deco(fl, 'hazard', g)
    cart = Shape().box((-0.17, y0 + 0.06, z - 0.012), (0.17, y0 + 0.4, z + 0.36), 0.03)
    cart.cyl(V(0, y0 + 0.23, z + 0.48), 0.09, 0.16, seg=12)
    p = part('fuel_cart', 'barrel', cart, min_cx=0.45)
    scr(p, V(0, y0 + 0.23, z + 0.56), min_cx=0.45)
    anchor(fl, V(0, y0 + 0.23, z), min_cx=0.45)


# ===================================================================== build it =====================================================================
secs = midship()
for i in range(4):
    bulkhead(i)
lower, upper = decks()
hammer()
bridge()
neck()
etop, ebot, esides = engine()
crew_quarters(MID[1], upper[0])
medbay(MID[1], upper[1])
engineering(MID[1], upper[2])
storage(KEEL[1], lower[0])
cargo(KEEL[1], lower[1])
hangar(KEEL[1], lower[2])
# on the hull
turret('turret_top', 0, (SEAMS[0] + SEAMS[1]) / 2, ZTO, secs[0][0], UP)
turret('turret_back', 0, 3.7, EZTO, etop, UP)
turret('turret_belly', 0, (SEAMS[0] + SEAMS[1]) / 2, ZB, secs[0][1], DOWN)
pad('landing_pad', 0, -4.25, HZ[0] - 0.15, bpy.data.objects['bridge_bottom'])
pad('landing_pad', -0.95, 3.5, EZB, ebot)
pad('landing_pad', 0.95, 3.5, EZB, ebot)
pod('escape_pod', -1, -1.4, 2.35, secs[0][2][0])
pod('escape_pod', 1, -1.4, 2.35, secs[0][2][1])
fin('radiator_left', -1, esides[0])
fin('radiator_right', 1, esides[1])
mast(etop)

bpy.context.view_layer.update()
os.makedirs(os.path.join(ROOT, 'games', 'unscrew', 'real'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'unscrew', 'corvette.blend'), compress=True)
K.export_glb(os.path.join(ROOT, 'games', 'unscrew', 'real', 'corvette.glb'))
parts = [o for o in bpy.data.objects if o.parent is None]
slots = [o for o in bpy.data.objects if o.name.startswith('screw')]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print(f'corvette: built {len(parts)} parts, {len(slots)} screw slots, {tris} triangles')
