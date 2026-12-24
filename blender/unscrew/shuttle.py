"""The space shuttle for Unscrew's realism mode. It takes the place of the 3D view's rocket (genRocket): the whole launch
stack, two minutes into its flight at the edge of space. A black and white orbiter rides on a big orange tank between two
solid rocket boosters. An original ship, the Horizon, a bit chunkier than the real ones so that screws fit on it.

Nothing is static: it flies, every part comes off, and there are screws all the way round, underneath too.

Builds the scene from scratch, saves blender/unscrew/shuttle.blend and exports games/unscrew/real/shuttle.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/shuttle.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the boosters can go first, from the outside in. They block the tank's screws, and the tank blocks the
black belly of the orbiter. The orbiter's own top and sides are free from the start: under the payload doors lies a space
telescope with a robot arm beside it, under the cabin roof sit two astronauts, and the engine room is behind the aft panels.

No deadlocks: the tank and the boosters have no screw that points at the orbiter, and the boosters none that points at the
tank. So boosters < tank < belly, always.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1981)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
FRONT, BACK, DOWN = V(0, -1, 0), V(0, 1, 0), V(0, 0, -1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'white': ('#f1f0ec', 0.55), 'blanket': ('#e2e3e4', 0.8), 'black': ('#33363d', 0.6), 'tile_a': ('#3f434b', 0.6), 'tile_b': ('#292b31', 0.6), 'tile_w': ('#d9dbdd', 0.6),
    'rcc': ('#6f747c', 0.45, 0.15), 'accent': ('#2456b8', 0.45), 'accent_b': ('#d8342f', 0.45), 'ink': ('#22252c', 0.5), 'line': ('#b3b7bc', 0.7),
    'tank': ('#d07a35', 0.85), 'tank_b': ('#b9642a', 0.85), 'tank_in': ('#cfd6c0', 0.35, 0.3), 'tank_rib': ('#9fb07a', 0.45, 0.2),
    'booster': ('#ecebe6', 0.5), 'booster_b': ('#c9ccd1', 0.5, 0.1), 'fuel': ('#8c7a72', 0.9), 'band': ('#2b2e35', 0.55),
    'metal': ('#aab0b9', 0.35, 0.5), 'steel': ('#7d848f', 0.45, 0.45), 'dark': ('#3b3f48', 0.5, 0.3), 'nozzle': ('#8b8580', 0.35, 0.55), 'copper': ('#c27a45', 0.35, 0.6),
    'gold': ('#e3b34a', 0.3, 0.55), 'foil': ('#d9dde3', 0.22, 0.55), 'solar': ('#22397a', 0.25, 0.25), 'frame': ('#8fa088', 0.55, 0.2), 'liner': ('#dfe1e3', 0.85),
    'glass': ('#1b2b40', 0.08, 0.3), 'visor': ('#c98f2c', 0.12, 0.6), 'suit': ('#f0742a', 0.8), 'seat': ('#4a5261', 0.8), 'panel': ('#565d69', 0.6), 'rubber': ('#26282d', 0.9),
    'glow': ('#7fd4ff', 0.4, 0.0, 3.0), 'fire': ('#ffb04a', 0.4, 0.0, 4.0), 'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'led_a': ('#61f0a0', 0.4, 0.0, 2.0), 'led_b': ('#ff6a4a', 0.4, 0.0, 2.0),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
BEV = 0.022


def paint(host, m, sh, min_cx=0.0, smooth=False):
    """Skin (K.skin) as decoration: it keeps its own normals and casts no smudge."""
    if not sh.bm.verts:
        return None
    o = K.decor(K.mesh_obj(B.uname(f'{host.name}-{m}'), sh.bm, B.M[m], smooth=smooth), host, min_cx)
    o['decal'] = 1
    return o


# ===================================================================== the plan =====================================================================
# The stack stands along z. Tank and boosters: around vertical axes. The orbiter hangs in front of the tank (-y) with its back
# to the camera; its own axes are u (from the nose down to the tail), x, and h (from the belly up, which is -y in the world).
ZN, YB = 10.95, -1.66           # the orbiter's nose; the plane of its belly
RT, SHELL = 1.3, 0.16           # the tank's radius and the thickness of its foam
BX, RB = 2.05, 0.6              # the boosters' axes and radius
T = 0.16                        # thickness of the orbiter's skin


def O(u, x, h):
    return V(x, YB - h, ZN - u)


UP_O = FRONT                    # "up" for somebody standing in the orbiter
# u, half-width, belly, spring line of the round top, top, radius of the belly's corners
HULL = K.Curve([(0.0, 0.12, 0.40, 0.50, 0.60, 0.08), (0.25, 0.36, 0.22, 0.48, 0.78, 0.16), (0.6, 0.54, 0.11, 0.52, 0.95, 0.2), (1.2, 0.72, 0.03, 0.62, 1.15, 0.22),
                (1.6, 0.8, 0.005, 0.7, 1.27, 0.22), (2.2, 0.855, 0.0, 0.82, 1.86, 0.2), (2.75, 0.86, 0.0, 0.85, 1.95, 0.2), (7.2, 0.86, 0.0, 0.85, 1.95, 0.2),
                (7.8, 0.93, 0.0, 0.88, 1.95, 0.2), (9.1, 0.95, 0.0, 0.9, 1.95, 0.2)])


def hull(u, t, off=0.0):
    """The orbiter's skin at u and t, shrunk by off. t in degrees: 0 to 180 over the round top from right to left, 180 to 200 down
    the left wall, 200 to 225 its corner, 225 to 315 the belly, then the right corner and the right wall."""
    w, bot, hs, top, rb = HULL(u)
    w, bot, top, rb = w - off, bot + off, top - off, max(0.03, rb - off)
    t %= 360
    if t <= 180:
        return O(u, w * math.cos(t * D2R), hs + (top - hs) * math.sin(t * D2R))
    s = -1 if t < 270 else 1
    k = t - 180 if s < 0 else 360 - t          # 0 at the spring line, 90 in the middle of the belly
    if k <= 20:
        return O(u, s * w, hs + (bot + rb - hs) * k / 20)
    if k <= 45:
        a = (k - 20) / 25 * math.pi / 2
        return O(u, s * (w - rb + rb * math.cos(a)), bot + rb - rb * math.sin(a))
    return O(u, s * (w - rb) * (90 - k) / 45, bot)


def hsurf(u, t, off=0.0):
    """(point, normal) on the skin."""
    a = hull(u + 0.004, t, off) - hull(u - 0.004, t, off)
    b = hull(u, t + 0.25, off) - hull(u, t - 0.25, off)
    n = a.cross(b).normalized()
    p = hull(u, t, off)
    c = O(u, 0, HULL(u)[2])
    return p, (n if n.dot(p - c) > 0 else -n)


def hull_panel(name, m, u0, u1, t0, t1, min_cx=0.0, du=0.21, dt=9, off=0.0, thick=T, bev=BEV, pt=2):
    sh = Fine()
    na, nb = max(2, round((u1 - u0) / du)), max(2, round((t1 - t0) / dt))
    K.shell(sh, lambda u, t: hull(u, t, off), lambda u, t: hull(u, t, off + thick), (u0, u1), (t0, t1), (na, nb), (max(1, na // 3), max(2, nb // pt)))
    return part(name, m, sh, min_cx=min_cx, bev=bev)


def hscr(p, u, t, off=0.0, force=False, min_cx=0.0):
    q, n = hsurf(u, t, off)
    return scr(p, q, n, force, min_cx)


def tiles(host, surf, a, b, na, nb, mats, share=0.5, gap=0.1, avoid=(), keep=lambda a, b: True, min_cx=0.0):
    """Heat tiles: a grid of na by nb, of which a share is a shade lighter or darker, so the surface reads as many small tiles."""
    lay = {m: Shape() for m in mats}
    da, db = (a[1] - a[0]) / na, (b[1] - b[0]) / nb
    for i in range(na):
        for j in range(nb):
            if RND.random() > share:
                continue
            u, v = a[0] + da * i, b[0] + db * j
            c = surf(u + da / 2, v + db / 2)[0]
            if not keep(u + da / 2, v + db / 2) or any((c - q).length < 0.26 for q in avoid):
                continue
            K.skin(lay[RND.choice(mats)], surf, (u + da * gap / 2, u + da * (1 - gap / 2)), (v + db * gap / 2, v + db * (1 - gap / 2)), lift=0.004)
    for m, sh in lay.items():
        paint(host, m, sh, min_cx)


def lines(host, m, surf, us=(), vs=(), a=(0, 1), b=(0, 1), w=0.006, n=8, lift=0.004):
    """Seams: thin lines at a = us (running along b) and at b = vs (running along a). w in units."""
    sh = Shape()
    for u in us:
        s = K.Details.scale(surf, u, (b[0] + b[1]) / 2)[0]
        K.skin(sh, surf, (u - w / s, u + w / s), b, (1, n), lift)
    for v in vs:
        s = K.Details.scale(surf, (a[0] + a[1]) / 2, v)[1]
        K.skin(sh, surf, a, (v - w / s, v + w / s), (n, 1), lift)
    paint(host, m, sh)


# ===================================================================== the boosters =====================================================================
def cyl_shell(name, m, c, prof_o, thick, z0, z1, nz, seg=32, min_cx=0.0):
    """A sleeve round a vertical axis at c: radius prof_o(z), thick deep."""
    zs = [z0 + (z1 - z0) * k / nz for k in range(nz + 1)]
    loop = [(prof_o(z), z) for z in zs] + [(prof_o(z) - thick, z) for z in reversed(zs)]
    return part(name, m, K.hoop(Fine(), loop, c, seg=seg, coarse=20), min_cx=min_cx, bev=0.016)


def out(a, tilt=0.0):
    """The direction at a degrees around a vertical axis, leaning up by tilt."""
    return V(math.cos(a * D2R) * math.cos(tilt * D2R), math.sin(a * D2R) * math.cos(tilt * D2R), math.sin(tilt * D2R))


def booster(s):
    """s = -1 the left one, 1 the right one. Angles are mirrored: a = 0 points away from the tank."""
    c = V(s * BX, 0, 0)

    def ang(a):
        return a if s > 0 else 180 - a

    def rs(p, a, z, r, tilt=0.0, force=False, mc=0.0):
        d = out(ang(a), tilt)
        return scr(p, V(c.x + r * math.cos(ang(a) * D2R), r * math.sin(ang(a) * D2R), z), d, force, mc)
    side = 'left' if s < 0 else 'right'
    # the propellant inside, a star shaped channel through its middle
    for i, (z0, z1) in enumerate(((1.62, 5.62), (5.64, 9.42))):
        co = Fine()
        co.cyl(V(c.x, 0, (z0 + z1) / 2), RB - SHELL, z1 - z0, seg=30)
        p = part(f'propellant_{side}', 'fuel', co, bev=0.012, seg=1)
        star = Shape()
        star.prism([V(c.x + (0.24 if k % 2 == 0 else 0.1) * math.cos(k * math.pi / 8), (0.24 if k % 2 == 0 else 0.1) * math.sin(k * math.pi / 8), z0 - 0.004) for k in range(16)], Z * (z1 - z0 + 0.008))
        deco(p, 'band', star)
        rings = Shape()
        for z in (z0 + 0.5, z1 - 0.5):
            K.hoop(rings, [(RB - SHELL - 0.01, z - 0.03), (RB - SHELL + 0.012, z - 0.03), (RB - SHELL + 0.012, z + 0.03), (RB - SHELL - 0.01, z + 0.03)], V(c.x, 0, 0), seg=24)
        deco(p, 'steel', rings)
        for z in ((2.6, 4.7) if i == 0 else (6.7, 8.6)):
            rs(p, 25, z, RB - SHELL, force=True)
    # four motor segments, held together by field joints
    segs = [(1.72, 3.68), (3.7, 5.66), (5.68, 7.64), (7.66, 9.5)]
    for i, (z0, z1) in enumerate(segs):
        p = cyl_shell(f'booster_{side}', 'booster', c, lambda z: RB, SHELL, z0, z1, 6)
        j = Shape()
        for z, h, r in ((z1 - 0.07, 0.05, 0.024), (z1 - 0.19, 0.018, 0.014), (z0 + 0.08, 0.02, 0.014)):
            K.hoop(j, [(RB - 0.01, z - h), (RB + r, z - h * 0.8), (RB + r, z + h * 0.8), (RB - 0.01, z + h)], c, seg=26)
        deco(p, 'booster_b', j)
        pins = Shape()
        for k in range(12):
            a = k * 30 * D2R
            pins.cyl(c + V(math.cos(a) * (RB + 0.024), math.sin(a) * (RB + 0.024), z1 - 0.07), 0.014, 0.02, axis=(math.cos(a), math.sin(a), 0), seg=5)
        deco(p, 'steel', pins)
        # the systems tunnel, a cable duct down the back
        fr = frame(V(c.x, RB, 0), X, Z, BACK)
        deco(p, 'booster_b', Shape().box((-0.07, z0 + 0.03, -0.02), (0.07, z1 - 0.03, 0.05), 0.012, fr))
        h = (z1 - z0) / 2
        rs(p, 0, z0 + 0.55, RB)
        rs(p, 0, z1 - 0.55, RB)
        rs(p, 50, z0 + h, RB, mc=0.0 if i % 2 else 0.3)
        if i in (0, 3):
            rs(p, -45, z0 + h, RB, mc=0.6)
        if i == 3:      # the black band on the left booster told the cameras which was which
            sf = lambda z, a: (c + V(RB * math.cos(a * D2R), RB * math.sin(a * D2R), z), out(a))  # noqa: E731
            bd = Shape()
            K.skin(bd, sf, (z0 + 0.16, z0 + 0.3), (0, 360), (1, 36), 0.004)
            paint(p, 'band' if s < 0 else 'accent_b', bd, smooth=True)
        if i == 2:
            tx = Shape()
            fr = frame(c + out(ang(-20)) * (RB + 0.0), Z.cross(out(ang(-20))), Z, out(ang(-20)))
            fr.translation.z = z0 + h
            sf = lambda z, a: (c + V(RB * math.cos(a * D2R), RB * math.sin(a * D2R), z), out(a))  # noqa: E731
            for k in range(5):
                K.skin(tx, sf, (z0 + 0.35 + k * 0.25, z0 + 0.47 + k * 0.25), (ang(-46), ang(-24)), (1, 4), 0.004)
            paint(p, 'band', tx, smooth=True)
    # the aft skirt, flared, with its hold-down feet, and the small motors that push it away from the tank
    skirt = K.Curve([(0.72, 0.88), (0.95, 0.83), (1.3, 0.7), (1.7, 0.625)])
    p = cyl_shell(f'skirt_{side}', 'booster', c, lambda z: skirt(z)[0], SHELL, 0.72, 1.7, 6)
    rib = Shape()
    for z in (0.79, 1.02, 1.28, 1.6):
        r = skirt(z)[0]
        K.hoop(rib, [(r - 0.01, z - 0.035), (r + 0.022, z - 0.03), (r + 0.022, z + 0.03), (r - 0.01, z + 0.035)], c, seg=26)
    deco(p, 'booster_b', rib)
    ft = Shape()
    for k in range(4):
        a = 45 + 90 * k
        d = out(a)
        ft.box((-0.09, -0.06, 0.70), (0.09, 0.12, 0.9), 0.012, frame(c + d * 0.86, Z.cross(d) * -1, d, Z))
    deco(p, 'steel', ft)
    for a, mc in ((0, 0), (75, 0), (-42, 0.5)):
        rs(p, a, 1.15, skirt(1.15)[0], tilt=20, mc=mc)
    # the heat shield round the nozzle, open to below
    h = part(f'heat_shield_{side}', 'band', K.hoop(Fine(), [(0.29, 0.99), (0.29, 1.14), (0.555, 1.14), (0.65, 0.99)], c, seg=32), bev=0.014, seg=1)
    qr = Shape()
    for k in range(16):
        d = out(k * 22.5 + 11)
        qr.box((-0.008, 0.31, -0.004), (0.008, 0.62, 0.008), 0, frame(c + Z * 0.99, d.cross(DOWN), d, DOWN))
    deco(h, 'steel', qr)
    for a, mc in ((36, 0), (150, 0.4), (-90, 0)):
        d = out(ang(a))
        scr(h, c + d * 0.47 + Z * 0.99, DOWN, min_cx=mc)
    # the nozzle, burning
    bell = K.Curve([(0.3, 0.5), (0.45, 0.47), (0.7, 0.38), (0.95, 0.27), (1.12, 0.245)])
    zs = [0.3 + 0.82 * k / 7 for k in range(8)]
    nz = part(f'nozzle_{side}', 'dark', K.hoop(Fine(), [(bell(z)[0], z) for z in zs] + [(bell(z)[0] - 0.07, z) for z in reversed(zs)], c, seg=32), bev=0.012, seg=1)
    rg = Shape()
    for z in (0.34, 0.5, 0.64):
        r = bell(z)[0]
        K.hoop(rg, [(r - 0.01, z - 0.02), (r + 0.02, z - 0.02), (r + 0.02, z + 0.02), (r - 0.01, z + 0.02)], c, seg=24)
    deco(nz, 'steel', rg)
    deco(nz, 'fire', K.turned(Shape(), [(0.24, 0.92), (0.31, 0.74), (0.2, 0.68), (0.0, 0.62)], c, seg=20))
    for a in (0, 120):
        rs(nz, a, 0.47, bell(0.47)[0], tilt=-22)
    # the forward skirt, the frustum and the nose cap
    p = cyl_shell(f'fwd_skirt_{side}', 'booster', c, lambda z: RB, SHELL, 9.52, 10.4, 3)
    lin = Shape()
    for k in range(24):
        a = k * 15
        lin.box((-0.012, 9.62, -0.004), (0.012, 10.3, 0.012), 0, frame(c + out(a) * RB, Z.cross(out(a)), Z, out(a)))
    deco(p, 'booster_b', lin)
    deco(p, 'steel', Shape().box((-0.1, 9.75, -0.01), (0.1, 10.1, 0.03), 0.01, frame(c + out(ang(-25)) * RB, Z.cross(out(ang(-25))), Z, out(ang(-25)))))
    rs(p, 0, 9.96, RB)
    rs(p, 95, 9.96, RB, mc=0.35)
    fr_r = lambda z: RB + (0.33 - RB) * (z - 10.42) / 0.86  # noqa: E731
    p = part(f'frustum_{side}', 'booster', K.turned(Fine(), [(fr_r(10.42 + 0.86 * k / 5), 10.42 + 0.86 * k / 5) for k in range(6)], c, seg=36), bev=0.016)
    mo = Shape()
    for k in range(4):      # separation motors
        d = out(ang(-60 + k * 16))
        q = c + d * (fr_r(10.62) + 0.01) + Z * 10.62
        mo.cyl(q, 0.045, 0.1, axis=(d - Z * 0.4), seg=12)
    deco(p, 'dark', mo)
    b2 = Shape()
    K.hoop(b2, [(fr_r(10.5), 10.46), (fr_r(10.5) + 0.03, 10.46), (fr_r(10.5) + 0.025, 10.53), (fr_r(10.5), 10.53)], c, seg=26)
    deco(p, 'booster_b', b2)
    for a, mc in ((15, 0), (100, 0.0)):
        rs(p, a, 10.85, fr_r(10.85), tilt=17.5, mc=mc)
    cap = [(0.34, 11.3), (0.325, 11.42), (0.28, 11.56), (0.2, 11.7), (0.1, 11.78), (0.0, 11.8)]
    p = part(f'nose_{side}', 'booster_b', K.turned(Fine(), cap, c, seg=30), bev=0.012, seg=1)
    deco(p, 'accent_b', K.hoop(Shape(), [(0.33, 11.32), (0.35, 11.32), (0.345, 11.37), (0.33, 11.37)], c, seg=30))
    scr(p, V(c.x, 0, 11.8), Z)


# ===================================================================== the tank =====================================================================
TANK = K.Curve([(9.3, RT), (9.8, RT * 0.995), (10.6, 1.21), (11.4, 0.99), (12.1, 0.7), (12.6, 0.44), (12.9, 0.27)])


def rt(z):
    return RT if z <= 9.3 else TANK(z)[0]


def tsurf(z, a, off=0.0):
    r = rt(z) - off
    k = (rt(z + 0.01) - rt(z - 0.01)) / 0.02
    return V(r * math.cos(a * D2R), r * math.sin(a * D2R), z), (V(math.cos(a * D2R), math.sin(a * D2R), -k)).normalized()


def tpt(off):
    return lambda z, a: tsurf(z, a, off)[0]


def tscr(p, z, a, off=0.0, force=False, mc=0.0):
    q, n = tsurf(z, a, off)
    return scr(p, q, n, force, mc)


def tank():
    # the aluminium tanks inside: hydrogen below, oxygen above, and a beam between them that carries the boosters
    r = RT - SHELL
    lo = part('hydrogen_tank', 'tank_in', K.turned(Fine(), [(0.3, 1.24), (0.7, 1.42), (1.0, 1.75), (r, 2.15)] + [(r, 2.15 + 2.75 * k / 6) for k in range(1, 7)], seg=36, coarse=24), bev=0.02)
    up = part('hydrogen_tank', 'tank_in', K.turned(Fine(), [(r, 4.92 + 2.2 * k / 5) for k in range(6)] + [(1.0, 7.42), (0.65, 7.62), (0.2, 7.7)], seg=36, coarse=24), bev=0.02)
    ox = part('oxygen_tank', 'foil', K.turned(Fine(), [(0.25, 9.12), (0.75, 9.22), (1.03, 9.4), (r, 9.72)] + [(rt(z) - SHELL, z) for z in (10.1, 10.5, 10.9, 11.3, 11.7, 12.05, 12.35)], seg=36, coarse=24), bev=0.02)
    for host, zs in ((lo, (2.6, 3.4, 4.2)), (up, (5.4, 6.2, 6.9)), (ox, (10.3, 11.1, 11.8))):
        rb = Shape()
        for z in zs:
            q = (rt(z) - SHELL)
            K.hoop(rb, [(q - 0.01, z - 0.025), (q + 0.01, z - 0.025), (rt(z + 0.025) - SHELL + 0.01, z + 0.025), (q - 0.01, z + 0.025)], seg=32)
        deco(host, 'tank_rib', rb)
    bm = Fine()
    bm.box((-1.1, -0.2, 8.2), (1.1, 0.2, 8.62), step=0.25).box((-0.2, -0.95, 8.26), (0.2, 0.95, 8.56), step=0.25)
    be = part('thrust_beam', 'frame', bm, bev=0.02)
    ho = Shape()
    for k in (-3, -2, -1, 1, 2, 3):
        for y in (-0.2, 0.2):
            ho.cyl(V(k * 0.29, y, 8.41), 0.1, 0.012, axis=Y, seg=16)
    deco(be, 'dark', ho)
    sph = Shape()
    for x, y in ((0.55, 0.6), (-0.55, 0.6), (0.55, -0.6), (-0.55, -0.6)):
        sph.blob(V(x, y, 8.4), (0.24, 0.24, 0.24), seg=16, rings=10)
        sph.cyl(V(x * 0.8, y * 0.75, 8.4), 0.03, 0.5, axis=(x, y, 0), seg=8)
    deco(be, 'gold', sph)
    scr(be, V(0, 0.95, 8.41), BACK)
    for x in (-0.65, 0.65):
        scr(be, V(x, 0.2, 8.41), BACK)
    # the foam skin: a half towards the orbiter (its screws at the sides, so they never point at the orbiter) and a half behind
    secs = [('low', 1.98, 3.92), ('mid', 3.94, 5.88), ('high', 5.9, 7.66), ('inter', 7.68, 9.28), ('ogive', 9.3, 11.24), ('top', 11.26, 12.7)]
    back = {}
    for i, (nm, z0, z1) in enumerate(secs):
        m = 'tank_b' if nm == 'inter' else 'tank'
        for half, a0, a1 in (('front', -179.4, -0.6), ('back', 0.6, 179.4)):
            sh = Fine()
            K.shell(sh, tpt(0), tpt(SHELL + 0.006), (z0, z1), (a0, a1), (max(4, round((z1 - z0) / 0.32)), 20), (5 if i > 3 else 1, 14))
            p = part(f'foam_{half}', m, sh, bev=BEV)
            zm, dz = (z0 + z1) / 2, (z1 - z0) / 2
            if half == 'back':
                back[nm] = p
                if nm == 'top':
                    tscr(p, z0 + 0.45, 50)
                    tscr(p, z0 + 0.45, 130)
                    tscr(p, z1 - 0.45, 90, mc=0.2)
                else:
                    for a, z, mc in ((28, zm + 0.45, 0), (152, zm + 0.45, 0), (90, zm - 0.5, 0), (50, zm - 0.5, 0.9), (130, zm - 0.5, 0.9), (12, zm - 0.5, 0.5), (168, zm - 0.5, 0.5)):
                        tscr(p, z, a, mc=mc)
            else:
                for a in (-15, -165):
                    tscr(p, zm, a)
            # rings the lathe left in the foam, a rough spot here and there
            rg = Shape()
            for k in range(1, 5):
                z = z0 + (z1 - z0) * k / 5
                K.skin(rg, tsurf, (z - 0.007, z + 0.007), (a0, a1), (1, 26), 0.003)
            paint(p, 'tank_b' if m == 'tank' else 'tank', rg, smooth=True)
            if half == 'back':
                dt = K.Details(20 + i)
                dt.scatter(p, tsurf, z0 + 0.15, z1 - 0.15, 8, 172, 9 if nm != 'top' else 4, ('tank', 'tank_b'), avoid=K.screw_points(), vents=0, clusters=2, spread=0.4)
                dt.flush()
                if nm not in ('ogive', 'top'):
                    tr = Shape()        # two cable trays down the back
                    for aa in (74, 106):
                        ee = out(aa)
                        fr_ = frame(ee * RT, Z.cross(ee), Z, ee)
                        tr.box((-0.045, z0 + 0.02, -0.01), (0.045, z1 - 0.02, 0.05), 0.01, fr_)
                        for k in range(4):
                            z = z0 + 0.2 + (z1 - z0 - 0.4) * k / 3
                            tr.box((-0.08, z - 0.03, -0.01), (0.08, z + 0.03, 0.03), 0.006, fr_)
                    deco(p, 'foil', tr)
            if nm == 'inter':       # the ribbed middle: stringers all round
                st = Shape()
                n = 34
                for k in range(n):
                    a = a0 + (a1 - a0) * (k + 0.5) / n
                    if any(abs((a - q + 180) % 360 - 180) < 12 for q in ((-15, -165) if half == 'front' else (28, 152, 90, 50, 130, 12, 168, 74, 106))):
                        continue
                    d = out(a)
                    st.box((-0.03, z0 + 0.12, -0.006), (0.03, z1 - 0.12, 0.024), 0.006, frame(d * RT, Z.cross(d), Z, d))
                deco(p, m, st)
            if nm == 'inter' and half == 'front':
                # the bipod that carries the orbiter's nose
                bp = Shape()
                for s in (-1, 1):
                    bp.tube([V(s * 0.45, -1.2, 9.0), V(s * 0.06, YB + 0.02, 9.12)], [0.05, 0.045], seg=10)
                deco(p, 'metal', bp)
                deco(p, 'dark', Shape().box((-0.12, YB - 0.01, 9.04), (0.12, YB + 0.08, 9.2), 0.015))
            if nm == 'low' and half == 'front':
                # the aft struts and the two umbilicals that feed the engines
                st = Shape()
                for s in (-1, 1):
                    st.tube([V(s * 0.95, -0.85, 3.05), V(s * 0.62, YB + 0.02, 3.05)], [0.075, 0.065], seg=12)
                    st.tube([V(s * 0.3, -1.25, 3.45), V(s * 0.62, YB + 0.03, 3.05)], [0.05, 0.05], seg=10)
                deco(p, 'metal', st)
                um = Shape()
                for s in (-1, 1):
                    um.box((s * 0.4 - 0.13, YB + 0.01, 2.35), (s * 0.4 + 0.13, -1.18, 2.75), 0.03)
                deco(p, 'steel', um)
    for host, z, mc in ((lo, 2.95, 0), (lo, 4.35, 0.4), (up, 5.45, 0.0), (up, 6.75, 0.4)):
        for a in (60, 120):
            tscr(host, z, a, SHELL, True, mc)
    for a in (60, 120):
        tscr(ox, 10.6, a, SHELL, True)
    tscr(ox, 11.8, 90, SHELL, True, 0.3)
    # the bottom dome
    dome = [(0.15, 0.93), (0.45, 0.98), (0.75, 1.1), (1.0, 1.32), (1.2, 1.62), (RT, 1.96)]
    inner = [(RT - SHELL - 0.004, 1.96), (1.05, 1.69), (0.87, 1.42), (0.65, 1.23), (0.4, 1.13), (0.15, 1.1)]
    d = part('tank_dome', 'tank_b', K.hoop(Fine(), dome + inner, seg=36, coarse=24), bev=0.02)
    deco(d, 'metal', Shape().cyl(V(0, 0, 0.98), 0.19, 0.14, seg=24, bev=0.02))
    gr = Shape()
    for k in range(12):
        a = k * 30 * D2R
        q = [(0.3, 0.945), (0.6, 1.03), (0.88, 1.19), (1.1, 1.45), (1.24, 1.72)]
        gr.tube([V(r * math.cos(a), r * math.sin(a), z) for r, z in q], [0.018] * 5, seg=5)
    deco(d, 'tank', gr)
    for a in (75, 165, 15, -90):
        e = V(math.cos(a * D2R), math.sin(a * D2R), 0)
        scr(d, e * 0.6 + Z * 1.03, V(e.x * 0.36, e.y * 0.36, -1), min_cx=0.4 if a in (15,) else 0.0)
    # the tip: a lightning rod
    n = part('tank_nose', 'tank_b', K.turned(Fine(), [(0.4, 12.56), (0.385, 12.72), (0.31, 12.88), (0.2, 13.0), (0.09, 13.1), (0.055, 13.4), (0.0, 13.55)], seg=32), bev=0.014, seg=1)
    deco(n, 'metal', K.turned(Shape(), [(0.1, 13.06), (0.06, 13.12), (0.052, 13.42), (0.0, 13.62)], seg=16))
    vz = Shape()
    for k in range(4):
        dd = out(45 + 90 * k)
        vz.box((-0.05, 12.74, -0.02), (0.05, 12.9, 0.05), 0.012, frame(dd * 0.36, Z.cross(dd), Z, dd))
    deco(n, 'dark', vz)
    scr(n, V(0, 0.36, 12.78), V(0, 1, 0.45))
    # the oxygen feed line down the side, and the cable tray beside it
    a = -52
    dd = out(a)
    q = dd * (RT + 0.1)
    fl = Fine()
    fl.tube([dd * (RT - 0.1) + Z * 9.0, dd * (RT + 0.06) + Z * 8.85, q + Z * 8.6, q + Z * 5.8, q + Z * 3.0, dd * (RT + 0.06) + Z * 2.75, dd * (RT - 0.1) + Z * 2.6], [0.12] * 7, seg=14)
    fl.px.box((-0.12, 2.7, -0.09), (0.12, 8.9, 0.21), 0, frame(dd * RT, Z.cross(dd), Z, dd))
    f = part('feed_line', 'foil', fl)
    br = Shape()
    e = Z.cross(dd)
    for z in (3.6, 4.7, 5.8, 6.9, 8.0):
        K.torus(br, q + Z * z, 0.125, 0.022, seg=18, ring=6)
        br.box((-0.17, z - 0.05, -0.02), (0.17, z + 0.05, 0.05), 0.01, frame(dd * RT, e, Z, dd))
    deco(f, 'steel', br)
    for z, mc in ((6.35, 0), (7.45, 0), (8.35, 0.5)):      # above the wing, so they look past the orbiter
        scr(f, q + dd * 0.11 + Z * z, dd, min_cx=mc)


# ===================================================================== the orbiter =====================================================================
SEAM = {'nose': (0.0, 0.42), 'fwd': (0.44, 1.52), 'cab': (1.54, 3.22), 'bay_a': (3.24, 5.32), 'bay_b': (5.34, 7.42), 'aft': (7.44, 9.0)}
FRAMES = {'f0': 1.24, 'f1': 2.99, 'f2': 5.02, 'f3': 6.98, 'f4': 8.7}


def orbiter_frames():
    out_ = {}
    for nm, u in FRAMES.items():
        a, b = u - 0.08, u + 0.08
        sh = Fine()
        if nm == 'f2':          # open at the top, so the payload can get out
            K.shell(sh, lambda q, t: hull(q, t, T - 0.0), lambda q, t: hull(q, t, T + 0.17), (a, b), (170, 370), (1, 30), (1, 20))
        else:
            ts = [k * 7.5 for k in range(48)]
            for bm, tt in ((sh.bm, ts), (sh.px.bm, ts[::2])):
                r0, r1 = [bm.verts.new(hull(a, t, T)) for t in tt], [bm.verts.new(hull(b, t, T)) for t in tt]
                bm.faces.new(r0)
                bm.faces.new(r1[::-1])
                for i in range(len(tt)):
                    j = (i + 1) % len(tt)
                    bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        p = part(f'frame_{nm}', 'frame', sh, bev=0.014, seg=1)
        if nm != 'f2':
            w = HULL(u)
            d = Shape()
            for s in (-1, 1):       # stiffeners and a hatch
                for x in (0.18, 0.4):
                    for q in (a, b):
                        d.box(O(q + 0.012, s * x + 0.012, w[1] + 0.3), O(q - 0.012, s * x - 0.012, w[3] - 0.42), 0)
            deco(p, 'steel', d)
        for t, mc in ((270, 0),) if nm == 'f0' else ((45, 0), (135, 0), (270, 0), (351, 0.4), (189, 0.4)) if nm != 'f2' else ((255, 0), (285, 0), (351, 0), (189, 0)):
            hscr(p, u, t, T, True, mc)
        out_[nm] = p
    return out_


def nose():
    sh = Fine()
    us = [0.015, 0.06, 0.12, 0.2, 0.28, 0.35, 0.42]
    for bm, tt, uu in ((sh.bm, [k * 7.5 for k in range(48)], us), (sh.px.bm, [k * 15 for k in range(24)], us[::2])):
        rows = [[bm.verts.new(hull(u, t)) for t in tt] for u in uu]
        for a, b in zip(rows, rows[1:]):
            for i in range(len(tt)):
                j = (i + 1) % len(tt)
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
    p = part('nose_cap', 'rcc', sh, bev=0.02)
    hscr(p, 0.24, 90)
    hscr(p, 0.24, 350, min_cx=0.2)
    hscr(p, 0.24, 190, min_cx=0.2)
    # the forward thrusters sit in a block on top
    f = hull_panel('fwd_top', 'white', *SEAM['fwd'], 1, 179)
    ho, rm = Shape(), Shape()
    for s in (-1, 1):
        for i, (u, t) in enumerate(((0.62, 90 - s * 20), (0.62, 90 - s * 42), (0.8, 90 - s * 68), (1.0, 90 - s * 68))):
            q, n = hsurf(u, t)
            ho.cyl(q, 0.05, 0.02, axis=n, seg=14)
            K.torus(rm, q + n * 0.006, 0.056, 0.012, axis=n, seg=16, ring=5)
    deco(f, 'ink', ho)
    deco(f, 'rcc', rm)
    lines(f, 'line', hsurf, us=(0.72, 1.36), vs=(60, 120), a=(0.46, 1.5), b=(4, 176), n=14)
    for t, u, mc in ((62, 1.16, 0), (118, 1.16, 0), (30, 1.12, 0.4), (150, 1.12, 0.4)):
        hscr(f, u, t, min_cx=mc)
    b = hull_panel('fwd_belly', 'black', *SEAM['fwd'], 181, 359)
    for u, t, mc in ((0.95, 270, 0), (0.95, 334, 0), (0.95, 206, 0)):
        hscr(b, u, t, min_cx=mc)
    tiles(b, hsurf, (0.48, 1.5), (184, 356), 8, 24, ('tile_a', 'tile_b'), avoid=[hsurf(0.95, t)[0] for t in (270, 334, 206)])
    # the nose wheel, folded away behind its door
    g = Fine()
    c = O(0.92, 0, 0.62)
    g.px.box(O(1.12, -0.2, 0.42), O(0.72, 0.2, 0.82), 0)
    for s in (-1, 1):
        g.look(lambda q: K.hoop(q, [(0.1, -0.05), (0.18, -0.055), (0.2, -0.03), (0.2, 0.03), (0.18, 0.055), (0.1, 0.05)], c + X * s * 0.12, axis=X, seg=24))
    gear = part('nose_gear', 'rubber', g, min_cx=0.2)
    deco(gear, 'metal', Shape().cyl(c, 0.105, 0.3, axis=X, seg=18).tube([c, O(1.12, 0, 0.76)], [0.05, 0.05], seg=10))
    scr(gear, O(0.92, 0, 0.42), BACK, min_cx=0.2)


def cabin():
    u0, u1 = SEAM['cab']
    uw = 2.26
    w = hull_panel('windshield', 'black', u0, uw, 24, 156, du=0.09, dt=6)
    pane, fr = Shape(), Shape()
    for s in (-1, 1):
        for t0, t1 in ((3, 19), (23, 38), (42, 56)):
            a, b = sorted((90 - s * t0, 90 - s * t1))
            K.skin(pane, hsurf, (1.63, 1.94), (a, b), (3, 3), 0.006)
            for t in (a, b):
                K.skin(fr, hsurf, (1.61, 1.96), (t - 0.8, t + 0.8), (3, 1), 0.009)
            for u in (1.61, 1.95):
                K.skin(fr, hsurf, (u, u + 0.02), (a, b), (1, 3), 0.009)
    paint(w, 'glass', pane, smooth=True)
    paint(w, 'steel', fr)
    for t in (68, 112):
        hscr(w, 2.12, t)
    top = hull_panel('cabin_top', 'white', uw + 0.02, u1, 24, 156)
    ow = Shape()
    for s in (-1, 1):
        a, b = sorted((90 - s * 8, 90 - s * 24))
        K.skin(ow, hsurf, (2.42, 2.66), (a, b), (2, 3), 0.006)
    paint(top, 'glass', ow, smooth=True)
    for u, t, mc in ((2.92, 60, 0), (2.92, 120, 0), (2.5, 38, 0.3), (2.5, 142, 0.3)):
        hscr(top, u, t, min_cx=mc)
    lines(top, 'line', hsurf, us=(2.78,), vs=(90,), a=(2.7, 3.2), b=(26, 154), n=14)
    for s, t0, t1, nm in ((1, -20, 22.4, 'right'), (-1, 157.6, 200, 'left')):
        p = hull_panel(f'cabin_{nm}', 'white', u0, u1, t0, t1, dt=6)
        # hatch with a round window on the left; the name on both sides
        if s < 0:
            hc = O(1.98, s * HULL(1.98)[0], 0.56)
            _, n = hsurf(1.98, 191)
            deco(p, 'line', K.torus(Shape(), hc, 0.2, 0.014, axis=n, seg=32, ring=6))
            deco(p, 'glass', Shape().cyl(hc, 0.07, 0.02, axis=n, seg=20))
            deco(p, 'steel', K.torus(Shape(), hc + n * 0.008, 0.078, 0.014, axis=n, seg=20, ring=6))
        else:
            sf = lambda u, t: hsurf(u, t)  # noqa: E731
            K_ = Shape()
            for k in range(3):
                K.skin(K_, sf, (1.72, 2.1), (346 + k * 6, 348.5 + k * 6), (3, 1), 0.004)
            paint(p, 'accent_b', K_)
        for u, t in ((1.78 if s < 0 else 1.9, 6), (2.95, -10)) if s > 0 else ((1.9, 171), (2.95, 190)):
            hscr(p, u, t)
        hscr(p, 2.6, 8 if s > 0 else 172, min_cx=0.5)
        tiles(p, hsurf, (1.58, 3.2), (t0 + 2, t0 + 9) if s > 0 else (t1 - 9, t1 - 2), 14, 2, ('tile_a', 'black'), share=0.92, avoid=K.screw_points())
    b = hull_panel('cabin_belly', 'black', u0, u1, 201, 339)
    for u, t, mc in ((1.95, 252, 0), (1.95, 288, 0), (2.92, 270, 0), (2.92, 236, 0.6), (2.92, 304, 0.6)):
        hscr(b, u, t, min_cx=mc)
    tiles(b, hsurf, (1.58, 3.2), (204, 336), 12, 16, ('tile_a', 'tile_b'), avoid=K.screw_points())
    # inside: the flight deck with two of the crew on it, and the lockers of the middeck below
    fl = part('flight_deck', 'panel', Fine().box(O(2.82, -0.62, 0.64), O(1.62, 0.62, 0.76), step=0.2), bev=0.012, seg=1)
    md = part('lockers', 'liner', Fine().box(O(2.8, -0.55, 0.17), O(2.1, 0.55, 0.49), step=0.2), min_cx=0.1, bev=0.02)
    lk = Shape()
    for i in range(4):
        for k in range(3):
            x, u = -0.52 + i * 0.262, 2.12 + k * 0.225
            lk.box(O(u + 0.2, x, 0.487), O(u, x + 0.24, 0.502), 0.004)
    deco(md, 'metal', lk)
    lt = Shape()
    for i in range(4):
        for k in range(3):
            lt.box(O(2.12 + k * 0.225 + 0.12, -0.52 + i * 0.262 + 0.1, 0.5), O(2.12 + k * 0.225 + 0.08, -0.52 + i * 0.262 + 0.14, 0.512), 0)
    deco(md, 'accent', lt)
    scr(md, O(2.45, 0.27, 0.49), UP_O, min_cx=0.1)
    scr(md, O(2.45, -0.27, 0.49), UP_O, min_cx=0.1)
    # the instrument panel
    ip = Fine()
    ip.box(O(1.78, -0.56, 0.748), O(1.62, 0.56, 0.94), step=0.2)
    cp = part('instruments', 'panel', ip, bev=0.015)
    sc, l1, l2 = Shape(), Shape(), Shape()
    for i in range(5):
        sc.box(O(1.786, -0.5 + i * 0.205, 0.82), O(1.778, -0.5 + i * 0.205 + 0.17, 0.92), 0)
    for i in range(12):
        (l1 if i % 3 else l2).box(O(1.79, -0.49 + i * 0.085, 0.775), O(1.778, -0.49 + i * 0.085 + 0.03, 0.8), 0)
    deco(cp, 'glow', sc)
    deco(cp, 'led_a', l1)
    deco(cp, 'led_b', l2)
    scr(cp, O(1.7, 0, 0.94), UP_O)
    deco(fl, 'steel', Shape().box(O(2.42, -0.1, 0.748), O(1.9, 0.1, 0.84), 0.015))
    bt = Shape()
    for i in range(5):
        for k in range(3):
            bt.box(O(2.12 + i * 0.05, -0.07 + k * 0.05, 0.838), O(2.145 + i * 0.05, -0.045 + k * 0.05, 0.852), 0)
    deco(fl, 'led_a', bt)
    for s, nm in ((-1, 'commander'), (1, 'pilot')):
        x = s * 0.35
        st = Fine()
        st.px.box(O(2.66, x - 0.19, 0.748), O(2.06, x + 0.19, 0.94), 0)
        st.look(lambda q: q.box(O(2.52, x - 0.19, 0.748), O(2.06, x + 0.19, 0.94), 0.03).box(O(2.66, x - 0.18, 0.78), O(2.5, x + 0.18, 1.34), 0.03))
        se = part(f'seat_{nm}', 'seat', st)
        anchor(fl, O(2.37, x, 0.76), UP_O)
        # who sits in it: an orange suit, a white helmet, a golden visor
        a = Fine()
        a.px.box(O(2.56, x - 0.17, 0.93), O(2.06, x + 0.17, 1.22), 0)
        a.look(lambda q: K.blend(q, [(O(2.42, x, 1.1), (0.13, 0.17, 0.11)), (O(2.36, x, 1.0), (0.15, 0.09, 0.12)), (O(2.18, x - 0.08, 1.01), (0.06, 0.06, 0.16)), (O(2.18, x + 0.08, 1.01), (0.06, 0.06, 0.16)),
                                         (O(2.28, x - 0.16, 1.12), (0.045, 0.05, 0.14)), (O(2.28, x + 0.16, 1.12), (0.045, 0.05, 0.14))], 0.045))
        cr = part(nm, 'suit', a)
        hc = O(2.44, x, 1.35)
        deco(cr, 'white', Shape().blob(hc, (0.125, 0.13, 0.125), seg=18, rings=12))
        deco(cr, 'visor', Shape().blob(hc + V(0, -0.02, 0.04), (0.098, 0.1, 0.098), seg=16, rings=10))
        deco(cr, 'accent', Shape().box(O(2.3, x - 0.05, 1.19), O(2.36, x + 0.05, 1.22), 0.004))
        scr(cr, O(2.21, x, 1.22), UP_O)
        anchor(se, O(2.37, x, 0.94), UP_O)


def payload_bay():
    # four doors with radiators on the inside, and the walls under them
    for tag, (u0, u1) in (('a', SEAM['bay_a']), ('b', SEAM['bay_b'])):
        L = u1 - u0
        for s, t0, t1, nm in ((1, 9, 89.5, 'right'), (-1, 90.5, 171, 'left')):
            p = hull_panel(f'door_{nm}', 'white', u0, u1, t0, t1, pt=1)
            f = lambda q: q if s > 0 else 180 - q  # noqa: E731
            for u, t, mc in ((u0 + 0.5, 62, 0), (u1 - 0.5, 62, 0), ((u0 + u1) / 2, 26, 0), (u0 + 0.5, 26, 0.7), (u1 - 0.5, 26, 0.7)):
                hscr(p, u, f(t), min_cx=mc)
            lines(p, 'line', hsurf, us=[u0 + L * k / 4 for k in (1, 2, 3)], vs=(f(44),), a=(u0 + 0.03, u1 - 0.03), b=tuple(sorted((f(11), f(87)))), n=10)
            hg = Shape()
            for k in range(5):
                u = u0 + 0.2 + (L - 0.4) * k / 4
                q, n = hsurf(u, f(11.5))
                hg.box((-0.07, -0.03, -0.01), (0.07, 0.03, 0.022), 0.006, frame(q, Z, n.cross(Z), n))
            deco(p, 'metal', hg)
            rad = Shape()
            K.shell(rad, lambda u, t: hull(u, t, T + 0.004), lambda u, t: hull(u, t, T + 0.022), (u0 + 0.12, u1 - 0.12), tuple(sorted((f(20), f(80)))), (4, 7))
            deco(p, 'foil', rad)
            if tag == 'a' and s > 0:       # a flag of our own: stripes and a rising sun
                fl = {'accent': Shape(), 'accent_b': Shape(), 'white': Shape(), 'gold': Shape()}
                K.skin(fl['white'], hsurf, (3.86, 4.66), (35, 63), (4, 4), 0.004)
                for k in range(4):
                    K.skin(fl['accent_b'], hsurf, (3.88 + k * 0.2, 3.98 + k * 0.2), (35.6, 62.4 if k > 1 else 48), (1, 4), 0.006)
                K.skin(fl['accent'], hsurf, (3.86, 4.26), (48, 63), (2, 3), 0.007)
                q, n = hsurf(4.06, 55.5)
                e = Z.cross(n)
                fl['gold'].prism([q + n * 0.004 + (e * math.sin(k * math.pi / 5) + Z * math.cos(k * math.pi / 5)) * (0.13 if k % 2 == 0 else 0.055) for k in range(10)], n * 0.008)
                for m, sh in fl.items():
                    (paint if m != 'gold' else deco)(p, m, sh)
        for s, t0, t1, nm in ((1, 340.5, 368.4, 'right'), (-1, 171.6, 199.5, 'left')):
            p = hull_panel(f'side_{nm}', 'white', u0, u1, t0, t1, dt=5)
            for u, mc in ((u0 + 0.42, 0), (u1 - 0.42, 0), ((u0 + u1) / 2, 0.6 if tag == 'b' else 9)):
                hscr(p, u, 357 if s > 0 else 183, min_cx=mc)
            if tag == 'a':
                fr_ = frame(O((u0 + u1) / 2 - 0.3, s * 0.8602, 0.68), Z * s, FRONT, X * s)
                K.letters(TXT := Shape(), 'HORIZON', fr_, 0.2, 0.012, 0.004, 1.05)
                deco(p, 'ink', TXT)
            else:
                vt = K.Details(3)
                vt.vent(p, 'dark', 'steel', hsurf, (u0 + u1) / 2 + 0.38, 357 if s > 0 else 183, 0.34, 0.2, slats=5)
                vt.flush()
        b = hull_panel(f'belly_{tag}', 'black', u0, u1, 200.5, 339.5)
        pts = [(u0 + 0.45, 247), (u0 + 0.45, 293), (u1 - 0.45, 247), (u1 - 0.45, 293), ((u0 + u1) / 2, 270)]
        for i, (u, t) in enumerate(pts):
            hscr(b, u, t, min_cx=0.0 if i in (0, 3) else 0.45 if i == 4 else 0.8)
        tiles(b, hsurf, (u0 + 0.03, u1 - 0.03), (203, 337), 14, 16, ('tile_a', 'tile_b'), avoid=[hsurf(*q)[0] for q in pts])
        # the bay's own floor, quilted white
        a0, a1 = (3.1, 4.92) if tag == 'a' else (5.12, 6.88)
        fl = part('bay_floor', 'liner', Fine().box(O(a1, -0.6, 0.26), O(a0, 0.6, 0.38), step=0.2), bev=0.014)
        q = Shape()
        for k in range(9):
            q.box(O(a0 + 0.11 + k * 0.21, -0.58, 0.375), O(a0 + 0.12 + k * 0.21, 0.58, 0.386), 0)
        deco(fl, 'line', q)
        BAY[tag] = fl
    # the telescope: a long silver tube on two cradles
    C, r1, r2 = 0.95, 0.34, 0.4
    cr = []
    for u, r in ((4.5, r1), (6.25, r2)):
        sh = Fine()
        r += 0.018      # the telescope stands on a pad under its round belly
        sh.px.box(O(u + 0.17, -0.5, 0.368), O(u - 0.17, 0.5, C - r), 0)
        sh.px.box(O(u + 0.12, -0.6, 0.45), O(u - 0.12, -0.5, 0.8), 0)
        sh.px.box(O(u + 0.12, 0.5, 0.45), O(u - 0.12, 0.6, 0.8), 0)

        def look(q):
            q.box(O(u + 0.17, -0.5, 0.368), O(u - 0.17, 0.5, C - r), 0.02)
            for s in (-1, 1):
                q.box(O(u + 0.1, s * 0.5 - 0.04, 0.4), O(u - 0.1, s * 0.5 + 0.04, 0.82), 0.015)
                q.tube([O(u, s * 0.48, 0.45), O(u, s * 0.26, C - r + 0.05)], [0.04, 0.04], seg=8)
        sh.look(look)
        p = part('cradle', 'gold', sh, bev=0.01, seg=1)
        cr.append(p)
    anchor(BAY['a'], O(4.5, -0.28, 0.38), UP_O)
    anchor(BAY['a'], O(4.5, 0.28, 0.38), UP_O)
    anchor(BAY['b'], O(6.25, -0.28, 0.38), UP_O)
    anchor(BAY['b'], O(6.25, 0.28, 0.38), UP_O)
    ax = DOWN       # towards the tail
    U1, U2 = 4.1, 5.56

    def barrel(name, u, r, prof, pad):
        sh = Fine()
        sh.px.box(O(u + prof[-1][1], -r * 0.7, C - r - 0.03), O(u + 0.04, r * 0.7, C + r), 0)
        sh.look(lambda q: (K.turned(q, prof, O(u, 0, C), axis=ax, seg=32), q.box(O(pad + 0.2, -0.2, C - r - 0.03), O(pad - 0.2, 0.2, C - r + 0.1), 0.01)))
        return part(name, 'foil', sh, bev=0.014)
    tu = barrel('telescope_tube', U1, r1, [(r1, z) for z in (0, 0.36, 0.72, 1.08, 1.44)], 4.5)
    rg = Shape()
    for z in (0.12, 0.45, 0.8, 1.15, 1.42):
        K.hoop(rg, [(r1 - 0.01, z - 0.02), (r1 + 0.016, z - 0.02), (r1 + 0.016, z + 0.02), (r1 - 0.01, z + 0.02)], O(U1, 0, C), axis=ax, seg=24)
    deco(tu, 'metal', rg)
    ba = barrel('telescope_body', U2, r2, [(r2, z) for z in (0, 0.3, 0.6, 0.9, 1.15)] + [(r2 - 0.05, 1.2)], 6.25)
    qu = Shape()
    for k in range(18):
        a = k * 20 * D2R
        qu.box(O(U2 + 0.06, math.sin(a) * r2, C + math.cos(a) * r2) + V(-0.006, -0.006, 0), O(U2 + 1.12, math.sin(a) * r2, C + math.cos(a) * r2) + V(0.006, 0.006, 0), 0)
    for z in (0.35, 0.8):
        K.hoop(qu, [(r2 - 0.01, z - 0.012), (r2 + 0.01, z - 0.012), (r2 + 0.01, z + 0.012), (r2 - 0.01, z + 0.012)], O(U2, 0, C), axis=ax, seg=24)
    deco(ba, 'metal', qu)
    anchor(cr[0], O(4.5, 0, C - r1 - 0.018), UP_O)
    anchor(cr[1], O(6.25, 0, C - r2 - 0.018), UP_O)
    scr(tu, O(4.75, 0, C + r1), UP_O)
    scr(tu, O(5.32, 0, C + r1), UP_O, min_cx=0.4)
    scr(ba, O(6.45, 0, C + r2), UP_O)
    # its lid, its solar panel and its antenna
    dr = part('telescope_lid', 'foil', K.turned(Fine(), [(r1 + 0.03, 0), (r1 + 0.03, 0.13), (r1 - 0.04, 0.17)], O(4.09, 0, C), axis=Z, seg=32, coarse=20), min_cx=0.15, bev=0.014)
    deco(dr, 'gold', Shape().box(O(4.12, -0.1, C + r1 - 0.02), O(3.96, 0.1, C + r1 + 0.05), 0.012))
    scr(dr, O(3.98, 0.21, C + 0.305), V(0.21, -0.305, 0), min_cx=0.15)
    a = 48 * D2R
    nn = V(math.sin(a), -math.cos(a), 0)
    fr_ = frame(O(6.0, 0, C) + nn * r2, DOWN, nn.cross(DOWN), nn)
    so = part('solar_panel', 'solar', Fine().box((-0.72, -0.17, -0.012), (0.75, 0.17, 0.13), frame=fr_, step=0.2), min_cx=0.3, bev=0.012)
    gd = Shape()
    for k in range(8):
        gd.box((-0.7 + k * 0.205, -0.16, 0.128), (-0.692 + k * 0.205, 0.16, 0.134), 0, fr_)
    gd.box((-0.71, -0.004, 0.128), (0.74, 0.004, 0.134), 0, fr_)
    deco(so, 'foil', gd)
    scr(so, fr_ @ V(-0.3, 0, 0.13), nn, min_cx=0.3)
    # the robot arm along the left sill
    AX, AH, r = -0.47, 1.045, 0.075
    j = [O(3.62, AX, AH), O(5.05, AX, AH), O(6.45, AX, AH)]
    for i, (p0, p1, nm, mc) in enumerate(((j[0], j[1], 'arm_upper', 0.25), (j[1], j[2], 'arm_lower', 0.25))):
        sh = Fine()
        d = (p1 - p0).normalized()
        a0, a1 = p0 + d * 0.0, p1 - d * 0.18
        sh.cyl((a0 + a1) / 2, r, (a1 - a0).length, axis=d, seg=16)
        sh.look(lambda q: q.blob(p0, (0.105, 0.105, 0.12), seg=14, rings=9))
        p = part(nm, 'white', sh, min_cx=mc)
        bn = Shape()
        for q in (0.3, 0.75, 1.15):
            K.hoop(bn, [(r - 0.005, -0.05), (r + 0.01, -0.05), (r + 0.01, 0.05), (r - 0.005, 0.05)], p0 + d * q, axis=d, seg=12)
        deco(p, 'accent' if i else 'gold', bn)
        scr(p, p0 + d * (0.5 if i else 0.39) + V(0, -r, 0), UP_O, min_cx=mc)
        scr(p, p0 + d * (1.06 if i else 0.93) + V(0, -r, 0), UP_O, min_cx=mc + 0.5)
    ee = part('arm_hand', 'metal', Fine().cyl(O(6.55, AX, AH), 0.08, 0.36, axis=Z, seg=20, bev=0.015), min_cx=0.25)
    deco(ee, 'ink', Shape().cyl(O(6.73, AX, AH), 0.055, 0.03, axis=Z, seg=16))
    deco(ee, 'lamp', Shape().cyl(O(6.63, AX - 0.02, AH + 0.07), 0.03, 0.05, axis=Y, seg=10))
    scr(ee, O(6.65, AX, AH + 0.08), UP_O, min_cx=0.25)
    # the airlock behind the cabin, with its hatch
    al = part('airlock', 'liner', K.turned(Fine(), [(0.34, -0.3), (0.38, -0.26), (0.38, 0.26), (0.34, 0.3)], O(3.5, 0.14, 0.378 + 0.3), axis=UP_O, seg=32, coarse=20), min_cx=0.0, bev=0.014)
    K.hoop(hr := Shape(), [(0.37, -0.02), (0.4, -0.02), (0.4, 0.02), (0.37, 0.02)], O(3.5, 0.14, 0.86), axis=UP_O, seg=32)
    deco(al, 'metal', hr)
    anchor(BAY['a'], O(3.5, 0.14, 0.38), UP_O)
    ha = part('airlock_hatch', 'metal', K.turned(Fine(), [(0.32, -0.012), (0.32, 0.12), (0.27, 0.16)], O(3.5, 0.14, 0.978), axis=UP_O, seg=32, coarse=20), min_cx=0.2, bev=0.012)
    wh = Shape()
    K.torus(wh, O(3.5, 0.14, 1.16), 0.2, 0.018, axis=UP_O, seg=24, ring=6)
    for k in range(3):
        a = k * 120 * D2R
        wh.tube([O(3.5, 0.14, 1.15), O(3.42 + 0.2 * math.cos(a), 0.14 + 0.2 * math.sin(a), 1.16)], [0.012, 0.012], seg=6)
    deco(ha, 'accent_b', wh)
    anchor(al, O(3.5, 0.14, 0.978), UP_O, min_cx=0.2)
    scr(al, O(3.5, 0.14 + 0.38, 0.66), X)
    scr(ha, O(3.5, 0.14, 1.138), UP_O, min_cx=0.2)
    return cr


BAY = {}


def aft(fr):
    u0, u1 = SEAM['aft']
    top = hull_panel('aft_top', 'blanket', u0, u1, 20.5, 159.5)
    for s, t0, t1, nm in ((1, 340.5, 379.5, 'right'), (-1, 160.5, 199.5, 'left')):
        p = hull_panel(f'aft_{nm}', 'white', u0, u1, t0, t1, dt=5)
        f = 357 if s > 0 else 183
        hscr(p, 7.85, f)
        hscr(p, 8.68, f)
        det = K.Details(5)
        det.vent(p, 'dark', 'steel', hsurf, 8.28, f, 0.24, 0.26, slats=4)
        det.flush()
        tiles(p, hsurf, (u0 + 0.03, u1 - 0.03), (341.5, 344.5) if s > 0 else (195.5, 198.5), 12, 1, ('tile_a', 'black'), share=0.95, avoid=K.screw_points())
    b = hull_panel('aft_belly', 'black', u0, u1, 200.5, 339.5)
    pts = [(7.9, 250), (7.9, 290), (8.7, 250), (8.7, 290)]
    for i, (u, t) in enumerate(pts):
        hscr(b, u, t, min_cx=0.0 if i in (0, 3) else 0.6)
    tiles(b, hsurf, (u0 + 0.03, u1 - 0.03), (203, 337), 11, 16, ('tile_a', 'tile_b'), avoid=[hsurf(*q)[0] for q in pts])
    # the engine pods beside the tail
    for s, nm in ((1, 'right'), (-1, 'left')):
        def bump(u, t):
            q = max(0.0, min(1.0, (u - 7.5) / 0.9))
            k = math.sin(min(1, q) * math.pi / 2) ** 0.8 * (1 - 0.25 * max(0, (u - 8.6) / 0.6) ** 2)
            c = 1 - ((t - 49) / 27) ** 2
            return 0.155 + 0.36 * k * max(0, c) ** 0.6

        def po(u, t):
            q, n = hsurf(u, t if s > 0 else 180 - t)
            return q + n * bump(u, t)

        def pi(u, t):
            q, n = hsurf(u, t if s > 0 else 180 - t)
            return q - n * 0.012
        sh = K.shell(Fine(), po, pi, (7.52, 9.16), (24, 75), (10, 11), (6, 8))
        p = part(f'pod_{nm}', 'white', sh, bev=0.03, seg=3)
        for u, t, mc in ((8.0, 49, 0), (8.75, 49, 0)):
            e = 0.01
            a, b_ = po(u + e, t) - po(u - e, t), po(u, t + 1) - po(u, t - 1)
            n = a.cross(b_).normalized()
            q = po(u, t)
            n = n if n.dot(q - O(u, 0, 0.9)) > 0 else -n
            scr(p, q, n, min_cx=mc)
        for u, mc in ((7.95, 0), (8.7, 0.0)):
            hscr(top, u, 50 if s > 0 else 130, force=True, min_cx=mc)
        c = (po(9.16, 49) + pi(9.16, 49)) / 2
        d = (DOWN + V(0, 0.12, 0)).normalized()
        nz = [(0.07, 0), (0.09, 0.08), (0.15, 0.2), (0.185, 0.34)]
        deco(p, 'nozzle', K.hoop(Shape(), nz + [(r - 0.018, z) for r, z in reversed(nz)], c, axis=d, seg=22))
        deco(p, 'ink', Shape().cyl(c + d * 0.04, 0.072, 0.04, axis=d, seg=16))
        th, rm = Shape(), Shape()
        for u, t in ((8.85, 31), (9.0, 31), (8.92, 65), (9.05, 65)):
            q = po(u, t)
            n = hsurf(u, t if s > 0 else 180 - t)[1]
            th.cyl(q, 0.042, 0.03, axis=n, seg=12)
            K.torus(rm, q + n * 0.012, 0.046, 0.01, axis=n, seg=14, ring=5)
        deco(p, 'ink', th)
        deco(p, 'rcc', rm)
        sf = lambda u, t: (po(u, t), hsurf(u, t if s > 0 else 180 - t)[1])  # noqa: E731
        tiles(p, sf, (7.6, 8.0), (30, 68), 4, 6, ('tile_w', 'line'), share=0.4, avoid=K.screw_points())
        ed = Shape()
        K.skin(ed, sf, (9.08, 9.15), (30, 68), (1, 10), 0.005)
        paint(p, 'black', ed)
    # the tail: a fin on a footing, and a rudder in two halves
    TH = 2.1
    ft = Fine()
    ft.box(O(9.0, -0.2, 1.935), O(7.55, 0.2, 2.1), step=0.25)
    pts = [(7.72, TH), (9.4, TH + 1.67), (9.72, TH + 1.67), (9.02, TH)]
    ft.prism([O(u, -0.125, h - (0.005 if h < TH + 1 else 0)) for u, h in pts], X * 0.25)
    fin = part('tail_fin', 'white', ft, bev=0.025, seg=3)
    le = Shape()
    le.tube([O(7.7, 0, TH - 0.02), O(9.4, 0, TH + 1.67)], [0.085, 0.085], seg=10)
    deco(fin, 'rcc', le)
    fs = {}
    for s in (-1, 1):
        fs[s] = lambda a, b, s=s: (O(7.72 + (a * 1.67) + b * (1.3 - 0.98 * a), s * 0.125, TH + a * 1.67), X * s)
        lines(fin, 'line', fs[s], us=(0.25, 0.5, 0.75), vs=(0.5,), a=(0.02, 0.98), b=(0.08, 0.97), n=1, lift=0.003)
        fl = {'accent': Shape(), 'accent_b': Shape()}
        for k in range(3):
            K.skin(fl['accent' if k != 1 else 'accent_b'], fs[s], (0.80 + k * 0.05, 0.835 + k * 0.05), (0.14, 0.92), (1, 1), 0.005)
        for m, sh in fl.items():
            paint(fin, m, sh)
        q = fs[s](0.24 if s > 0 else 0.6, 0.45)[0]
        scr(fin, q, X * s)
    anchor(top, hull(8.0, 90), UP_O)
    anchor(top, hull(8.65, 90), UP_O)
    for i, (h0, h1) in enumerate(((TH + 0.05, TH + 0.81), (TH + 0.85, TH + 1.63))):
        k = lambda h: 9.02 + (h - TH) * 0.7 / 1.67  # noqa: E731
        w = lambda h: 0.48 - 0.1 * (h - TH) / 1.6  # noqa: E731
        rd = Fine()
        ol = [O(k(h0) + 0.02, 0, h0), O(k(h1) + 0.02, 0, h1), O(k(h1) + 0.02 + w(h1), 0, h1), O(k(h0) + 0.02 + w(h0), 0, h0)]
        wd = (0.115, 0.115, 0.06, 0.06)
        for bm in (rd.bm, rd.px.bm):
            L = [bm.verts.new(p - X * d) for p, d in zip(ol, wd)]
            R = [bm.verts.new(p + X * d) for p, d in zip(ol, wd)]
            bm.faces.new(L)
            bm.faces.new(R[::-1])
            for a in range(4):
                bm.faces.new((L[a], R[a], R[(a + 1) % 4], L[(a + 1) % 4]))
        r = part('rudder', 'white' if i else 'white', rd, min_cx=0.0, bev=0.02)
        hm = (h0 + h1) / 2
        for s in (-1, 1):
            mc = 0.0 if (s > 0) == (i == 0) else 0.6
            q = O(k(hm) + 0.02 + w(hm) * 0.6, s * 0.082, hm + (0.17 if (s > 0) else -0.17))
            scr(r, q, V(s, 0, -0.055 / w(hm)), min_cx=mc)
    # the thrust plate at the back, with three engines
    sh = Fine()
    ts = [k * 7.5 for k in range(48)]
    for bm, tt in ((sh.bm, ts), (sh.px.bm, ts[::2])):
        r0, r1 = [bm.verts.new(hull(8.99, t, 0.04)) for t in tt], [bm.verts.new(hull(9.0, t, 0.04) + DOWN * 0.15) for t in tt]
        for q in r0:
            q.co.z = ZN - 9.02 + 0.0
        bm.faces.new(r0)
        bm.faces.new(r1[::-1])
        for i in range(len(tt)):
            j = (i + 1) % len(tt)
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    pl = part('thrust_plate', 'black', sh, bev=0.025)
    zp = ZN - 9.15
    for x, h in ((0.62, 1.2), (-0.62, 1.2)):
        scr(pl, V(x, YB - h, zp), DOWN)
    for i, (x, h) in enumerate(((0, 1.3), (-0.48, 0.52), (0.48, 0.52))):
        c = V(x, YB - h, zp)
        d = (DOWN + V(0, 0.0 if i else -0.08, 0)).normalized()
        e = Fine()
        prof = K.Curve([(0.45, 0.17), (0.56, 0.14), (0.68, 0.2), (0.93, 0.31), (1.26, 0.38)])
        zs = [0.46 + 0.8 * k / 7 for k in range(8)]
        e.px.cyl(c + DOWN * 0.244, 0.3, 0.512, seg=20)
        e.px.cyl(c + d * 0.86, 0.17, 0.8, axis=d, r2=0.37, seg=20)
        e.look(lambda q: q.cyl(c + DOWN * 0.244, 0.3, 0.512, seg=32, bev=0.03))
        en = part('engine', 'steel', e, bev=0.0)
        deco(en, 'nozzle', K.hoop(Shape(), [(prof(z)[0], z) for z in zs] + [(prof(z)[0] - 0.025, z) for z in reversed(zs)], c, axis=d, seg=26))
        hp = Shape()
        for z in (0.72, 0.85, 0.98, 1.11, 1.23):
            r = prof(z)[0]
            K.hoop(hp, [(r - 0.006, z - 0.012), (r + 0.014, z - 0.01), (r + 0.014, z + 0.01), (r - 0.006, z + 0.012)], c, axis=d, seg=26)
        deco(en, 'steel', hp)
        pp = Shape()
        for k in range(5):
            a = k * 72 * D2R + 0.4
            q = V(math.cos(a), math.sin(a), 0)
            pp.tube([c + q * 0.25 + DOWN * 0.48, c + q * 0.27 + DOWN * 0.58, c + q * 0.17 + DOWN * 0.68], [0.03, 0.03, 0.02], seg=7)
        deco(en, 'copper', pp)
        deco(en, 'glow', K.turned(Shape(), [(0.13, 0.62), (0.21, 0.76), (0.12, 0.86), (0.0, 0.92)], c, axis=d, seg=20))
        dd = (UP_O if i == 0 else V(x, 0, 0).normalized())
        scr(en, c + DOWN * 0.33 + dd * 0.3, dd)
        anchor(pl, c, DOWN)
    for t in (30, 150):
        q = hull(9.0, t, 0.45)
        anchor(fr['f4'], V(q.x, q.y, ZN - FRAMES['f4'] - 0.08), DOWN)
    # the flap under the engines
    bf = part('body_flap', 'black', Fine().box(O(9.95, -0.78, 0.0), O(9.2, 0.78, 0.17), step=0.2), bev=0.03, seg=3)
    sf = lambda u, x: (O(u, x, 0.0), BACK)  # noqa: E731
    tiles(bf, sf, (9.22, 9.93), (-0.75, 0.75), 6, 12, ('tile_a', 'tile_b'), avoid=[O(9.6, x, 0) for x in (-0.4, 0.4)])
    for x in (-0.4, 0.4):
        scr(bf, O(9.6, x, 0.0), BACK)
    # the engine room: fuel pumps, helium bottles and a forest of pipes
    for i, (x, h) in enumerate(((0, 1.12), (-0.38, 0.62), (0.38, 0.62))):
        pu = Fine()
        c = O(8.1, x, h)
        pu.px.box(c - V(0.2, 0.2, 0.4), c + V(0.2, 0.2, 0.4), 0)
        pu.look(lambda q: q.cyl(c, 0.16, 0.7, seg=22, bev=0.03).blob(c + Z * 0.2, (0.2, 0.2, 0.17), seg=18, rings=10).blob(c - Z * 0.2, (0.2, 0.2, 0.17), seg=18, rings=10))
        p = part('turbopump', 'metal', pu, min_cx=0.1 * i)
        t = Shape()
        for k in range(3):
            a = k * 120 * D2R + i
            q = V(math.cos(a) * 0.19, math.sin(a) * 0.19, 0)
            t.tube([c + q + Z * 0.38, c + q * 1.15, c + q - Z * 0.38], [0.028] * 3, seg=7)
        deco(p, 'copper', t)
        n = UP_O if i == 0 else V(x, 0, 0).normalized()
        scr(p, c + n * 0.2, n, min_cx=0.1 * i)
    return top


# ===================================================================== the wings =====================================================================
# The plan of a wing as (x, u): a long strake, then the delta. s mirrors it.
LE = [(0.87, 3.5), (1.42, 5.35), (3.15, 7.35)]          # leading edge: root, kink, tip
UH = 8.12                                                # the hinge line of the elevons
SPLIT = 1.92                                             # between the inner and the outer panels


def le(x):
    if x <= LE[1][0]:
        a, b = LE[0], LE[1]
    else:
        a, b = LE[1], LE[2]
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


def wing(s, frames):
    side = 'right' if s > 0 else 'left'
    G = 0.09        # the panels stop this far behind the leading edge strip

    def slab(x0, x1, h0, h1, u1=UH, back=G, step=0.16):
        """A slab of wing between x0 and x1, cut into a grid for the shading."""
        sh = Fine()
        xs = [x0, x1] if x1 <= LE[1][0] or x0 >= LE[1][0] else [x0, LE[1][0], x1]
        for bm, fine in ((sh.bm, True), (sh.px.bm, False)):
            xx = []
            for a, b in zip(xs, xs[1:]):
                n = max(1, round((b - a) / step)) if fine else 1
                xx += [a + (b - a) * k / n for k in range(n)]
            xx.append(x1)
            nu = max(2, round((u1 - le(x0) - back) / 0.24)) if fine else 1
            row = [[(x, le(x) + back * 1.3 + (u1 - le(x) - back * 1.3) * k / nu) for k in range(nu + 1)] for x in xx]
            K.slab_into(bm, [[O(u, s * x, h1) for x, u in r] for r in row], [[O(u, s * x, h0) for x, u in r] for r in row], smooth=False)
        return sh
    core = part(f'wing_{side}', 'frame', slab(0.875, 3.0, 0.152, 0.3, back=0.13), bev=0.012, seg=1)
    rib = Shape()
    for x in (1.1, 1.45, 1.75, 2.3, 2.65):
        for h0, h1 in ((0.147, 0.153), (0.299, 0.305)):
            rib.box(O(UH - 0.05, s * x - 0.015, h0), O(le(x) + 0.25, s * x + 0.015, h1), 0)
    for u in (5.9, 6.6, 7.3, 7.9):
        w = 0
        for x in (3.0, 2.6, 2.2, 1.9, 1.6, 1.3):
            if le(x) + 0.2 < u:
                w = x
                break
        for h0, h1 in ((0.147, 0.153), (0.299, 0.305)):
            rib.box(O(u + 0.015, min(s * 0.9, s * w), h0), O(u - 0.015, max(s * 0.9, s * w), h1), 0)
    deco(core, 'steel', rib)
    top_h, bot_h = (0.288, 0.45), (0.0, 0.164)
    tp = lambda u, x: (O(u, s * x, top_h[1]), FRONT)  # noqa: E731
    bt = lambda u, x: (O(u, s * x, bot_h[0]), BACK)  # noqa: E731
    ti = part(f'wing_top_{side}', 'white', slab(0.875, SPLIT - 0.01, *top_h), bev=BEV)
    to = part(f'wing_top_{side}', 'white', slab(SPLIT + 0.01, 3.13, *top_h), bev=BEV)
    bi = part(f'wing_belly_{side}', 'black', slab(0.875, SPLIT - 0.01, *bot_h), bev=BEV)
    bo = part(f'wing_belly_{side}', 'black', slab(SPLIT + 0.01, 3.13, *bot_h), bev=BEV)
    for p, pts, f in ((ti, ((1.2, 5.35, 0), (1.56, 7.72, 0), (1.56, 6.45, 0.3)), tp), (to, ((2.25, 7.7, 0), (2.8, 7.75, 0.3)), tp),
                      (bi, ((1.2, 5.35, 0), (1.56, 7.72, 0), (1.2, 6.55, 0.5)), bt), (bo, ((2.25, 7.7, 0), (2.88, 7.8, 0.3)), bt)):
        for x, u, mc in pts:
            q, n = f(u, x)
            scr(p, q, n, min_cx=mc)
        av = [f(u, x)[0] for x, u, _ in pts]
        x0, x1 = (0.9, SPLIT - 0.03) if p in (ti, bi) else (SPLIT + 0.03, 3.1)
        ok = lambda u, x: u - 0.12 > le(x) + G * 1.3 and u < UH - 0.05  # noqa: E731
        if f is bt:
            tiles(p, bt, (3.6 if p is bi else 5.9, UH), (x0, x1), 34 if p is bi else 17, 8 if p is bi else 9, ('tile_a', 'tile_b'), avoid=av, keep=lambda u, x: ok(u, x) and ok(u, x + 0.06))
        else:
            sm = Shape()
            for u in (6.1, 6.9, 7.45):
                xe = min(x1, LE[1][0] + (u - 0.2 - LE[1][1]) * (LE[2][0] - LE[1][0]) / (LE[2][1] - LE[1][1]))
                if xe > x0 + 0.1:
                    K.skin(sm, tp, (u - 0.005, u + 0.005), (x0, xe), (1, 1), 0.003)
            paint(p, 'line', sm)
    for x, u in ((1.25, 5.9), (1.5, 7.1), (2.3, 7.35)):
        anchor(core, O(u, s * x, 0.3), FRONT, min_cx=0.0 if x < 2 else 0.4)
        anchor(core, O(u, s * x, 0.152), BACK, min_cx=0.0 if x > 2 else 0.4)
    # markings: a roundel on one wing, stripes and the name on the other
    fr_ = frame(O(7.32, s * 2.45, top_h[1]), X, Z, FRONT)
    if s < 0:
        ro = {'accent': Shape(), 'white': Shape(), 'accent_b': Shape()}
        cc = O(6.95, s * 1.42, top_h[1])
        ro['accent'].cyl(cc, 0.24, 0.012, axis=Y, seg=36)
        ro['white'].cyl(cc, 0.19, 0.018, axis=Y, seg=36)
        ro['accent_b'].prism([cc + V((0.17 if k % 2 == 0 else 0.07) * math.sin(k * math.pi / 5), -0.004, (0.17 if k % 2 == 0 else 0.07) * math.cos(k * math.pi / 5)) for k in range(10)], V(0, -0.009, 0))
        for m, sh in ro.items():
            deco(ti, m, sh)['decal'] = 1
        K.letters(tx := Shape(), 'H-1', fr_ @ Matrix.Translation((0.0, 0.08, 0)), 0.2, 0.01, 0.006)
        deco(to, 'ink', tx)['decal'] = 1
    else:
        for m, k in (('accent', 0), ('accent_b', 1), ('accent', 2)):
            sh = Shape()
            K.skin(sh, tp, (7.02 + k * 0.1, 7.08 + k * 0.1), (1.0, 1.75), (1, 1), 0.005)
            paint(ti, m, sh)
        K.letters(tx := Shape(), 'HORIZON', fr_ @ Matrix.Translation((0.03, 0.07, 0)), 0.125, 0.01, 0.003)
        deco(to, 'ink', tx)['decal'] = 1
    deco(to, 'white', Shape().box(O(UH, s * 3.145 - 0.02, 0.02), O(le(3.13) + 0.05, s * 3.145 + 0.02, 0.44), 0.012))
    # the leading edge: grey carbon, rounded, in two pieces
    for i, (a, b) in enumerate(((LE[0], LE[1]), (LE[1], LE[2]))):
        A, C = O(a[1], s * a[0], 0.225), O(b[1], s * b[0], 0.225)
        d = (C - A).normalized()
        n = d.cross(Y).normalized()
        n = n if n.z > 0 else -n
        L = (C - A).length
        fr2 = frame(A, d, n.cross(d) if (n.cross(d)).y < 0 else -(n.cross(d)), n)
        x0, x1 = (0.03, L - 0.01) if i == 0 else (0.01, L + 0.02)
        pr = [(-0.2, -0.03), (-0.215, 0.02), (-0.17, 0.12), (-0.09, 0.19), (0.0, 0.215), (0.09, 0.19), (0.17, 0.12), (0.215, 0.02), (0.2, -0.03)]
        sh = Fine()
        nn = max(3, round(L / 0.16))
        for bm, m in ((sh.bm, nn), (sh.px.bm, 1)):
            rows = [[bm.verts.new(fr2 @ V(x0 + (x1 - x0) * k / m, q, r)) for q, r in pr] for k in range(m + 1)]
            for r0, r1 in zip(rows, rows[1:]):
                for j in range(len(pr)):
                    jj = (j + 1) % len(pr)
                    bm.faces.new((r0[j], r0[jj], r1[jj], r1[j]))
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1][::-1])
        p = part(f'wing_edge_{side}', 'rcc', sh, bev=0.012, seg=1)
        gr = Shape()
        for k in range(1, nn // 2 + 1):
            x = x0 + (x1 - x0) * k * 2 / nn
            for (q0, r0), (q1, r1) in zip(pr[1:-1], pr[2:-1]):
                e = V(0, q1 - q0, r1 - r0)
                gr.box((-0.006, 0, -0.004), (0.006, e.length, 0.003), 0, fr2 @ frame(V(x, q0, r0), X, e.normalized(), X.cross(e.normalized())))
        deco(p, 'dark', gr)
        for k, mc in (((0.3, 0), (0.75, 0.5)) if i == 0 else ((0.22, 0), (0.72, 0))):
            scr(p, fr2 @ V(L * k, 0, 0.215), n, min_cx=mc)
    # the elevons behind the hinge
    for x0, x1, mc in ((0.95, SPLIT - 0.02, 0), (SPLIT + 0.02, 3.13, 0)):
        ev = Fine()
        for bm in (ev.bm, ev.px.bm):
            n = 7 if bm is ev.bm else 1
            rows = []
            for k in range(n + 1):
                x = s * (x0 + (x1 - x0) * k / n)
                ue = 8.86 - 0.14 * (abs(x) - 0.95) / 2.2
                rows.append([bm.verts.new(O(u, x, h)) for u, h in ((UH + 0.03, 0.02), (UH + 0.03, 0.43), ((UH + ue) / 2, 0.37), (ue, 0.26), (ue, 0.08), ((UH + ue) / 2, 0.03))])
            for r0, r1 in zip(rows, rows[1:]):
                for j in range(6):
                    bm.faces.new((r0[j], r0[(j + 1) % 6], r1[(j + 1) % 6], r1[j]))
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1][::-1])
        p = part(f'elevon_{side}', 'white', ev, bev=0.018)
        xm = (x0 + x1) / 2
        sf = lambda u, x: (O(u, s * x, 0.02 + (0.01 if u < 8.5 else 0.01 + 0.05 * (u - 8.47) / 0.35)), BACK)  # noqa: E731
        bl = Shape()
        K.skin(bl, sf, (UH + 0.05, 8.68), (x0 + 0.03, x1 - 0.03), (2, 4), -0.02)
        paint(p, 'black', bl)
        scr(p, O(8.37, s * (xm + 0.18), 0.402), V(0, -1, -0.17))
        scr(p, O(8.37, s * (xm - 0.22), 0.0275), V(0, 1, 0), min_cx=0.4)


booster(-1)
booster(1)
tank()
FR = orbiter_frames()
nose()
cabin()
payload_bay()
aft(FR)
for side in (-1, 1):
    wing(side, FR)

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.4, ao=0.65, edge=0.14, grime=0.13, base=0.93, grain={'tank': ((3.5, 3.5, 1.2), 0.16), 'tank_b': ((3.5, 3.5, 1.2), 0.16)})
B.save(ROOT, 'shuttle')
