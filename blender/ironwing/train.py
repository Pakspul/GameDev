"""Ironwing's armoured train (enemy types "loco", "gunwagon", "armorwagon"), modelled on the armoured trains of
the Russian army: a small diesel shunter under armour plate, flatcars with an armoured wall and a BMP-2 turret,
and armoured boxcars (docs/IRONWING.md, "Earth's vehicles").

Builds each car with the style sheet in kit.py, saves blender/ironwing/train-<car>.blend and renders, all
driving along +X like the code drawings: loco.png (36 x 20 field units) with locoT.png (its twin 23 mm gun,
26 x 12), gunwagon.png (32 x 18) with gunwagonT.png (the BMP-2 turret, 30 x 12), and armorwagon.png (32 x 18).
A turret's ring is the middle of its sprite: the game turns it to the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/train.py [preview.png]
With a path, it also renders a three-quarter view of each car (preview-loco.png, ...).

Scale: Europe's railway is drawn with its rails 5.4 units apart, so 3.5 units a metre makes the cars as wide as
real ones on that track (3.1 m, 11 units). The cars are short ones, as long as the game's train has room for (34
units from car to car): the locomotive is 9.5 m, a little shorter than a TGM4 shunter, the cars 9 m. Field green with darker blobs, the army's red
chevron on each roof, yellow and black on the locomotive's front.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

S = 3.45               # field units a metre: 1.52 m between the rails is the game's 5.4 units


def m(*v):
    return tuple(x * S for x in v)


def sym(half):
    """A symmetric outline from its left half (y > 0), front to back."""
    return [(x, -y) for x, y in half] + [(x, y) for x, y in reversed(half)]


def materials():
    return {
        'green': K.camo('tr_green', '#6e7a5a', '#4b5540', scale=0.035, amount=0.58),
        'green_flat': K.mat('tr_green_flat', '#66704f', 0.65),
        'green_dark': K.mat('tr_green_dark', '#465036', 0.7),
        'frame': K.mat('tr_frame', '#2b2a26', 0.7),
        'wheel': K.mat('tr_wheel', '#3a3833', 0.5, metal=0.6),
        'soot': K.mat('tr_soot', 'soot', 0.7),
        'metal': K.mat('tr_metal', 'gunmetal', 0.4, metal=0.7),
        'glass': K.mat('tr_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
        'yellow': K.mat('tr_yellow', '#e2b83a', 0.5),
        'black': K.mat('tr_black', '#1c1b18', 0.6),
        'red': K.mat('tr_red', 'red', 0.5),
        'sand': K.mat('tr_sandbag', '#a89a72', 0.9),
    }


def chassis(M, half_len, bogies):
    """The frame, the bogies under it (wheels showing at the sides), the couplers and buffers at both ends."""
    K.box('frame', m(-half_len, half_len), m(-1.45, 1.45), m(0.75, 1.05), M['frame'], bevel=0.04)
    for bx in bogies:
        K.box('bogie', m(bx - 1.2, bx + 1.2), m(-1.1, 1.1), m(0.3, 0.8), M['frame'], bevel=0.05)
        for dx in (-0.8, 0.8):
            for s in (1, -1):
                K.wheel('wheel', m(bx + dx, 0.76 * s, 0.48), 0.45 * S, 0.14 * S, M['wheel'], seg=16)
    for s in (1, -1):
        K.box('coupler', m(*sorted((s * half_len, s * (half_len + 0.35)))), m(-0.18, 0.18), m(0.8, 1.0), M['metal'], bevel=0.02)
        for y in (-0.85, 0.85):
            K.cyl('buffer', m(s * half_len, y, 0.9), m(s * (half_len + 0.3), y, 0.9), 0.17 * S, M['metal'], seg=12)


def chevron(M, x, z, size=0.45):
    """The army's red chevron on a roof, its point to the back."""
    for sgn in (1, -1):
        x0, y0, x1, y1 = x - size * 0.5, 0.0, x + size * 0.5, size * sgn
        nx, ny = -(y1 - y0), (x1 - x0)
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln * 0.07, ny / ln * 0.07
        pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
        K.prism('chevron', [m(px, py, z) for px, py in pts], [m(px, py, z + 0.04) for px, py in pts], M['red'], bevel=0)


def armour_box(name, M, x0, x1, half_w, z0, z1, inset=0.18, mat='green'):
    """An armoured box with its sides sloping in."""
    lo = sym([(x1, half_w), (x0, half_w)])
    hi = sym([(x1 - inset, half_w - inset), (x0 + inset * 0.5, half_w - inset)])
    return K.prism(name, [m(x, y, z0) for x, y in lo], [m(x, y, z1) for x, y in hi], M[mat], bevel=0.06)


def preview(name):
    if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
        base, ext = os.path.splitext(os.path.abspath(sys.argv[-1]))
        K.render_preview(f'{base}-{name}{ext}', dist=80)


# ---- The locomotive: a TGM4 shunter under armour, its long hood in front, the cab behind ----
LOCO_GUN = 2.1        # metres ahead of the middle: render.js TURRETS
sc = K.setup(36, 20)
M = materials()
chassis(M, 4.75, (2.6, -2.6))
# Walkways along both sides, with their handrails.
for s in (1, -1):
    K.box('walkway', m(-4.75, 4.75), sorted(m(1.2 * s, 1.55 * s)), m(1.05, 1.12), M['green_dark'], bevel=0.02)
    K.box('rail', m(-4.4, 4.4), sorted(m(1.5 * s, 1.55 * s)), m(1.12, 1.9), M['metal'], bevel=0.0)
# The long hood in armour plate, its grilles, the gun mount on it; the cab; the short hood behind.
armour_box('hood', M, -0.2, 4.5, 1.12, 1.1, 2.75, inset=0.2)
for k in range(5):
    x = 3.4 - k * 0.3
    K.box('grille', m(x, x + 0.18), m(-0.55, 0.55), m(2.72, 2.78), M['soot'], bevel=0.01)
K.cyl('fan', m(0.95, 0, 2.7), m(0.95, 0, 2.8), 0.48 * S, M['soot'], seg=20)
armour_box('cab', M, -2.7, -0.2, 1.5, 1.1, 3.35, inset=0.22)
K.box('cab_roof', m(-2.35, -0.5), m(-1.08, 1.08), m(3.3, 3.42), M['green_flat'], bevel=0.05)
for y in (-0.7, 0.7):
    K.box('window', m(-0.42, -0.25), m(y - 0.32, y + 0.32), m(2.9, 3.15), M['glass'], bevel=0.01)
K.box('hatch', m(-2.0, -1.35), m(-0.35, 0.35), m(3.4, 3.48), M['green_dark'], bevel=0.03)
chevron(M, -1.45, 3.42)
armour_box('short_hood', M, -4.5, -2.7, 1.05, 1.1, 2.5, inset=0.18)
K.cyl('exhaust', m(-3.5, 0, 2.4), m(-3.5, 0, 2.7), 0.16 * S, M['soot'], seg=12)
# The front: a plough with yellow and black stripes, two lamps.
K.prism('plough', [m(4.75, -1.45, 0.3), m(5.15, -0.4, 0.3), m(5.15, 0.4, 0.3), m(4.75, 1.45, 0.3)],
        [m(4.75, -1.45, 1.0), m(5.0, -0.35, 1.0), m(5.0, 0.35, 1.0), m(4.75, 1.45, 1.0)], M['green_dark'], bevel=0.04)
for k in range(6):
    y0 = -1.2 + k * 0.4
    K.box('stripe', m(4.5, 4.78), m(y0, y0 + 0.4), m(1.12, 1.2), M['yellow' if k % 2 else 'black'], bevel=0)
for y in (-0.6, 0.6):
    K.cyl('lamp', m(4.45, y, 2.2), m(4.55, y, 2.2), 0.14 * S, M['glass'], seg=12)
# The gun: a ZU-23-2 (two 23 mm barrels) behind a shield, on a ring on the hood. Its own sprite.
with K.part('gun', m(LOCO_GUN, 0)) as G:
    K.cyl('ring', m(LOCO_GUN, 0, 2.75), m(LOCO_GUN, 0, 2.95), 0.95 * S, M['green_flat'], seg=24)
    K.prism('shield', [m(LOCO_GUN + 0.55, -0.85, 2.95), m(LOCO_GUN + 0.75, -0.85, 2.95), m(LOCO_GUN + 0.75, 0.85, 2.95), m(LOCO_GUN + 0.55, 0.85, 2.95)],
            [m(LOCO_GUN + 0.45, -0.8, 3.6), m(LOCO_GUN + 0.6, -0.8, 3.6), m(LOCO_GUN + 0.6, 0.8, 3.6), m(LOCO_GUN + 0.45, 0.8, 3.6)], M['green'], bevel=0.03)
    K.box('cradle', m(LOCO_GUN - 0.55, LOCO_GUN + 0.5), m(-0.42, 0.42), m(2.95, 3.3), M['green_dark'], bevel=0.04)
    K.box('seat', m(LOCO_GUN - 0.75, LOCO_GUN - 0.4), m(-0.25, 0.25), m(2.95, 3.4), M['black'], bevel=0.03)
    for y in (-0.2, 0.2):
        K.cyl('barrel', m(LOCO_GUN + 0.3, y, 3.35), m(LOCO_GUN + 2.85, y, 3.35), 0.055 * S, M['metal'], seg=10)
        K.cyl('flash', m(LOCO_GUN + 2.75, y, 3.35), m(LOCO_GUN + 3.0, y, 3.35), 0.085 * S, M['soot'], seg=10)
    K.box('magazine', m(LOCO_GUN - 0.1, LOCO_GUN + 0.35), m(-0.62, -0.32), m(3.25, 3.6), M['metal'], bevel=0.02)
    K.box('magazine', m(LOCO_GUN - 0.1, LOCO_GUN + 0.35), m(0.32, 0.62), m(3.25, 3.6), M['metal'], bevel=0.02)
K.save_blend('train-loco')
K.render_sprite('loco', 36, 20, hide=G.names)
K.render_part('locoT', 26, 12, G, K.meshes())
preview('loco')


# ---- The gun car: a flatcar behind an armoured wall, a BMP-2 turret in the middle ----
sc = K.setup(32, 18)
M = materials()
chassis(M, 4.5, (2.6, -2.6))
K.box('deck', m(-4.5, 4.5), m(-1.45, 1.45), m(1.05, 1.2), M['green_dark'], bevel=0.03)
for s in (1, -1):
    K.prism('wall', [m(-4.45, 1.2 * s, 1.15), m(4.45, 1.2 * s, 1.15), m(4.45, 1.5 * s, 1.15), m(-4.45, 1.5 * s, 1.15)],
            [m(-4.45, 1.28 * s, 2.25), m(4.45, 1.28 * s, 2.25), m(4.45, 1.48 * s, 2.25), m(-4.45, 1.48 * s, 2.25)], M['green'], bevel=0.03)
    K.box('end_wall', m(*sorted((4.15 * s, 4.5 * s))), m(-1.3, 1.3), m(1.15, 2.1), M['green'], bevel=0.03)
# Sandbags, ammunition boxes and a hatch to the car below on the deck, around the turret.
for x, y in ((-3.4, 0.75), (-3.4, -0.75), (3.3, 0.8)):
    K.box('ammo', m(x - 0.4, x + 0.4), m(y - 0.3, y + 0.3), m(1.2, 1.6), M['green_flat'], bevel=0.04)
for k in range(5):
    K.ellipsoid('sandbag', m(3.0 - k * 0.02, -0.95 + k * 0.42, 1.38), m(0.3, 0.2, 0.17), M['sand'])
K.box('hatch', m(-3.75, -2.9), m(-0.35, 0.35), m(1.2, 1.3), M['frame'], bevel=0.02)
K.cyl('turret_ring', m(0, 0, 1.2), m(0, 0, 1.45), 1.2 * S, M['green_flat'], seg=28)
chevron(M, -3.9, 2.25, 0.35)
# The BMP-2 turret: low, its sides sloping in, the 30 mm gun long and thin, the Konkurs launcher on its roof.
with K.part('turret', m(0, 0)) as T:
    half = [(0.85, 0.45), (0.55, 0.95), (-0.65, 0.98), (-1.0, 0.6)]
    K.prism('turret', [m(x, y, 1.45) for x, y in sym(half)], [m(x * 0.75, y * 0.72, 2.15) for x, y in sym(half)], M['green'], bevel=0.06)
    K.box('mantlet', m(0.55, 0.95), m(-0.28, 0.28), m(1.55, 2.0), M['green_flat'], bevel=0.04)
    K.cyl('gun', m(0.9, 0, 1.8), m(3.95, 0, 1.8), 0.055 * S, M['metal'], seg=10)
    K.cyl('muzzle', m(3.75, 0, 1.8), m(4.0, 0, 1.8), 0.085 * S, M['soot'], seg=10)
    K.cyl('commander', m(-0.25, -0.42, 2.12), m(-0.25, -0.42, 2.26), 0.32 * S, M['green_dark'], seg=20)
    K.cyl('gunner', m(-0.2, 0.45, 2.12), m(-0.2, 0.45, 2.24), 0.28 * S, M['green_dark'], seg=20)
    K.box('sight', m(0.25, 0.55), m(0.3, 0.55), m(2.1, 2.4), M['glass'], bevel=0.02)
    K.cyl('konkurs', m(-0.55, 0.0, 2.35), m(0.75, 0.0, 2.35), 0.1 * S, M['green_flat'], seg=12)
    K.box('konkurs_mount', m(-0.2, 0.2), m(-0.1, 0.1), m(2.1, 2.3), M['metal'], bevel=0.01)
    for s in (1, -1):
        for k in range(3):
            K.cyl('smoke', m(-0.5 - k * 0.2, 0.9 * s, 1.8), m(-0.45 - k * 0.2, 1.1 * s, 1.95), 0.06 * S, M['metal'], seg=8)
K.save_blend('train-gunwagon')
K.render_sprite('gunwagon', 32, 18, hide=T.names)
K.render_part('gunwagonT', 30, 12, T, K.meshes())
preview('gunwagon')


# ---- The armoured car: a boxcar in sloping armour plate, gun slits along its sides, hatches and vents on top ----
sc = K.setup(32, 18)
M = materials()
chassis(M, 4.5, (2.6, -2.6))
armour_box('body', M, -4.45, 4.45, 1.5, 1.05, 3.1, inset=0.35)
K.box('roof', m(-3.9, 3.9), m(-1.0, 1.0), m(3.05, 3.15), M['green_flat'], bevel=0.05)
for x in (-2.6, 0.0, 2.6):
    K.box('seam', m(x - 0.04, x + 0.04), m(-1.35, 1.35), m(1.6, 3.16), M['green_dark'], bevel=0)
for x in (-1.8, 1.8):
    K.box('hatch', m(x - 0.4, x + 0.4), m(-0.4, 0.4), m(3.12, 3.22), M['green_dark'], bevel=0.03)
for x in (-3.3, 0.0, 3.3):
    K.cyl('vent', m(x, 0, 3.1), m(x, 0, 3.32), 0.2 * S, M['green_dark'], seg=12)
    K.cyl('vent_cap', m(x, 0, 3.32), m(x, 0, 3.38), 0.26 * S, M['green_flat'], seg=12)
for x in (-3.4, -1.7, 0.85, 2.55):
    for s in (1, -1):
        K.box('slit', m(x - 0.3, x + 0.3), sorted(m(1.28 * s, 1.44 * s)), m(2.15, 2.35), M['black'], bevel=0)
chevron(M, -3.0, 3.15, 0.35)
K.save_blend('train-armorwagon')
K.render_sprite('armorwagon', 32, 18)
preview('armorwagon')
