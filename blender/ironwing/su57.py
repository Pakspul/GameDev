"""Ironwing's Dart (enemy type "dart"), modelled on the Su-57: the first of Earth's units made to look like a real
aircraft (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/su57.blend and renders the sprite
games/ironwing/sprites/dart.png (22 x 24 field units, nose down, like the code drawing it replaces).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/su57.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a Su-57 from above: a long pointed nose with chines and a gold canopy well forward; a wide, flat
body between two engine nacelles set far apart; leading-edge extensions that run from the wing to beside the
cockpit; trapezoid wings; small all-moving twin tails leaning outward; big swept tailplanes; and the "stinger",
a tail cone between the two nozzles that reaches past them. No weapons outside: they sit in internal bays.
Grey-blue camouflage, with the enemy army's red chevrons and tail tips.
Real size 20.1 m long, 14.1 m span; here 22.4 x 15.7 units. Hit radius 11 (config.js).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 22, 24          # the sprite's box in field units (sprites.js: ["dart", 22, 24, ...]; wide enough for the code drawing too)
sc = K.setup(W, H)

M = {
    'skin': K.camo('su57_skin', 'sky', 'sky_dark', scale=0.05, amount=0.56),
    'flap': K.mat('su57_flap', 'sky_dark', 0.5),
    'belly': K.mat('su57_belly', '#7f8c98', 0.55),
    'radome': K.mat('su57_radome', 'radome', 0.45),
    'metal': K.mat('su57_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('su57_soot', 'soot', 0.6),
    'red': K.mat('su57_red', 'red', 0.45),
    'glass': K.mat('su57_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- Forward fuselage: nose (-Y) to the stinger. (y, half width, half height, height of its middle) ----
K.loft('fuselage', [
    (-11.2, 0.04, 0.04, 1.0),
    (-10.4, 0.42, 0.32, 1.02),
    (-9.0, 0.78, 0.52, 1.06),
    (-7.4, 1.0, 0.66, 1.1),
    (-5.5, 1.15, 0.74, 1.12),
    (-3.5, 1.35, 0.74, 1.1),
    (-1.5, 1.5, 0.68, 1.05),
    (1.5, 1.45, 0.62, 1.0),
    (5.0, 1.25, 0.52, 0.95),
    (7.5, 0.85, 0.4, 0.95),
    (8.6, 0.45, 0.32, 0.95),
], M['skin'], seg=24, shape=2.8)
K.loft('radome', [(-11.26, 0.04, 0.04, 1.0), (-10.4, 0.45, 0.35, 1.02), (-9.7, 0.64, 0.45, 1.04)], M['radome'], seg=24, shape=2.8, subsurf=0)
K.ellipsoid('canopy', (0, -6.3, 1.72), (0.62, 1.95, 0.62), M['glass'])
# The stinger: a tail cone between the nozzles, past them.
K.cyl('stinger', (0, 7.8, 0.95), (0, 11.2, 0.95), 0.4, M['skin'], seg=16, r2=0.2)

# ---- The flat body between the engines, and the engines ----
K.mirror_x(K.slab('body', [(0, -4.8), (1.2, -4.6), (2.5, -1.8), (2.75, 7.6), (1.0, 8.4), (0, 8.4)], M['skin'], thick=0.7, z=0.85, taper=0.04, bevel=0.08))
for s in (1, -1):
    n = K.loft('nacelle', [(-2.4, 0.5, 0.42, 0.7), (0.0, 0.7, 0.52, 0.72), (5.0, 0.72, 0.55, 0.76), (8.6, 0.66, 0.5, 0.8), (9.3, 0.6, 0.46, 0.8)], M['skin'], seg=20, shape=3)
    n.location.x = 1.9 * s
    K.cyl('nozzle', (1.9 * s, 8.8, 0.8), (1.9 * s, 10.3, 0.8), 0.64, M['metal'], seg=20, r2=0.56)
    K.cyl('nozzle_in', (1.9 * s, 10.1, 0.8), (1.9 * s, 10.36, 0.8), 0.42, M['soot'], seg=20)
# Intakes under the leading-edge extensions.
K.mirror_x(K.slab('intake', [(1.3, -2.8), (2.65, -2.8), (2.75, -0.4), (1.3, -0.4)], M['belly'], thick=0.75, z=0.45, bevel=0.08))
K.mirror_x(K.slab('intake_mouth', [(1.4, -2.95), (2.55, -2.95), (2.55, -2.7), (1.4, -2.7)], M['soot'], thick=0.55, z=0.45, bevel=0.02))

# ---- Wings: the leading-edge extension runs forward to beside the cockpit ----
K.mirror_x(K.slab('wing', [(1.1, -4.7), (2.8, -1.6), (3.0, -1.2), (7.85, 4.0), (7.8, 5.4), (3.3, 6.0), (2.0, 6.0)],
                  M['skin'], thick=0.3, z=1.0, taper=0.05, bevel=0.06))
K.mirror_x(K.slab('flaperon', [(3.3, 5.3), (7.75, 4.85), (7.8, 5.42), (3.3, 6.02)], M['flap'], thick=0.32, z=1.0, bevel=0.02))
# Tailplanes, all-moving, swept back past the nozzles.
K.mirror_x(K.slab('tailplane', [(2.5, 7.0), (6.05, 9.9), (6.05, 10.9), (2.6, 9.9)], M['skin'], thick=0.22, z=0.82, taper=0.05, bevel=0.04))

# Twin tails on the nacelles, small, leaning far out, with red tips.
for s in (1, -1):
    fin = K.slab('tail', [(0, 4.8), (0, 8.4), (2.4, 9.0), (2.4, 7.3)], M['skin'], thick=0.18, taper=0.03, bevel=0.03)
    tip = K.slab('tailtip', [(1.95, 6.95), (1.95, 8.85), (2.45, 9.02), (2.45, 7.3)], M['red'], thick=0.22, bevel=0.02)
    for o in (fin, tip):
        o.rotation_euler = (0, math.radians(-90 + 26 * s), 0)
        o.location = (2.15 * s, 0, 1.2)

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = 5.4 * s, 3.0
    K.slab('mark', [(cx, cy - 0.75), (cx + 0.85, cy + 0.5), (cx + 0.45, cy + 0.5), (cx, cy - 0.15), (cx - 0.45, cy + 0.5), (cx - 0.85, cy + 0.5)],
           M['red'], thick=0.05, z=1.17, bevel=0.0)

K.save_blend('su57')
K.render_sprite('dart', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=52)
