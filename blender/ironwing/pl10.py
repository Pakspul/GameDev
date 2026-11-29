"""What the J-20 (Ironwing's Wasp) fires: a PL-10 short-range air-to-air missile (docs/IRONWING.md, "Earth's
aircraft"). The real J-20 has no gun; its missiles sit in internal bays. In the game they fly straight, in the
Wasp's spreads of three, with the hit box and damage of an ordinary bullet (the look comes from `shot: "pl10"` in
config.js ENEMIES; render.js ROCKETS).

Builds the missile with the style sheet in kit.py, saves blender/ironwing/pl10.blend and renders the sprite
games/ironwing/sprites/pl10.png (6 x 14 field units). Nose UP in the picture (Blender +Y), like the player's
missiles: the renderer turns it along its flight and draws the motor's flame and smoke behind it in code.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/pl10.py [preview.png]

What makes it a PL-10: a slim white body with a rounded seeker nose, long low strakes along the middle, and four
swept tail fins in a cross, seen from above as two. Real size 3 m; here 11 units long, far bigger than to scale,
so it reads in the game. A red band (the army's colour) behind the seeker.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 6, 14           # the sprite's box in field units (sprites.js: ["pl10", 6, 14, ...])
L = 11.0               # body length, nose at +L/2
R = 0.75               # body radius
sc = K.setup(W, H)
M = {
    'body': K.mat('pl10_body', 'white', 0.4),
    'seeker': K.mat('pl10_seeker', '#3c4552', 0.15, metal=0.4, coat=1.0),
    'fin': K.mat('pl10_fin', '#c9ccd2', 0.45),
    'red': K.mat('pl10_red', 'red', 0.45),
    'soot': K.mat('pl10_soot', 'soot', 0.6),
}
top, tail = L / 2, -L / 2
K.cyl('body', (0, tail + 0.3, 0), (0, top - 1.2, 0), R, M['body'], seg=24)
K.ellipsoid('seeker', (0, top - 1.2, 0), (R, 1.25, R), M['seeker'])
K.cyl('band', (0, top - 2.3, 0), (0, top - 1.6, 0), R * 1.04, M['red'], seg=24)
K.cyl('nozzle', (0, tail, 0), (0, tail + 0.35, 0), R * 0.7, M['soot'], seg=20)
# Long low strakes along the middle, and four swept tail fins (a cross, seen from above as two).
for a in (0, 90):
    for s in (1, -1):
        st = K.slab('strake', [(R * 0.6, -1.6), (R + 0.35, -1.2), (R + 0.35, 1.6), (R * 0.6, 2.1)], M['fin'], thick=0.12, bevel=0.0)
        fin = K.slab('fin', [(R * 0.6, tail + 0.4), (R + 1.55, tail + 0.4), (R + 1.55, tail + 1.0), (R * 0.6, tail + 2.6)], M['fin'], thick=0.16, bevel=0.02)
        for o in (st, fin):
            o.scale = (s, 1, 1)
            o.rotation_euler = (0, math.radians(a + 45), 0)

K.save_blend('pl10')
K.render_sprite('pl10', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=20)
