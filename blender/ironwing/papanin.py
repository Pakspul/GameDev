"""Ironwing's Icebreaker (enemy type "icebreaker"), modelled on the Project 23550 armed icebreaker (the Ivan
Papanin class; docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/papanin.blend and renders two sprites:
games/ironwing/sprites/icebreaker.png, the ship (72 x 26 field units, sailing along +X like the code drawing),
and icebreakerT.png, a 76 mm gun mount (30 x 10), its ring in the middle: the game draws two of them, turned to
the ship, on the foredeck and behind the funnel.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/papanin.py [preview.png]

What makes it a 23550 from above: an icebreaker's hull, broad with a rounded spoon bow and a square stern; a
tall white superstructure forward of the middle with the bridge across its front and a mast with its radome;
the funnel behind it, cranes, the hangar, and a helicopter deck over the whole stern; a stealthy, faceted gun
mount on the foredeck. Real size 114 m long, 20 m wide; here 0.62 units a metre (71 units long). Its guns are
drawn twice their real size, so they read in the game (a 76 mm gun to scale would be 3 units long).
Icebreaker red hull, a dark grey deck, white superstructure, the army's red chevron on the helicopter deck.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 72, 26          # the ship's sprite (sprites.js: ["icebreaker", 72, 26, ...])
TW, TH = 30, 10        # a gun mount's sprite, its ring in the middle
S = 0.62               # field units a metre
GS = 2.0               # the guns are drawn this many times their real size
GUNS = (36.0, -14.0)   # the gun mounts, metres ahead of the middle: render.js TURRETS (22.3 and -8.7 units)


def m(*v):
    return tuple(x * S for x in v)


def sym(half):
    return [(x, -y) for x, y in half] + [(x, y) for x, y in reversed(half)]


sc = K.setup(W, H)
M = {
    'red': K.mat('ib_red', '#a8372a', 0.55),
    'red_dark': K.mat('ib_red_dark', '#7c2a20', 0.6),
    'deck': K.mat('ib_deck', '#4e5650', 0.75),
    'white': K.mat('ib_white', '#dfe3e6', 0.5),
    'grey': K.mat('ib_grey', '#a7afb6', 0.55),
    'grey_dark': K.mat('ib_grey_dark', '#6a727a', 0.6),
    'soot': K.mat('ib_soot', 'soot', 0.7),
    'metal': K.mat('ib_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('ib_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'yellow': K.mat('ib_yellow', '#e2b83a', 0.5),
    'chevron': K.mat('ib_chevron', '#d23a2a', 0.5),
    'orange': K.mat('ib_orange', '#e8742a', 0.5),
}

# ---- The hull: a rounded spoon bow, a square stern; the deck inside the bulwark ----
hull = sym([(57.0, 0.0), (55.5, 4.5), (51.5, 8.0), (44.0, 9.8), (30.0, 10.1), (-48.0, 10.1), (-55.0, 9.4), (-57.0, 7.8)])
K.prism('hull', [m(x * 0.99, y * 0.9, 0.0) for x, y in hull], [m(x, y, 6.0) for x, y in hull], M['red'], bevel=0.1)
deck = sym([(55.4, 0.0), (54.0, 4.0), (50.4, 7.2), (43.5, 9.0), (30.0, 9.3), (-48.0, 9.3), (-54.4, 8.7), (-56.2, 7.2)])
K.prism('deck', [m(x * 0.985, y * 0.86, 5.6) for x, y in deck], [m(x * 0.985, y * 0.86, 6.1) for x, y in deck], M['deck'], bevel=0.02)
# The forecastle: anchors, capstans, bollards, the breakwater in front of the gun.
for s in (1, -1):
    K.cyl('capstan', m(49.0, 2.2 * s, 6.1), m(49.0, 2.2 * s, 6.6), 0.9 * S, M['grey_dark'], seg=14)
    K.box('anchor', m(50.5, 52.5), sorted(m(5.0 * s, 6.4 * s)), m(6.0, 6.4), M['soot'], bevel=0.05)
    for x in (46.0, 40.0):
        K.cyl('bollard', m(x, 7.5 * s, 6.1), m(x, 7.5 * s, 6.8), 0.45 * S, M['grey_dark'], seg=10)
K.prism('breakwater', [m(43.5, -7.0, 6.0), m(45.5, 0.0, 6.0), m(43.5, 7.0, 6.0), m(42.7, 7.0, 6.0), m(44.7, 0.0, 6.0), m(42.7, -7.0, 6.0)],
        [m(43.5, -7.0, 7.4), m(45.5, 0.0, 7.4), m(43.5, 7.0, 7.4), m(42.7, 7.0, 7.4), m(44.7, 0.0, 7.4), m(42.7, -7.0, 7.4)], M['grey'], bevel=0.05)
K.cyl('gun_ring', m(GUNS[0], 0, 6.0), m(GUNS[0], 0, 6.5), 2.6 * GS * S, M['grey_dark'], seg=24)

# ---- The superstructure: tiers of white, the bridge across the front with its wings, the mast and radome ----
K.prism('house1', [m(x, y, 6.0) for x, y in sym([(30.0, 7.6), (6.0, 8.4)])], [m(x, y, 12.0) for x, y in sym([(29.5, 7.4), (6.3, 8.2)])], M['white'], bevel=0.12)
K.prism('house2', [m(x, y, 12.0) for x, y in sym([(29.0, 6.6), (11.0, 7.0)])], [m(x, y, 16.0) for x, y in sym([(28.5, 6.4), (11.3, 6.8)])], M['white'], bevel=0.12)
K.prism('bridge', [m(x, y, 16.0) for x, y in sym([(29.5, 5.6), (21.0, 6.0)])], [m(x, y, 19.5) for x, y in sym([(28.8, 5.4), (21.3, 5.8)])], M['white'], bevel=0.12)
K.box('wings', m(25.5, 28.5), m(-9.6, 9.6), m(16.5, 18.0), M['white'], bevel=0.08)
K.box('bridge_glass', m(28.7, 29.7), m(-5.0, 5.0), m(17.0, 19.0), M['glass'], bevel=0.04)
for s in (1, -1):
    K.box('wing_glass', m(25.5, 28.5), sorted(m(9.4 * s, 9.8 * s)), m(16.8, 17.8), M['glass'], bevel=0.02)
K.box('roof', m(21.8, 28.3), m(-5.0, 5.0), m(19.4, 19.8), M['grey'], bevel=0.05)
K.cyl('mast', m(23.5, 0, 19.8), m(23.5, 0, 30.0), 0.5 * S, M['white'], seg=12)
K.box('yard', m(23.0, 24.0), m(-4.0, 4.0), m(26.0, 26.6), M['white'], bevel=0.05)
K.ellipsoid('radome', m(23.5, 0, 31.0), m(1.8, 1.8, 1.6), M['white'])
K.box('radar', m(21.0, 22.0), m(-3.0, 3.0), m(21.5, 22.0), M['grey_dark'], bevel=0.03)
# Life rafts along the sides of the house.
for s in (1, -1):
    for x in (9.0, 13.0, 17.0):
        K.cyl('raft', m(x - 1.1, 8.6 * s, 13.0), m(x + 1.1, 8.6 * s, 13.0), 0.7 * S, M['white'], seg=12)
    K.box('boat', m(8.0, 16.0), sorted(m(8.4 * s, 10.2 * s)), m(12.5, 14.5), M['orange'], bevel=0.1)

# ---- The funnel, cranes and the gun behind it ----
K.prism('funnel', [m(x, y, 12.0) for x, y in sym([(6.0, 3.0), (-2.0, 3.6)])], [m(x, y, 21.0) for x, y in sym([(5.2, 2.6), (-1.6, 3.2)])], M['white'], bevel=0.1)
K.box('funnel_top', m(-1.2, 4.8), m(-2.6, 2.6), m(20.9, 21.2), M['soot'], bevel=0.05)
K.box('funnel_band', m(-1.65, 5.25), m(-3.25, 3.25), m(19.0, 19.8), M['red_dark'], bevel=0.02)
for s in (1, -1):
    K.cyl('crane_post', m(-5.0, 7.0 * s, 6.0), m(-5.0, 7.0 * s, 13.0), 0.8 * S, M['yellow'], seg=12)
    K.box('crane_jib', m(-14.0, -4.4), sorted(m(6.7 * s, 7.3 * s)), m(12.0, 13.0), M['yellow'], bevel=0.05)
K.box('gun_deck', m(-18.0, -8.5), m(-6.0, 6.0), m(6.0, 8.5), M['white'], bevel=0.1)
K.cyl('gun_ring', m(GUNS[1], 0, 8.5), m(GUNS[1], 0, 9.0), 2.6 * GS * S, M['grey_dark'], seg=24)

# ---- The hangar and the helicopter deck over the stern ----
K.box('hangar', m(-31.0, -18.5), m(-7.0, 7.0), m(6.0, 13.0), M['white'], bevel=0.12)
K.box('hangar_door', m(-31.3, -30.9), m(-5.5, 5.5), m(6.5, 12.0), M['grey'], bevel=0.02)
K.prism('helideck', [m(x, y, 7.6) for x, y in sym([(-31.0, 8.2), (-54.6, 8.2)])], [m(x, y, 8.0) for x, y in sym([(-31.0, 8.2), (-54.6, 8.2)])], M['grey_dark'], bevel=0.04)
ring = [(math.cos(i / 32 * math.tau), math.sin(i / 32 * math.tau)) for i in range(32)]
cx = -43.5
K.prism('touchdown', [m(cx + x * 6.6, y * 6.6, 8.0) for x, y in ring], [m(cx + x * 6.6, y * 6.6, 8.06) for x, y in ring], M['yellow'], bevel=0)
K.prism('touchdown_in', [m(cx + x * 5.8, y * 5.8, 8.04) for x, y in ring], [m(cx + x * 5.8, y * 5.8, 8.1) for x, y in ring], M['grey_dark'], bevel=0)
for sgn in (1, -1):  # the army's chevron in the touchdown circle, its point to the stern
    x0, y0, x1, y1 = cx - 2.4, 0.0, cx + 1.8, 3.6 * sgn
    nx, ny = -(y1 - y0), (x1 - x0)
    ln = math.hypot(nx, ny)
    nx, ny = nx / ln * 0.8, ny / ln * 0.8
    pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
    K.prism('chevron', [m(px, py, 8.08) for px, py in pts], [m(px, py, 8.14) for px, py in pts], M['chevron'], bevel=0)
K.box('edge', m(-54.8, -31.0), m(-8.4, 8.4), m(7.4, 7.6), M['soot'], bevel=0.02)

# ---- A gun mount: the faceted gunhouse of an AK-176M and its 76 mm barrel; its own sprite (drawn twice) ----
with K.part('gun', m(GUNS[0], 0)) as G:
    g = GUNS[0]
    gh = sym([(1.9, 0.7), (0.9, 1.5), (-2.0, 1.5), (-2.3, 1.1)])
    K.prism('gunhouse', [m(g + x * GS, y * GS, 6.5) for x, y in gh], [m(g + x * GS * 0.85, y * GS * 0.7, 6.5 + 2.2 * GS) for x, y in gh], M['grey'], bevel=0.08)
    K.cyl('barrel', m(g + 1.6 * GS, 0, 6.5 + 1.0 * GS), m(g + 6.3 * GS, 0, 6.5 + 1.0 * GS), 0.12 * GS * S, M['grey'], seg=10)
    K.cyl('muzzle', m(g + 6.0 * GS, 0, 6.5 + 1.0 * GS), m(g + 6.4 * GS, 0, 6.5 + 1.0 * GS), 0.17 * GS * S, M['soot'], seg=10)
    K.box('vent', m(g - 1.7 * GS, g - 0.9 * GS), m(-0.5 * GS, 0.5 * GS), m(6.5 + 2.1 * GS, 6.5 + 2.3 * GS), M['grey_dark'], bevel=0.02)

K.save_blend('papanin')
K.render_sprite('icebreaker', W, H, hide=G.names)
K.render_part('icebreakerT', TW, TH, G, K.meshes())
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=150)
