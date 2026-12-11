"""Ironwing's SAM truck (enemy type "samtruck"), modelled on the 9K33 Osa (docs/IRONWING.md, "Earth's vehicles").

Builds the model with the style sheet in kit.py, saves blender/ironwing/osa.blend and renders three sprites:
games/ironwing/sprites/samtruck.png, the 6x6 body (30 x 22 field units, driving along +X like the code drawing),
and the launcher turret with its radars, its ring in the middle, turned to the ship by the game: samtruckR.png
(30 x 14, four missiles) and samtruckRE.png (the same just after a launch: one missile gone).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/osa.py [preview.png]

What makes it an Osa from above: a long boat-shaped body on six big wheels (it swims), the cab's windows in its
sloping nose; behind the middle a turret that carries everything: a missile on a rail each side, two by two,
pointing where the turret looks, the round tracking radar in the middle of its front, and the wide search radar
on its back. Real size 9.1 m long, 2.8 m wide, the 9M33 missile 3.2 m; here 3.2 units a metre. Sand with
brown blobs; white missiles with red noses, like every missile of the army.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 30, 22          # the body's sprite (sprites.js: ["samtruck", 30, 22, ...])
TW, TH = 30, 14        # the turret's sprite, its ring in the middle
S = 3.2                # field units a metre
RING = (-0.6, 0.0)     # the turret ring, metres from the body's middle (+X is the front): render.js TURRETS


def m(*v):
    return tuple(x * S for x in v)


def ring(pts, z):
    return [m(x + RING[0], y + RING[1], z) for x, y in pts]


def sym(half):
    """A symmetric outline from its left half (y > 0), front to back: counter-clockwise from above."""
    return [(x, -y) for x, y in half] + [(x, y) for x, y in reversed(half)]


sc = K.setup(W, H)
M = {
    'sand': K.camo('osa_sand', '#bda87a', '#8c7149', scale=0.04, amount=0.6),
    'sand_flat': K.mat('osa_sand_flat', '#b19c70', 0.65),
    'sand_dark': K.mat('osa_sand_dark', '#87744e', 0.7),
    'tyre': K.mat('osa_tyre', '#262420', 0.85),
    'hub': K.mat('osa_hub', '#6c6248', 0.6),
    'soot': K.mat('osa_soot', 'soot', 0.7),
    'metal': K.mat('osa_metal', 'gunmetal', 0.4, metal=0.7),
    'glass': K.mat('osa_glass', '#2b4f63', 0.05, metal=0.3, coat=1.0),
    'white': K.mat('osa_white', 'white', 0.4),
    'red': K.mat('osa_red', 'red', 0.45),
    'dish': K.mat('osa_dish', '#d9d3c0', 0.45),
}

# ---- The body: six wheels, the boat-shaped hull over them, the cab windows in the nose ----
for x in (3.05, 0.1, -2.75):
    for s in (1, -1):
        K.wheel('tyre', m(x, 1.05 * s, 0.62), 0.66 * S, 0.5 * S, M['tyre'])
        K.cyl('hub', m(x, 1.3 * s, 0.62), m(x, 1.33 * s, 0.62), 0.3 * S, M['hub'], seg=14)
half = [(4.6, 0.55), (4.2, 1.0), (3.75, 1.12), (-4.4, 1.12), (-4.55, 0.9)]
top = [(4.0, 0.5), (3.6, 0.9), (3.2, 1.02), (-4.3, 1.02), (-4.45, 0.82)]
K.prism('hull', [(*m(x, y), 0.55 * S) for x, y in sym(half)], [(*m(x, y), 1.75 * S) for x, y in sym(top)], M['sand'], bevel=0.12)
# Fenders over the wheels, a little wider than the hull.
for x in (3.05, 0.1, -2.75):
    for s in (1, -1):
        K.box('fender', m(x - 0.75, x + 0.75), sorted(m(1.0 * s, 1.36 * s)), m(1.2, 1.35), M['sand_dark'], bevel=0.05)
# The cab's windows in the sloping nose, the hatches above them.
for y in (-0.6, -0.2, 0.2, 0.6):
    K.box('window', m(3.55, 3.78), m(y - 0.15, y + 0.15), m(1.45, 1.66), M['glass'], bevel=0.02)
for y in (-0.45, 0.45):
    K.box('hatch', m(2.6, 3.3), m(y - 0.32, y + 0.32), m(1.72, 1.8), M['sand_dark'], bevel=0.04)
# Engine grilles at the back, the waterjet's cover, stowage on the deck.
for k in range(6):
    x = -4.05 + k * 0.26
    K.box('grille', m(x, x + 0.14), m(-0.75, 0.75), m(1.72, 1.8), M['soot'], bevel=0.01)
K.box('box', m(1.6, 2.3), m(0.5, 0.95), m(1.72, 2.0), M['sand_dark'], bevel=0.04)
K.box('box', m(1.6, 2.1), m(-0.95, -0.55), m(1.72, 1.95), M['sand_dark'], bevel=0.04)
K.box('turret_ring', m(RING[0] - 1.25, RING[0] + 1.25), m(-1.0, 1.0), m(1.72, 1.82), M['sand_flat'], bevel=0.05)

# ---- The turret: missiles, the tracking radar, the search radar; rendered on its own ----
missiles = []
with K.part('turret', m(*RING)) as T:
    body = sym([(1.05, 0.5), (0.7, 0.85), (-1.1, 0.85), (-1.3, 0.6)])
    K.prism('turret', ring(body, 1.8), ring([(x * 0.94, y * 0.92) for x, y in body], 2.75), M['sand'], bevel=0.08)
    # The tracking radar: a round dish facing forward in the middle of the front, two small ones beside it.
    K.cyl('track_dish', m(RING[0] + 1.0, 0, 2.6), m(RING[0] + 1.25, 0, 2.6), 0.55 * S, M['dish'], seg=24, r2=0.35 * S)
    for s in (1, -1):
        K.cyl('link', m(RING[0] + 0.95, 0.62 * s, 2.85), m(RING[0] + 1.12, 0.62 * s, 2.85), 0.18 * S, M['dish'], seg=16)
    # The search radar on the back: a wide, shallow dish on its mast.
    K.cyl('mast', m(RING[0] - 0.8, 0, 2.7), m(RING[0] - 0.8, 0, 3.2), 0.12 * S, M['metal'], seg=10)
    K.box('search', m(RING[0] - 1.05, RING[0] - 0.6), m(-1.25, 1.25), m(3.1, 3.3), M['dish'], bevel=0.05)
    K.box('search_feed', m(RING[0] - 0.6, RING[0] - 0.3), m(-0.12, 0.12), m(3.15, 3.25), M['metal'], bevel=0.02)
    # Two missiles on rails each side, pointing forward: white bodies, red noses, dark fins.
    for s in (1, -1):
        K.box('arm', m(RING[0] - 0.6, RING[0] + 0.4), sorted(m(0.85 * s, 1.55 * s)), m(2.1, 2.25), M['sand_flat'], bevel=0.03)
        for k, y in enumerate((1.05, 1.42)):
            yy = y * s
            with K.part('missile') as mi:
                K.cyl('missile', m(RING[0] - 1.0, yy, 2.4), m(RING[0] + 1.9, yy, 2.4), 0.105 * S, M['white'], seg=12)
                K.cyl('nose', m(RING[0] + 1.9, yy, 2.4), m(RING[0] + 2.2, yy, 2.4), 0.105 * S, M['red'], seg=12, r2=0.01)
                K.box('canard', m(RING[0] + 1.45, RING[0] + 1.6), m(yy - 0.2, yy + 0.2), m(2.38, 2.42), M['metal'], bevel=0)
                K.box('fin', m(RING[0] - 0.95, RING[0] - 0.65), m(yy - 0.26, yy + 0.26), m(2.38, 2.42), M['metal'], bevel=0)
            missiles.append(mi)

K.save_blend('osa')
everything = K.meshes()
K.render_sprite('samtruck', W, H, hide=T.names)
K.render_part('samtruckR', TW, TH, T, everything)
# Just after a launch: the outer missile on the right is gone.
gone = missiles[3]
for o in gone.objs:
    o.hide_render = True
K.render_part('samtruckRE', TW, TH, T, everything)
for o in gone.objs:
    o.hide_render = False
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=70)
