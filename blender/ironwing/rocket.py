"""What your ship's rockets (the secondary gun) fire: an unguided 70 mm rocket after the CRV7 (docs/IRONWING.md,
"Ammunition: real ones"). Your ship is our own design, so its rocket is a generic one, in the ship's colours:
light grey with a steel-blue warhead and the ship's orange band, unlike the enemy helicopters' olive Hydras.

Builds the rocket with the style sheet in kit.py, saves blender/ironwing/rocket.blend and renders the sprite
games/ironwing/sprites/rocket.png (4 x 12 field units). Nose UP in the picture (Blender +Y): the renderer turns it
along its flight and draws the motor's flame and smoke behind it.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/rocket.py [preview.png]

A slim tube, a pointed warhead, and four small wrap-around fins at the tail (a cross, seen from above as two).
Real size 1.5 m; here 10 units, far bigger than to scale, so it reads.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 4, 12           # the sprite's box in field units (sprites.js: ["rocket", 4, 12, ...])
L = 10.0               # length, nose at +L/2
R = 0.55               # body radius
sc = K.setup(W, H)
M = {
    'tube': K.mat('rocket_tube', '#c9ced8', 0.4),
    'warhead': K.mat('rocket_warhead', '#5d6a80', 0.4),
    'band': K.mat('rocket_band', '#e0662e', 0.45),
    'fin': K.mat('rocket_fin', '#8d9bb3', 0.45),
    'soot': K.mat('rocket_soot', 'soot', 0.6),
}
top, tail = L / 2, -L / 2
K.cyl('tube', (0, tail + 0.2, 0), (0, top - 2.6, 0), R, M['tube'], seg=20)
K.cyl('warhead', (0, top - 2.6, 0), (0, top - 1.4, 0), R * 1.02, M['warhead'], seg=20)
K.cyl('band', (0, top - 2.6, 0), (0, top - 2.25, 0), R * 1.05, M['band'], seg=20)
K.cyl('nose', (0, top - 1.4, 0), (0, top, 0), R * 1.02, M['warhead'], seg=20, r2=0.06)
K.cyl('nozzle', (0, tail, 0), (0, tail + 0.25, 0), R * 0.72, M['soot'], seg=16)
for a in (0, 90):
    for s in (1, -1):
        fin = K.slab('fin', [(R * 0.6, tail + 0.15), (R + 0.8, tail + 0.15), (R + 0.8, tail + 0.6), (R * 0.6, tail + 1.3)], M['fin'], thick=0.12, bevel=0.0)
        fin.scale = (s, 1, 1)
        fin.rotation_euler = (0, math.radians(a + 45), 0)

K.save_blend('rocket')
K.render_sprite('rocket', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=18)
