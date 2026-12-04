"""Ironwing's bunker (enemy type "bunker"): a concrete pillbox with the turret of a BTR-80 on its roof (docs/IRONWING.md,
"Earth's buildings"). Armies put the turrets of old armoured cars on concrete like this along their borders.

Builds the model with the style sheet in kit.py, saves blender/ironwing/bunker.blend and renders two sprites:
games/ironwing/sprites/bunker.png, the pillbox (38 x 38 field units: the walls, the roof slab with its loopholes,
a vent, the blast wall before the door at the back), and bunkerT.png, the turret (36 x 14, its ring in the
middle, the guns along +X): the game turns it to the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/bunker.py [preview.png]

What makes it what it is from above: a square slab of thick, chamfered concrete with dark loopholes in every
wall; in its middle the BTR-80's small cone of a turret, the long 14.5 mm KPVT with the PKT beside it, the sight
on its left. The pillbox 6 m square, 4.6 units a metre (as wide as its hit radius); the turret drawn 1.4 times
larger so its gun reads. Grey concrete, olive turret, the army's red chevron.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 38, 38          # the pillbox (sprites.js: ["bunker", 38, 38, ...])
TW, TH = 36, 14        # the turret, its ring in the middle (render.js TURRETS)
S = 4.6                # field units a metre: the pillbox
G = 6.4                # field units a metre: the turret (1.4 times larger)


def g(*v):
    return tuple(x * G for x in v)


sc = K.setup(W, H)
M = {
    'concrete': K.camo('bk_concrete', '#b9b19d', '#a69e8a', scale=0.025, amount=0.6, rough=0.9),
    'wall': K.mat('bk_wall', '#a59d89', 0.9),
    'dark': K.mat('bk_dark', '#1d1a17', 0.9),
    'earth': K.mat('bk_earth', '#7d6f55', 0.95),
    'olive': K.camo('bk_olive', '#626739', '#4b502d', scale=0.12, amount=0.6),
    'olive_flat': K.mat('bk_olive_flat', '#6a6f40', 0.6),
    'metal': K.mat('bk_metal', 'gunmetal', 0.35, metal=0.7),
    'barrel': K.mat('bk_barrel', '#3b3d42', 0.3, metal=0.8),
    'glass': K.mat('bk_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'red': K.mat('bk_red', 'red', 0.45),
    'door': K.mat('bk_door', '#4f5236', 0.6, metal=0.3),
}

# ---- The pillbox: earth banked against the walls, the walls, the roof with a loophole in each side ----
half = 3.0 * S          # the walls' half width
K.prism('bank', [(x * (half + 2.2), y * (half + 2.2), 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        [(x * (half + 0.3), y * (half + 0.3), 3.2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M['earth'], bevel=0.6)
K.box('walls', (-half, half), (-half, half), (0, 7.5), M['wall'], bevel=0.2)
# The roof: a thick slab, its edges chamfered, notched where a loophole opens below it.
r0, r1, n = half + 0.8, half - 1.6, 1.4  # the slab's foot, its top, half a notch
out = []
for k in range(4):  # one side at a time, counter-clockwise from the bottom (-Y)
    a = k * math.pi / 2
    cs, sn = math.cos(a), math.sin(a)
    for px, py in ((-1, -1), (-n / r0, -1), (-n / r0, -0.8), (n / r0, -0.8), (n / r0, -1)):
        out.append((px * cs - py * sn, px * sn + py * cs))
K.prism('roof', [(x * r0, y * r0, 7.2) for x, y in out], [(x * r1 if abs(x) > 0.99 else x * r0 * 0.88, y * r1 if abs(y) > 0.99 else y * r0 * 0.88, 9.6) for x, y in out], M['concrete'], bevel=0.25)
for k in range(4):  # the loopholes: dark slits under the notches
    a = k * math.pi / 2
    cs, sn = math.cos(a), math.sin(a)
    x0, y0 = 0, -(half + 0.25)
    o = K.box('loophole', (-n * 0.9, n * 0.9), (-0.5, 0.5), (4.6, 7.4), M['dark'], bevel=0.05)
    o.location = (x0 * cs - y0 * sn, x0 * sn + y0 * cs, 0)
    o.rotation_euler = (0, 0, a)
# The way in at the back (-Y, bottom of the picture): a steel door, a blast wall in front of it.
K.box('door', (-5.5, -1.5), (-half - 0.3, -half + 0.2), (0, 6.5), M['door'], bevel=0.05)
K.box('blastwall', (-9.0, 1.0), (-half - 2.6, -half - 1.2), (0, 5.0), M['wall'], bevel=0.2)
# On the roof: the turret's collar, a vent with its cap, a periscope, a few patched spalls.
K.cyl('collar', (0, 0, 9.4), (0, 0, 10.1), 6.4, M['wall'], seg=32)
K.cyl('vent', (-9.5, 9.0, 9.5), (-9.5, 9.0, 11.5), 1.0, M['metal'], seg=12)
K.cyl('vent_cap', (-9.5, 9.0, 11.5), (-9.5, 9.0, 12.0), 1.7, M['metal'], seg=12)
K.cyl('periscope', (9.0, -9.0, 9.5), (9.0, -9.0, 10.6), 0.9, M['dark'], seg=10)
for (x, y, r) in ((8.5, 7.5, 1.6), (-8.0, -6.5, 1.2), (3.0, -10.0, 1.0)):
    K.cyl('patch', (x, y, 9.55), (x, y, 9.62), r, M['wall'], seg=9)

# ---- The turret: a low cone, the KPVT with the PKT beside it, the sight ----
with K.part('turret', (0, 0)) as T:
    K.cyl('ring', (0, 0, 10.0), (0, 0, 10.6), 0.82 * G, M['olive_flat'], seg=32)
    K.cyl('cone', (0, 0, 10.6), (0, 0, 13.4), 0.78 * G, M['olive'], seg=32, r2=0.5 * G)
    K.box('mantlet', g(0.35, 0.72), g(-0.3, 0.3), (11.0, 13.0), M['olive'], bevel=0.15)
    K.cyl('kpvt', (*g(0.6, -0.05), 12.0), (*g(2.15, -0.05), 12.0), 0.06 * G, M['barrel'], seg=12)
    K.cyl('kpvt_jacket', (*g(0.6, -0.05), 12.0), (*g(1.15, -0.05), 12.0), 0.1 * G, M['metal'], seg=12)
    K.cyl('kpvt_muzzle', (*g(2.05, -0.05), 12.0), (*g(2.25, -0.05), 12.0), 0.08 * G, M['metal'], seg=12)
    K.cyl('pkt', (*g(0.6, -0.24), 11.8), (*g(1.2, -0.24), 11.8), 0.035 * G, M['barrel'], seg=8)
    K.box('sight', g(0.05, 0.38), g(0.28, 0.48), (12.8, 14.0), M['metal'], bevel=0.05)
    K.box('sight_glass', g(0.36, 0.4), g(0.3, 0.46), (13.2, 13.8), M['glass'], bevel=0.0)
    K.box('vision', g(-0.4, -0.2), g(-0.38, -0.2), (12.6, 13.6), M['metal'], bevel=0.04)
    K.prism('chevron', [(*g(x, y), 13.38) for x, y in ((-0.38, -0.15), (-0.12, 0), (-0.38, 0.15), (-0.27, 0))],
            [(*g(x, y), 13.46) for x, y in ((-0.38, -0.15), (-0.12, 0), (-0.38, 0.15), (-0.27, 0))], M['red'], bevel=0)

K.save_blend('bunker')
everything = K.meshes()
K.render_sprite('bunker', W, H, hide=T.names)
K.render_part('bunkerT', TW, TH, T, everything)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=75)
