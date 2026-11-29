"""Ironwing's Warden (enemy type "warden", the mini-boss), modelled on the Mi-26 (docs/IRONWING.md, "Earth's
aircraft"): the biggest helicopter there is, armed by the enemy army as a gunship.

Builds the model with the style sheet in kit.py, saves blender/ironwing/mi26.blend and renders the sprite
games/ironwing/sprites/warden.png (64 x 70 field units, nose down like every air enemy). The main rotor isn't in
the model: the game draws it on top, turning (sprite "rotor8", eight blades). The sprite's middle is the rotor
mast, the point the helicopter turns around.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/mi26.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a Mi-26 from above: a huge, long body with a glazed nose; the two engines side by side on top,
their intakes forward; fat sponsons low on the sides for the landing gear; the cargo doors at the back going up
into a long, thin tail boom with a small tailplane, a fin, and the tail rotor on its right, seen edge on. The
army's own: stub wings with a gun pod and a rocket pod on each side (the real one carries cargo, not guns).
Real size 33.7 m long, rotor 32 m; here 1.6 units a metre (54 units long, the rotor 51 across: `rotor: 1.65` of
the rotor sprite, a little smaller than its hit radius of 30 in config.js). Khaki and olive in big blobs, with
the army's red on the fin and tail tips.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 64, 70          # the sprite's box in field units (sprites.js: ["warden", 64, 70, ...])
S = 1.6                # field units a metre
MAST = 13.0            # metres from the nose to the rotor mast: the middle of the sprite


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units. Nose to -Y, so the pilot's
    left is +X."""
    return (x * S, (d - MAST) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


def body(name, st, material, **kw):
    """A loft from stations (d metres back, half width, half height, height of its middle) in metres."""
    return K.loft(name, [((d - MAST) * S, w * S, h * S, z * S) for d, w, h, z in st], material, **kw)


sc = K.setup(W, H)
M = {
    'skin': K.camo('mi26_skin', 'khaki', 'olive', scale=0.025, amount=0.55),
    'dark': K.mat('mi26_dark', '#4f5030', 0.5),
    'metal': K.mat('mi26_metal', 'gunmetal', 0.35, metal=0.8),
    'steel': K.mat('mi26_steel', 'steel', 0.35, metal=0.6),
    'soot': K.mat('mi26_soot', 'soot', 0.6),
    'red': K.mat('mi26_red', 'red', 0.45),
    'glass': K.mat('mi26_glass', 'amber', 0.04, metal=0.3, coat=1.0),
    'blur': K.mat('mi26_blur', '#2a2c22', 0.6),
}

# ---- The body: a glazed nose, the long hold, the doors going up into the boom ----
body('fuselage', [
    (0.0, 0.4, 0.4, 1.6), (0.7, 1.1, 1.05, 1.75), (2.2, 1.55, 1.55, 2.05), (4.0, 1.7, 1.75, 2.25),
    (18.5, 1.7, 1.75, 2.3), (21.0, 1.3, 1.25, 2.9), (23.0, 0.7, 0.7, 3.4), (31.0, 0.42, 0.45, 3.7),
    (33.2, 0.25, 0.3, 3.8), (33.7, 0.1, 0.1, 3.8),
], M['skin'], seg=28, shape=2.6)
K.slab('glazing', outline([(-0.9, 0.9), (0.9, 0.9), (1.25, 2.5), (-1.25, 2.5)]), M['glass'], thick=0.4 * S, z=3.35 * S, taper=0.15, bevel=0.05)
K.slab('frame', outline([(-0.07, 0.85), (0.07, 0.85), (0.07, 2.55), (-0.07, 2.55)]), M['dark'], thick=0.5 * S, z=3.4 * S, bevel=0.0)

# ---- The two engines side by side on top, their intakes forward and exhausts out the back ----
for s in (1, -1):
    e = body('engine', [(5.0, 0.3, 0.3, 4.3), (5.6, 0.68, 0.62, 4.3), (12.0, 0.7, 0.62, 4.3), (15.5, 0.55, 0.5, 4.3), (16.4, 0.35, 0.35, 4.3)], M['skin'], seg=20)
    e.location.x = 0.75 * s * S
    K.cyl('intake', (0.75 * s * S, (4.9 - MAST) * S, 4.3 * S), (0.75 * s * S, (5.2 - MAST) * S, 4.3 * S), 0.42 * S, M['soot'], seg=16)
    K.cyl('exhaust', (0.85 * s * S, (15.6 - MAST) * S, 4.3 * S), (1.15 * s * S, (17.0 - MAST) * S, 4.25 * S), 0.38 * S, M['metal'], seg=16)
# The gearbox fairing under the mast.
body('gearbox', [(11.0, 0.4, 0.3, 4.9), (11.8, 1.0, 0.55, 4.9), (14.5, 1.0, 0.55, 4.9), (16.0, 0.4, 0.3, 4.9)], M['skin'], seg=20)

# ---- Sponsons low on the sides ----
for s in (1, -1):
    sp = body('sponson', [(8.0, 0.2, 0.2, 0.9), (8.8, 0.6, 0.6, 0.9), (15.5, 0.65, 0.65, 0.95), (17.0, 0.25, 0.3, 1.1)], M['skin'], seg=18)
    sp.location.x = 1.9 * s * S

# ---- The army's guns: stub wings with a gun pod outside and a rocket pod inside, each side ----
K.mirror_x(K.slab('stubwing', outline([(1.6, 8.6), (5.6, 9.0), (5.6, 10.6), (1.6, 11.0)]), M['skin'], thick=0.25 * S, z=2.6 * S, taper=0.04, bevel=0.05))
for s in (1, -1):
    K.cyl('rocketpod', (3.6 * s * S, (7.6 - MAST) * S, 2.15 * S), (3.6 * s * S, (11.0 - MAST) * S, 2.15 * S), 0.42 * S, M['steel'], seg=20)
    K.cyl('rocketpod_front', (3.6 * s * S, (7.5 - MAST) * S, 2.15 * S), (3.6 * s * S, (7.65 - MAST) * S, 2.15 * S), 0.36 * S, M['soot'], seg=20)
    K.cyl('gunpod', (5.2 * s * S, (8.0 - MAST) * S, 2.2 * S), (5.2 * s * S, (11.2 - MAST) * S, 2.2 * S), 0.3 * S, M['dark'], seg=16)
    K.cyl('gunbarrel', (5.2 * s * S, (6.6 - MAST) * S, 2.2 * S), (5.2 * s * S, (8.0 - MAST) * S, 2.2 * S), 0.09 * S, M['metal'], seg=10)

# ---- The tail: tailplane, fin with a red tip, the tail rotor on the right, seen edge on ----
K.mirror_x(K.slab('tailplane', outline([(0.2, 29.2), (3.6, 29.6), (3.7, 30.9), (0.2, 31.1)]), M['skin'], thick=0.2 * S, z=3.6 * S, taper=0.04, bevel=0.04))
K.mirror_x(K.slab('tail_tip', outline([(3.0, 29.5), (3.7, 29.6), (3.7, 30.9), (3.0, 30.95)]), M['red'], thick=0.24 * S, z=3.6 * S, bevel=0.02))
K.slab('fin', outline([(-0.14, 30.3), (0.14, 30.3), (0.14, 33.4), (-0.14, 33.4)]), M['skin'], thick=4.0 * S, z=5.6 * S, bevel=0.04)
K.slab('fin_tip', outline([(-0.18, 31.6), (0.18, 31.6), (0.18, 33.45), (-0.18, 33.45)]), M['red'], thick=0.5 * S, z=7.6 * S, bevel=0.02)
K.slab('tailrotor', outline([(-0.75, 28.8), (-0.45, 28.8), (-0.45, 34.6), (-0.75, 34.6)]), M['blur'], thick=0.3 * S, z=6.2 * S, bevel=0.02)
K.cyl('tailhub', (-0.15 * S, (31.8 - MAST) * S, 6.2 * S), (-0.8 * S, (31.8 - MAST) * S, 6.2 * S), 0.25 * S, M['metal'], seg=12)

# ---- The mast's hub on top (the rotor sprite turns over it) ----
K.cyl('mast', (0, 0, 5.3 * S), (0, 0, 6.0 * S), 0.45 * S, M['metal'], seg=16)

K.save_blend('mi26')
K.render_sprite('warden', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=120)
