"""Ironwing's Helicopter (enemy type "heli"), modelled on the AH-64 Apache (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/ah64.blend and renders the sprite
games/ironwing/sprites/heli.png (24 x 42 field units, nose down like every air enemy). The main rotor isn't in
the model: the game draws it on top, turning (sprite "rotor", 4 blades). The sprite's middle is the rotor mast,
the point the helicopter turns around.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/ah64.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it an Apache from above: a narrow body with two cockpits one behind the other and the sensor turret
in the nose; big engine nacelles on each side behind the cockpits, their exhausts turned out; stub wings with a
Hellfire rack (four missiles) outside and a rocket pod inside on each; a long tail boom with the stabilator at
its end, the fin and the tail rotor on its left, seen edge on.
Real size 15.1 m long, rotor 14.6 m; here 2 units a metre (30 units long, a little more than twice its hit radius
of 13 in config.js, so it looks heavier than the Little Bird; the rotor 29 units across: `rotor: 0.94` of the
rotor sprite). Olive drab in big blobs, with the
army's red on the stabilator tips and the fin.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 24, 42          # the sprite's box in field units (sprites.js: ["heli", 24, 42, ...])
S = 2.0                # field units a metre
MAST = 5.5             # metres from the nose to the rotor mast: the middle of the sprite


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units."""
    return (x * S, (d - MAST) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


def body(name, st, material, **kw):
    """A loft from stations (d metres back, half width, half height, height of its middle) in metres."""
    return K.loft(name, [((d - MAST) * S, w * S, h * S, z * S) for d, w, h, z in st], material, **kw)


sc = K.setup(W, H)
M = {
    'skin': K.camo('ah64_skin', '#6a6d3e', '#4c4f2c', scale=0.05, amount=0.55),
    'dark': K.mat('ah64_dark', '#3f4128', 0.5),
    'metal': K.mat('ah64_metal', 'gunmetal', 0.35, metal=0.8),
    'steel': K.mat('ah64_steel', 'steel', 0.35, metal=0.6),
    'soot': K.mat('ah64_soot', 'soot', 0.6),
    'red': K.mat('ah64_red', 'red', 0.45),
    'glass': K.mat('ah64_glass', 'amber', 0.04, metal=0.3, coat=1.0),
    'white': K.mat('ah64_white', 'white', 0.45),
    'blur': K.mat('ah64_blur', '#2a2c22', 0.6),
}

# ---- Body: the sensor turret, the two cockpits, the middle with its side bays, the tail boom ----
body('fuselage', [
    (0.55, 0.3, 0.32, 1.0), (1.0, 0.48, 0.5, 1.05), (2.6, 0.55, 0.62, 1.12), (4.4, 0.62, 0.7, 1.2),
    (5.5, 0.8, 0.72, 1.2), (7.2, 0.78, 0.66, 1.18), (8.2, 0.5, 0.5, 1.25), (11.0, 0.32, 0.36, 1.35),
    (14.2, 0.2, 0.24, 1.45), (14.6, 0.08, 0.1, 1.45),
], M['skin'], seg=24, shape=3.0)
K.ellipsoid('turret', (0, (0.5 - MAST) * S, 0.85 * S), (0.42 * S, 0.45 * S, 0.42 * S), M['dark'])
K.ellipsoid('sensor', (0, (0.12 - MAST) * S, 0.85 * S), (0.2 * S, 0.12 * S, 0.2 * S), M['glass'])
# Two cockpits, the pilot's behind and higher: flat glass panels.
K.slab('canopy_front', outline([(-0.4, 1.25), (0.4, 1.25), (0.46, 2.8), (-0.46, 2.8)]), M['glass'], thick=0.5 * S, z=1.62 * S, taper=0.18, bevel=0.06)
K.slab('canopy_back', outline([(-0.44, 2.95), (0.44, 2.95), (0.5, 4.4), (-0.5, 4.4)]), M['glass'], thick=0.5 * S, z=1.85 * S, taper=0.18, bevel=0.06)
K.slab('frame', outline([(-0.48, 2.8), (0.48, 2.8), (0.48, 2.95), (-0.48, 2.95)]), M['dark'], thick=0.62 * S, z=1.75 * S, bevel=0.02)

# ---- Engine nacelles on each side, their exhausts turned out ----
for s in (1, -1):
    n = body('nacelle', [(4.2, 0.26, 0.3, 1.75), (4.5, 0.36, 0.4, 1.75), (6.8, 0.38, 0.42, 1.75), (7.7, 0.28, 0.3, 1.75)], M['skin'], seg=20)
    n.location.x = 1.05 * s * S
    K.cyl('intake', (1.05 * s * S, (4.18 - MAST) * S, 1.75 * S), (1.05 * s * S, (4.3 - MAST) * S, 1.75 * S), 0.26 * S, M['soot'], seg=16)
    K.cyl('exhaust', (1.1 * s * S, (7.3 - MAST) * S, 1.75 * S), (1.75 * s * S, (8.1 - MAST) * S, 1.7 * S), 0.24 * S, M['metal'], seg=16)
    K.cyl('exhaust_in', (1.73 * s * S, (8.07 - MAST) * S, 1.7 * S), (1.78 * s * S, (8.14 - MAST) * S, 1.7 * S), 0.16 * S, M['soot'], seg=16)

# ---- Stub wings, a Hellfire rack outside and a rocket pod inside on each ----
K.mirror_x(K.slab('stubwing', outline([(0.7, 4.85), (2.8, 5.0), (2.8, 5.95), (0.7, 6.15)]), M['skin'], thick=0.16 * S, z=1.2 * S, taper=0.05, bevel=0.04))
for s in (1, -1):
    # A 19-tube rocket pod: grey, its front dark with the tubes.
    K.cyl('pod', (1.85 * s * S, (4.1 - MAST) * S, 0.92 * S), (1.85 * s * S, (6.6 - MAST) * S, 0.92 * S), 0.3 * S, M['steel'], seg=20)
    K.cyl('pod_front', (1.85 * s * S, (4.05 - MAST) * S, 0.92 * S), (1.85 * s * S, (4.13 - MAST) * S, 0.92 * S), 0.26 * S, M['soot'], seg=20)
    # Four Hellfires, two by two: white bodies, dark seekers.
    for dx in (-0.14, 0.14):
        x = (2.55 + dx) * s
        K.cyl('hellfire', (x * S, (3.95 - MAST) * S, 0.88 * S), (x * S, (5.6 - MAST) * S, 0.88 * S), 0.1 * S, M['white'], seg=12)
        K.ellipsoid('seeker', (x * S, (3.95 - MAST) * S, 0.88 * S), (0.1 * S, 0.14 * S, 0.1 * S), M['dark'])

# ---- The tail: stabilator, fin, and the tail rotor on the left of the fin, seen edge on ----
K.mirror_x(K.slab('stabilator', outline([(0.1, 13.75), (1.7, 14.05), (1.7, 14.7), (0.1, 14.8)]), M['skin'], thick=0.12 * S, z=1.1 * S, taper=0.05, bevel=0.03))
K.mirror_x(K.slab('stab_tip', outline([(1.42, 14.0), (1.72, 14.05), (1.72, 14.7), (1.42, 14.72)]), M['red'], thick=0.14 * S, z=1.1 * S, bevel=0.02))
K.slab('fin', outline([(-0.07, 13.1), (0.07, 13.1), (0.07, 15.0), (-0.07, 15.0)]), M['skin'], thick=1.9 * S, z=2.2 * S, bevel=0.03)
K.slab('fin_tip', outline([(-0.09, 14.1), (0.09, 14.1), (0.09, 15.02), (-0.09, 15.02)]), M['red'], thick=0.3 * S, z=3.05 * S, bevel=0.02)
K.slab('tailrotor', outline([(-0.32, 13.05), (-0.18, 13.05), (-0.18, 15.55), (-0.32, 15.55)]), M['blur'], thick=0.3 * S, z=2.3 * S, bevel=0.02)
K.cyl('tailhub', (-0.1 * S, (14.3 - MAST) * S, 2.3 * S), (-0.36 * S, (14.3 - MAST) * S, 2.3 * S), 0.12 * S, M['metal'], seg=12)

# ---- The mast's hub on top (the rotor sprite turns over it) ----
K.cyl('mast', (0, 0, 1.9 * S), (0, 0, 2.5 * S), 0.22 * S, M['metal'], seg=16)

K.save_blend('ah64')
K.render_sprite('heli', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=60)
