"""Ironwing's Brute (enemy type "brute"), modelled on the AC-130J gunship (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/ac130.blend and renders the sprite
games/ironwing/sprites/brute.png (48 x 44 field units, nose down like every air enemy). Its four propellers
aren't in the model: the game draws them in code in front of the engines, blurred and flickering (sprite "prop",
config.js `props`).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/ac130.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it an AC-130 from above: a high, straight wing much wider than the plane is long, with four
turboprop engines on it; a fat, round body with a blunt nose and the cockpit's many small windows; a big tail
with a wide tailplane; the cargo ramp going up into the tail; and its guns, the 30 mm and the 105 mm, sticking
out of the left side behind the wing.
Real size 29.8 m long, 40.4 m span; here 1.12 units a metre (33.4 x 45.2 units: the span is what has to fit, a
little more than its hit radius of 22 each side in config.js). Grey, as the real ones, in big blobs, with the
army's red chevrons and tail tips.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 48, 44          # the sprite's box in field units (sprites.js: ["brute", 48, 44, ...])
S = 1.12               # field units a metre
NOSE = 15.0            # metres from the nose to the middle of the model


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units. Nose to -Y, so the pilot's
    left is +X."""
    return (x * S, (d - NOSE) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


def body(name, st, material, **kw):
    """A loft from stations (d metres back, half width, half height, height of its middle) in metres."""
    return K.loft(name, [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st], material, **kw)


sc = K.setup(W, H)
M = {
    'skin': K.camo('ac130_skin', '#80868c', '#62686f', scale=0.03, amount=0.55),
    'dark': K.mat('ac130_dark', '#4c5157', 0.5),
    'metal': K.mat('ac130_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('ac130_soot', 'soot', 0.6),
    'red': K.mat('ac130_red', 'red', 0.45),
    'glass': K.mat('ac130_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- The body: a blunt nose, a fat round middle, the ramp going up into the tail ----
body('fuselage', [
    (0.0, 0.2, 0.2, 2.0), (0.6, 1.0, 1.0, 2.05), (1.8, 1.6, 1.55, 2.2), (3.5, 2.0, 1.95, 2.3),
    (5.0, 2.15, 2.1, 2.35), (17.0, 2.15, 2.1, 2.35), (20.5, 1.85, 1.75, 2.7), (24.0, 1.1, 1.1, 3.3),
    (27.5, 0.55, 0.55, 3.7), (29.3, 0.25, 0.3, 3.8),
], M['skin'], seg=28)
# The cockpit's many small windows, as a band of glass over the nose.
K.slab('windows', outline([(-1.2, 1.3), (1.2, 1.3), (1.45, 2.6), (-1.45, 2.6)]), M['glass'], thick=0.4 * S, z=3.95 * S, taper=0.15, bevel=0.04)
K.slab('frame', outline([(-0.06, 1.25), (0.06, 1.25), (0.06, 2.65), (-0.06, 2.65)]), M['dark'], thick=0.5 * S, z=4.0 * S, bevel=0.0)

# ---- The wing on top, straight and long, with four turboprops ----
K.mirror_x(K.slab('wing', outline([(1.0, 9.0), (8.5, 9.3), (20.2, 10.5), (20.2, 12.3), (8.5, 13.4), (1.0, 13.6)]),
                  M['skin'], thick=0.5 * S, z=4.55 * S, taper=0.04, bevel=0.06))
K.mirror_x(K.slab('flaps', outline([(1.5, 12.9), (16.0, 11.95), (16.0, 12.55), (1.5, 13.55)]), M['dark'], thick=0.52 * S, z=4.55 * S, bevel=0.02))
for x in (5.2, 10.0):
    for s in (1, -1):
        n = body('nacelle', [(6.2, 0.25, 0.25, 4.2), (6.6, 0.55, 0.6, 4.2), (8.5, 0.62, 0.7, 4.2), (13.5, 0.55, 0.55, 4.3), (15.0, 0.2, 0.2, 4.4)], M['skin'], seg=18)
        n.location.x = x * s * S
        K.cyl('spinner', (x * s * S, (5.7 - NOSE) * S, 4.2 * S), (x * s * S, (6.3 - NOSE) * S, 4.2 * S), 0.35 * S, M['metal'], seg=16, r2=0.08 * S)

# ---- The tail: a wide tailplane and a big fin with a red tip ----
K.mirror_x(K.slab('tailplane', outline([(0.3, 25.3), (7.8, 27.0), (8.1, 28.7), (0.3, 29.1)]), M['skin'], thick=0.3 * S, z=3.9 * S, taper=0.04, bevel=0.04))
K.slab('fin', outline([(-0.2, 22.5), (0.2, 22.5), (0.2, 29.6), (-0.2, 29.6)]), M['skin'], thick=6.0 * S, z=6.6 * S, bevel=0.04)
K.slab('fin_tip', outline([(-0.24, 26.5), (0.24, 26.5), (0.24, 29.7), (-0.24, 29.7)]), M['red'], thick=0.6 * S, z=9.4 * S, bevel=0.02)
K.mirror_x(K.slab('tail_tip', outline([(7.0, 26.8), (8.1, 27.05), (8.1, 28.7), (7.0, 28.85)]), M['red'], thick=0.34 * S, z=3.9 * S, bevel=0.02))

# ---- The guns out of the left side behind the wing: the 30 mm forward, the 105 mm aft ----
for d, r, l, name in ((14.8, 0.14, 1.6, 'gun30'), (18.2, 0.3, 2.4, 'gun105')):
    K.cyl(name + '_mount', (1.9 * S, (d - NOSE) * S, 1.7 * S), (2.4 * S, (d - NOSE) * S, 1.7 * S), r * 2.2 * S, M['dark'], seg=14)
    K.cyl(name, (2.2 * S, (d - NOSE) * S, 1.7 * S), ((2.2 + l) * S, (d - NOSE) * S, 1.7 * S), r * S, M['metal'], seg=14)
    K.cyl(name + '_muzzle', ((2.15 + l) * S, (d - NOSE) * S, 1.7 * S), ((2.25 + l) * S, (d - NOSE) * S, 1.7 * S), r * 1.3 * S, M['soot'], seg=14)

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = P(14.5 * s, 11.0)
    K.slab('mark', [(cx, cy - 1.1), (cx + 1.25, cy + 0.75), (cx + 0.66, cy + 0.75), (cx, cy - 0.22), (cx - 0.66, cy + 0.75), (cx - 1.25, cy + 0.75)],
           M['red'], thick=0.05, z=4.55 * S + 0.35, bevel=0.0)

K.save_blend('ac130')
K.render_sprite('brute', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=95)
