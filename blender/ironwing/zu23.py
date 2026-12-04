"""Ironwing's gun nest (enemy type "turret"): a ZU-23-2 in a ring of sandbags (docs/IRONWING.md, "Earth's buildings").

Builds the model with the style sheet in kit.py, saves blender/ironwing/zu23.blend and renders two sprites:
games/ironwing/sprites/turret.png, the nest (30 x 30 field units: the sandbags, the pit, the gun's three-legged
carriage, ammunition crates), and turretT.png, the part that turns (40 x 14, its pivot in the middle, the guns
along +X): the game turns it to the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/zu23.py [preview.png]

What makes it a ZU-23-2 from above: two long 23 mm barrels side by side with their flash hiders, the receivers
between the two square ammunition boxes, a seat each side behind them (the gunner's with the sight in front of
it), all on a turntable over a carriage with three legs and a jack pad on each. Real gun 4.6 m long in travel,
the barrels about 2 m; the nest 4.5 units a metre (about 6 m across, the size of its hit radius), the gun drawn
1.4 times larger or its barrels would be a few pixels long. Olive guns, burlap sandbags.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 30, 30          # the nest (sprites.js: ["turret", 30, 30, ...])
TW, TH = 40, 14        # what turns, its pivot in the middle (render.js TURRETS)
S = 4.5                # field units a metre: the nest
G = 6.3                # field units a metre: the gun (1.4 times larger)


def g(*v):
    return tuple(x * G for x in v)


sc = K.setup(W, H)
M = {
    'bag': K.mat('zu_bag', '#b9a676', 0.95),
    'bag_dark': K.mat('zu_bag_dark', '#9a8758', 0.95),
    'floor': K.mat('zu_floor', '#5e5444', 0.95),
    'olive': K.camo('zu_olive', '#5f6439', '#4a4e2c', scale=0.12, amount=0.62),
    'olive_flat': K.mat('zu_olive_flat', '#666b3e', 0.6),
    'crate': K.mat('zu_crate', '#596036', 0.7),
    'crate_lid': K.mat('zu_crate_lid', '#6c7444', 0.7),
    'metal': K.mat('zu_metal', 'gunmetal', 0.35, metal=0.7),
    'barrel': K.mat('zu_barrel', '#3b3d42', 0.3, metal=0.8),
    'seat': K.mat('zu_seat', '#2a2a26', 0.8),
    'glass': K.mat('zu_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'red': K.mat('zu_red', 'red', 0.45),
}

# ---- The nest: the pit's floor, two courses of sandbags with a way in at the back, crates against the wall ----
K.cyl('floor', (0, 0, -0.2), (0, 0, 0.05), 11.2, M['floor'], seg=40)
gap = (math.radians(240), math.radians(292))
for k in range(2):
    n = 17
    for i in range(n):
        a = math.tau * (i + 0.5 * k) / n
        if gap[0] <= a % math.tau <= gap[1]:
            continue
        K.sandbag('bag', 10.6 * math.cos(a), 10.6 * math.sin(a), a + math.pi / 2, (4.3, 2.5, 1.5),
                  M['bag'] if (i + k) % 3 else M['bag_dark'], z=k * 1.3)
# Ammunition crates stacked against the wall, a lid open on one.
for (x, y, a, z) in ((-6.6, 4.4, 0.6, 0), (-7.4, 1.6, 1.3, 0), (-6.8, 4.2, 0.65, 1.3)):
    o = K.box('crate', (-1.4, 1.4), (-0.8, 0.8), (z, z + 1.25), M['crate'], bevel=0.08)
    o.location = (x, y, 0)
    o.rotation_euler = (0, 0, a)
o = K.box('crate_lid', (-1.3, 1.3), (-0.7, 0.7), (1.26, 1.36), M['crate_lid'], bevel=0.03)
o.location = (-7.4, 1.6, 0)
o.rotation_euler = (0, 0, 1.3)
o = K.box('crate', (-1.2, 1.2), (-0.7, 0.7), (0, 1.1), M['crate'], bevel=0.08)
o.location = (5.8, -6.0, 0)
o.rotation_euler = (0, 0, -0.4)
o = K.box('crate_stripe', (-1.21, 1.21), (-0.15, 0.15), (0.9, 1.12), M['red'], bevel=0.0)
o.location = (5.8, -6.0, 0)
o.rotation_euler = (0, 0, -0.4)

# The carriage: three legs from the middle, a jack pad on each, the pedestal under the turntable.
for a in (0, math.tau / 3, 2 * math.tau / 3):
    a2 = a + math.radians(90)
    tip = (6.4 * math.cos(a2), 6.4 * math.sin(a2), 0.75)
    K.cyl('leg', (0, 0, 1.0), tip, 0.42, M['olive_flat'], seg=8)
    K.cyl('pad', (tip[0], tip[1], 0.05), (tip[0], tip[1], 0.45), 0.95, M['metal'], seg=14)
K.cyl('pedestal', (0, 0, 0.05), (0, 0, 2.0), 2.4, M['olive_flat'], seg=24)

# ---- What turns: the turntable, two guns, the ammunition boxes, the seats and the sight ----
with K.part('gun', (0, 0)) as T:
    K.cyl('turntable', (0, 0, 2.0), (0, 0, 2.5), 0.62 * G, M['olive'], seg=28)
    K.box('cradle', g(-0.45, 0.75), g(-0.36, 0.36), (2.5, 3.3), M['olive'], bevel=0.12)
    for s in (1, -1):
        y = 0.17 * s
        K.box('receiver', g(-0.55, 0.62), g(y - 0.09, y + 0.09), (3.3, 4.2), M['metal'], bevel=0.08)
        K.cyl('barrel', (*g(0.62, y), 3.95), (*g(2.38, y), 3.95), 0.06 * G, M['barrel'], seg=10)
        K.cyl('jacket', (*g(0.62, y), 3.95), (*g(1.0, y), 3.95), 0.09 * G, M['metal'], seg=12)
        K.cyl('hider', (*g(2.3, y), 3.95), (*g(2.62, y), 3.95), 0.095 * G, M['metal'], seg=12, r2=0.075 * G)
        # The square ammunition box outside each gun.
        yb = 0.42 * s
        K.box('ammo', g(-0.3, 0.22), g(yb - 0.15, yb + 0.15), (3.1, 4.6), M['olive'], bevel=0.12)
        K.box('ammo_lid', g(-0.26, 0.18), g(yb - 0.12, yb + 0.12), (4.6, 4.75), M['olive_flat'], bevel=0.05)
        # A seat each side behind, its back towards the rear.
        ys = 0.5 * s
        K.box('seat', g(-0.86, -0.62), g(ys - 0.13, ys + 0.13), (3.0, 3.35), M['olive_flat'], bevel=0.08)
        K.box('cushion', g(-0.82, -0.66), g(ys - 0.09, ys + 0.09), (3.35, 3.5), M['seat'], bevel=0.05)
        K.box('seat_back', g(-0.92, -0.86), g(ys - 0.12, ys + 0.12), (3.0, 4.0), M['olive_flat'], bevel=0.03)
        K.box('arm', g(-0.65, -0.2), g(ys - 0.04, ys + 0.04), (2.6, 2.9), M['olive_flat'], bevel=0.03)
    # The gunner's sight on the left (+Y), the handwheels, the army's red mark on the cradle.
    K.box('sight', g(-0.55, -0.25), g(0.62, 0.74), (4.0, 5.0), M['metal'], bevel=0.04)
    K.box('sight_glass', g(-0.58, -0.55), g(0.63, 0.73), (4.4, 4.8), M['glass'], bevel=0.0)
    for s in (1, -1):
        K.cyl('wheel', (*g(-0.5, 0.4 * s), 3.2), (*g(-0.5, 0.46 * s), 3.2), 0.12 * G, M['metal'], seg=14)
    K.prism('chevron', [(*g(x, y), 3.31) for x, y in ((-0.42, -0.12), (-0.2, 0), (-0.42, 0.12), (-0.32, 0))],
            [(*g(x, y), 3.36) for x, y in ((-0.42, -0.12), (-0.2, 0), (-0.42, 0.12), (-0.32, 0))], M['red'], bevel=0)

K.save_blend('zu23')
everything = K.meshes()
K.render_sprite('turret', W, H, hide=T.names)
K.render_part('turretT', TW, TH, T, everything)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=60)
