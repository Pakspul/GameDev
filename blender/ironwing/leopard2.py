"""Ironwing's Tunnel tank (enemy type "tunneltank"), modelled on the Leopard 2A4 with a dozer blade
(docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/leopard2.blend and renders two sprites:
games/ironwing/sprites/ttank.png, the hull with its dozer blade (32 x 26 field units, driving along +X like the
code drawing), and ttankT.png, the turret with its gun (40 x 16), its turret ring in the middle.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/leopard2.py [preview.png]

What makes it a Leopard 2A4 from above, and not the Abrams of the Sahara: a turret like a long box, its front
flat and wide, square to the gun, the stowage baskets along its back and the smoke dischargers in two rows of
four on its rear sides; the commander's PERI periscope standing up on the right; the wide dozer blade across the
front of the hull, a tool for clearing the tunnels it waits in. Real size: hull 7.7 m, 3.7 m wide, gun 5.3 m;
here 3.3 units a metre, the same scale as the Abrams. NATO green with big black-green blobs, its blade's top
edge with yellow and black stripes, the army's red chevron on the turret's back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 32, 26          # the hull's sprite (sprites.js: ["ttank", 32, 26, ...])
TW, TH = 40, 16        # the turret's sprite, its ring in the middle
S = 3.3                # field units a metre
DX = -0.75             # the hull sits back a little in the sprite, so the blade fits
RING = (DX - 0.3, 0.0)  # the turret ring, metres from the sprite's middle (+X is the front): render.js TURRETS


def m(*v):
    return tuple(x * S for x in v)


def hx(x):
    return x + DX


def ring(pts, z):
    return [m(x + RING[0], y + RING[1], z) for x, y in pts]


sc = K.setup(W, H)
M = {
    'green': K.camo('leo_green', '#56613f', '#2f3626', scale=0.035, amount=0.56),
    'green_flat': K.mat('leo_green_flat', '#4f5a3a', 0.65),
    'green_dark': K.mat('leo_green_dark', '#3a4230', 0.7),
    'track': K.mat('leo_track', '#25241f', 0.8),
    'soot': K.mat('leo_soot', 'soot', 0.7),
    'metal': K.mat('leo_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('leo_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'yellow': K.mat('leo_yellow', '#e2b83a', 0.5),
    'black': K.mat('leo_black', '#1c1b18', 0.6),
    'red': K.mat('leo_red', 'red', 0.5),
    'canvas': K.mat('leo_canvas', '#6f6a4a', 0.9),
}

# ---- The hull: tracks showing at both ends, skirts, the deck, the engine deck with its big grilles ----
for s in (1, -1):
    K.box('track', m(hx(-3.95), hx(3.7)), sorted(m(1.2 * s, 1.82 * s)), m(0.0, 0.8), M['track'], bevel=0.25)
    for i, (x0, x1) in enumerate([(2.3, 3.75), (0.6, 2.25), (-1.1, 0.55), (-2.8, -1.15)]):
        K.box('skirt', m(hx(x0), hx(x1)), sorted(m(1.6 * s, 1.85 * s)), m(0.55, 1.32), M['green'], bevel=0.05)
K.box('deck', m(hx(-3.85), hx(2.4)), m(-1.62, 1.62), m(0.6, 1.4), M['green'], bevel=0.08)
K.prism('glacis', [m(hx(2.35), -1.62, 0.6), m(hx(3.8), -1.62, 0.6), m(hx(3.8), 1.62, 0.6), m(hx(2.35), 1.62, 0.6)],
        [m(hx(2.35), -1.62, 1.4), m(hx(3.05), -1.58, 1.15), m(hx(3.05), 1.58, 1.15), m(hx(2.35), 1.62, 1.4)], M['green'], bevel=0.06)
K.cyl('driver', m(hx(2.15), 0.55, 1.36), m(hx(2.15), 0.55, 1.48), 0.34 * S, M['green_dark'], seg=20)
for y in (0.3, 0.55, 0.8):
    K.box('periscope', m(hx(2.45), hx(2.56)), m(y - 0.07, y + 0.07), m(1.35, 1.52), M['glass'], bevel=0.02)
# The engine deck: the big square grilles, the exhaust grilles on both sides at the back.
for y0, y1 in ((0.1, 1.4), (-1.4, -0.1)):
    K.box('grille_frame', m(hx(-3.7), hx(-1.75)), m(y0, y1), m(1.35, 1.44), M['green_dark'], bevel=0.03)
    for k in range(9):
        x = -3.62 + k * 0.21
        K.box('grille', m(hx(x), hx(x + 0.11)), m(y0 + 0.07, y1 - 0.07), m(1.38, 1.46), M['soot'], bevel=0.01)
for s in (1, -1):
    K.box('exhaust', m(hx(-3.95), hx(-3.6)), sorted(m(0.95 * s, 1.55 * s)), m(1.0, 1.42), M['soot'], bevel=0.02)
    K.cyl('tow_cable', m(hx(-1.4), 1.48 * s, 1.44), m(hx(1.6), 1.48 * s, 1.44), 0.05 * S, M['metal'], seg=8)

# ---- The dozer blade across the front, on two arms, its top edge striped ----
bx = hx(3.85)
for s in (1, -1):
    K.box('blade_arm', m(hx(3.3), bx + 0.1), sorted(m(0.95 * s, 1.2 * s)), m(0.35, 0.65), M['green_dark'], bevel=0.04)
K.prism('blade', [m(bx, -1.98, 0.0), m(bx + 0.55, -1.98, 0.0), m(bx + 0.55, 1.98, 0.0), m(bx, 1.98, 0.0)],
        [m(bx + 0.05, -1.98, 1.05), m(bx + 0.3, -1.98, 1.05), m(bx + 0.3, 1.98, 1.05), m(bx + 0.05, 1.98, 1.05)], M['green_flat'], bevel=0.05)
for k in range(10):
    y0 = -1.98 + k * 0.396
    K.box('stripe', m(bx + 0.04, bx + 0.32), m(y0, y0 + 0.396), m(1.0, 1.1), M['yellow' if k % 2 else 'black'], bevel=0.0)
for s in (1, -1):
    K.cyl('marker', m(bx + 0.15, 1.9 * s, 1.0), m(bx + 0.15, 1.9 * s, 1.6), 0.05 * S, M['yellow'], seg=8)

# ---- The turret with its gun: a sprite of its own, turned around its ring ----
with K.part('turret', m(*RING)) as T:
    low = [(2.35, 1.0), (2.2, 1.6), (-2.25, 1.6), (-2.5, 1.35), (-2.5, -1.35), (-2.25, -1.6), (2.2, -1.6), (2.35, -1.0)]
    low = list(reversed(low))
    K.prism('turret', ring(low, 1.4), ring([(x - 0.12 if x > 2 else x, y * 0.95) for x, y in low], 2.32), M['green'], bevel=0.08)
    # Stowage baskets on the back and its rear sides, with kit in them.
    for s in (1, -1):
        K.box('basket', m(RING[0] - 2.1, RING[0] - 0.6), sorted(m(1.6 * s, 1.95 * s)), m(1.6, 2.05), M['metal'], bevel=0.02)
        K.ellipsoid('bag', m(RING[0] - 1.35, 1.78 * s, 2.0), m(0.6, 0.16, 0.2), M['canvas'])
    K.box('rear_basket', m(RING[0] - 3.05, RING[0] - 2.45), m(-1.45, 1.45), m(1.6, 2.1), M['metal'], bevel=0.02)
    K.ellipsoid('roll', m(RING[0] - 2.75, 0.0, 2.05), m(0.25, 1.2, 0.22), M['canvas'])
    # Smoke dischargers, four a side, pointing out and forwards.
    for s in (1, -1):
        for k in range(4):
            x = RING[0] - 0.35 - k * 0.24
            K.cyl('smoke', m(x, 1.6 * s, 2.05), m(x + 0.12, 1.88 * s, 2.25), 0.08 * S, M['metal'], seg=8)
    # The mantlet, flat and square in the flat front, and the 120 mm gun with its fume extractor.
    K.box('mantlet', m(RING[0] + 2.2, RING[0] + 2.62), m(-0.55, 0.55), m(1.55, 2.2), M['green_flat'], bevel=0.05)
    K.cyl('gun', m(RING[0] + 2.6, 0, 1.9), m(RING[0] + 7.85, 0, 1.9), 0.13 * S, M['green_flat'], seg=16, r2=0.11 * S)
    K.cyl('extractor', m(RING[0] + 4.3, 0, 1.9), m(RING[0] + 5.3, 0, 1.9), 0.19 * S, M['green_flat'], seg=18)
    K.cyl('muzzle', m(RING[0] + 7.72, 0, 1.9), m(RING[0] + 7.88, 0, 1.9), 0.135 * S, M['soot'], seg=14)
    # The gunner's sight on the front right, the commander's hatch and PERI periscope, the loader's hatch.
    K.box('emes', m(RING[0] + 1.4, RING[0] + 2.25), m(-1.05, -0.55), m(2.3, 2.55), M['green_flat'], bevel=0.04)
    K.box('emes_glass', m(RING[0] + 2.18, RING[0] + 2.28), m(-0.98, -0.62), m(2.34, 2.52), M['glass'], bevel=0.01)
    K.cyl('commander', m(RING[0] - 0.7, -0.85, 2.3), m(RING[0] - 0.7, -0.85, 2.45), 0.42 * S, M['green_dark'], seg=22)
    K.cyl('peri', m(RING[0] + 0.25, -0.55, 2.3), m(RING[0] + 0.25, -0.55, 2.85), 0.22 * S, M['green_flat'], seg=16)
    K.box('peri_head', m(RING[0] + 0.25, RING[0] + 0.5), m(-0.72, -0.38), m(2.65, 2.88), M['glass'], bevel=0.02)
    K.cyl('loader', m(RING[0] - 0.6, 0.8, 2.3), m(RING[0] - 0.6, 0.8, 2.42), 0.4 * S, M['green_dark'], seg=22)
    K.cyl('mg3', m(RING[0] - 0.4, 0.8, 2.58), m(RING[0] + 0.8, 0.8, 2.58), 0.045 * S, M['metal'], seg=8)
    K.cyl('wind', m(RING[0] - 1.9, -0.2, 2.3), m(RING[0] - 1.9, -0.2, 2.9), 0.03 * S, M['metal'], seg=6)
    # The army's chevron on the back of the roof.
    for a, b in (((-2.3, 0.0), (-2.05, 0.35)), ((-2.3, 0.0), (-2.05, -0.35))):
        (x0, y0), (x1, y1) = a, b
        nx, ny = -(y1 - y0), (x1 - x0)
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln * 0.06, ny / ln * 0.06
        pts = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
        if (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0]) < 0:
            pts.reverse()
        K.prism('chevron', ring(pts, 2.3), ring(pts, 2.35), M['red'], bevel=0)

K.save_blend('leopard2')
K.render_sprite('ttank', W, H, hide=T.names)
K.render_part('ttankT', TW, TH, T, K.meshes())
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=70)
