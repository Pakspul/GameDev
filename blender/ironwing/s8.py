"""What the Mi-26 fires from its rocket pods: an S-8 80 mm rocket (docs/IRONWING.md, "Ammunition: real ones").
In the game they fly straight, in the Warden's aimed spreads of three, with the hit box and damage of the
bullets they replace (the look comes from `shot: [.., "s8"]` in config.js ENEMIES).

Builds the rocket with the style sheet in kit.py, saves blender/ironwing/s8.blend and renders the sprite
games/ironwing/sprites/s8.png (4 x 11 field units). Nose UP in the picture (Blender +Y), like the Hydra: the
renderer turns it along its flight and draws the motor's flame and smoke behind it in code.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/s8.py [preview.png]

What makes it an S-8 and not a Hydra: fatter for its length (80 mm, 1.57 m), a long pointed nose, grey-green
paint with the army's red band, and the long thin folding fins at the tail that open to the sides after launch
(here open, a cross seen from above as two). Real size 1.57 m; here 9 units, far bigger than to scale, so it reads.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 4, 11           # the sprite's box in field units (sprites.js: ["s8", 4, 11, ...])
L = 9.0                # length, nose at +L/2
R = 0.62               # body radius
sc = K.setup(W, H)
M = {
    'tube': K.mat('s8_tube', '#7c8270', 0.45),
    'warhead': K.mat('s8_warhead', 'khaki_dark', 0.5),
    'band': K.mat('s8_band', 'red', 0.45),
    'fin': K.mat('s8_fin', '#5a5e56', 0.45),
    'soot': K.mat('s8_soot', 'soot', 0.6),
}
top, tail = L / 2, -L / 2
K.cyl('tube', (0, tail + 0.2, 0), (0, top - 2.8, 0), R, M['tube'], seg=20)
K.cyl('warhead', (0, top - 2.8, 0), (0, top - 1.6, 0), R * 1.02, M['warhead'], seg=20)
K.cyl('band', (0, top - 2.6, 0), (0, top - 2.25, 0), R * 1.05, M['band'], seg=20)
K.cyl('nose', (0, top - 1.6, 0), (0, top, 0), R * 1.02, M['warhead'], seg=20, r2=0.06)
K.cyl('nozzle', (0, tail, 0), (0, tail + 0.25, 0), R * 0.72, M['soot'], seg=16)
# The folding fins, open: long and narrow, hinged at the tail and swept back.
for a in (0, 90):
    for s in (1, -1):
        fin = K.slab('fin', [(R * 0.7, tail + 0.1), (R + 1.05, tail - 0.25), (R + 1.05, tail + 0.15), (R * 0.7, tail + 1.6)], M['fin'], thick=0.1, bevel=0.0)
        fin.scale = (s, 1, 1)
        fin.rotation_euler = (0, math.radians(a + 45), 0)

K.save_blend('s8')
K.render_sprite('s8', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=18)
