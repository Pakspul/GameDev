"""What the Apache and the Little Bird fire: a Hydra 70 rocket (docs/IRONWING.md, "Earth's aircraft"). In the
game they fly straight, in the Apache's spreads of three and the Little Bird's quick bursts, with the hit box and
damage of the bullets they replace (the look comes from `shot: "hydra"` in config.js ENEMIES).

Builds the rocket with the style sheet in kit.py, saves blender/ironwing/hydra.blend and renders the sprite
games/ironwing/sprites/hydra.png (4 x 10 field units). Nose UP in the picture (Blender +Y), like the PL-10: the
renderer turns it along its flight and draws the motor's flame and smoke behind it in code.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/hydra.py [preview.png]

What makes it a Hydra: a slim tube, smaller than a missile, with an olive warhead and its yellow band, and four
small folding fins at the tail (two seen from above). No seeker: it's unguided. Real size 1.06 m; here 8 units,
far bigger than to scale, so it reads.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 4, 10           # the sprite's box in field units (sprites.js: ["hydra", 4, 10, ...])
L = 8.0                # length, nose at +L/2
R = 0.55               # body radius
sc = K.setup(W, H)
M = {
    'tube': K.mat('hydra_tube', '#d8d6cc', 0.4),
    'warhead': K.mat('hydra_warhead', 'olive', 0.5),
    'band': K.mat('hydra_band', '#e2c23a', 0.45),
    'fin': K.mat('hydra_fin', '#9a9ea6', 0.45),
    'soot': K.mat('hydra_soot', 'soot', 0.6),
}
top, tail = L / 2, -L / 2
K.cyl('tube', (0, tail + 0.2, 0), (0, top - 2.4, 0), R, M['tube'], seg=20)
K.cyl('warhead', (0, top - 2.4, 0), (0, top - 1.0, 0), R * 1.02, M['warhead'], seg=20)
K.cyl('band', (0, top - 1.9, 0), (0, top - 1.6, 0), R * 1.05, M['band'], seg=20)
K.cyl('nose', (0, top - 1.0, 0), (0, top, 0), R * 1.02, M['warhead'], seg=20, r2=0.08)
K.cyl('nozzle', (0, tail, 0), (0, tail + 0.25, 0), R * 0.7, M['soot'], seg=16)
K.mirror_x(K.slab('fin', [(R * 0.6, tail + 0.15), (R + 0.85, tail + 0.15), (R + 0.85, tail + 0.55), (R * 0.6, tail + 1.4)], M['fin'], thick=0.12, bevel=0.0))

K.save_blend('hydra')
K.render_sprite('hydra', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=16)
