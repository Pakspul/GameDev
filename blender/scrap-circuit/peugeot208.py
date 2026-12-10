"""The Tin Can as a small five-door hatchback after the Peugeot 208 (2015, after its facelift), in grey.

    .blender-venv/bin/python blender/scrap-circuit/peugeot208.py [views.png]

Writes games/scrap-circuit/cars/tincan.glb and blender/scrap-circuit/peugeot208.blend, and with a file name a
sheet of four views to look at it. A look-alike, not a replica: no badges, no names, and a gun on the bonnet.

Built after the real car's measurements, in metres: 3.96 long, 1.74 wide (without the mirrors), 1.46 high, a
wheelbase of 2.54 m and 195/55 R16 tyres. The body is lofted along X from cross sections (kit.Body), the glass
house is a second loft on top of it, and the lights, grilles and plates are patches that lie on the body.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
from kit import curve, smoothstep, lerp  # noqa: E402

XF, XR = 1.985, -1.985          # the front and the back
AXF, AXR = 1.16, -1.38          # the axles
WR, TRACK = 0.31, 0.737         # wheel radius, half the track
ARCH = 0.372                    # wheel arch radius
XWS, XRW = 0.74, -1.80          # where the windscreen and the rear window meet the body

# ---- The body's shape -----------------------------------------------------------------------------------------
# The shoulder: the bonnet's edges at the front, the line under the side windows, the top of the tailgate.
TOP = curve([(-1.985, 0.93), (-1.95, 0.975), (-1.90, 0.995), (-1.80, 1.012), (-1.62, 1.03), (-1.40, 1.022),
             (-1.0, 0.998), (-0.4, 0.974), (0.3, 0.95), (0.74, 0.934), (1.0, 0.908), (1.3, 0.868), (1.6, 0.818),
             (1.80, 0.782), (1.90, 0.758), (1.985, 0.72)])
BOTTOM = curve([(-1.985, 0.36), (-1.93, 0.27), (-1.80, 0.23), (-1.5, 0.19), (-1.0, 0.17), (1.0, 0.17),
                (1.5, 0.19), (1.75, 0.20), (1.90, 0.205), (1.985, 0.215)])
CROWN = curve([(-1.985, 0.01), (-1.80, 0.012), (-1.6, 0.0), (0.6, 0.0), (0.8, 0.03), (1.985, 0.035)])
WIDTH = curve([(-1.985, 0.835), (-1.6, 0.858), (-1.38, 0.866), (-0.5, 0.866), (0.4, 0.862), (1.16, 0.856),
               (1.5, 0.842), (1.985, 0.80)])


def half_width(x):
    """The body's half width at x, with rounded corners seen from above (a superellipse at each end)."""
    w = WIDTH(x)
    if x > 1.55:
        t = min(1.0, (x - 1.55) / (XF - 1.55))
        w *= (1 - t ** 3.0) ** (1 / 3.0)
    elif x < -1.70:
        t = min(1.0, (-1.70 - x) / (-1.70 - XR))
        w *= (1 - t ** 3.4) ** (1 / 3.4)
    return w


def lower(x):
    """The body's cross section at x, left half, bottom middle round to top middle (15 points)."""
    W, T, B, c = half_width(x), TOP(x), BOTTOM(x), CROWN(x)
    h = T - B
    zs = [B, B, B + 0.012, B + 0.05, B + 0.12, B + 0.45 * h, B + 0.70 * h, max(T - 0.09, B + 0.76 * h),
          max(T - 0.035, B + 0.88 * h), T - 0.008]
    ys = [0, 0.6, 0.88, 0.965, 0.993, 1.0, 0.995, 0.975, 0.945, 0.905]
    pts = [(y * W, z) for y, z in zip(ys, zs)]
    pts += [(0.84 * W, T + 0.12 * c), (0.70 * W, T + 0.45 * c), (0.48 * W, T + 0.78 * c), (0.24 * W, T + 0.95 * c),
            (0.0, T + c)]
    return pts


def lean(x, y, z):
    """The nose leans back above the bumper and tucks in below it; the tailgate leans a little forward."""
    k = smoothstep(1.45, XF, x)
    x -= k * (0.32 * max(0.0, z - 0.45) + 0.45 * max(0.0, 0.30 - z))
    k = smoothstep(-1.70, XR, x)
    x += k * (0.10 * max(0.0, z - 0.55) + 0.35 * max(0.0, 0.32 - z))
    return x, y, z


ROOF = curve([(-1.80, 1.012), (-1.76, 1.12), (-1.70, 1.25), (-1.64, 1.335), (-1.58, 1.382), (-1.48, 1.405),
              (-1.0, 1.425), (-0.5, 1.43), (-0.2, 1.41), (0.0, 1.375), (0.2, 1.30), (0.45, 1.155), (0.62, 1.04),
              (0.74, 0.934)])
ROOF_W = curve([(-1.80, 0.70), (-1.6, 0.60), (-1.2, 0.615), (-0.4, 0.625), (0.0, 0.62), (0.4, 0.66), (0.74, 0.74)])


def house(x):
    """The glass house's cross section at x, left half (12 points): from inside the body, up the side window,
    over the roof's edge to the middle."""
    W, T, R, wr = half_width(x), TOP(x), ROOF(x), ROOF_W(x)
    zb = T + 0.022
    rs = max(R - 0.06, zb + 0.004)
    pts = [(0.86 * W, T - 0.03), (0.90 * W, T + 0.004), (0.895 * W, zb)]
    yb, yr = 0.895 * W, min(wr + 0.035, 0.895 * W)
    for t in (0.25, 0.5, 0.75, 1.0):
        pts.append((lerp(yb, yr, t) + 0.01 * math.sin(math.pi * t), lerp(zb, rs, t)))
    pts += [(min(wr + 0.018, yr), max(R - 0.028, rs + 0.002)), (wr - 0.025, max(R - 0.006, rs + 0.004)),
            (0.75 * wr, R + 0.014), (0.4 * wr, R + 0.021), (0.0, R + 0.023)]
    return pts


BODY = K.Body(lower, lean)
HOUSE = K.Body(house)


def s_at(body, x, z, top=9):
    """The s on the side of `body` at x where the surface is at height z."""
    half = body.section(x)
    for j in range(top):
        z0, z1 = half[j][1], half[j + 1][1]
        if z0 <= z <= z1 and z1 > z0:
            return j + (z - z0) / (z1 - z0)
    return 0.0 if z < half[0][1] else float(top)


def on_end(y, z, front=True):
    """(x, s) of the point on the front (or back) face at height z, y from the middle."""
    y = max(y, 0.004)
    lo, hi = (1.5, XF) if front else (XR, -1.6)
    for _ in range(40):
        mid = (lo + hi) / 2
        far = abs(BODY.point(mid, s_at(BODY, mid, z)).y)
        if (far > y) == front:
            lo = mid
        else:
            hi = mid
    x = (lo + hi) / 2
    return x, s_at(BODY, x, z)


def on_side(x, z):
    return x, s_at(BODY, x, z)


def stations(a, b, n, ends=0.5):
    """n + 1 stations from a to b, closer together at both ends."""
    out = []
    for i in range(n + 1):
        u = i / n
        out.append(lerp(a, b, lerp(u, (1 - math.cos(math.pi * u)) / 2, ends)))
    return out


# ---- Build ----------------------------------------------------------------------------------------------------
sc = K.reset()
M = {
    'paint': K.mat('paint', '#8b8f94', rough=0.32, metal=0.45, coat=0.7),
    'black': K.mat('black', '#151617', rough=0.65),
    'black_gloss': K.mat('black_gloss', '#0d0e0f', rough=0.12, coat=0.5),
    'chrome': K.mat('chrome', '#d4d7db', rough=0.12, metal=1.0),
    'glass': K.mat('glass', '#151c23', rough=0.04, coat=1.0),
    'lamp': K.mat('lamp', '#c9d3da', rough=0.08, metal=0.5),
    'lamp_led': K.mat('lamp_led', '#f2f6ff', rough=0.2, emit=4.0),
    'tail': K.mat('tail', '#a8141d', rough=0.15, emit=0.6),
    'tail_dark': K.mat('tail_dark', '#4a0b10', rough=0.1),
    'plate': K.mat('plate', '#e6e6df', rough=0.5),
    'tyre': K.mat('tyre', '#171717', rough=0.85),
    'rim': K.mat('rim', '#b7bcc2', rough=0.28, metal=0.9),
    'gun': K.mat('gun', '#3b3e43', rough=0.45, metal=0.6),
}
NAMES = list(M)
IDX = {n: i for i, n in enumerate(NAMES)}
MATS = [M[n] for n in NAMES]

# The body.
xs = stations(XR, XF, 70)


def body_mat(i, j, c):
    if j <= 1:
        return IDX['black']                       # the underside
    if c.x > 1.70 and c.z < 0.27:
        return IDX['black']                       # the lip under the front bumper
    if c.x < -1.78 and c.z < 0.37:
        return IDX['black']                       # the diffuser under the rear bumper
    return IDX['paint']


body = BODY.mesh('body', xs, MATS, body_mat)
for x, r, zc in ((AXF, ARCH, 0.33), (AXR, ARCH - 0.005, 0.335)):
    for side in (1, -1):
        cutter = K.cyl('arch', (x, side * 0.50, zc), (x, side * 1.2, zc), r, M['black'], seg=32)
        K.cut(body, cutter)

# The glass house.
hx = stations(XRW, XWS, 44, ends=0.6)


def house_mat(i, j, c):
    x = c.x
    if j == 0:
        return IDX['paint']
    if j == 1:
        return IDX['chrome'] if -1.30 < x < 0.62 else IDX['paint']       # the chrome line under the windows
    if 2 <= j <= 5:                                                   # the side windows
        if x > 0.56:
            return IDX['black']                                       # the corner by the mirror
        if -0.36 < x < -0.26:
            return IDX['black_gloss']                                 # the B pillar
        if x < -1.30:
            return IDX['paint']                                       # the C pillar
        return IDX['glass']
    if j == 6:                                                        # the frame over the side windows
        return IDX['black'] if -1.30 < x < 0.56 else IDX['paint']
    if j == 7:
        return IDX['paint']                                           # the roof's edge, the A pillars
    if x > -0.10:
        return IDX['black'] if x < -0.03 else IDX['glass']            # the windscreen, its black band at the top
    if x < -1.585:
        return IDX['glass'] if x < -1.62 else IDX['black']            # the rear window
    return IDX['paint']


HOUSE.mesh('house', hx, MATS, house_mat)

# The front: the floating grille in its chrome frame, the plate, the fog lamp pockets, the swept head lights.
BODY.patch('grille_frame', M['chrome'], lambda a, b: on_end(lerp(0.0, lerp(0.585, 0.50, b), a), lerp(0.20, 0.535, b)),
           na=12, nb=6, lift=0.004)
BODY.patch('grille', M['black'], lambda a, b: on_end(lerp(0.0, lerp(0.56, 0.478, b), a), lerp(0.222, 0.515, b)),
           na=12, nb=6, lift=0.007)
BODY.patch('grille_bar', M['chrome'], lambda a, b: on_end(lerp(0.0, 0.47, a), lerp(0.43, 0.447, b)),
           na=8, nb=1, lift=0.010)
BODY.patch('plate_front', M['plate'], lambda a, b: on_end(lerp(0.0, 0.25, a), lerp(0.29, 0.39, b)),
           na=4, nb=1, lift=0.012)
BODY.patch('fog', M['black'], lambda a, b: on_end(lerp(0.625, 0.775, a), lerp(0.225, 0.35, b)),
           na=5, nb=3, lift=0.005)
BODY.patch('fog_lamp', M['lamp_led'], lambda a, b: on_end(lerp(0.655, 0.75, a), lerp(0.32, 0.334, b)),
           na=3, nb=1, lift=0.008)

AC = 0.42    # the share of the head light on the front face; the rest runs back along the wing


def headlight(a, b):
    """The head light: from beside the grille's top corner out to the front corner, then back along the top of
    the wing, narrowing to a point."""
    if a <= AC:
        t = a / AC
        z_lo, z_hi = lerp(0.615, 0.56, t ** 0.8), lerp(0.66, 0.75, t ** 0.6)
        return on_end(lerp(0.34, 0.75, t), lerp(z_lo, z_hi, b))
    t = (a - AC) / (1 - AC)
    xc = on_end(0.75, lerp(0.56, 0.75, b))[0]
    x = lerp(xc, 1.36, t)
    s_lo = lerp(s_at(BODY, x, 0.56), 8.85, t ** 0.75)
    s_hi = lerp(s_at(BODY, x, 0.75), 9.6, t)
    return x, lerp(s_lo, s_hi, b)


BODY.patch('headlight', M['lamp'], headlight, na=24, nb=5, lift=0.005)
BODY.patch('headlight_inner', M['black_gloss'], lambda a, b: headlight(lerp(0.12, 0.42, a), lerp(0.2, 0.5, b)),
           na=10, nb=3, lift=0.008)
BODY.patch('drl', M['lamp_led'], lambda a, b: headlight(lerp(0.03, 0.93, a), lerp(0.66, 0.82, b)),
           na=20, nb=1, lift=0.010)

# The back: lights round the corners, the plate on the tailgate, a chrome strip, reflectors.


def taillight(a, b):
    x = lerp(-1.972, -1.735, a)
    z_lo = lerp(0.795, 0.86, a ** 1.5)
    z_hi = lerp(0.975, 0.985, a)
    return on_side(x, lerp(z_lo, z_hi, b))


BODY.patch('taillight', M['tail'], taillight, na=16, nb=5, lift=0.005)
BODY.patch('tail_claw', M['tail_dark'], lambda a, b: taillight(lerp(0.12, 0.62, a), lerp(0.35 + 0.2 * a, 0.55 + 0.2 * a, b)),
           na=8, nb=2, lift=0.008)
BODY.patch('plate_rear', M['plate'], lambda a, b: on_end(lerp(0.0, 0.25, a), lerp(0.585, 0.69, b), front=False),
           na=4, nb=1, lift=0.006)
BODY.patch('tail_strip', M['chrome'], lambda a, b: on_end(lerp(0.0, 0.34, a), lerp(0.715, 0.73, b), front=False),
           na=5, nb=1, lift=0.006)
BODY.patch('reflector', M['tail'], lambda a, b: on_end(lerp(0.60, 0.74, a), lerp(0.33, 0.36, b), front=False),
           na=3, nb=1, lift=0.006)

# The sides: door shut lines and handles.
for xd, z0, z1 in ((0.745, 0.26, 0.92), (-0.31, 0.24, 0.96), (-1.06, 0.62, 0.99)):
    BODY.patch('shut', M['black'], lambda a, b, xd=xd, z0=z0, z1=z1: on_side(xd + lerp(-0.004, 0.004, a), lerp(z0, z1, b)),
               na=1, nb=8, lift=0.0015)
for xh in (0.10, -0.68):
    BODY.patch('handle', M['paint'], lambda a, b, xh=xh: on_side(xh + lerp(-0.07, 0.07, a), lerp(0.855, 0.885, b)),
               na=3, nb=1, lift=0.012, thick=0.01)

# The roof spoiler, with the third brake light.
HOUSE.patch('spoiler', M['paint'], lambda a, b: (lerp(-1.47, -1.60, a), lerp(6.6, 11.0, b)), na=3, nb=6, lift=0.012, thick=0.02)
K.box('spoiler_lip', (-1.665, -1.56), (-0.56, 0.56), (1.385, 1.405), M['paint'], bevel=0.008)
K.box('brake_light', (-1.668, -1.64), (-0.14, 0.14), (1.372, 1.386), M['tail'])

# The mirrors, on black arms.
for side in (1, -1):
    K.box('mirror_arm', (0.56, 0.66), sorted((side * 0.80, side * 0.90)), (0.955, 0.985), M['black'], bevel=0.008)
    bm = K.bmesh.new()
    K.bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1)
    for v in bm.verts:
        p = v.co
        sx = 0.075 if p.x > 0 else 0.035                               # rounded in front, cut off behind
        v.co = K.Vector((0.585 + p.x * sx, side * (0.915 + p.y * 0.085), 1.0 + p.z * 0.062))
    K.obj('mirror', bm, [M['paint']])
    K.box('mirror_glass', (0.548, 0.552), sorted((side * 0.85, side * 0.98)), (0.955, 1.045), M['glass'])

# The wheels: tyres, five double spokes, the dark inside of the rim.
for x in (AXF, AXR):
    for side in (1, -1):
        c = (x, side * TRACK, WR)
        K.lathe('tyre', [(0.285, -0.098), (0.304, -0.085), (WR, -0.055), (WR, 0.055), (0.304, 0.085), (0.285, 0.098),
                         (0.205, 0.094)], M['tyre'], seg=20, center=c, axis_y=side)
        K.lathe('rim_lip', [(0.205, 0.094), (0.19, 0.08)], M['rim'], seg=20, center=c, axis_y=side)
        K.lathe('rim_well', [(0.0, 0.03), (0.19, 0.03), (0.19, 0.08)], M['black'], seg=12, center=c, axis_y=side)
        K.lathe('hub', [(0.0, 0.088), (0.05, 0.085), (0.055, 0.05)], M['rim'], seg=8, center=c, axis_y=side)
        for k in range(10):
            a = math.tau * (k // 2) / 5 + (0.17 if k % 2 else -0.17)
            bm = K.bmesh.new()
            K.bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts:
                r = lerp(0.045, 0.192, v.co.x + 0.5)
                t = v.co.z * lerp(0.028, 0.02, v.co.x + 0.5)          # a spoke narrows towards the rim
                yy = lerp(0.062, 0.084, v.co.y + 0.5) - 0.01 * (v.co.x + 0.5)
                ca, sa = math.cos(a), math.sin(a)
                v.co = K.Vector((x + r * ca - t * sa, side * (TRACK + yy), WR + r * sa + t * ca))
            K.obj('spoke', bm, [M['rim']])

# The gun, bolted to the bonnet.
K.box('gun_plate', (0.80, 1.20), (-0.13, 0.13), (TOP(1.0) + 0.02, TOP(1.0) + 0.05), M['gun'], bevel=0.01)
K.box('gun_body', (0.84, 1.16), (-0.085, 0.085), (TOP(1.0) + 0.05, TOP(1.0) + 0.17), M['gun'], bevel=0.015)
K.box('gun_ammo', (0.88, 1.08), (0.085, 0.16), (TOP(1.0) + 0.05, TOP(1.0) + 0.14), M['black'], bevel=0.01)
K.cyl('gun_barrel', (1.16, 0, TOP(1.0) + 0.11), (1.86, 0, TOP(1.0) + 0.11), 0.028, M['gun'], seg=10)
K.cyl('gun_muzzle', (1.80, 0, TOP(1.0) + 0.11), (1.90, 0, TOP(1.0) + 0.11), 0.04, M['black'], seg=10)

car = K.join('tincan')
K.smooth(car, 38)
K.stats(car)
K.save_blend('peugeot208')
K.export_glb('tincan')
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_views(os.path.abspath(sys.argv[-1]))
