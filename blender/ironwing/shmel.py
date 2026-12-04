"""Ironwing's Gunboat (enemy type "gunboat"), modelled on the Project 1204 Shmel river gunboat
(docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/shmel.blend and renders two sprites:
games/ironwing/sprites/gunboat.png, the boat (46 x 14 field units, sailing along +X like the code drawing), and
gunboatT.png, its tank turret with the 76 mm gun (28 x 10), the turret ring in the middle: the game turns it to
the ship.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/shmel.py [preview.png]

What makes it a Shmel from above: a long, slim hull with a sharp bow and a square stern; on the foredeck the
turret of a PT-76 tank, gun and all (that's what makes it a gunboat); the wheelhouse with its mast behind it, a
rocket launcher amidships, and a twin 25 mm mount on the afterdeck. Real size 27.7 m long, 4.3 m wide; here
1.6 units a metre (44 units long, longer than the code drawing: a gunboat that size is long and slim). Navy grey,
a darker deck, the army's red chevron on the afterdeck.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 46, 14          # the boat's sprite (sprites.js: ["gunboat", 46, 14, ...])
TW, TH = 28, 10        # the turret's sprite, its ring in the middle (as wide as its code drawing)
S = 1.6                # field units a metre
GUN = 8.5              # the turret ring, metres ahead of the middle: render.js TURRETS (13.6 units)


def m(*v):
    return tuple(x * S for x in v)


def sym(half):
    return [(x, -y) for x, y in half] + [(x, y) for x, y in reversed(half)]


sc = K.setup(W, H)
M = {
    'grey': K.mat('sh_grey', '#8f989f', 0.55),
    'grey_light': K.mat('sh_grey_light', '#aab2b8', 0.5),
    'deck': K.mat('sh_deck', '#5e666c', 0.7),
    'green': K.mat('sh_green', '#6a7458', 0.6),
    'soot': K.mat('sh_soot', 'soot', 0.7),
    'metal': K.mat('sh_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('sh_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'red': K.mat('sh_red', 'red', 0.5),
    'white': K.mat('sh_white', 'white', 0.45),
    'black': K.mat('sh_black', '#1c1b18', 0.6),
}

# ---- The hull: a sharp bow, a square stern; the deck inside a low bulwark ----
hull = sym([(13.85, 0.0), (12.0, 1.05), (8.5, 1.95), (3.0, 2.15), (-11.0, 2.15), (-13.85, 1.9)])
deck = sym([(13.1, 0.0), (11.6, 0.82), (8.3, 1.68), (3.0, 1.88), (-11.0, 1.88), (-13.55, 1.66)])
K.prism('hull', [m(x, y * 0.85, 0.0) for x, y in hull], [m(x, y, 1.3) for x, y in hull], M['grey'], bevel=0.08)
K.prism('deck', [m(x, y, 1.0) for x, y in deck], [m(x, y, 1.34) for x, y in deck], M['deck'], bevel=0.02)
# The forecastle a step higher, round the turret.
fore = sym([(12.6, 0.0), (11.3, 0.68), (8.6, 1.45), (6.0, 1.6), (5.6, 1.55)])
K.prism('forecastle', [m(x, y, 1.2) for x, y in fore], [m(x, y, 1.75) for x, y in fore], M['grey'], bevel=0.05)
K.cyl('ring', m(GUN, 0, 1.7), m(GUN, 0, 1.85), 1.15 * S, M['deck'], seg=24)
K.cyl('anchor', m(12.2, 0.35, 1.75), m(12.2, 0.35, 1.82), 0.18 * S, M['black'], seg=10)
# The wheelhouse with its windows and the mast with the radar.
wh = sym([(5.4, 0.9), (4.9, 1.35), (1.2, 1.4), (1.0, 1.2)])
K.prism('wheelhouse', [m(x, y, 1.3) for x, y in wh], [m(x - 0.15, y * 0.88, 3.2) for x, y in wh], M['grey_light'], bevel=0.06)
K.box('roof', m(1.5, 4.6), m(-1.05, 1.05), m(3.15, 3.3), M['grey'], bevel=0.04)
for y in (-0.75, -0.25, 0.25, 0.75):
    K.box('window', m(5.08, 5.22), m(y - 0.18, y + 0.18), m(2.55, 2.95), M['glass'], bevel=0.01)
K.cyl('mast', m(2.4, 0, 3.3), m(2.4, 0, 5.8), 0.1 * S, M['metal'], seg=8)
K.box('yard', m(2.3, 2.5), m(-0.9, 0.9), m(5.2, 5.3), M['metal'], bevel=0.01)
K.box('radar', m(2.0, 2.8), m(-0.12, 0.12), m(5.8, 5.95), M['white'], bevel=0.02)
K.box('cupola', m(3.3, 4.1), m(-0.4, 0.4), m(3.3, 3.55), M['grey'], bevel=0.04)
# Amidships: the engine room's skylight and vents, the rocket launcher on its turntable.
K.box('skylight', m(-2.8, 0.6), m(-0.8, 0.8), m(1.3, 1.75), M['grey_light'], bevel=0.05)
for x in (-2.3, -1.2, 0.1):
    K.box('vent', m(x - 0.25, x + 0.25), m(-0.6, 0.6), m(1.75, 1.82), M['soot'], bevel=0.01)
K.cyl('mrl_base', m(-5.0, 0, 1.3), m(-5.0, 0, 1.75), 1.0 * S, M['grey'], seg=20)
K.box('mrl', m(-6.0, -3.6), m(-0.75, 0.75), m(1.9, 2.5), M['green'], bevel=0.04)
for k in range(5):
    for j in range(3):
        y = -0.56 + k * 0.28
        K.cyl('tube', m(-3.62, y, 2.0 + j * 0.2), m(-3.55, y, 2.0 + j * 0.2), 0.1 * S, M['soot'], seg=8)
# The afterdeck: a twin 25 mm mount, ammunition boxes, the army's chevron.
K.cyl('aft_ring', m(-9.6, 0, 1.3), m(-9.6, 0, 1.6), 0.85 * S, M['grey'], seg=20)
K.box('aft_shield', m(-9.9, -9.0), m(-0.7, 0.7), m(1.6, 2.2), M['grey_light'], bevel=0.04)
for y in (-0.22, 0.22):
    K.cyl('aft_gun', m(-9.2, y, 2.0), m(-7.4, y, 2.0), 0.05 * S, M['metal'], seg=8)
for y in (-1.35, 1.35):
    K.box('ammo', m(-8.2, -7.2), m(y - 0.3, y + 0.3), m(1.3, 1.7), M['green'], bevel=0.03)
for sgn in (1, -1):
    x0, y0, x1, y1 = -12.6, 0.0, -11.8, 0.75 * sgn
    nx, ny = -(y1 - y0), (x1 - x0)
    ln = math.hypot(nx, ny)
    nx, ny = nx / ln * 0.14, ny / ln * 0.14
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    K.prism('chevron', [m(px, py, 1.34) for px, py in pts], [m(px, py, 1.38) for px, py in pts], M['red'], bevel=0)

# ---- The turret of a PT-76 tank: round and low, the 76 mm gun with its muzzle brake ----
with K.part('turret', m(GUN, 0)) as T:
    rr = [(math.cos(a) * r, math.sin(a) * r) for a, r in ((i / 16 * math.tau, 1.12) for i in range(16))]
    K.prism('turret', [m(GUN + x, y, 1.85) for x, y in rr], [m(GUN + x * 0.72, y * 0.72, 2.6) for x, y in rr], M['green'], bevel=0.06)
    K.box('mantlet', m(GUN + 0.75, GUN + 1.15), m(-0.3, 0.3), m(2.0, 2.45), M['green'], bevel=0.04)
    K.cyl('gun', m(GUN + 1.1, 0, 2.22), m(GUN + 4.1, 0, 2.22), 0.065 * S, M['green'], seg=10)
    K.cyl('brake', m(GUN + 3.9, 0, 2.22), m(GUN + 4.3, 0, 2.22), 0.11 * S, M['soot'], seg=10)
    K.cyl('hatch', m(GUN - 0.25, 0.35, 2.58), m(GUN - 0.25, 0.35, 2.66), 0.36 * S, M['deck'], seg=16)
    K.box('vision', m(GUN + 0.15, GUN + 0.35), m(-0.5, -0.25), m(2.5, 2.68), M['glass'], bevel=0.01)

K.save_blend('shmel')
K.render_sprite('gunboat', W, H, hide=T.names)
K.render_part('gunboatT', TW, TH, T, K.meshes())
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=90)
