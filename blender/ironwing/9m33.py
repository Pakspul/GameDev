"""What the SAM sites and the Osa launch: a 9M33 missile (docs/IRONWING.md, "Ammunition: real ones"). In the game it
is an enemy of its own (`missile` in config.js ENEMIES, shape `emissile`): it can be shot down, it turns towards
the ship, and the renderer draws its flame and smoke trail behind it.

Builds the missile with the style sheet in kit.py, saves blender/ironwing/9m33.blend and renders the sprite
games/ironwing/sprites/emissile.png (10 x 22 field units). Nose DOWN in the picture (Blender -Y), like every air
enemy and the code drawing it replaces.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/9m33.py [preview.png]

What makes it a 9M33: a plain white tube with a blunt ogive nose, four small canard rudders just behind the nose,
four big cropped-delta wings at the tail (a cross, seen from above as two), and the army's red band. Real size
3.16 m long, 0.21 m across; here 18 units long, far fatter than to scale, so it reads as the thing to shoot.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 10, 22          # the sprite's box in field units (sprites.js: ["emissile", 10, 22, ...])
L = 18.0               # body length, nose at -L/2 (down the picture)
R = 1.55               # body radius
sc = K.setup(W, H)
M = {
    'body': K.mat('9m33_body', 'white', 0.4),
    'nose': K.mat('9m33_nose', '#d9dccf', 0.35),
    'red': K.mat('9m33_red', 'red', 0.45),
    'fin': K.mat('9m33_fin', 'gunmetal', 0.45),
    'soot': K.mat('9m33_soot', 'soot', 0.6),
}
nose, tail = -L / 2, L / 2
K.cyl('body', (0, tail - 0.4, 0), (0, nose + 3.2, 0), R, M['body'], seg=28)
K.loft('nose', [(nose + 3.2, R, R, 0), (nose + 1.8, R * 0.86, R * 0.86, 0), (nose + 0.7, R * 0.55, R * 0.55, 0), (nose, 0.18, 0.18, 0)], M['nose'], seg=28, subsurf=1)
K.cyl('band', (0, nose + 5.0, 0), (0, nose + 5.9, 0), R * 1.03, M['red'], seg=28)
K.cyl('nozzle', (0, tail - 0.45, 0), (0, tail, 0), R * 0.72, M['soot'], seg=20)
for a in (0, 90):
    for s in (1, -1):
        # The canards: small trapezoids just behind the nose.
        can = K.slab('canard', [(R * 0.8, nose + 3.1), (R + 1.35, nose + 3.7), (R + 1.35, nose + 4.6), (R * 0.8, nose + 5.0)], M['fin'], thick=0.18, bevel=0.02)
        # The wings: big cropped deltas at the tail.
        wing = K.slab('wing', [(R * 0.8, tail - 6.6), (R + 3.0, tail - 1.6), (R + 3.0, tail - 0.6), (R * 0.8, tail - 0.5)], M['fin'], thick=0.22, bevel=0.03)
        for o in (can, wing):
            o.scale = (s, 1, 1)
            o.rotation_euler = (0, math.radians(a + 45), 0)

K.save_blend('9m33')
K.render_sprite('emissile', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=34)
