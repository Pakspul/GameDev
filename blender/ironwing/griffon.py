"""Ironwing's Hovercraft (enemy type "hover"), modelled on the Griffon 2000TD (docs/IRONWING.md, "Earth's
vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/griffon.blend and renders two sprites:
games/ironwing/sprites/hover.png, the craft (32 x 24 field units, sliding along +X like the code drawing), and
hoverT.png, the heavy machine gun on its ring on the cabin roof (20 x 10), its ring in the middle: the game
turns it to the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/griffon.py [preview.png]

What makes it a Griffon from above: a rounded box on a fat black skirt that sticks out all round; the cabin in
front with its windows wrapped round the bow; behind it the engine house and one big ducted propeller across
the back, with two rudders behind the duct. Real size 12.7 m long, 6.1 m wide on its cushion; here 2.35 units a
metre. Arctic grey-blue on a light grey hull (white would vanish on the ice), the army's red as a band round the cabin.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 32, 24          # the craft's sprite (sprites.js: ["hover", 32, 24, ...])
TW, TH = 20, 10        # the gun's sprite, its ring in the middle
S = 2.35               # field units a metre
GUN = (1.0, 0.0)       # the gun's ring, metres from the middle (+X is the front): render.js TURRETS (2.35 units)


def m(*v):
    return tuple(x * S for x in v)


def rounded(hx, hy, r, n=6):
    """A rectangle of half sizes hx, hy with round corners of radius r, counter-clockwise from above."""
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


sc = K.setup(W, H)
M = {
    'white': K.mat('gr_white', '#c9d2db', 0.5),
    'arctic': K.mat('gr_arctic', '#8796a8', 0.5),
    'grey': K.mat('gr_grey', '#a3acb5', 0.55),
    'grey_dark': K.mat('gr_grey_dark', '#6c757e', 0.6),
    'skirt': K.mat('gr_skirt', '#232528', 0.85),
    'soot': K.mat('gr_soot', 'soot', 0.7),
    'metal': K.mat('gr_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('gr_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'red': K.mat('gr_red', 'red', 0.5),
    'yellow': K.mat('gr_yellow', '#e2b83a', 0.5),
}

# ---- The skirt: a fat black ring round everything, the buoyancy tanks above it ----
sk = rounded(6.35, 3.05, 1.6)
K.prism('skirt', [m(x, y, 0.0) for x, y in sk], [m(x * 0.97, y * 0.93, 0.95) for x, y in sk], M['skirt'], bevel=0.2)
hl = rounded(5.9, 2.6, 1.2)
K.prism('hull', [m(x, y, 0.7) for x, y in hl], [m(x * 0.99, y * 0.98, 1.15) for x, y in hl], M['grey'], bevel=0.05)
# The side decks, with a grab rail and tie-down points.
for s in (1, -1):
    K.box('rail', m(-3.8, 2.6), sorted(m(2.4 * s, 2.47 * s)), m(1.15, 1.45), M['metal'], bevel=0)
    for x in (-3.0, 0.0, 2.4):
        K.cyl('cleat', m(x, 2.25 * s, 1.15), m(x, 2.25 * s, 1.22), 0.1 * S, M['metal'], seg=8)

# ---- The cabin in front: windows wrapped round its bow, a red band, a roof hatch and the gun's ring ----
cab = rounded(2.4, 1.85, 0.9)
cab = [(x + 2.6, y) for x, y in cab]
K.prism('cabin', [m(x, y, 1.1) for x, y in cab], [m(2.6 + (x - 2.6) * (0.78 if x > 2.6 else 0.97), y * 0.88, 2.65) for x, y in cab], M['arctic'], bevel=0.12)
K.prism('band', [m(x, y * 1.01, 1.55) for x, y in cab], [m(x, y * 1.01, 1.78) for x, y in cab], M['red'], bevel=0.02)
for a in range(-60, 61, 20):
    r = math.radians(a)
    cx, cy = 2.6 + 2.05 * math.cos(r), 1.5 * math.sin(r)
    K.box('window', m(cx - 0.2, cx + 0.2), m(cy - 0.24, cy + 0.24), m(2.0, 2.45), M['glass'], bevel=0.02)
for s in (1, -1):
    for x in (0.9, 2.0, 3.1):
        K.box('side_window', m(x - 0.35, x + 0.35), sorted(m(1.7 * s, 1.8 * s)), m(1.95, 2.3), M['glass'], bevel=0.01)
K.box('roof_hatch', m(-0.1, 0.6), m(-0.95, -0.35), m(2.6, 2.72), M['grey_dark'], bevel=0.03)
K.cyl('gun_ring', m(*GUN, 2.6), m(*GUN, 2.78), 0.6 * S, M['grey_dark'], seg=20)
K.box('light', m(4.3, 4.5), m(-0.2, 0.2), m(2.5, 2.7), M['yellow'], bevel=0.02)

# ---- The engine house and the big ducted propeller across the back, the rudders behind it ----
eng = [(x - 1.6, y) for x, y in rounded(1.15, 1.2, 0.5)]
K.prism('engine', [m(x, y, 1.1) for x, y in eng], [m(x * 0.95 - 0.08, y * 0.85, 2.15) for x, y in eng], M['grey'], bevel=0.06)
for k in range(4):
    x = -2.3 + k * 0.4
    K.box('intake', m(x, x + 0.2), m(-0.8, 0.8), m(2.12, 2.18), M['soot'], bevel=0.01)
# The duct: a fat ring standing across the craft, seen from above as a thick bar with the fan blurred inside.
K.box('duct', m(-4.6, -3.65), m(-2.05, 2.05), m(1.1, 4.6), M['arctic'], bevel=0.2)
K.box('duct_in', m(-4.45, -3.8), m(-1.75, 1.75), m(1.6, 4.62), M['soot'], bevel=0.05)
K.box('fan', m(-4.2, -4.05), m(-1.7, 1.7), m(1.7, 4.5), M['grey_dark'], bevel=0.02)
K.cyl('hub', m(-4.1, 0, 2.9), m(-3.75, 0, 2.9), 0.3 * S, M['metal'], seg=14)
for y in (-0.9, 0.9):
    K.box('rudder', m(-5.6, -4.75), m(y - 0.06, y + 0.06), m(1.2, 4.2), M['grey'], bevel=0.02)
K.box('ramp', m(-6.0, -5.2), m(-1.4, 1.4), m(0.95, 1.2), M['grey_dark'], bevel=0.04)

# ---- The gun on its ring: a heavy machine gun behind a small shield; its own sprite ----
with K.part('gun', m(*GUN)) as G:
    gx, gy = GUN
    K.cyl('mount', m(gx, gy, 2.78), m(gx, gy, 3.1), 0.12 * S, M['metal'], seg=10)
    K.box('shield', m(gx + 0.25, gx + 0.35), m(gy - 0.42, gy + 0.42), m(2.95, 3.5), M['grey'], bevel=0.02)
    K.box('receiver', m(gx - 0.45, gx + 0.3), m(gy - 0.12, gy + 0.12), m(3.1, 3.32), M['metal'], bevel=0.02)
    K.cyl('barrel', m(gx + 0.3, gy, 3.22), m(gx + 1.9, gy, 3.22), 0.05 * S, M['metal'], seg=8)
    K.cyl('muzzle', m(gx + 1.8, gy, 3.22), m(gx + 1.98, gy, 3.22), 0.08 * S, M['soot'], seg=8)
    K.box('ammo', m(gx - 0.2, gx + 0.1), m(gy + 0.12, gy + 0.38), m(3.05, 3.3), M['grey_dark'], bevel=0.02)
    K.box('grips', m(gx - 0.7, gx - 0.45), m(gy - 0.15, gy + 0.15), m(3.15, 3.25), M['soot'], bevel=0.01)

K.save_blend('griffon')
K.render_sprite('hover', W, H, hide=G.names)
K.render_part('hoverT', TW, TH, G, K.meshes())
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=70)
