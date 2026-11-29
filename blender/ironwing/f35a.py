"""Ironwing's jet fighter (enemy type "jet", and "parked": the same plane standing on an army base), modelled on
the F-35A (docs/IRONWING.md, "Earth's aircraft"). It took the place of a made-up jet (jet.py, in git history).

Builds the model with the style sheet in kit.py, saves blender/ironwing/f35a.blend and renders the sprite
games/ironwing/sprites/jet.png (26 x 30 field units, nose down like every air enemy).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/f35a.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it an F-35A from above: one engine, so one round nozzle; a short, chunky body, widest at the bumped
intakes beside the cockpit; a large frameless gold canopy; trapezoid wings with the trailing edge swept a little
forward; trapezoid tailplanes close behind them; two tails leaning outward; and, the A's own, the GAU-22/A
cannon in a bump on the left shoulder (it fires the tracers in the game). No weapons outside: they sit in
internal bays.
Real size 15.7 m long, 10.7 m span; here 25.1 x 17.1 units (1.6 units a metre, about twice its hit radius of
12 in config.js). Grey, as the real ones, in big blobs, with the army's red chevrons and tail tips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 26, 30          # the sprite's box in field units (sprites.js: ["jet", 26, 30, ...])
S = 1.6                # field units a metre
NOSE = 7.85            # metres from the nose to the middle of the model


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units. Nose to -Y, so the pilot's
    left is +X."""
    return (x * S, (d - NOSE) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


sc = K.setup(W, H)
M = {
    'skin': K.camo('f35_skin', '#7b8086', '#5d6268', scale=0.05, amount=0.55),
    'dark': K.mat('f35_dark', '#4b5056', 0.5),
    'edge': K.mat('f35_edge', '#979ca2', 0.45),
    'belly': K.mat('f35_belly', '#666b71', 0.55),
    'metal': K.mat('f35_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('f35_soot', 'soot', 0.6),
    'red': K.mat('f35_red', 'red', 0.45),
    'glass': K.mat('f35_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- Fuselage: short and chunky, one engine. (d metres back, half width, half height, height of its middle) ----
st = [
    (0.0, 0.05, 0.05, 1.0), (0.8, 0.34, 0.28, 1.0), (2.2, 0.6, 0.46, 1.04), (3.8, 0.8, 0.6, 1.08),
    (5.2, 1.3, 0.64, 1.08), (6.8, 1.78, 0.66, 1.05), (9.5, 1.85, 0.64, 1.0), (12.0, 1.55, 0.58, 0.98),
    (13.8, 1.0, 0.5, 0.98), (14.7, 0.66, 0.46, 0.98),
]
K.loft('fuselage', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st], M['skin'], seg=24, shape=3.2)
K.loft('radome', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st[:3]], M['dark'], seg=24, shape=3.2, subsurf=0).scale = (1.02, 1, 1.02)
K.ellipsoid('canopy', (0, (4.0 - NOSE) * S, 1.66 * S), (0.56 * S, 1.65 * S, 0.55 * S), M['glass'])

# Bumped intakes beside the cockpit, their lips swept forward.
K.mirror_x(K.slab('intake', outline([(0.85, 5.6), (1.55, 4.9), (1.75, 8.2), (1.0, 8.4)]), M['belly'], thick=0.95 * S, z=0.72 * S, bevel=0.08))
K.mirror_x(K.slab('intake_mouth', outline([(0.92, 5.55), (1.52, 4.95), (1.56, 5.25), (0.95, 5.85)]), M['soot'], thick=0.75 * S, z=0.72 * S, bevel=0.02))
# The GAU-22/A in its bump on the left shoulder, its muzzle a dark slot.
K.loft('gun', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in [(5.7, 0.04, 0.04, 1.62), (6.2, 0.24, 0.2, 1.62), (8.6, 0.26, 0.2, 1.62), (9.3, 0.06, 0.06, 1.62)]],
       M['skin'], seg=16).location.x = 1.05 * S
K.cyl('muzzle', (1.05 * S, (5.85 - NOSE) * S, 1.68 * S), (1.05 * S, (6.3 - NOSE) * S, 1.72 * S), 0.09 * S, M['soot'], seg=10)

# ---- One round nozzle ----
K.cyl('nozzle', (0, (14.4 - NOSE) * S, 0.98 * S), (0, (15.7 - NOSE) * S, 0.98 * S), 0.66 * S, M['metal'], seg=24, r2=0.56 * S)
K.cyl('nozzle_in', (0, (15.5 - NOSE) * S, 0.98 * S), (0, (15.75 - NOSE) * S, 0.98 * S), 0.42 * S, M['soot'], seg=24)

# ---- Wing: a trapezoid, the leading edge swept back 34 degrees, the trailing edge a little forward ----
K.mirror_x(K.slab('wing', outline([(1.3, 5.6), (1.7, 6.8), (5.35, 9.3), (5.35, 10.9), (1.7, 12.1), (1.3, 12.1)]),
                  M['skin'], thick=0.3 * S, z=0.9 * S, taper=0.05, bevel=0.06))
K.mirror_x(K.slab('wing_edge', outline([(1.72, 6.78), (5.35, 9.3), (5.2, 9.45), (1.65, 7.05)]), M['edge'], thick=0.34 * S, z=0.9 * S, bevel=0.0))
K.mirror_x(K.slab('flaperon', outline([(1.8, 11.6), (5.3, 10.5), (5.35, 10.9), (1.8, 12.1)]), M['dark'], thick=0.32 * S, z=0.9 * S, bevel=0.02))
# Tailplanes, trapezoids too, close behind the wing.
K.mirror_x(K.slab('tailplane', outline([(1.05, 12.0), (3.45, 13.75), (3.45, 14.85), (1.0, 15.3)]), M['skin'], thick=0.24 * S, z=0.86 * S, taper=0.05, bevel=0.04))

# ---- Two tails leaning out, with red tips ----
for s in (1, -1):
    fin = K.slab('tail', [(0, (10.9 - NOSE) * S), (0, (14.0 - NOSE) * S), (2.4 * S, (14.5 - NOSE) * S), (2.4 * S, (12.9 - NOSE) * S)],
                 M['skin'], thick=0.2, taper=0.03, bevel=0.03)
    tip = K.slab('tailtip', [(1.95 * S, (12.55 - NOSE) * S), (1.95 * S, (14.4 - NOSE) * S), (2.44 * S, (14.52 - NOSE) * S), (2.44 * S, (12.9 - NOSE) * S)],
                 M['red'], thick=0.24, bevel=0.02)
    for o in (fin, tip):
        o.rotation_euler = (0, math.radians(-90 + 25 * s), 0)
        o.location = (1.25 * s * S, 0, 1.25 * S)

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = P(3.4 * s, 9.6)
    K.slab('mark', [(cx, cy - 0.8), (cx + 0.9, cy + 0.55), (cx + 0.48, cy + 0.55), (cx, cy - 0.16), (cx - 0.48, cy + 0.55), (cx - 0.9, cy + 0.55)],
           M['red'], thick=0.05, z=0.9 * S + 0.2, bevel=0.0)

K.save_blend('f35a')
K.render_sprite('jet', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=50)
