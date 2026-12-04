"""Ironwing's Armed gondola (enemy type "gondola"), modelled on a modern eight-seat cabin of a gondola lift
(docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/gondola.blend and renders the sprite
games/ironwing/sprites/gondola.png (22 x 26 field units). The game draws it 9 units below its cable, with a
shadow, so the sprite has the grip on the cable at its top (9 units above the middle) and the cabin below it,
the way the code drawing has it. Its gun under the floor is the game's own barrel sprite, drawn below the cabin.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/gondola.py [preview.png]

What makes it a gondola from above: a rounded cabin that's widest at its waist, a band of glass all round under
a smaller roof, the hanger rising from the middle of the roof and bending up to the grip, whose wheels run on
the cable; under the floor, the army's gun pod. Real size 2.4 m along the cable, 1.8 m across; here 7.5 units a
metre (a small thing, drawn as large as the code drawing). Red, a white stripe on the roof.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 22, 26          # the sprite (sprites.js: ["gondola", 22, 26, ...])
S = 7.5                # field units a metre
CY = -0.15             # the cabin's middle, metres up the picture from the sprite's middle
CABLE = 1.25           # the cable's line, metres up the picture (9 units: where the game's cable is)


def m(*v):
    return tuple(x * S for x in v)


def rounded(hx, hy, r, cy=0.0, n=6):
    pts = []
    for cx, cyy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cyy + cy + r * math.sin(a)))
    return pts


sc = K.setup(W, H)
M = {
    'red': K.mat('go_red', '#c0533a', 0.45, coat=0.4),
    'red_dark': K.mat('go_red_dark', '#8a3324', 0.5),
    'white': K.mat('go_white', '#e4e6e8', 0.45),
    'glass': K.mat('go_glass', '#3c5c72', 0.05, metal=0.3, coat=1.0),
    'metal': K.mat('go_metal', 'gunmetal', 0.4, metal=0.7),
    'steel': K.mat('go_steel', 'steel', 0.35, metal=0.6),
    'soot': K.mat('go_soot', 'soot', 0.7),
    'olive': K.mat('go_olive', '#5f6340', 0.7),
}

# ---- The cabin: a floor pan, the waist widest, a band of glass, the roof smaller on top ----
floor = rounded(1.05, 0.72, 0.4, CY)
waist = rounded(1.22, 0.9, 0.5, CY)
top = rounded(0.98, 0.66, 0.4, CY)
K.prism('lower', [m(x, y, 0.0) for x, y in floor], [m(x, y, 0.75) for x, y in waist], M['red'], bevel=0.1)
K.prism('glass', [m(x, y, 0.75) for x, y in waist], [m(x, y, 1.7) for x, y in top], M['glass'], bevel=0.05)
# Window frames: thin posts in the glass.
for a in range(0, 360, 45):
    r = math.radians(a + 22.5)
    x, y = 1.08 * math.cos(r), 0.77 * math.sin(r) + CY
    K.box('post', m(x - 0.04, x + 0.04), m(y - 0.04, y + 0.04), m(0.75, 1.72), M['red_dark'], bevel=0)
roof = rounded(0.92, 0.6, 0.36, CY)
K.prism('roof', [m(x, y, 1.7) for x, y in top], [m(x * 0.9, CY + (y - CY) * 0.85, 1.95) for x, y in roof], M['red'], bevel=0.08)
K.box('stripe', m(-0.8, 0.8), m(CY - 0.04, CY + 0.04), m(1.9, 1.97), M['white'], bevel=0)
K.box('vent', m(-0.55, -0.25), m(CY - 0.3, CY + 0.3), m(1.9, 2.0), M['soot'], bevel=0.02)
K.box('vent', m(0.25, 0.55), m(CY - 0.3, CY + 0.3), m(1.9, 2.0), M['soot'], bevel=0.02)
# The army's gun pod under the floor, sticking out below the cabin (as the code drawing shows it).
K.box('gun_pod', m(-0.3, 0.3), m(CY - 1.05, CY - 0.55), m(-0.3, 0.1), M['olive'], bevel=0.04)

# ---- The hanger: up from the roof, bent over towards the cable, the grip with its wheels on the cable ----
K.box('hanger_base', m(-0.2, 0.2), m(CY - 0.12, CY + 0.12), m(1.95, 2.15), M['steel'], bevel=0.03)
pts = [(0.0, CY, 2.1), (0.0, CY + 0.15, 2.9), (0.0, CY + 0.55, 3.5), (0.0, CABLE - 0.2, 3.8), (0.0, CABLE, 3.85)]
for a, b in zip(pts, pts[1:]):
    K.cyl('hanger', m(*a), m(*b), 0.06 * S, M['steel'], seg=10)
K.box('grip', m(-0.5, 0.5), m(CABLE - 0.12, CABLE + 0.12), m(3.8, 4.05), M['metal'], bevel=0.03)
for x in (-0.38, 0.38):
    K.cyl('roller', m(x, CABLE - 0.14, 4.0), m(x, CABLE + 0.14, 4.0), 0.12 * S, M['soot'], seg=12)
K.box('grip_arm', m(-0.12, 0.12), m(CABLE - 0.16, CABLE + 0.16), m(3.75, 4.15), M['steel'], bevel=0.02)

K.save_blend('gondola')
K.render_sprite('gondola', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=110)
