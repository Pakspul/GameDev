"""Ironwing's fuel tank (enemy type "fueltank") on an army base (docs/IRONWING.md, "Earth's buildings").

Builds the model with the style sheet in kit.py, saves blender/ironwing/fueltank.blend and renders
games/ironwing/sprites/fueltank.png (22 x 22 field units).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/fueltank.py [preview.png]

A welded steel storage tank for jet fuel, as every airfield has them: a short round tank with a low cone of a
roof, the handrail round its edge, a stair climbing the outside, a hatch, a vent and a gauge on top, the red band
that says it burns. About 6 m across, 3 units a metre. Pale grey, so it stands out
on every ground and the player learns to look for it: it blows up and takes its neighbours along.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 22, 22          # sprites.js: ["fueltank", 22, 22, ...]
R = 8.4                # the tank's radius in field units

sc = K.setup(W, H)
M = {
    'shell': K.mat('ft_shell', '#d9dbd6', 0.45, metal=0.35),
    'roof': K.mat('ft_roof', '#c8cbc6', 0.5, metal=0.35),
    'red': K.mat('ft_red', 'red', 0.45),
    'rail': K.mat('ft_rail', '#e2b83a', 0.5),
    'metal': K.mat('ft_metal', 'gunmetal', 0.4, metal=0.7),
    'dark': K.mat('ft_dark', '#2a2724', 0.8),
}

K.cyl('shell', (0, 0, 0), (0, 0, 8.0), R, M['shell'], seg=48)
K.cyl('band', (0, 0, 6.6), (0, 0, 7.6), R + 0.06, M['red'], seg=48)
K.cyl('roof', (0, 0, 8.0), (0, 0, 9.8), R, M['roof'], seg=48, r2=1.4)
K.cyl('roof_band', (0, 0, 8.0), (0, 0, 8.35), R - 0.05, M['red'], seg=48, r2=R - 0.4)
# Roof seams: lines from the rim to the middle.
for k in range(12):
    a = k * math.tau / 12
    K.cyl('seam', (R * 0.96 * math.cos(a), R * 0.96 * math.sin(a), 8.25), (1.5 * math.cos(a), 1.5 * math.sin(a), 9.72),
          0.06, M['metal'], seg=4)
# The handrail round the rim: posts and a rail.
n = 32
for k in range(n):
    a, b = k * math.tau / n, (k + 1) * math.tau / n
    K.cyl('rail', ((R - 0.3) * math.cos(a), (R - 0.3) * math.sin(a), 9.2), ((R - 0.3) * math.cos(b), (R - 0.3) * math.sin(b), 9.2), 0.12, M['rail'], seg=4)
    if k % 4 == 0:
        K.cyl('post', ((R - 0.3) * math.cos(a), (R - 0.3) * math.sin(a), 8.0), ((R - 0.3) * math.cos(a), (R - 0.3) * math.sin(a), 9.2), 0.1, M['rail'], seg=4)
# The stair climbing the outside, from the bottom right to the top.
for k in range(10):
    a = math.radians(-70 + k * 9)
    z = 0.4 + k * 0.8
    o = K.box('step', (R + 0.05, R + 1.3), (-0.5, 0.5), (z, z + 0.15), M['metal'], bevel=0.02)
    o.rotation_euler = (0, 0, a)
for k in range(10):
    a = math.radians(-70 + k * 9)
    K.cyl('stair_rail', ((R + 1.3) * math.cos(a), (R + 1.3) * math.sin(a), 0.4 + k * 0.8 + 1.0),
          ((R + 1.3) * math.cos(a + math.radians(9)), (R + 1.3) * math.sin(a + math.radians(9)), 1.2 + k * 0.8 + 1.0), 0.1, M['rail'], seg=4)
# On the roof: the hatch, the vent with its cap, the gauge.
K.cyl('hatch', (-3.2, 2.6, 8.9), (-3.2, 2.6, 9.6), 1.2, M['metal'], seg=16)
K.cyl('vent', (0, 0, 9.6), (0, 0, 10.6), 0.7, M['metal'], seg=12)
K.cyl('vent_cap', (0, 0, 10.6), (0, 0, 11.0), 1.3, M['dark'], seg=12)
K.box('gauge', (2.8, 4.2), (-3.6, -2.6), (8.6, 9.6), M['metal'], bevel=0.08)

K.save_blend('fueltank')
K.render_sprite('fueltank', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=50)
