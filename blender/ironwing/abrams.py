"""Ironwing's Tank (enemy type "tank"), modelled on the M1A2 Abrams (docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/abrams.blend and renders two sprites:
games/ironwing/sprites/tank.png, the hull (28 x 26 field units, driving along +X like the code drawing), and
tankT.png, the turret with its gun (40 x 16), its turret ring in the middle: the game turns it to the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/abrams.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it an Abrams from above: a long, low hull with straight side skirts and the engine deck's grilles
at the back; a big flat turret, wide and angular, its cheeks cut back towards the gun, the bustle rack full of
kit behind it; the commander's cupola with its .50 on the right, the loader's hatch and machine gun on the left,
the CITV (a small turret of its own) at the left front, the gunner's sight box at the right front; the long
120 mm gun with its fume extractor halfway.
Real size: hull 7.9 m long, 3.7 m wide, gun 5.3 m; here 3.3 units a metre (the hull 26 units long, twice its
hit radius of 13 in config.js). Desert tan, with the army's red chevron on the bustle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 28, 26          # the hull's sprite (sprites.js: ["tank", 28, 26, ...])
TW, TH = 40, 16        # the turret's sprite, its ring in the middle
S = 3.3                # field units a metre
RING = (-0.3, 0.0)     # the turret ring, metres from the hull's middle (+X is the front)


def m(*v):
    return tuple(x * S for x in v)


def ring(pts, z):
    """An outline in metres at height z, around the turret ring."""
    return [m(x + RING[0], y + RING[1], z) for x, y in pts]


def mirror(pts):
    """A symmetric outline from its left half, front to back (y >= 0), counter-clockwise."""
    return pts + [(x, -y) for x, y in reversed(pts) if y > 0] if pts[0][1] == 0 else pts + [(x, -y) for x, y in reversed(pts)]


sc = K.setup(W, H)
M = {
    'tan': K.mat('m1_tan', '#b59e70', 0.62),
    'tan_dark': K.mat('m1_tan_dark', '#8f7a52', 0.65),
    'tan_light': K.mat('m1_tan_light', '#cbb58a', 0.6),
    'track': K.mat('m1_track', '#2a2722', 0.8),
    'soot': K.mat('m1_soot', 'soot', 0.7),
    'metal': K.mat('m1_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('m1_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'olive': K.mat('m1_olive', '#6b6a45', 0.8),
    'canvas': K.mat('m1_canvas', '#8a7d58', 0.9),
    'red': K.mat('m1_red', 'red', 0.5),
}

# ---- The hull: tracks just showing at the ends, side skirts, the deck, the glacis and the engine deck ----
for s in (1, -1):
    K.box('track', m(-4.0, 3.75), sorted(m(1.22 * s, 1.8 * s)), m(0.0, 0.78), M['track'], bevel=0.25)
    # Side skirts in panels, each a little apart.
    for i, (x0, x1) in enumerate([(2.35, 3.9), (0.75, 2.3), (-0.85, 0.7), (-2.45, -0.9), (-3.85, -2.5)]):
        K.box('skirt', m(x0, x1), sorted(m(1.6 * s, 1.84 * s)), m(0.55, 1.3), M['tan_light' if i % 2 else 'tan'], bevel=0.05)
# The deck between the fenders, the glacis sloping down to the front.
K.prism('deck', [m(-3.95, -1.66, 0.6), m(2.6, -1.66, 0.6), m(2.6, 1.66, 0.6), m(-3.95, 1.66, 0.6)],
        [m(-3.95, -1.66, 1.36), m(2.6, -1.66, 1.36), m(2.6, 1.66, 1.36), m(-3.95, 1.66, 1.36)], M['tan'], bevel=0.08)
K.prism('glacis', [m(2.55, -1.66, 0.6), m(3.96, -1.66, 0.6), m(3.96, 1.66, 0.6), m(2.55, 1.66, 0.6)],
        [m(2.55, -1.66, 1.36), m(3.3, -1.62, 1.12), m(3.3, 1.62, 1.12), m(2.55, 1.66, 1.36)], M['tan'], bevel=0.06)
# The driver's hatch at the front, in the middle, with its three periscopes.
K.cyl('driver', m(2.45, 0, 1.3), m(2.45, 0, 1.44), 0.38 * S, M['tan_dark'], seg=20)
for y in (-0.25, 0, 0.25):
    K.box('periscope', m(2.7, 2.82), m(y - 0.08, y + 0.08), m(1.3, 1.5), M['glass'], bevel=0.02)
# The engine deck: two rows of grilles, the access doors between them, the exhaust at the back.
for y0, y1 in ((0.15, 1.35), (-1.35, -0.15)):
    K.box('grille_frame', m(-3.75, -1.55), m(y0, y1), m(1.3, 1.4), M['tan_dark'], bevel=0.03)
    for k in range(7):
        x = -3.6 + k * 0.3
        K.box('grille', m(x, x + 0.16), m(y0 + 0.08, y1 - 0.08), m(1.35, 1.42), M['soot'], bevel=0.01)
K.box('exhaust', m(-3.98, -3.8), m(-1.0, 1.0), m(0.85, 1.3), M['soot'], bevel=0.02)
# Tow cables and the fender stowage boxes along each side.
for s in (1, -1):
    K.box('stowage', m(-3.4, -1.9), sorted(m(1.3 * s, 1.6 * s)), m(1.3, 1.55), M['tan_dark'], bevel=0.04)
    K.cyl('cable', m(-1.3, 1.45 * s, 1.42), m(1.8, 1.45 * s, 1.42), 0.05 * S, M['metal'], seg=8)
    K.cyl('light', m(3.15, 1.45 * s, 1.2), m(3.35, 1.45 * s, 1.2), 0.1 * S, M['metal'], seg=10)

# ---- The turret, with its gun: a sprite of its own, turned around its ring ----
with K.part('turret', m(*RING)) as T:
    # The planform: the cheeks cut back to the mantlet, straight sides, the bustle a little narrower.
    plan = [(2.45, 0.0), (2.45, 0.55), (1.05, 1.66), (-1.95, 1.66), (-2.55, 1.5)]
    low = mirror(plan)
    K.prism('turret', ring(low, 1.36), ring([(x - 0.05 if x > 2 else x, y * 0.93) for x, y in low], 2.3), M['tan'], bevel=0.1)
    # The bustle rack: a frame full of bags and a box, the army's chevron on its end.
    K.box('rack_floor', m(RING[0] - 3.35, RING[0] - 2.5), m(-1.5, 1.5), m(1.55, 1.65), M['metal'], bevel=0.02)
    for y in (-1.5, 1.5):
        K.box('rack_rail', m(RING[0] - 3.4, RING[0] - 2.5), m(y - 0.05, y + 0.05), m(1.6, 2.15), M['metal'], bevel=0.01)
    K.box('rack_end', m(RING[0] - 3.42, RING[0] - 3.32), m(-1.53, 1.53), m(1.6, 2.15), M['metal'], bevel=0.01)
    for (x, y, w, d, h, c) in ((-2.95, 0.95, 0.7, 0.5, 0.45, 'olive'), (-2.9, 0.25, 0.75, 0.7, 0.5, 'canvas'),
                               (-2.95, -0.6, 0.65, 0.75, 0.4, 'olive'), (-2.85, -1.15, 0.6, 0.5, 0.55, 'canvas')):
        K.ellipsoid('bag', m(x + RING[0], y, 1.65 + h / 2), m(w / 2, d / 2, h / 2), M[c])
    K.prism('chevron', ring([(-3.13, 0.0), (-3.05, 0.0), (-2.9, 0.35), (-2.98, 0.35)], 2.18),
            ring([(-3.13, 0.0), (-3.05, 0.0), (-2.9, 0.35), (-2.98, 0.35)], 2.22), M['red'], bevel=0)
    K.prism('chevron', ring([(-2.98, -0.35), (-2.9, -0.35), (-3.05, 0.0), (-3.13, 0.0)], 2.18),
            ring([(-2.98, -0.35), (-2.9, -0.35), (-3.05, 0.0), (-3.13, 0.0)], 2.22), M['red'], bevel=0)
    # Roof plates.
    K.box('roof_plate', m(RING[0] - 1.6, RING[0] + 0.6), m(-1.3, 1.3), m(2.28, 2.34), M['tan_light'], bevel=0.04)
    # The mantlet and the 120 mm gun, its fume extractor halfway and the muzzle reference sensor.
    K.prism('mantlet', ring([(2.2, -0.5), (2.75, -0.42), (2.75, 0.42), (2.2, 0.5)], 1.6),
            ring([(2.2, -0.45), (2.72, -0.36), (2.72, 0.36), (2.2, 0.45)], 2.15), M['tan_dark'], bevel=0.05)
    K.cyl('gun', m(RING[0] + 2.7, 0, 1.88), m(RING[0] + 7.95, 0, 1.88), 0.13 * S, M['tan'], seg=16, r2=0.11 * S)
    K.cyl('extractor', m(RING[0] + 4.6, 0, 1.88), m(RING[0] + 5.6, 0, 1.88), 0.19 * S, M['tan'], seg=18)
    K.cyl('muzzle', m(RING[0] + 7.8, 0, 1.88), m(RING[0] + 7.97, 0, 1.88), 0.135 * S, M['soot'], seg=14)
    K.box('mrs', m(RING[0] + 7.55, RING[0] + 7.75), m(-0.07, 0.07), m(2.0, 2.12), M['metal'], bevel=0.01)
    # The commander's cupola on the right, its periscopes and the .50 pointing ahead.
    cx, cy = RING[0] - 0.45, -0.8
    K.cyl('cupola', m(cx, cy, 2.28), m(cx, cy, 2.55), 0.5 * S, M['tan'], seg=24)
    K.cyl('cupola_hatch', m(cx, cy, 2.55), m(cx, cy, 2.62), 0.38 * S, M['tan_dark'], seg=24)
    for k in range(6):
        a = -1.2 + k * 0.48
        K.box('vision', m(cx + 0.47 * math.cos(a) - 0.06, cx + 0.47 * math.cos(a) + 0.06),
              m(cy + 0.47 * math.sin(a) - 0.06, cy + 0.47 * math.sin(a) + 0.06), m(2.4, 2.5), M['glass'], bevel=0.01)
    K.cyl('m2', m(cx + 0.2, cy - 0.15, 2.7), m(cx + 1.75, cy - 0.15, 2.7), 0.06 * S, M['metal'], seg=10)
    K.box('m2_body', m(cx - 0.1, cx + 0.45), m(cy - 0.27, cy - 0.03), m(2.6, 2.8), M['metal'], bevel=0.02)
    # The loader's hatch on the left with its machine gun behind a shield.
    lx, ly = RING[0] - 0.55, 0.78
    K.cyl('loader_hatch', m(lx, ly, 2.3), m(lx, ly, 2.4), 0.42 * S, M['tan_dark'], seg=22)
    K.box('m240_shield', m(lx + 0.45, lx + 0.55), m(ly - 0.45, ly + 0.45), m(2.35, 2.75), M['tan'], bevel=0.02)
    K.cyl('m240', m(lx + 0.2, ly, 2.62), m(lx + 1.35, ly, 2.62), 0.045 * S, M['metal'], seg=8)
    # The CITV at the left front, the gunner's sight box at the right front, the wind sensor at the back.
    K.cyl('citv', m(RING[0] + 0.9, 1.0, 2.3), m(RING[0] + 0.9, 1.0, 2.75), 0.3 * S, M['tan'], seg=18)
    K.box('citv_head', m(RING[0] + 1.0, RING[0] + 1.25), m(0.82, 1.18), m(2.5, 2.72), M['glass'], bevel=0.02)
    K.box('gps', m(RING[0] + 0.55, RING[0] + 1.55), m(-0.7, -0.15), m(2.3, 2.62), M['tan'], bevel=0.05)
    K.box('gps_glass', m(RING[0] + 1.5, RING[0] + 1.6), m(-0.62, -0.23), m(2.4, 2.58), M['glass'], bevel=0.01)
    K.cyl('wind', m(RING[0] - 2.15, 0.2, 2.3), m(RING[0] - 2.15, 0.2, 2.9), 0.03 * S, M['metal'], seg=6)
    # Smoke grenade launchers on both cheeks.
    for s in (1, -1):
        for k in range(3):
            K.cyl('smoke', m(RING[0] + 1.15 - k * 0.22, 1.66 * s, 2.0), m(RING[0] + 1.4 - k * 0.22, 1.8 * s, 2.12), 0.07 * S, M['metal'], seg=8)

K.save_blend('abrams')
K.render_sprite('tank', W, H, hide=T.names)
K.render_part('tankT', TW, TH, T, K.meshes())
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=70)
