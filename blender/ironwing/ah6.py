"""Ironwing's Little Bird (enemy type "littlebird"), modelled on the AH-6 Little Bird (docs/IRONWING.md, "Earth's
aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/ah6.blend and renders the sprite
games/ironwing/sprites/littlebird.png (16 x 26 field units, nose down like every air enemy). The main rotor
isn't in the model: the game draws it on top, turning (sprite "rotor5", 5 blades). The sprite's middle is the
rotor mast, the point the helicopter turns around.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/ah6.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a Little Bird from above: an egg-shaped cabin with a big glass nose; a thin tail boom with a
small tail plane and fins at its ends; two skids along the sides; and the weapons plank across the cabin with a
minigun inside and a seven-tube rocket pod outside on each side.
Real size 7.0 m long, rotor 8.05 m; here 2.4 units a metre (16.8 units long, about twice its hit radius of 9 in
config.js; the rotor 19 units across: `rotor: 0.62` of the rotor sprite). Black, as the Night Stalkers' are, with
the army's red on the tail fins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 16, 26          # the sprite's box in field units (sprites.js: ["littlebird", 16, 26, ...])
S = 2.4                # field units a metre
MAST = 2.0             # metres from the nose to the rotor mast: the middle of the sprite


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
    'skin': K.mat('ah6_skin', '#40444b', 0.45),
    'dark': K.mat('ah6_dark', '#26292e', 0.5),
    'metal': K.mat('ah6_metal', 'gunmetal', 0.35, metal=0.8),
    'steel': K.mat('ah6_steel', 'steel', 0.35, metal=0.6),
    'soot': K.mat('ah6_soot', 'soot', 0.6),
    'red': K.mat('ah6_red', 'red', 0.45),
    'glass': K.mat('ah6_glass', 'amber', 0.04, metal=0.3, coat=1.0),
    'blur': K.mat('ah6_blur', '#1d1f23', 0.6),
}

# ---- The egg: a big glass nose, the cabin, the engine's back end ----
cabin = [(0.0, 0.08, 0.1, 0.95), (0.3, 0.5, 0.52, 1.0), (0.9, 0.68, 0.68, 1.05), (1.8, 0.7, 0.7, 1.08),
         (2.6, 0.6, 0.6, 1.1), (3.2, 0.36, 0.38, 1.15), (3.5, 0.18, 0.2, 1.18)]
body('cabin', cabin, M['skin'], seg=24)
body('nose', [(d, w * 1.02, h * 1.02, z) for d, w, h, z in cabin[:3]] + [(1.25, 0.66, 0.66, 1.06)], M['glass'], seg=24)
K.cyl('exhaust', (0, (2.9 - MAST) * S, 1.55 * S), (0, (3.3 - MAST) * S, 1.5 * S), 0.12 * S, M['soot'], seg=12)

# ---- Tail boom, tail plane with a fin at each end, the fin and the two-blade tail rotor (edge on, left) ----
body('boom', [(3.2, 0.2, 0.2, 1.2), (6.6, 0.11, 0.11, 1.35), (6.9, 0.06, 0.06, 1.35)], M['skin'], seg=16)
K.mirror_x(K.slab('tailplane', outline([(0.05, 6.2), (0.85, 6.3), (0.85, 6.75), (0.05, 6.8)]), M['skin'], thick=0.08 * S, z=1.35 * S, taper=0.05, bevel=0.02))
K.mirror_x(K.slab('endplate', outline([(0.8, 6.15), (0.92, 6.15), (0.92, 6.85), (0.8, 6.85)]), M['red'], thick=0.6 * S, z=1.35 * S, bevel=0.02))
K.slab('fin', outline([(-0.05, 6.3), (0.05, 6.3), (0.05, 6.95), (-0.05, 6.95)]), M['skin'], thick=1.0 * S, z=1.6 * S, bevel=0.02)
K.slab('tailrotor', outline([(-0.2, 6.1), (-0.12, 6.1), (-0.12, 7.25), (-0.2, 7.25)]), M['blur'], thick=0.15 * S, z=1.45 * S, bevel=0.01)

# ---- Skids along the sides, their fronts turned up ----
for s in (1, -1):
    K.cyl('skid', (0.95 * s * S, (0.5 - MAST) * S, 0.12 * S), (0.95 * s * S, (3.3 - MAST) * S, 0.12 * S), 0.06 * S, M['dark'], seg=10)
    K.cyl('skid_tip', (0.95 * s * S, (0.5 - MAST) * S, 0.12 * S), (0.95 * s * S, (0.25 - MAST) * S, 0.32 * S), 0.06 * S, M['dark'], seg=10)
    for d in (1.2, 2.6):
        K.cyl('strut', (0.55 * s * S, (d - MAST) * S, 0.75 * S), (0.95 * s * S, (d - MAST) * S, 0.12 * S), 0.05 * S, M['dark'], seg=8)

# ---- The weapons plank: a minigun inside, a seven-tube rocket pod outside, each side ----
K.slab('plank', outline([(-1.55, 1.75), (1.55, 1.75), (1.55, 2.05), (-1.55, 2.05)]), M['dark'], thick=0.1 * S, z=0.6 * S, bevel=0.02)
for s in (1, -1):
    K.cyl('pod', (1.45 * s * S, (1.05 - MAST) * S, 0.45 * S), (1.45 * s * S, (2.5 - MAST) * S, 0.45 * S), 0.2 * S, M['steel'], seg=16)
    K.cyl('pod_front', (1.45 * s * S, (1.0 - MAST) * S, 0.45 * S), (1.45 * s * S, (1.08 - MAST) * S, 0.45 * S), 0.17 * S, M['soot'], seg=16)
    K.cyl('minigun', (1.08 * s * S, (1.4 - MAST) * S, 0.45 * S), (1.08 * s * S, (2.3 - MAST) * S, 0.45 * S), 0.1 * S, M['metal'], seg=12)
    K.cyl('barrels', (1.08 * s * S, (0.75 - MAST) * S, 0.45 * S), (1.08 * s * S, (1.4 - MAST) * S, 0.45 * S), 0.05 * S, M['soot'], seg=8)

# ---- The mast's hub on top (the rotor sprite turns over it) ----
K.cyl('mast', (0, 0, 1.6 * S), (0, 0, 2.05 * S), 0.14 * S, M['metal'], seg=16)

K.save_blend('ah6')
K.render_sprite('littlebird', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=32)
