"""Ironwing's jet fighter (enemy type "jet", and "parked": the same plane standing on an army base).

Builds the model from scratch with the style sheet in kit.py, saves blender/ironwing/jet.blend and renders the
sprite games/ironwing/sprites/jet.png (26 x 30 field units, nose down, like the code drawing it replaces).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/jet.py [preview.png]
With a path, it also renders a three-quarter view of the model there, to look at it.
In Blender: open the Scripting tab, open this file and press Run (or ask Claude to run it over Blender MCP).

The plane: a long fuselage with a red radome and an amber canopy, swept wings that run into the fuselage
beside the cockpit, twin tails leaning outward, tailplanes, two engine nozzles, a missile on each wingtip and
one under each wing. Khaki and olive camouflage, gunmetal engines, red tail tips and wing markings.
Hit radius 12 (config.js): the wings reach 11.3 from the middle, nose and tail 13.4.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 26, 30          # the sprite's box in field units (sprites.js: ["jet", 26, 30, ...])
sc = K.setup(W, H)

M = {
    'skin': K.camo('jet_skin', 'khaki', 'olive', scale=0.045, amount=0.55),
    'flap': K.mat('jet_flap', 'khaki_dark', 0.55),
    'belly': K.mat('jet_dark', 'khaki_dark', 0.6),
    'metal': K.mat('jet_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('jet_soot', 'soot', 0.6),
    'red': K.mat('jet_red', 'red', 0.45),
    'glass': K.mat('jet_glass', 'amber', 0.04, metal=0.3, coat=1.0),
    'white': K.mat('jet_white', 'white', 0.45),
    'steel': K.mat('jet_steel', 'steel', 0.3, metal=0.6),
}

# ---- Fuselage: nose (-Y) to tail (+Y). (y, half width, half height, height of its middle) ----
K.loft('fuselage', [
    (-13.35, 0.05, 0.05, 1.12),
    (-12.6, 0.55, 0.48, 1.16),
    (-11.2, 1.0, 0.85, 1.24),
    (-9.2, 1.4, 1.08, 1.32),
    (-7.0, 1.62, 1.2, 1.4),
    (-5.0, 1.85, 1.2, 1.4),
    (-3.0, 2.55, 1.12, 1.32),
    (0.0, 2.95, 1.04, 1.2),
    (4.0, 2.95, 0.98, 1.16),
    (8.0, 2.75, 0.94, 1.12),
    (10.6, 2.5, 0.9, 1.1),
    (11.6, 2.3, 0.86, 1.1),
], M['skin'], seg=24, shape=2.6)
K.loft('radome', [
    (-13.42, 0.05, 0.05, 1.12),
    (-12.6, 0.58, 0.51, 1.16),
    (-11.9, 0.82, 0.71, 1.2),
], M['red'], seg=24, shape=2.6, subsurf=0)
# A spine behind the canopy and the dark anti-glare panel in front of it.
K.loft('spine', [(-5.2, 0.05, 0.05, 2.35), (-4.4, 0.75, 0.5, 2.2), (1.0, 0.7, 0.45, 2.05), (7.5, 0.35, 0.3, 1.95), (9.5, 0.05, 0.05, 1.9)],
       M['skin'], seg=16, subsurf=1)
K.slab('glare', [(-0.7, -10.6), (0.7, -10.6), (0.95, -9.4), (-0.95, -9.4)], M['soot'], thick=0.1, z=2.28, bevel=0.02)

# The canopy: amber glass with a frame across it.
K.ellipsoid('canopy', (0, -7.1, 2.3), (0.95, 2.55, 0.9), M['glass'])
K.cyl('canopy_frame', (-1.0, -6.4, 2.55), (1.0, -6.4, 2.55), 0.1, M['metal'], seg=8)

# ---- Wings: one side, mirrored. The leading edge runs into the fuselage beside the cockpit. ----
wing = K.slab('wing', [(1.2, -8.2), (3.3, -2.4), (10.5, 4.2), (10.8, 6.1), (3.0, 6.8), (1.2, 6.8)],
              M['skin'], thick=0.38, z=1.0, taper=0.06, bevel=0.07)
K.mirror_x(wing)
# The intakes under the wing roots.
K.mirror_x(K.slab('intake', [(2.0, -4.3), (3.3, -4.3), (3.5, 1.0), (2.0, 1.0)], M['belly'], thick=0.9, z=0.55, bevel=0.1))
K.mirror_x(K.slab('intake_mouth', [(2.1, -4.45), (3.2, -4.45), (3.2, -4.2), (2.1, -4.2)], M['soot'], thick=0.7, z=0.55, bevel=0.02))
# Tailplanes.
K.mirror_x(K.slab('tailplane', [(2.2, 8.4), (7.4, 11.6), (7.5, 12.9), (2.4, 12.6)], M['skin'], thick=0.26, z=0.95, taper=0.05, bevel=0.05))

# Twin tails leaning outward, with red tips. Drawn flat (x = height), then stood up and leaned.
for side in (1, -1):
    fin = K.slab('tail_' + ('r' if side > 0 else 'l'), [(0, 6.6), (0, 11.4), (3.9, 12.5), (3.9, 10.7)], M['skin'], thick=0.22, taper=0.03, bevel=0.04)
    tip = K.slab('tailtip_' + ('r' if side > 0 else 'l'), [(3.25, 10.1), (3.25, 12.2), (3.95, 12.55), (3.95, 10.7)], M['red'], thick=0.26, bevel=0.03)
    for o in (fin, tip):
        o.rotation_euler = (0, math.radians(-90 + 18 * side), 0)
        o.location = (2.0 * side, 0, 1.75)

# ---- Engines: two nozzles at the tail ----
for x in (1.25, -1.25):
    K.cyl('nozzle', (x, 10.6, 1.1), (x, 13.0, 1.1), 1.0, M['metal'], seg=20, r2=0.82)
    K.cyl('nozzle_in', (x, 12.75, 1.1), (x, 13.06, 1.1), 0.66, M['soot'], seg=20)

# ---- Missiles: one on each wingtip, one under each wing (its nose shows ahead of the wing) ----
def missile(name, x, y0, y1, z, r=0.27):
    K.cyl(name, (x, y0, z), (x, y1, z), r, M['white'], seg=12)
    K.cyl(name + '_nose', (x, y0 - 1.0, z), (x, y0, z), 0.02, M['red'], seg=12, r2=r)
    K.cyl(name + '_fins', (x, y1 - 0.6, z), (x, y1, z), r * 2.6, M['steel'], seg=4, r2=r * 2.6)


for s in (1, -1):
    missile('tipmissile', 11.05 * s, -1.4, 5.8, 1.0)
    K.slab('tiprail', [(10.75 * s, -0.4), (11.05 * s, -0.4), (11.05 * s, 5.6), (10.75 * s, 5.6)], M['steel'], thick=0.2, z=1.0)
    missile('wingmissile', 6.4 * s, -2.8, 4.6, 0.38, r=0.3)
    K.slab('pylon', [(6.25 * s, -0.6), (6.55 * s, -0.6), (6.55 * s, 3.8), (6.25 * s, 3.8)], M['steel'], thick=0.5, z=0.7)

# Flaps along the wings' trailing edge, a shade darker.
K.mirror_x(K.slab('flap', [(3.1, 5.55), (10.55, 5.0), (10.75, 6.05), (3.05, 6.75)], M['flap'], thick=0.4, z=1.0, bevel=0.03))

# ---- Markings: a red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = 6.9 * s, 2.6
    K.slab('mark', [(cx, cy - 1.0), (cx + 1.15, cy + 0.7), (cx + 0.6, cy + 0.7), (cx, cy - 0.2), (cx - 0.6, cy + 0.7), (cx - 1.15, cy + 0.7)][::s],
           M['red'], thick=0.05, z=1.2, bevel=0.0)

K.save_blend('jet')
K.render_sprite('jet', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]))
