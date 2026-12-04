"""What your ship's seekers and swarm special fire: a short-range heat-seeking missile after the AIM-9 Sidewinder
(docs/IRONWING.md, "Ammunition: real ones"). Your ship is our own design, so its missile is a generic one: no
real air force's markings, in the ship's colours (white with its orange band).

Builds the missile with the style sheet in kit.py, saves blender/ironwing/seeker.blend and renders the sprite
games/ironwing/sprites/missile.png (5 x 15 field units). Nose UP in the picture (Blender +Y), as your ship flies:
the renderer turns it along its flight and draws its flame and smoke trail. The swarm's missiles are the same
sprite drawn smaller.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/seeker.py [preview.png]

What makes it read as a Sidewinder: a slim white tube, a dark glass seeker dome, four pointed canards just behind
it and four clipped tail fins with the rollerons (small dark wheels) in their tips. Real size 2.9 m; here 13 units.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 5, 15           # the sprite's box in field units (sprites.js: ["missile", 5, 15, ...])
L = 13.0               # body length, nose at +L/2
R = 0.62               # body radius
sc = K.setup(W, H)
M = {
    'body': K.mat('seeker_body', '#f2f3f5', 0.35),
    'dome': K.mat('seeker_dome', '#24384a', 0.1, metal=0.3, coat=1.0),
    'band': K.mat('seeker_band', '#e0662e', 0.45),
    'fin': K.mat('seeker_fin', '#b8c0cc', 0.4),
    'roller': K.mat('seeker_roller', '#5d6a80', 0.35, metal=0.5),
    'soot': K.mat('seeker_soot', 'soot', 0.6),
}
top, tail = L / 2, -L / 2
K.cyl('body', (0, tail + 0.3, 0), (0, top - 0.7, 0), R, M['body'], seg=24)
K.ellipsoid('dome', (0, top - 0.7, 0), (R, 0.75, R), M['dome'])
K.cyl('band', (0, top - 3.0, 0), (0, top - 2.5, 0), R * 1.05, M['band'], seg=24)
K.cyl('nozzle', (0, tail, 0), (0, tail + 0.35, 0), R * 0.7, M['soot'], seg=20)
for a in (0, 90):
    for s in (1, -1):
        can = K.slab('canard', [(R * 0.7, top - 2.2), (R + 1.0, top - 2.0), (R + 1.0, top - 1.7), (R * 0.7, top - 0.9)], M['fin'], thick=0.1, bevel=0.0)
        fin = K.slab('fin', [(R * 0.7, tail + 0.3), (R + 1.5, tail + 0.3), (R + 1.5, tail + 1.0), (R * 0.7, tail + 2.3)], M['fin'], thick=0.12, bevel=0.0)
        # the roller: a dark notch in the fin's tip
        rol = K.slab('roller', [(R + 1.05, tail + 0.3), (R + 1.5, tail + 0.3), (R + 1.5, tail + 0.75), (R + 1.05, tail + 0.75)], M['roller'], thick=0.16, bevel=0.0)
        for o in (can, fin, rol):
            o.scale = (s, 1, 1)
            o.rotation_euler = (0, math.radians(a + 45), 0)

K.save_blend('seeker')
K.render_sprite('missile', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=22)
