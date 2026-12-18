"""Idle Miner's models, built in Blender (docs/IDLE-MINER.md, "Models from Blender").

One file, games/idle-miner/models/site.glb, holds every model as a top-level node with its parts as children.
The game clones a model by its name and moves the parts it animates (legs, arms, the excavator's boom), so a
part that moves has its origin at its joint:

    miner           a miner, about 1.6 m tall, facing -Y (toward the camera). miner_body (the vest, "paint"),
                    miner_legL/R (hips), miner_armL/R (shoulders) with miner_handL/R, miner_head (neck) with
                    the helmet ("hat"), eyes and lamp, miner_sack on the back (shown when carrying)
    tool_shovel, tool_pick, tool_jackhammer, tool_drill
                    held in miner_handR: origin at the grip, the tool hanging down along -Z
    ladder_seg      a metre of ladder (the game stacks them down the pit wall)
    headframe       the lift's tower on the rim, with headframe_wheel (spins on X)
    lift_cage       the cage that runs up and down; lift_rail: a metre of its guide rails
    bin             the wooden bin you tip ore into
    excavator       exc_tracks, exc_house (turns on Z) > exc_boom (pitch) > exc_stick (pitch) > exc_bucket (pitch)
    tnt             a crate of dynamite with the plunger box; tnt_handle (pushed down for a blast)
    office          the site cabin
    tree_round, tree_pine, bush, rock, fence_seg, sign, ore
                    scenery; ore is one lump, tinted in the game by its layer

Materials are named by what they are; the game keeps their colours, except "paint" (each miner's vest), "hat"
and "ore", which it tints. The light is baked into vertex colours (bake_shading from Unscrew's kit), which the
game multiplies with the material colour.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
    .blender-venv/bin/python blender/idle-miner/models.py                          # about 20 s
"""
import math
import os
import random
import sys

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'blender', 'unscrew'))
import unscrew_kit as K  # noqa: E402

OUT = os.path.join(ROOT, 'games', 'idle-miner', 'models', 'site.glb')
K.reset_scene()
random.seed(7)

# ---- Materials ---------------------------------------------------------------------------------------------
M = {
    'paint': K.mat('paint', '#f28a1e', rough=0.7),
    'hat': K.mat('hat', '#ffd23a', rough=0.35),
    'skin': K.mat('skin', '#f0c08e', rough=0.75),
    'pants': K.mat('pants', '#34476e', rough=0.8),
    'boot': K.mat('boot', '#4a3322', rough=0.8),
    'dark': K.mat('dark', '#26292d', rough=0.6),
    'lamp': K.mat('lamp', '#fff3c4', rough=0.3, emit=2.0),
    'sack': K.mat('sack', '#c7a46a', rough=0.95),
    'wood': K.mat('wood', '#b07a43', rough=0.85),
    'woodDark': K.mat('woodDark', '#7a5230', rough=0.85),
    'steel': K.mat('steel', '#9aa3ab', rough=0.4, metal=0.6),
    'yellow': K.mat('yellow', '#f4b70f', rough=0.45),
    'rubber': K.mat('rubber', '#1f2124', rough=0.9),
    'glass': K.mat('glass', '#8fd0ea', rough=0.15),
    'red': K.mat('red', '#d23b2a', rough=0.5),
    'cabin': K.mat('cabin', '#ece7dc', rough=0.7),
    'trim': K.mat('trim', '#3c6fb8', rough=0.5),
    'bark': K.mat('bark', '#6d4a2b', rough=0.95),
    'leaf': K.mat('leaf', '#5db33a', rough=0.85),
    'pine': K.mat('pine', '#3f8f3a', rough=0.85),
    'rock': K.mat('rock', '#8d8a84', rough=0.9),
    'ore': K.mat('ore', '#ffffff', rough=0.8),
    'white': K.mat('white', '#f6f4ee', rough=0.6),
}

# ---- Helpers -----------------------------------------------------------------------------------------------
X_AT = [0.0]


def model(name):
    """A new top-level model: an empty, placed apart from the others so their baked shadows don't mix."""
    e = bpy.data.objects.new(name, None)
    K.link(e)
    e.location = (X_AT[0], 0, 0)
    X_AT[0] += 9
    return e


def attach(obj, parent, at=(0, 0, 0)):
    """Parent obj to parent with its origin at `at` in the parent's space (no parent inverse: clean joints)."""
    obj.parent = parent
    obj.matrix_parent_inverse.identity()
    obj.location = at
    return obj


def shape(name, mat, build, parent, at=(0, 0, 0), bev=None, smooth=False):
    s = K.Shape()
    build(s)
    o = s.finish(name, M[mat])
    if smooth:
        o.data.shade_smooth()
    if bev:
        K.bevel(o, width=bev, segments=2)
    return attach(o, parent, at)


def lumpy(amount, scale=2.2, seed=0):
    """A shape function for blobs: pushes the unit sphere in and out with noise (rocks, leaves)."""
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))

    def f(p):
        return p * (1 + amount * noise.noise(p * scale + off))
    return f


def empty(name, parent, at=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    K.link(e)
    return attach(e, parent, at)


# ---- The miner ---------------------------------------------------------------------------------------------
def build_miner():
    r = model('miner')
    body = shape('miner_body', 'paint', lambda s: s.blob((0, 0, 0.98), (0.31, 0.25, 0.36), seg=20, rings=12), r)
    shape('miner_belt', 'pants', lambda s: s.cyl((0, 0, 0.66), 0.27, 0.16, seg=20), body)
    shape('miner_stripe', 'white', lambda s: s.cyl((0, 0, 0.92), 0.315, 0.06, seg=24), body)
    shape('miner_sack', 'sack', lambda s: s.blob((0, 0, 0), (0.25, 0.17, 0.27), seg=14, rings=8, shape=lumpy(0.12, 3, 1)).cyl((0, 0, 0.27), 0.07, 0.08, seg=10), body, at=(0, 0.33, 1.02))
    for side, sx in (('L', -1), ('R', 1)):
        leg = shape(f'miner_leg{side}', 'pants', lambda s: s.cyl((0, 0, -0.22), 0.105, 0.44, seg=12), r, at=(sx * 0.13, 0, 0.62))
        shape(f'miner_boot{side}', 'boot', lambda s: s.box((-0.1, -0.16, -0.1), (0.1, 0.1, 0.04), bev=0.04), leg, at=(0, 0, -0.5))
        arm = shape(f'miner_arm{side}', 'paint', lambda s: s.cyl((0, 0, -0.2), 0.085, 0.42, seg=12).blob((0, 0, 0), (0.1, 0.1, 0.1), seg=10, rings=6), r, at=(sx * 0.36, 0, 1.18))
        shape(f'miner_hand{side}', 'skin', lambda s: s.blob((0, 0, 0), (0.085, 0.085, 0.09), seg=10, rings=6), arm, at=(0, 0, -0.45))
    head = empty('miner_head', r, at=(0, 0, 1.32))
    shape('miner_face', 'skin', lambda s: s.blob((0, 0, 0.2), (0.22, 0.21, 0.22), seg=20, rings=12), head)
    shape('miner_eyes', 'dark', lambda s: s.blob((-0.075, -0.2, 0.22), (0.032, 0.02, 0.045), seg=8, rings=5).blob((0.075, -0.2, 0.22), (0.032, 0.02, 0.045), seg=8, rings=5), head)
    shape('miner_hat', 'hat', lambda s: s.lathe([(0.0, 0.3), (0.235, 0.3), (0.24, 0.36), (0.22, 0.44), (0.17, 0.5), (0.09, 0.535), (0.0, 0.545)], seg=24).cyl((0, -0.03, 0.31), 0.29, 0.035, seg=24), head)
    shape('miner_lamp', 'lamp', lambda s: s.cyl((0, -0.235, 0.39), 0.05, 0.05, axis=(0, 1, 0), seg=12), head)
    return r


def build_tools():
    # Origin at the grip; the tool hangs down along -Z from the hand.
    r = model('tool_shovel')
    shape('shovel_handle', 'wood', lambda s: s.cyl((0, 0, -0.3), 0.025, 0.72, seg=8).box((-0.08, -0.02, 0.04), (0.08, 0.02, 0.08)), r)
    shape('shovel_blade', 'steel', lambda s: s.box((-0.11, -0.015, -0.9), (0.11, 0.025, -0.64), bev=0.01).cyl((0, 0, -0.64), 0.04, 0.08, seg=8), r)
    r = model('tool_pick')
    shape('pick_handle', 'wood', lambda s: s.cyl((0, 0, -0.32), 0.028, 0.76, seg=8), r)
    shape('pick_head', 'steel', lambda s: s.tube([(0, 0.34, -0.62), (0, 0.16, -0.69), (0, 0, -0.71), (0, -0.16, -0.69), (0, -0.34, -0.62)], [0.012, 0.035, 0.045, 0.035, 0.012], seg=8), r)
    r = model('tool_jackhammer')
    shape('jack_grip', 'dark', lambda s: s.cyl((0, 0, 0), 0.03, 0.34, axis=(1, 0, 0), seg=8).box((-0.03, -0.03, -0.12), (0.03, 0.03, 0)), r)
    shape('jack_body', 'yellow', lambda s: s.box((-0.08, -0.07, -0.5), (0.08, 0.07, -0.1), bev=0.03), r)
    shape('jack_bit', 'steel', lambda s: s.cyl((0, 0, -0.66), 0.025, 0.32, seg=8, r2=0.008), r)
    r = model('tool_drill')
    shape('drill_grip', 'dark', lambda s: s.cyl((0, 0, 0), 0.035, 0.4, axis=(1, 0, 0), seg=8).box((-0.035, -0.035, -0.12), (0.035, 0.035, 0)), r)
    shape('drill_body', 'red', lambda s: s.cyl((0, 0, -0.32), 0.1, 0.4, seg=14).cyl((0, 0, -0.1), 0.12, 0.06, seg=14), r)
    shape('drill_bit', 'steel', lambda s: s.cyl((0, 0, -0.72), 0.03, 0.42, seg=8, r2=0.006), r)


# ---- The site ----------------------------------------------------------------------------------------------
def build_ladder():
    r = model('ladder_seg')

    def b(s):
        for x in (-0.28, 0.28):
            s.box((x - 0.035, -0.03, 0), (x + 0.035, 0.03, 1.0), bev=0.01)
        for z in (0.17, 0.5, 0.83):
            s.cyl((0, 0, z), 0.025, 0.56, axis=(1, 0, 0), seg=8)
    shape('ladder_wood', 'wood', b, r)


def build_lift():
    r = model('headframe')
    H, W = 4.4, 0.85

    def legs(s):
        for x in (-W, W):
            for y in (-0.55, 0.55):
                s.tube([(x, y, 0), (x * 0.55, y * 0.6, H)], [0.07, 0.06], seg=8)
        for z in (1.2, 2.4, 3.5):
            k = 1 - 0.45 * z / H
            for y in (-0.55, 0.55):
                s.cyl((0, y * (1 - 0.4 * z / H), z), 0.035, 2 * W * k, axis=(1, 0, 0), seg=6)
            for x in (-W, W):
                s.cyl((x * k, 0, z), 0.035, 1.1 * (1 - 0.4 * z / H), axis=(0, 1, 0), seg=6)
        s.box((-0.62, -0.45, H - 0.05), (0.62, 0.45, H + 0.08))
    shape('headframe_steel', 'trim', legs, r)
    shape('headframe_feet', 'dark', lambda s: [s.box((x - 0.16, y - 0.16, -0.05), (x + 0.16, y + 0.16, 0.12)) for x in (-W, W) for y in (-0.55, 0.55)] and s, r)
    wheel = empty('headframe_wheel', r, at=(0, 0, H + 0.45))

    def wh(s):
        s.cyl((0, 0, 0), 0.48, 0.07, axis=(1, 0, 0), seg=28)
        s.cyl((0, 0, 0), 0.09, 0.2, axis=(1, 0, 0), seg=12)
    shape('headframe_disc', 'red', wh, wheel)
    shape('headframe_axle', 'dark', lambda s: s.box((-0.22, -0.08, -0.5), (0.22, 0.08, -0.38)), wheel)

    r = model('lift_cage')

    def cage(s):
        for x in (-0.55, 0.55):
            for y in (-0.5, 0.5):
                s.box((x - 0.05, y - 0.05, 0), (x + 0.05, y + 0.05, 1.45))
        for z in (0.75, 1.4):
            s.box((-0.6, -0.55, z), (0.6, -0.47, z + 0.06)).box((-0.6, 0.47, z), (0.6, 0.55, z + 0.06))
            s.box((-0.6, -0.55, z), (-0.52, 0.55, z + 0.06)).box((0.52, -0.55, z), (0.6, 0.55, z + 0.06))
    shape('cage_frame', 'yellow', cage, r)
    shape('cage_floor', 'steel', lambda s: s.box((-0.62, -0.57, -0.06), (0.62, 0.57, 0.06), bev=0.02), r)
    shape('cage_hook', 'dark', lambda s: s.cyl((0, 0, 1.55), 0.06, 0.2, seg=8).box((-0.6, -0.04, 1.45), (0.6, 0.04, 1.52)), r)

    r = model('lift_rail')

    def rail(s):
        for x in (-0.68, 0.68):
            s.box((x - 0.05, -0.04, 0), (x + 0.05, 0.04, 1.0))
        s.box((-0.7, 0.02, 0.45), (0.7, 0.08, 0.55))
    shape('rail_steel', 'steel', rail, r)


def build_bin():
    r = model('bin')
    W, D, H = 0.95, 0.7, 0.85

    def walls(s):
        t = 0.08
        s.box((-W, -D, 0.08), (W, -D + t, H), bev=0.02).box((-W, D - t, 0.08), (W, D, H + 0.25), bev=0.02)
        s.box((-W, -D, 0.08), (-W + t, D, H), bev=0.02).box((W - t, -D, 0.08), (W, D, H), bev=0.02)
        s.box((-W + 0.05, -D + 0.05, 0.08), (W - 0.05, D - 0.05, 0.22))
        for z in (0.32, 0.6):
            s.box((-W - 0.01, -D - 0.012, z), (W + 0.01, -D + 0.02, z + 0.05))
    shape('bin_wood', 'wood', walls, r)

    def bands(s):
        for x in (-W, W):
            for y in (-D, D):
                s.box((x - 0.07, y - 0.07, 0), (x + 0.07, y + 0.07, H + 0.06), bev=0.015)
    shape('bin_bands', 'dark', bands, r)
    shape('bin_sign', 'yellow', lambda s: s.box((-0.55, -D - 0.06, 0.32), (0.55, -D - 0.02, 0.62), bev=0.015), r)


def build_excavator():
    r = model('excavator')

    def tracks(s):
        for x in (-0.72, 0.72):
            s.box((x - 0.26, -1.15, 0.02), (x + 0.26, 1.15, 0.5), bev=0.14)
    shape('exc_tracks', 'rubber', tracks, r, bev=0.03)

    def idlers(s):
        for x in (-0.72, 0.72):
            for y in (-0.9, -0.3, 0.3, 0.9):
                s.cyl((x + (0.27 if x > 0 else -0.27), y, 0.24), 0.14, 0.04, axis=(1, 0, 0), seg=12)
    shape('exc_wheels', 'steel', idlers, r)
    shape('exc_ring', 'dark', lambda s: s.cyl((0, 0, 0.58), 0.55, 0.14, seg=20), r)
    house = empty('exc_house', r, at=(0, 0, 0.65))

    def body(s):
        s.box((-0.85, -0.25, 0), (0.85, 1.1, 0.75), bev=0.06)       # engine house
        s.box((-0.85, -0.85, 0), (-0.05, -0.2, 0.35), bev=0.04)     # deck under the cab
        s.box((-0.82, -0.82, 0.3), (-0.1, -0.15, 1.35), bev=0.08)    # cab
    shape('exc_body', 'yellow', body, house, bev=0.02)
    shape('exc_glass', 'glass', lambda s: s.box((-0.76, -0.84, 0.62), (-0.16, -0.8, 1.27)).box((-0.84, -0.76, 0.62), (-0.8, -0.22, 1.27)), house)
    shape('exc_weight', 'dark', lambda s: s.box((-0.86, 0.95, 0.05), (0.86, 1.22, 0.62), bev=0.08).cyl((0.55, 0.55, 0.95), 0.05, 0.45, seg=8), house)
    boom = empty('exc_boom', house, at=(0.35, -0.3, 0.55))

    shape('exc_boom_ram', 'steel', lambda s: s.tube([(0, 0.1, -0.35), (0, -0.85, 0.12)], [0.05, 0.05], seg=8), boom)
    stick = empty('exc_stick', boom, at=(0, -2.0, 0.2))
    shape('exc_stick_arm', 'yellow', lambda s: s.tube([(0, 0, 0), (0, -0.3, -0.6), (0, -0.45, -1.35)], [0.1, 0.09, 0.08], seg=6), stick)
    bucket = empty('exc_bucket', stick, at=(0, -0.45, -1.35))

    def bk(s):
        # an open scoop: a back, a curved bottom and two sides, open toward -Y
        s.box((-0.3, 0.05, -0.05), (0.3, 0.14, 0.28), bev=0.02)
        s.tube([(-0.3, 0.1, -0.05), (-0.3, -0.12, -0.18), (-0.3, -0.38, -0.12)], [0.03, 0.03, 0.03], seg=6)
        s.box((-0.3, -0.4, -0.2), (0.3, 0.1, -0.12), bev=0.02)
        s.box((-0.33, -0.4, -0.2), (-0.27, 0.14, 0.28)).box((0.27, -0.4, -0.2), (0.33, 0.14, 0.28))
    shape('exc_scoop', 'yellow', bk, bucket)
    shape('exc_teeth', 'steel', lambda s: [s.box((x - 0.04, -0.5, -0.2), (x + 0.04, -0.38, -0.13)) for x in (-0.2, 0, 0.2)] and s, bucket)


def build_tnt():
    r = model('tnt')
    shape('tnt_crate', 'wood', lambda s: s.box((-0.4, -0.3, 0), (0.4, 0.3, 0.42), bev=0.03), r)

    def sticks(s):
        for i, (x, y) in enumerate([(-0.2, -0.08), (-0.06, -0.1), (0.08, -0.08), (0.22, -0.1), (-0.13, 0.1), (0.01, 0.1), (0.15, 0.1)]):
            s.cyl((x, y, 0.5), 0.06, 0.18, seg=10)
    shape('tnt_sticks', 'red', sticks, r)
    shape('tnt_box', 'woodDark', lambda s: s.box((0.55, -0.22, 0), (0.95, 0.22, 0.36), bev=0.03), r)
    handle = empty('tnt_handle', r, at=(0.75, 0, 0.36))
    shape('tnt_rod', 'steel', lambda s: s.cyl((0, 0, 0.22), 0.025, 0.44, seg=8), handle)
    shape('tnt_t', 'dark', lambda s: s.cyl((0, 0, 0.45), 0.04, 0.42, axis=(1, 0, 0), seg=8), handle)
    shape('tnt_wire', 'dark', lambda s: s.tube([(0.55, 0, 0.1), (0.3, -0.35, 0.02), (0, -0.45, 0.02), (-0.25, -0.2, 0.3)], [0.015] * 4, seg=5), r)


def build_office():
    r = model('office')
    W, D, H = 1.8, 1.2, 2.3
    shape('office_walls', 'cabin', lambda s: s.box((-W, -D, 0.25), (W, D, H), bev=0.05), r, bev=0.02)
    shape('office_base', 'dark', lambda s: s.box((-W + 0.1, -D + 0.1, 0), (W - 0.1, D - 0.1, 0.28)), r)
    shape('office_roof', 'trim', lambda s: s.box((-W - 0.12, -D - 0.12, H), (W + 0.12, D + 0.12, H + 0.16), bev=0.04), r)
    shape('office_strip', 'trim', lambda s: s.box((-W - 0.01, -D - 0.01, 1.0), (W + 0.01, D + 0.01, 1.08)), r)

    def windows(s):
        for x in (-1.1, 0.95):
            s.box((x - 0.45, -D - 0.04, 1.25), (x + 0.45, -D + 0.02, 1.95))
        s.box((W - 0.02, -0.5, 1.25), (W + 0.04, 0.5, 1.95))
    shape('office_glass', 'glass', windows, r)
    shape('office_door', 'trim', lambda s: s.box((-0.3, -D - 0.05, 0.28), (0.4, -D + 0.02, 2.0), bev=0.02), r)
    shape('office_steps', 'woodDark', lambda s: s.box((-0.4, -D - 0.55, 0), (0.5, -D, 0.14), bev=0.02).box((-0.4, -D - 0.3, 0.14), (0.5, -D, 0.27), bev=0.02), r)
    shape('office_ac', 'steel', lambda s: s.box((1.0, D, 1.4), (1.6, D + 0.3, 1.9), bev=0.03), r)


def build_scenery():
    r = model('tree_round')
    shape('tree_trunk', 'bark', lambda s: s.cyl((0, 0, 0.7), 0.14, 1.4, seg=10, r2=0.1), r)

    def crown(s):
        for (x, y, z, rad, i) in ((0, 0, 1.75, 0.85, 1), (0.45, 0.2, 1.45, 0.55, 2), (-0.4, -0.25, 1.5, 0.6, 3), (0.05, 0.05, 2.35, 0.55, 4)):
            s.blob((x, y, z), (rad, rad, rad * 0.92), seg=16, rings=10, shape=lumpy(0.16, 1.8, i))
    shape('tree_crown', 'leaf', crown, r)

    r = model('tree_pine')
    shape('pine_trunk', 'bark', lambda s: s.cyl((0, 0, 0.45), 0.13, 0.9, seg=10), r)

    def cones(s):
        for z, rad, h in ((0.7, 0.95, 1.2), (1.35, 0.75, 1.05), (1.95, 0.5, 0.9)):
            s.cyl((0, 0, z + h / 2), rad, h, seg=12, r2=0.04)
    shape('pine_needles', 'pine', cones, r)

    r = model('bush')
    shape('bush_leaves', 'leaf', lambda s: s.blob((0, 0, 0.3), (0.55, 0.45, 0.38), seg=14, rings=8, shape=lumpy(0.2, 2.4, 5)).blob((0.35, 0.15, 0.25), (0.35, 0.3, 0.3), seg=12, rings=7, shape=lumpy(0.2, 2.4, 6)), r)

    r = model('rock')
    shape('rock_stone', 'rock', lambda s: s.blob((0, 0, 0.2), (0.55, 0.45, 0.36), seg=14, rings=8, shape=lumpy(0.28, 1.6, 7)), r)

    r = model('fence_seg')

    def fence(s):
        for x in (-1.0, 1.0):
            s.box((x - 0.06, -0.06, 0), (x + 0.06, 0.06, 0.8), bev=0.02)
        for z in (0.3, 0.6):
            s.box((-1.0, -0.03, z), (1.0, 0.03, z + 0.1), bev=0.015)
    shape('fence_wood', 'wood', fence, r)

    r = model('sign')
    shape('sign_posts', 'woodDark', lambda s: s.box((-0.85, -0.05, 0), (-0.75, 0.05, 1.6)).box((0.75, -0.05, 0), (0.85, 0.05, 1.6)), r)
    shape('sign_board', 'white', lambda s: s.box((-1.0, -0.09, 0.8), (1.0, -0.03, 1.75), bev=0.03), r)
    shape('sign_frame', 'trim', lambda s: s.box((-1.04, -0.06, 0.76), (1.04, -0.01, 1.79), bev=0.02), r)

    r = model('ore')
    shape('ore_lump', 'ore', lambda s: s.blob((0, 0, 0.1), (0.15, 0.13, 0.11), seg=10, rings=6, shape=lumpy(0.3, 2.0, 9)), r)


build_miner()
build_tools()
build_ladder()
build_lift()
build_bin()
build_excavator()
build_tnt()
build_office()
build_scenery()

# Light and wear, baked into vertex colours.
K.bake_shading(ao_dist=0.6, ao_rays=24, ao=0.7, edge=0.22, grime=0.1, grime_scale=1.6, base=0.92)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
K.export_glb(OUT)
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
