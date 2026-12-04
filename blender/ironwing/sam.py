"""Ironwing's SAM sites (enemy types "sam" and "sam2"): fixed launchers for the army's 9M33 missile (docs/IRONWING.md,
"Earth's buildings"). The missile is the one the 9K33 Osa carries (osa.py, 9m33.py); the site is laid out the way
fixed SAM positions are: the launcher on a concrete pad, dug in behind sandbags or concrete walls.

Builds both with the style sheet in kit.py, saves blender/ironwing/sam.blend and sam2.blend and renders:
  sam.png      30 x 30  the single site: a round concrete pad in a ring of sandbags, the launcher's pedestal
  sam2.png     32 x 32  the double site: a square pad behind concrete walls on three sides, yellow corners
  samrack.png  26 x 10  the single launcher with its missile, along +X; samrackE.png the same, empty
  samrack2.png 26 x 16  the double launcher with two missiles; samrack2E.png the same, empty
The game turns a launcher to the ship around the pad's middle, which is 3 units behind the middle of its
sprite (render.js drawSam). A launcher's missiles are drawn half again their real size, as the Osa's are.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/sam.py [preview.png]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

BACK = 3               # the pad's middle is this many units behind the middle of the launcher's sprite


def materials():
    return {
        'bag': K.mat('sam_bag', '#b9a676', 0.95),
        'bag_dark': K.mat('sam_bag_dark', '#9a8758', 0.95),
        'concrete': K.camo('sam_concrete', '#b9b19d', '#a69e8a', scale=0.025, amount=0.6, rough=0.9),
        'wall': K.mat('sam_wall', '#a59d89', 0.9),
        'seam': K.mat('sam_seam', '#6f6858', 0.9),
        'yellow': K.mat('sam_yellow', '#e2b83a', 0.6),
        'olive': K.camo('sam_olive', '#5f6439', '#4a4e2c', scale=0.12, amount=0.62),
        'olive_flat': K.mat('sam_olive_flat', '#666b3e', 0.6),
        'metal': K.mat('sam_metal', 'gunmetal', 0.4, metal=0.7),
        'white': K.mat('sam_white', 'white', 0.4),
        'red': K.mat('sam_red', 'red', 0.45),
        'dark': K.mat('sam_dark', '#262420', 0.85),
        'earth': K.mat('sam_earth', '#6e6250', 0.95),
    }


def missile(M, y, z):
    """A 9M33 on its rail along +X: white body, red nose, canards behind the nose, big tail wings."""
    with K.part('missile') as p:
        K.cyl('missile', (-7.0, y, z), (10.6, y, z), 0.72, M['white'], seg=14)
        K.cyl('nose', (10.6, y, z), (13.2, y, z), 0.72, M['red'], seg=14, r2=0.05)
        K.box('band', (-1.6, -0.9), (y - 0.74, y + 0.74), (z + 0.55, z + 0.75), M['red'], bevel=0)
        K.box('canard', (8.4, 9.2), (y - 1.4, y + 1.4), (z - 0.08, z + 0.08), M['metal'], bevel=0)
        K.prism('wing', [(x, yy + y, z - 0.08) for x, yy in ((-6.8, -2.2), (-4.4, -0.4), (-4.4, 0.4), (-6.8, 2.2))],
                [(x, yy + y, z + 0.08) for x, yy in ((-6.8, -2.2), (-4.4, -0.4), (-4.4, 0.4), (-6.8, 2.2))], M['metal'], bevel=0)
    return p


def launcher(M, ys):
    """The part that turns: the turntable, a rail beam under each missile, the guidance box at the back."""
    w = max(abs(y) for y in ys) + 1.4
    K.cyl('turntable', (0, 0, 2.2), (0, 0, 2.8), 2.6, M['olive'], seg=26)
    K.box('yoke', (-2.2, 2.2), (-w + 0.6, w - 0.6), (2.8, 3.6), M['olive'], bevel=0.15)
    for y in ys:
        K.box('rail', (-6.0, 8.0), (y - 0.5, y + 0.5), (3.6, 4.3), M['olive_flat'], bevel=0.08)
    K.box('guidance', (-4.6, -2.4), (-w + 0.4, -w + 1.9), (3.6, 5.4), M['olive'], bevel=0.15)
    K.box('beam', (-5.0, 3.0), (-w + 0.9, w - 0.9), (3.4, 3.7), M['olive_flat'], bevel=0.08)
    K.box('cable', (-2.4, -1.0), (-w + 0.9, -w + 1.3), (4.6, 4.9), M['dark'], bevel=0.03)
    return [missile(M, y, 5.05) for y in ys]


def render(name, W, H, two, extra):
    """Render the pad (W x H) and the launcher, loaded and empty."""
    rn, rh = ('samrack2', 16) if two else ('samrack', 10)
    everything = K.meshes()
    K.render_sprite(name, W, H, hide=T.names)
    K.render_part(rn, 26, rh, T, everything)
    for p in missiles:
        for o in p.objs:
            o.hide_render = True
    K.render_part(rn + 'E', 26, rh, T, everything)
    for p in missiles:
        for o in p.objs:
            o.hide_render = False
    if extra:
        K.render_preview(extra, dist=55)


preview = os.path.abspath(sys.argv[-1]) if len(sys.argv) > 1 and sys.argv[-1].endswith('.png') else None

# ---- The single site: a round pad in a ring of sandbags, a way in at the back ----
K.setup(30, 30)
M = materials()
K.cyl('floor', (0, 0, -0.3), (0, 0, 0.1), 12.4, M['earth'], seg=40)
K.cyl('pad', (0, 0, -0.2), (0, 0, 0.6), 9.6, M['concrete'], seg=8)
for a in (0, math.pi / 2):
    K.box('seam', (-9.0, 9.0), (-0.12, 0.12), (0.6, 0.65), M['seam'], bevel=0).rotation_euler = (0, 0, a + math.pi / 8)
K.sandbag_ring('bag', 11.6, 16, (4.0, 2.3, 1.5), M['bag'], courses=2, gap=(math.radians(250), math.radians(290)))
K.box('cabletrench', (-0.5, 0.5), (-10.4, -3.0), (0, 0.7), M['dark'], bevel=0.05)
K.cyl('pedestal', (0, 0, 0.6), (0, 0, 2.2), 3.2, M['olive_flat'], seg=24)
with K.part('launcher', (BACK, 0)) as T:
    missiles = launcher(M, [0])
K.save_blend('sam')
render('sam', 30, 30, False, preview)

# ---- The double site: a square pad behind concrete walls on three sides, yellow corners ----
K.setup(32, 32)
M = materials()
K.box('pad', (-12.2, 12.2), (-12.2, 12.2), (-0.2, 0.6), M['concrete'], bevel=0.2)
for x in (-4.1, 4.1):
    K.box('seam', (x - 0.1, x + 0.1), (-11.8, 11.8), (0.6, 0.65), M['seam'], bevel=0)
    K.box('seam', (-11.8, 11.8), (x - 0.1, x + 0.1), (0.6, 0.65), M['seam'], bevel=0)
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    K.box('corner', sorted((sx * 12.2, sx * 9.6)), sorted((sy * 12.2, sy * 9.6)), (0.6, 0.68), M['yellow'], bevel=0.02)
# The walls: precast blocks, a gap at the back (-Y) to drive the reloads in.
blocks = [((x, x + 4.6), (12.8, 14.6)) for x in (-14.6, -9.8, -5.0, -0.2, 4.6, 9.4)]
blocks += [((s * 14.6, s * 12.8), (y, y + 4.6)) for s in (1, -1) for y in (-14.6, -9.8, -5.0, 0.0)]
for xs, ys in blocks:
    K.box('wall', tuple(sorted(xs)), ys, (0, 3.2), M['wall'], bevel=0.25)
K.box('cabletrench', (8.0, 9.0), (-12.0, -4.0), (0, 0.7), M['dark'], bevel=0.05)
K.cyl('pedestal', (0, 0, 0.6), (0, 0, 2.2), 3.6, M['olive_flat'], seg=24)
with K.part('launcher', (BACK, 0)) as T:
    missiles = launcher(M, [-3.4, 3.4])
K.save_blend('sam2')
render('sam2', 32, 32, True, preview and preview.replace('.png', '2.png'))
