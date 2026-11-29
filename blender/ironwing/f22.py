"""Ironwing's Diver (enemy type "diver"), modelled on the F-22 (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/f22.blend and renders the sprite
games/ironwing/sprites/diver.png (20 x 26 field units, nose down like every air enemy; the Diver comes up from
behind, so the game turns it nose up).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/f22.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it an F-22 from above: a diamond-shaped wing (the leading edge swept back, the trailing edge swept
forward) with clipped tips; diamond-shaped tailplanes just behind it, nearly as wide as the wing is at their
place; two big tails leaning outward; a wide, flat body with chines from the pointed nose to the wing; caret
intakes beside the cockpit; a large frameless gold canopy; and two flat, square nozzles close together. No
weapons outside: they sit in internal bays.
Real size 18.9 m long, 13.6 m span; here 22 x 15.8 units (1.16 units a metre). Hit radius 11 (config.js).
Two greys in big blobs, as the real ones, with the army's red chevrons and tail tips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 20, 26          # the sprite's box in field units (sprites.js: ["diver", 20, 26, ...])
S = 1.16               # field units a metre
NOSE = 9.3             # metres from the nose to the middle of the model


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units."""
    return (x * S, (d - NOSE) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


sc = K.setup(W, H)
M = {
    'skin': K.camo('f22_skin', '#9aa1a8', '#78818b', scale=0.045, amount=0.55),
    'dark': K.mat('f22_dark', '#646c76', 0.5),
    'edge': K.mat('f22_edge', '#b4bac0', 0.45),
    'belly': K.mat('f22_belly', '#7c848d', 0.55),
    'metal': K.mat('f22_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('f22_soot', 'soot', 0.6),
    'red': K.mat('f22_red', 'red', 0.45),
    'glass': K.mat('f22_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- Fuselage: nose to nozzles, flat and wide behind the cockpit. (d metres back, half width, half height,
# height of its middle), in metres ----
st = [
    (0.0, 0.05, 0.05, 1.0), (0.9, 0.36, 0.28, 1.0), (2.4, 0.62, 0.44, 1.02), (4.0, 0.8, 0.56, 1.06),
    (5.6, 1.0, 0.58, 1.04), (7.2, 1.7, 0.56, 1.0), (10.0, 1.9, 0.54, 0.96), (13.0, 1.8, 0.52, 0.94),
    (15.5, 1.55, 0.48, 0.92), (16.8, 1.35, 0.44, 0.9),
]
K.loft('fuselage', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st], M['skin'], seg=24, shape=3.4)
K.loft('radome', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st[:3]], M['dark'], seg=24, shape=3.4, subsurf=0).scale = (1.02, 1, 1.02)
K.ellipsoid('canopy', (0, (4.1 - NOSE) * S, 1.6 * S), (0.55 * S, 2.0 * S, 0.55 * S), M['glass'])

# Caret intakes beside the cockpit: their lips swept, their mouths dark.
K.mirror_x(K.slab('intake', outline([(0.95, 5.2), (1.75, 5.9), (1.85, 9.0), (1.1, 9.0)]), M['belly'], thick=0.95 * S, z=0.62 * S, bevel=0.08))
K.mirror_x(K.slab('intake_mouth', outline([(1.0, 5.25), (1.72, 5.88), (1.7, 6.15), (1.0, 5.55)]), M['soot'], thick=0.75 * S, z=0.62 * S, bevel=0.02))

# ---- Two flat, square nozzles close together, a dark gap between them ----
K.mirror_x(K.slab('nozzle', outline([(0.2, 16.3), (1.3, 16.3), (1.22, 18.0), (0.28, 18.0)]), M['metal'], thick=0.6 * S, z=0.9 * S, bevel=0.05))
K.mirror_x(K.slab('nozzle_in', outline([(0.32, 17.8), (1.18, 17.8), (1.18, 18.05), (0.32, 18.05)]), M['soot'], thick=0.45 * S, z=0.9 * S, bevel=0.0))

# ---- Wing: a diamond, the leading edge swept back 42 degrees and the trailing edge forward 17, clipped tips ----
K.mirror_x(K.slab('wing', outline([(1.5, 7.4), (6.8, 12.2), (6.8, 13.5), (1.8, 15.0)]), M['skin'], thick=0.3 * S, z=0.78 * S, taper=0.05, bevel=0.06))
K.mirror_x(K.slab('wing_edge', outline([(1.55, 7.45), (6.8, 12.2), (6.65, 12.4), (1.5, 7.8)]), M['edge'], thick=0.34 * S, z=0.78 * S, bevel=0.0))
K.mirror_x(K.slab('flaperon', outline([(2.0, 14.5), (6.75, 13.05), (6.8, 13.5), (2.0, 15.0)]), M['dark'], thick=0.32 * S, z=0.78 * S, bevel=0.02))
# Tailplanes, diamonds too, just behind the wing and a little lower.
K.mirror_x(K.slab('tailplane', outline([(1.4, 14.6), (4.4, 17.0), (4.4, 17.8), (1.4, 18.6)]), M['skin'], thick=0.24 * S, z=0.7 * S, taper=0.05, bevel=0.04))

# ---- Two big tails on the engine sides, leaning out, with red tips ----
for s in (1, -1):
    fin = K.slab('tail', [(0, (12.6 - NOSE) * S), (0, (16.4 - NOSE) * S), (3.1, (16.9 - NOSE) * S), (3.1, (15.1 - NOSE) * S)],
                 M['skin'], thick=0.2, taper=0.03, bevel=0.03)
    tip = K.slab('tailtip', [(2.6, (14.75 - NOSE) * S), (2.6, (16.82 - NOSE) * S), (3.15, (16.95 - NOSE) * S), (3.15, (15.1 - NOSE) * S)],
                 M['red'], thick=0.24, bevel=0.02)
    for o in (fin, tip):
        o.rotation_euler = (0, math.radians(-90 + 28 * s), 0)
        o.location = (1.9 * s * S, 0, 1.1 * S)

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = P(4.3 * s, 12.0)
    K.slab('mark', [(cx, cy - 0.8), (cx + 0.9, cy + 0.55), (cx + 0.48, cy + 0.55), (cx, cy - 0.16), (cx - 0.48, cy + 0.55), (cx - 0.9, cy + 0.55)],
           M['red'], thick=0.05, z=0.78 * S + 0.2, bevel=0.0)

K.save_blend('f22')
K.render_sprite('diver', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=55)
