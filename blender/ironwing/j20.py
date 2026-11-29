"""Ironwing's Wasp (enemy type "wasp"), modelled on the J-20 (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/j20.blend and renders the sprite
games/ironwing/sprites/wasp.png (30 x 27 field units, nose down, like every air enemy; as wide as the code
drawing, which the menu drawer's switch still shows, so the plane has room on both sides).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/j20.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a J-20 from above: long and slender; a pointed, chined nose with a gold canopy; big canards just
behind the cockpit, set above the wing and ahead of it (close-coupled); caret intakes on the fuselage sides
under the canards; leading-edge extensions that run from the intakes into a large cranked delta wing with
clipped tips; NO tailplanes (the canards do that job); two small all-moving tails leaning outward; two engines
close together. Its missiles (PL-10, PL-15) sit in internal bays: nothing hangs under it. What it fires is
blender/ironwing/pl10.py.
Real size 20.4 m long, 13.0 m span; here 24 x 15.3 units (1.18 units a metre). Hit radius 12 (config.js).
Dark grey, as the real ones, in big blobs (small ones turn to noise in the game), with the army's red
chevrons and tail tips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 30, 27          # the sprite's box in field units (sprites.js: ["wasp", 30, 27, ...])
S = 1.18               # field units a metre
NOSE = 10.2            # metres from the nose to the middle of the model


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units."""
    return (x * S, (d - NOSE) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


sc = K.setup(W, H)
M = {
    'skin': K.camo('j20_skin', '#6c7581', '#4f5864', scale=0.045, amount=0.55),
    'dark': K.mat('j20_dark', '#434b56', 0.5),
    'edge': K.mat('j20_edge', '#8d96a1', 0.45),
    'belly': K.mat('j20_belly', '#59616c', 0.55),
    'metal': K.mat('j20_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('j20_soot', 'soot', 0.6),
    'red': K.mat('j20_red', 'red', 0.45),
    'glass': K.mat('j20_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- Fuselage: nose to nozzles. (d metres back, half width, half height, height of its middle), in metres ----
st = [
    (0.0, 0.05, 0.05, 1.0), (0.8, 0.32, 0.26, 1.0), (2.2, 0.58, 0.44, 1.02), (3.8, 0.74, 0.56, 1.06),
    (5.6, 0.86, 0.6, 1.06), (7.5, 1.15, 0.56, 1.0), (10.0, 1.6, 0.52, 0.96), (13.5, 1.75, 0.5, 0.93),
    (17.0, 1.62, 0.48, 0.9), (18.8, 1.42, 0.46, 0.9), (19.4, 1.28, 0.44, 0.9),
]
# Wide and flat behind the cockpit: the body blends into the intakes and the wing.
K.loft('fuselage', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st], M['skin'], seg=24, shape=3.2)
K.loft('radome', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st[:3]], M['dark'], seg=24, shape=2.8, subsurf=0).scale = (1.02, 1, 1.02)
K.ellipsoid('canopy', (0, (4.3 - NOSE) * S, 1.62 * S), (0.5 * S, 1.75 * S, 0.5 * S), M['glass'])

# ---- Engines close together, and their nozzles ----
for s in (1, -1):
    K.cyl('nozzle', (0.72 * s * S, (19.0 - NOSE) * S, 0.88 * S), (0.72 * s * S, (20.4 - NOSE) * S, 0.88 * S), 0.6 * S, M['metal'], seg=20, r2=0.52 * S)
    K.cyl('nozzle_in', (0.72 * s * S, (20.2 - NOSE) * S, 0.88 * S), (0.72 * s * S, (20.45 - NOSE) * S, 0.88 * S), 0.4 * S, M['soot'], seg=20)

# Caret intakes on the fuselage sides, under the canards: a box that sticks out, its mouth dark.
K.mirror_x(K.slab('intake', outline([(0.8, 6.0), (1.55, 6.3), (1.75, 10.2), (1.1, 10.4)]), M['belly'], thick=0.95 * S, z=0.62 * S, bevel=0.08))
K.mirror_x(K.slab('intake_mouth', outline([(0.86, 6.0), (1.52, 6.28), (1.5, 6.55), (0.86, 6.35)]), M['soot'], thick=0.75 * S, z=0.62 * S, bevel=0.02))

# ---- Main wing: the leading-edge extension starts at the intakes, then a big cranked delta with clipped tips ----
K.mirror_x(K.slab('wing', outline([(1.2, 9.0), (2.3, 11.6), (6.35, 16.3), (6.5, 17.75), (2.6, 18.6), (1.2, 18.7)]),
                  M['skin'], thick=0.32 * S, z=0.72 * S, taper=0.05, bevel=0.06))
K.mirror_x(K.slab('flaperon', outline([(2.7, 18.0), (6.45, 17.15), (6.5, 17.75), (2.7, 18.6)]), M['dark'], thick=0.34 * S, z=0.72 * S, bevel=0.02))
K.mirror_x(K.slab('wing_edge', outline([(2.35, 11.5), (6.35, 16.3), (6.15, 16.4), (2.25, 11.9)]), M['edge'], thick=0.36 * S, z=0.72 * S, bevel=0.0))

# ---- Canards: ahead of the wing and above it, swept, with clipped tips; a little dihedral ----
for s in (1, -1):
    c = K.slab('canard', [(x * s, y) for x, y in outline([(1.3, 7.3), (4.15, 9.75), (4.25, 10.45), (1.4, 10.6)])],
               M['skin'], thick=0.24 * S, z=1.15 * S, taper=0.05, bevel=0.04)
    c.rotation_euler = (0, math.radians(-7 * s), 0)
    e = K.slab('canard_edge', [(x * s, y) for x, y in outline([(1.35, 7.35), (4.15, 9.75), (4.0, 9.9), (1.3, 7.75)])],
               M['edge'], thick=0.28 * S, z=1.15 * S, bevel=0.0)
    e.rotation_euler = c.rotation_euler

# ---- Two all-moving tails on the engine sides, leaning far out, with red tips ----
for s in (1, -1):
    fin = K.slab('tail', [(0, (15.8 - NOSE) * S), (0, (19.4 - NOSE) * S), (3.0, (20.0 - NOSE) * S), (3.0, (18.0 - NOSE) * S)],
                 M['skin'], thick=0.2, taper=0.03, bevel=0.03)
    tip = K.slab('tailtip', [(2.45, (17.6 - NOSE) * S), (2.45, (19.85 - NOSE) * S), (3.05, (20.02 - NOSE) * S), (3.05, (18.0 - NOSE) * S)],
                 M['red'], thick=0.24, bevel=0.02)
    for o in (fin, tip):
        o.rotation_euler = (0, math.radians(-90 + 28 * s), 0)
        o.location = (1.55 * s * S, 0, 1.1 * S)

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = P(4.0 * s, 15.6)
    K.slab('mark', [(cx, cy - 0.8), (cx + 0.9, cy + 0.55), (cx + 0.48, cy + 0.55), (cx, cy - 0.16), (cx - 0.48, cy + 0.55), (cx - 0.9, cy + 0.55)],
           M['red'], thick=0.05, z=0.72 * S + 0.2, bevel=0.0)

K.save_blend('j20')
K.render_sprite('wasp', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=58)
