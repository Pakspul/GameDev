"""Idle Miner's models, built in Blender (docs/IDLE-MINER.md, "Models from Blender").

One file, games/idle-miner/models/site.glb, holds every model as a top-level node with its parts as children.
The game clones a model by its name and moves the parts it animates, so a part that moves has its origin at its
joint (or axle). Blender's -Y is a model's front; the game turns it to face where it goes.

    miner           about 1.75 m with the helmet. miner_hips (bob and sway) > miner_body (the torso, bends and twists;
                    "paint" is the vest) > miner_head, miner_armL/R (shoulders) > miner_foreL/R (elbows) >
                    miner_handL/R; miner_hips > miner_legL/R (hips) > miner_shinL/R (knees) > boots. miner_sack on
                    the back (shown when carrying). "paint" and "hat" are tinted per miner.
    tool_shovel, tool_pick, tool_jackhammer, tool_drill
                    held in miner_handR: origin at the grip, the tool hanging down along -Z
    excavator       exc_tracks, exc_house (turns) > exc_boom (pitch) > exc_stick (pitch) > exc_bucket (pitch)
    tipper          the first truck, a small four-wheel tipper. Origin under the rear axle; tipper_body tips about
                    its rear hinge; tipper_dirt is the load (scaled and tinted by the game)
    hauler_front, hauler_rear
                    an articulated hauler in two halves, both with their origin under the articulation joint: the
                    front (cab, engine, front axle) reaches forward, the rear (two axles, the body) backward.
                    hauler_body tips about its rear hinge; hauler_dirt is the load
    rigid           a big rigid hauler: origin under the rear axle, rigid_body, rigid_dirt
                    Wheels: every mesh with "_wheel" in its name spins about its own X axis (origin at the axle).
    loader          a wheel loader at the plant: loader_arm (pitch) > loader_bucket (pitch)
    drill_rig       a tracked drill: drill_head slides on the mast, drill_rod spins
    sluice_box, hopper, conveyor (a metre of belt along +Y), post (a metre of steel leg), trommel (trommel_drum
    spins about Y), screen (screen_deck shakes), sluice_run, water_tank, gold_room, pump
                    the wash plant, built up in the game from these as it grows
    office, workshop, fuel_tank, light_tower, portaloo, stake, cone, barrier
    tree_round, tree_pine, bush, rock, fence_seg, sign, ore
                    scenery; ore is one lump, tinted in the game by its layer

Materials are named by what they are; the game keeps their colours, except "paint" (each miner's vest), "hat",
"ore" (tinted by layer) and "water" (animated). The light is baked into vertex colours (bake_shading from
Unscrew's kit), which the game multiplies with the material colour.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
    .blender-venv/bin/python blender/idle-miner/models.py                          # about a minute
"""
import math
import os
import random
import sys

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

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
    'glove': K.mat('glove', '#d9c27a', rough=0.85),
    'dark': K.mat('dark', '#26292d', rough=0.6),
    'lamp': K.mat('lamp', '#fff3c4', rough=0.3, emit=2.0),
    'redlamp': K.mat('redlamp', '#ff5040', rough=0.3, emit=1.5),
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
    'plant': K.mat('plant', '#2f6fa8', rough=0.5),
    'green': K.mat('green', '#4f8a3c', rough=0.6),
    'concrete': K.mat('concrete', '#bdb8ad', rough=0.9),
    'bark': K.mat('bark', '#6d4a2b', rough=0.95),
    'leaf': K.mat('leaf', '#5db33a', rough=0.85),
    'pine': K.mat('pine', '#3f8f3a', rough=0.85),
    'rock': K.mat('rock', '#8d8a84', rough=0.9),
    'ore': K.mat('ore', '#ffffff', rough=0.8),
    'water': K.mat('water', '#5fb6d9', rough=0.1),
    'white': K.mat('white', '#f6f4ee', rough=0.6),
    'orange': K.mat('orange', '#ff7a1a', rough=0.5),
    'shovelPaint': K.mat('shovelPaint', '#e2692a', rough=0.5),
    'ePaint': K.mat('ePaint', '#ebe8e0', rough=0.55),
    'bwPaint': K.mat('bwPaint', '#d8d2bf', rough=0.6),
    'cable': K.mat('cable', '#2c2f33', rough=0.7),
    'belt': K.mat('belt', '#33363a', rough=0.85),
}

# ---- Helpers -----------------------------------------------------------------------------------------------
X_AT = [0.0]


def model(name, width=9):
    """A new top-level model: an empty, placed apart from the others so their baked shadows don't mix."""
    X_AT[0] += max(0, width - 9) / 2
    e = bpy.data.objects.new(name, None)
    K.link(e)
    e.location = (X_AT[0], 0, 0)
    X_AT[0] += 9 + max(0, width - 9) / 2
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




def wheel(name, parent, at, r, w, hub='steel', lugs=12):
    """A tyre with chunky treads (so you can see it turn) and a hub on both faces; turns about X at its origin."""
    def tire(s):
        s.cyl((0, 0, 0), r * 0.88, w, axis=(1, 0, 0), seg=20)
        for k in range(lugs):
            fr = Matrix.Rotation(2 * math.pi * k / lugs, 4, 'X')
            s.box((-w / 2 * 0.97, -0.055 * r / 0.5, r * 0.8), (w / 2 * 0.97, 0.06 * r / 0.5, r), bev=0, frame=fr)
    t = shape(name, 'rubber', tire, parent, at)

    def hb(s):
        for sx in (-1, 1):
            s.cyl((sx * (w / 2 + 0.004), 0, 0), r * 0.52, 0.04, axis=(1, 0, 0), seg=20)
            s.cyl((sx * (w / 2 + 0.03), 0, 0), r * 0.17, 0.06, axis=(1, 0, 0), seg=12)
    shape(name + '_hub', hub, hb, t)
    return t


def dirt(name, parent, center, radii, seed):
    """A heap of dirt in a truck's body; the game scales it with the load and tints it by layer."""
    return shape(name, 'ore', lambda s: s.blob(center, radii, seg=18, rings=8, shape=lumpy(0.22, 2.6, seed)), parent)


# ---- The miner ---------------------------------------------------------------------------------------------
def build_miner():
    r = model('miner')
    hips = empty('miner_hips', r, at=(0, 0, 0.62))
    shape('miner_pelvis', 'pants', lambda s: s.blob((0, 0, 0.02), (0.25, 0.2, 0.13), seg=16, rings=8), hips)
    body = empty('miner_body', hips, at=(0, 0, 0.0))
    shape('miner_torso', 'paint', lambda s: s.blob((0, 0, 0.36), (0.31, 0.25, 0.35), seg=20, rings=12), body)
    shape('miner_belt', 'pants', lambda s: s.cyl((0, 0, 0.07), 0.27, 0.13, seg=20), body)
    shape('miner_stripe', 'white', lambda s: s.cyl((0, 0, 0.3), 0.315, 0.06, seg=24).cyl((0, 0, 0.46), 0.3, 0.05, seg=24), body)
    shape('miner_sack', 'sack', lambda s: s.blob((0, 0, 0), (0.25, 0.17, 0.27), seg=14, rings=8, shape=lumpy(0.12, 3, 1)).cyl((0, 0, 0.27), 0.07, 0.08, seg=10), body, at=(0, 0.33, 0.4))
    for side, sx in (('L', -1), ('R', 1)):
        leg = empty(f'miner_leg{side}', hips, at=(sx * 0.13, 0, 0))
        shape(f'miner_thigh{side}', 'pants', lambda s: s.cyl((0, 0, -0.13), 0.11, 0.28, seg=12).blob((0, 0, -0.27), (0.1, 0.1, 0.07), seg=10, rings=6), leg)
        shin = empty(f'miner_shin{side}', leg, at=(0, 0, -0.27))
        shape(f'miner_calf{side}', 'pants', lambda s: s.cyl((0, 0, -0.12), 0.095, 0.24, seg=12), shin)
        shape(f'miner_boot{side}', 'boot', lambda s: s.box((-0.1, -0.17, -0.06), (0.1, 0.1, 0.06), bev=0.04).cyl((0, 0.0, 0.08), 0.1, 0.1, seg=12), shin, at=(0, 0, -0.29))
        arm = empty(f'miner_arm{side}', body, at=(sx * 0.36, 0, 0.56))
        shape(f'miner_upper{side}', 'paint', lambda s: s.cyl((0, 0, -0.12), 0.085, 0.24, seg=12).blob((0, 0, 0), (0.105, 0.105, 0.1), seg=10, rings=6), arm)
        fore = empty(f'miner_fore{side}', arm, at=(0, 0, -0.24))
        shape(f'miner_forearm{side}', 'skin', lambda s: s.cyl((0, 0, -0.1), 0.07, 0.22, seg=12).blob((0, 0, 0), (0.08, 0.08, 0.07), seg=10, rings=6), fore)
        hand = empty(f'miner_hand{side}', fore, at=(0, 0, -0.23))
        shape(f'miner_glove{side}', 'glove', lambda s: s.blob((0, 0, 0), (0.085, 0.085, 0.09), seg=10, rings=6), hand)
    head = empty('miner_head', body, at=(0, 0, 0.7))
    shape('miner_face', 'skin', lambda s: s.blob((0, 0, 0.2), (0.22, 0.21, 0.22), seg=20, rings=12), head)
    shape('miner_nose', 'skin', lambda s: s.blob((0, -0.21, 0.17), (0.04, 0.035, 0.04), seg=10, rings=6), head)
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
    shape('exc_boom_arm', 'yellow', lambda s: s.tube([(0, 0.08, 0), (0, -0.95, 0.78), (0, -2.0, 0.22)], [0.14, 0.13, 0.1], seg=8), boom)
    shape('exc_boom_ram', 'steel', lambda s: s.tube([(0, 0.05, -0.4), (0, -0.75, 0.5)], [0.055, 0.055], seg=8).tube([(0, -0.95, 0.98), (0, -1.9, 0.62)], [0.045, 0.045], seg=8), boom)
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




# ---- The big machines: mining shovels and the bucket-wheel excavator ----------------------------------------------
def crawlers(name, parent, xs, y0, y1, w, h, mat='dark'):
    """Crawler tracks with their pads showing (so you can see how big they are) and rollers on the outside."""
    def t(s):
        for x in xs:
            s.box((x - w / 2, y0, 0.02), (x + w / 2, y1, h), bev=min(0.3, h * 0.35))
            n = int((y1 - y0) / 0.42)
            for k in range(n + 1):
                y = y0 + 0.15 + k * (y1 - y0 - 0.3) / max(n, 1)
                s.box((x - w / 2 - 0.015, y - 0.07, 0.0), (x + w / 2 + 0.015, y + 0.07, 0.09), bev=0)
                s.box((x - w / 2 - 0.015, y - 0.07, h - 0.08), (x + w / 2 + 0.015, y + 0.07, h + 0.01), bev=0)
    shape(name + '_tracks', mat, t, parent)

    def r(s):
        for x in xs:
            side = 1 if x > 0 else -1
            for k in range(5):
                y = y0 + 0.6 + k * (y1 - y0 - 1.2) / 4
                s.cyl((x + side * (w / 2 + 0.02), y, h * 0.45), h * 0.22, 0.05, axis=(1, 0, 0), seg=14)
    shape(name + '_rollers', 'steel', r, parent)


def railing(s, pts, z0, z1, post=0.05):
    """A handrail along a polyline at height z1 above a deck at z0, with posts."""
    for a, b in zip(pts, pts[1:]):
        s.tube([(a[0], a[1], z1), (b[0], b[1], z1)], [0.03, 0.03], seg=6)
        n = max(1, int(math.dist(a, b) / 0.8))
        for k in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            s.box((x - post / 2, y - post / 2, z0), (x + post / 2, y + post / 2, z1), bev=0)
    return s


def big_house(name, house, paint, electric):
    """The upper works of a mining shovel: engine (or electric) house, counterweight, raised cab, walkways."""
    def body(s):
        s.box((-1.75, -0.55, 0), (1.75, 2.7, 1.75), bev=0.08)            # machinery house
        s.box((-1.75, -1.55, 0), (-0.35, -0.45, 1.25), bev=0.06)          # deck under the cab
        s.box((-1.7, -1.5, 1.25), (-0.55, -0.5, 2.55), bev=0.1)           # cab
        s.box((0.2, -1.25, 0), (1.75, -0.45, 0.9), bev=0.06)              # step at the front right
    shape(name + '_body', paint, body, house, bev=0.02)
    shape(name + '_glass', 'glass', lambda s: s.box((-1.62, -1.53, 1.65), (-0.62, -1.49, 2.45)).box((-1.73, -1.42, 1.65), (-1.69, -0.6, 2.45)), house)
    shape(name + '_weight', 'dark', lambda s: s.box((-1.8, 2.45, 0.1), (1.8, 3.1, 1.55), bev=0.12), house)
    shape(name + '_roof', 'white', lambda s: s.box((-1.76, -1.56, 2.55), (-0.48, -0.44, 2.65), bev=0.04), house)

    def rails(s):
        railing(s, [(-1.7, -0.45), (-1.7, 2.6), (1.7, 2.6), (1.7, -0.45)], 1.75, 2.2)
        railing(s, [(0.25, -1.2), (1.7, -1.2)], 0.9, 1.35)
        # a ladder down the left side, to the tracks
        s.box((-1.95, -0.2, 0.0), (-1.9, -0.15, 1.75)).box((-1.95, 0.35, 0.0), (-1.9, 0.4, 1.75))
        for k in range(7):
            z = 0.15 + k * 0.25
            s.box((-1.96, -0.17, z), (-1.89, 0.37, z + 0.04), bev=0)
    shape(name + '_rails', 'yellow' if paint != 'yellow' else 'white', rails, house)
    if electric:
        # no exhaust: the high-voltage cabinet and its warning stripe
        shape(name + '_cabinet', 'dark', lambda s: s.box((0.3, 0.2, 1.75), (1.5, 1.6, 2.35), bev=0.06), house)
        shape(name + '_stripe', 'orange', lambda s: s.box((-1.77, 0.0, 1.2), (1.77, 2.65, 1.4)), house)
    else:
        shape(name + '_stacks', 'dark', lambda s: s.cyl((0.9, 1.6, 2.05), 0.1, 0.6, seg=10).cyl((1.3, 1.6, 2.05), 0.1, 0.6, seg=10).box((0.4, 0.6, 1.75), (1.5, 2.2, 1.95), bev=0.05), house)
    shape(name + '_lamps', 'lamp', lambda s: s.box((-1.5, -1.58, 2.4), (-1.25, -1.54, 2.5)).box((-0.8, -1.58, 2.4), (-0.55, -1.54, 2.5)).box((0.5, -0.58, 1.55), (0.8, -0.54, 1.65)), house)
    shape(name + '_beacon', 'orange', lambda s: s.cyl((-1.1, -1.0, 2.72), 0.08, 0.14, seg=10), house)


def build_backhoe():
    """A mining backhoe, in the class of the biggest hydraulic backhoes: twice the excavator, walkways and all."""
    r = model('backhoe', width=12)
    crawlers('bh', r, (-1.5, 1.5), -2.4, 2.4, 0.8, 1.0)
    shape('bh_carbody', 'dark', lambda s: s.box((-1.1, -1.5, 0.45), (1.1, 1.5, 1.1), bev=0.08), r)
    shape('bh_ring', 'steel', lambda s: s.cyl((0, 0, 1.18), 1.25, 0.16, seg=28), r)
    house = empty('bh_house', r, at=(0, 0, 1.26))
    big_house('bh', house, 'yellow', False)
    boom = empty('bh_boom', house, at=(0.3, -0.7, 1.0))
    shape('bh_boom_arm', 'yellow', lambda s: s.tube([(0, 0.15, 0), (0, -2.0, 1.9), (0, -4.3, 0.4)], [0.34, 0.31, 0.22], seg=10), boom)
    shape('bh_boom_ram', 'steel', lambda s: s.tube([(-0.42, 0.1, -0.85), (-0.42, -1.5, 1.05)], [0.11, 0.11], seg=8).tube([(0.42, 0.1, -0.85), (0.42, -1.5, 1.05)], [0.11, 0.11], seg=8)
          .tube([(0, -2.1, 2.3), (0, -4.1, 1.15)], [0.09, 0.09], seg=8), boom)
    stick = empty('bh_stick', boom, at=(0, -4.3, 0.35))
    shape('bh_stick_arm', 'yellow', lambda s: s.tube([(0, 0.25, 0.25), (0, -0.55, -1.2), (0, -0.85, -2.7)], [0.24, 0.21, 0.17], seg=8), stick)
    bucket = empty('bh_bucket', stick, at=(0, -0.85, -2.7))

    def bk(s):
        w = 0.78
        s.box((-w, 0.1, -0.1), (w, 0.3, 0.62), bev=0.04)
        s.box((-w, -0.85, -0.42), (w, 0.22, -0.24), bev=0.04)
        s.tube([(-w, 0.2, -0.1), (-w, -0.25, -0.4), (-w, -0.82, -0.28)], [0.06, 0.06, 0.06], seg=6)
        s.box((-w - 0.06, -0.85, -0.42), (-w + 0.06, 0.3, 0.62)).box((w - 0.06, -0.85, -0.42), (w + 0.06, 0.3, 0.62))
    shape('bh_scoop', 'yellow', bk, bucket)
    shape('bh_teeth', 'steel', lambda s: [s.box((x - 0.08, -1.08, -0.42), (x + 0.08, -0.82, -0.28)) for x in (-0.55, -0.18, 0.18, 0.55)] and s, bucket)


def build_face_shovel(name, prefix, paint, electric):
    """A face shovel: a short boom up and forward, a stick that pushes the bucket up the face in front, and a
    bucket that opens forward. The electric one runs on a cable, coiled on a reel at the back."""
    r = model(name, width=12)
    crawlers(prefix, r, (-1.6, 1.6), -2.6, 2.6, 0.85, 1.1)
    shape(prefix + '_carbody', 'dark', lambda s: s.box((-1.2, -1.7, 0.5), (1.2, 1.7, 1.2), bev=0.08), r)
    shape(prefix + '_ring', 'steel', lambda s: s.cyl((0, 0, 1.28), 1.3, 0.16, seg=28), r)
    if electric:
        # the cable reel on the carbody and the cable trailing behind, over the floor
        shape(prefix + '_reel', 'steel', lambda s: s.cyl((0, 2.0, 0.95), 0.62, 0.9, axis=(1, 0, 0), seg=20).cyl((0, 2.0, 0.95), 0.75, 0.08, axis=(1, 0, 0), seg=20), r)
        shape(prefix + '_cable', 'cable', lambda s: s.tube([(0.3, 2.3, 0.5), (0.6, 2.9, 0.12), (1.2, 3.8, 0.07), (0.7, 5.0, 0.07), (-0.4, 6.0, 0.07), (-0.6, 7.4, 0.07), (0.2, 8.6, 0.07)],
                                                                [0.07] * 7, seg=6), r)
    house = empty(prefix + '_house', r, at=(0, 0, 1.36))
    big_house(prefix, house, paint, electric)
    boom = empty(prefix + '_boom', house, at=(0.25, -0.75, 1.1))
    shape(prefix + '_boom_arm', paint, lambda s: s.tube([(0, 0.2, -0.1), (0, -1.4, 1.35), (0, -2.6, 2.3)], [0.36, 0.32, 0.27], seg=10), boom)
    shape(prefix + '_boom_ram', 'steel', lambda s: s.tube([(-0.45, -0.35, -1.25), (-0.45, -1.45, 1.0)], [0.12, 0.12], seg=8).tube([(0.45, -0.35, -1.25), (0.45, -1.45, 1.0)], [0.12, 0.12], seg=8), boom)
    stick = empty(prefix + '_stick', boom, at=(0, -2.6, 2.3))
    shape(prefix + '_stick_arm', paint, lambda s: s.tube([(0, 0.2, 0.1), (0, -0.9, -0.85), (0, -1.5, -1.95)], [0.27, 0.25, 0.22], seg=8), stick)
    shape(prefix + '_crowd', 'steel', lambda s: s.tube([(-0.38, 0.6, 0.15), (-0.38, -0.9, -1.4)], [0.09, 0.09], seg=8).tube([(0.38, 0.6, 0.15), (0.38, -0.9, -1.4)], [0.09, 0.09], seg=8), stick)
    bucket = empty(prefix + '_bucket', stick, at=(0, -1.5, -1.95))

    def bk(s):
        # open forward and up: a back, a floor, two sides; the lip with its teeth in front
        w = 0.9
        s.box((-w, 0.2, -0.65), (w, 0.42, 0.75), bev=0.05)                 # back
        s.box((-w, -1.15, -0.72), (w, 0.4, -0.52), bev=0.05)               # floor
        s.box((-w - 0.08, -1.15, -0.72), (-w + 0.04, 0.42, 0.75), bev=0.03)
        s.box((w - 0.04, -1.15, -0.72), (w + 0.08, 0.42, 0.75), bev=0.03)
    shape(prefix + '_scoop', paint, bk, bucket)
    shape(prefix + '_teeth', 'steel', lambda s: [s.box((x - 0.09, -1.45, -0.7), (x + 0.09, -1.1, -0.54)) for x in (-0.66, -0.33, 0, 0.33, 0.66)] and s, bucket)


def build_bucketwheel():
    """A bucket-wheel excavator, in the class of the giants of the brown-coal pits: crawlers under a turntable,
    a long boom with the wheel on its end (spinning), a counterweight boom behind, a mast with stays, and a
    discharge conveyor. Origin at the turntable on the ground; the wheel boom points to -Y."""
    r = model('bucketwheel', width=16)
    crawlers('bw', r, (-2.1, 2.1), -3.4, -0.6, 1.3, 1.25)
    crawlers('bw_rear', r, (-2.1, 2.1), 0.6, 3.4, 1.3, 1.25)
    shape('bw_under', 'bwPaint', lambda s: s.box((-2.4, -2.9, 1.0), (2.4, 2.9, 1.9), bev=0.15).box((-1.4, -1.4, 1.9), (1.4, 1.4, 2.3), bev=0.1), r)
    shape('bw_ring', 'steel', lambda s: s.cyl((0, 0, 2.38), 1.7, 0.16, seg=32), r)
    house = empty('bw_house', r, at=(0, 0, 2.46))

    def deck(s):
        s.box((-2.0, -2.0, 0), (2.0, 3.2, 0.55), bev=0.08)                 # the turntable's deck
        s.box((-1.5, 0.2, 0.55), (1.5, 3.0, 2.3), bev=0.1)                 # machinery house
    shape('bw_deck', 'bwPaint', deck, house, bev=0.02)
    shape('bw_trim', 'orange', lambda s: s.box((-1.52, 0.18, 1.9), (1.52, 3.02, 2.05)).box((-2.02, -2.02, 0.4), (2.02, 3.22, 0.5)), house)
    shape('bw_house_rails', 'orange', lambda s: railing(s, [(-1.95, -1.95), (-1.95, 3.15), (1.95, 3.15), (1.95, -1.95)], 0.55, 1.0), house)

    def mast(s):
        top = (0, 0.6, 7.4)
        for x in (-1.3, 1.3):
            s.tube([(x, -0.6, 0.55), top], [0.14, 0.1], seg=8)
            s.tube([(x, 2.4, 0.55), top], [0.14, 0.1], seg=8)
        s.tube([(-1.3, 0.9, 3.2), (1.3, 0.9, 3.2)], [0.08, 0.08], seg=6)
        s.cyl(top, 0.32, 0.5, axis=(1, 0, 0), seg=14)
    shape('bw_mast', 'bwPaint', mast, house)
    # stays from the top of the mast to the wheel boom's end and to the counterweight
    shape('bw_stays', 'steel', lambda s: s.tube([(0, 0.6, 7.4), (0.0, -10.0, 4.2)], [0.045, 0.045], seg=6).tube([(0, 0.6, 7.4), (0.0, 9.2, 4.0)], [0.045, 0.045], seg=6)
          .tube([(0.15, 0.6, 7.4), (0.55, -6.0, 2.9)], [0.04, 0.04], seg=6).tube([(-0.15, 0.6, 7.4), (-0.55, -6.0, 2.9)], [0.04, 0.04], seg=6), house)

    def cw(s):
        for x in (-0.6, 0.6):
            s.tube([(x, 1.5, 0.9), (x, 8.6, 3.0)], [0.12, 0.12], seg=6)
            s.tube([(x, 1.5, 2.2), (x, 8.6, 3.6)], [0.1, 0.1], seg=6)
        for k in range(6):
            y = 2.2 + k * 1.1
            z0, z1 = 0.9 + (y - 1.5) * 2.1 / 7.1, 2.2 + (y - 1.5) * 1.4 / 7.1
            s.tube([(-0.6, y, z0), (0.6, y + 0.5, z1)], [0.06, 0.06], seg=5).tube([(0.6, y, z0), (-0.6, y + 0.5, z1)], [0.06, 0.06], seg=5)
    shape('bw_cwboom', 'bwPaint', cw, house)
    shape('bw_weight', 'dark', lambda s: s.box((-1.3, 8.0, 2.0), (1.3, 9.8, 4.1), bev=0.15), house)

    def discharge(s):
        s.tube([(-1.9, 0.6, 0.6), (-3.6, 3.5, 1.7), (-5.0, 6.0, 2.2)], [0.18, 0.16, 0.14], seg=6)
        s.box((-5.4, 5.6, 1.6), (-4.6, 6.6, 2.5), bev=0.06)
    shape('bw_discharge', 'bwPaint', discharge, house)
    shape('bw_discharge_belt', 'belt', lambda s: s.tube([(-1.9, 0.6, 0.85), (-3.6, 3.5, 1.95), (-5.0, 6.0, 2.45)], [0.12, 0.12, 0.12], seg=6), house)
    shape('bw_cab', 'bwPaint', lambda s: s.box((1.2, -1.95, 0.55), (2.1, -0.9, 1.65), bev=0.08), house)
    shape('bw_cab_glass', 'glass', lambda s: s.box((1.25, -1.98, 0.95), (2.05, -1.94, 1.55)).box((2.08, -1.85, 0.95), (2.12, -1.0, 1.55)), house)
    shape('bw_lamps', 'lamp', lambda s: s.box((-1.4, -2.03, 0.25), (-1.0, -1.99, 0.4)).box((1.0, -2.03, 0.25), (1.4, -1.99, 0.4)), house)
    shape('bw_beacon', 'orange', lambda s: s.cyl((0, 0.6, 7.75), 0.12, 0.2, seg=10), house)

    # The wheel boom: a lattice with a belt on top; it pitches at its root.
    boom = empty('bw_boom', house, at=(0, -1.8, 1.0))
    L, RISE = 8.4, 2.6

    def lattice(s):
        z = lambda d: d / L * RISE         # the boom rises toward the wheel: d metres out
        for x in (-0.65, 0.65):
            s.tube([(x, 0.2, -0.3), (x, -L, z(L) - 0.3)], [0.12, 0.11], seg=6)
            s.tube([(x, 0.2, 0.55), (x, -L, z(L) + 0.45)], [0.1, 0.09], seg=6)
        n = 8
        for k in range(n):
            d0, d1 = k * L / n, (k + 1) * L / n
            for x in (-0.65, 0.65):
                s.tube([(x, -d0, z(d0) - 0.3), (x, -d1, z(d1) + 0.45)], [0.05, 0.05], seg=5)
            s.tube([(-0.65, -d0, z(d0) + 0.5), (0.65, -d1, z(d1) + 0.5)], [0.045, 0.045], seg=5)
        s.box((-0.75, -L - 0.3, z(L) - 0.55), (0.75, -L + 0.6, z(L) + 0.6), bev=0.08)    # the head, carrying the wheel
    shape('bw_lattice', 'bwPaint', lattice, boom)
    shape('bw_belt', 'belt', lambda s: s.prism([(-0.45, 0.0, 0.62), (0.45, 0.0, 0.62), (0.45, 0.0, 0.7), (-0.45, 0.0, 0.7)], (0, -L, RISE), bev=0.0), boom)
    shape('bw_boom_cab', 'orange', lambda s: s.box((-1.45, -6.4, 2.2), (-0.72, -5.5, 3.1), bev=0.06), boom)
    shape('bw_boom_glass', 'glass', lambda s: s.box((-1.4, -6.43, 2.5), (-0.77, -6.39, 3.0)), boom)

    wheel_ = empty('bw_wheel', boom, at=(1.05, -L - 0.2, RISE + 0.05))
    R = 2.1

    def hub(s):
        s.cyl((0, 0, 0), 0.45, 0.5, axis=(1, 0, 0), seg=16)
        for k in range(10):
            a = 2 * math.pi * k / 10
            s.tube([(0, 0, 0), (0, math.sin(a) * (R - 0.25), math.cos(a) * (R - 0.25))], [0.08, 0.07], seg=5)
        ring = [(0, math.sin(2 * math.pi * k / 40) * (R - 0.15), math.cos(2 * math.pi * k / 40) * (R - 0.15)) for k in range(41)]
        s.tube([(-0.35,) + p[1:] for p in ring], [0.08] * 41, seg=6)
        s.tube([(0.35,) + p[1:] for p in ring], [0.08] * 41, seg=6)
    shape('bw_wheel_frame', 'orange', hub, wheel_)

    def buckets(s):
        for k in range(12):
            fr = Matrix.Rotation(2 * math.pi * k / 12, 4, 'X')
            s.box((-0.45, -0.38, R - 0.35), (0.45, 0.32, R + 0.25), bev=0.05, frame=fr)
    shape('bw_buckets', 'dark', buckets, wheel_)

    def teeth(s):
        for k in range(12):
            fr = Matrix.Rotation(2 * math.pi * k / 12, 4, 'X')
            for x in (-0.3, 0, 0.3):
                s.box((x - 0.06, -0.55, R + 0.05), (x + 0.06, -0.36, R + 0.25), bev=0.0, frame=fr)
    shape('bw_teeth', 'steel', teeth, wheel_)


# ---- Trucks ------------------------------------------------------------------------------------------------
def body_shell(s, y0, y1, w, h, floor=0.0, lip=0.35, rise=0.12, front=None):
    """A dump body: a floor from y0 (front) to y1 (the hinge end), sides rising toward the front, a front wall
    (`front` high, if it's taller than the sides) and a canopy lip reaching forward over the cab."""
    t = 0.09
    hw = front or h
    s.box((-w, y0, floor), (w, y1, floor + 0.12), bev=0.03)
    for x in (-w, w - t):
        s.prism([(x, y0, floor), (x, y1 + 0.02, floor + rise), (x, y1 + 0.05, floor + h * 0.82), (x, y0 - 0.08, floor + h)], (t, 0, 0), bev=0.02)
    s.box((-w, y0 - 0.1, floor), (w, y0 + 0.05, floor + hw + 0.1), bev=0.03)
    s.box((-w, y0 - lip, floor + hw), (w, y0 + 0.05, floor + hw + 0.12), bev=0.03)


def body_ribs(s, y0, y1, w, h, floor=0.0, n=4):
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        for x in (-w - 0.04, w):
            s.box((x, y - 0.05, floor + 0.15), (x + 0.04, y + 0.05, floor + h * 0.75), bev=0.01)


def build_tipper():
    r = model('tipper')
    R, W = 0.42, 0.3
    shape('tipper_chassis', 'dark', lambda s: s.box((-0.4, -2.55, 0.42), (0.4, 0.55, 0.7), bev=0.04), r)
    shape('tipper_cab', 'red', lambda s: s.box((-0.78, -2.75, 0.62), (0.78, -1.75, 1.75), bev=0.1).box((-0.75, -3.0, 0.55), (0.75, -2.6, 1.05), bev=0.08), r, bev=0.02)
    shape('tipper_glass', 'glass', lambda s: s.box((-0.66, -2.77, 1.2), (0.66, -2.73, 1.65)).box((-0.8, -2.55, 1.2), (-0.76, -1.95, 1.62)).box((0.76, -2.55, 1.2), (0.8, -1.95, 1.62)), r)
    shape('tipper_bumper', 'dark', lambda s: s.box((-0.8, -3.1, 0.4), (0.8, -2.92, 0.58), bev=0.03).box((-0.35, -3.02, 0.62), (0.35, -2.98, 0.95)), r)
    shape('tipper_lights', 'lamp', lambda s: s.box((-0.68, -3.03, 0.75), (-0.46, -2.98, 0.9)).box((0.46, -3.03, 0.75), (0.68, -2.98, 0.9)), r)
    shape('tipper_beacon', 'orange', lambda s: s.cyl((0, -2.2, 1.82), 0.08, 0.14, seg=10), r)
    shape('tipper_guards', 'dark', lambda s: [s.box((x - 0.2, y - 0.5, 0.78), (x + 0.2, y + 0.5, 0.86)) for x in (-0.66, 0.66) for y in (-2.0, 0.0)] and s, r)
    for name, x, y in (('FL', -0.66, -2.0), ('FR', 0.66, -2.0), ('RL', -0.66, 0.0), ('RR', 0.66, 0.0)):
        wheel(f'tipper_wheel{name}', r, (x, y, R), R, W, hub='yellow', lugs=10)
    body = empty('tipper_body', r, at=(0, 0.6, 0.86))

    def b(s):
        body_shell(s, -2.25, 0.0, 0.82, 0.62, lip=0.25)
        body_ribs(s, -2.25, 0.0, 0.82, 0.62, n=3)
    shape('tipper_bin', 'yellow', b, body)
    dirt('tipper_dirt', body, (0, -1.1, 0.25), (0.72, 1.05, 0.42), 11)


def build_hauler():
    # The front half: cab, engine and the front axle.
    r = model('hauler_front')
    R, W = 0.56, 0.44
    shape('hauler_hitch', 'dark', lambda s: s.box((-0.38, -0.55, 0.45), (0.38, 0.12, 0.85), bev=0.05).cyl((0, 0, 0.65), 0.2, 0.5, seg=12), r)
    shape('hauler_frontframe', 'dark', lambda s: s.box((-0.45, -2.25, 0.5), (0.45, -0.4, 0.85), bev=0.04), r)

    def hood(s):
        s.box((-0.78, -2.2, 0.72), (0.78, -1.05, 1.4), bev=0.1)
        s.prism([(-0.78, -2.2, 1.4), (-0.78, -1.05, 1.4), (-0.78, -1.05, 1.55), (-0.78, -1.9, 1.5)], (1.56, 0, 0), bev=0.04)
        s.box((-0.75, -1.15, 0.95), (0.75, -0.25, 2.25), bev=0.1)                 # the cab
        for x in (-0.82, 0.82):                                                    # wheel arches
            s.box((x - 0.27, -1.95, 1.08), (x + 0.27, -0.75, 1.18), bev=0.04)
    shape('hauler_paint', 'yellow', hood, r, bev=0.02)
    shape('hauler_roof', 'white', lambda s: s.box((-0.8, -1.2, 2.22), (0.8, -0.2, 2.34), bev=0.04), r)
    shape('hauler_glass', 'glass', lambda s: s.box((-0.64, -1.17, 1.55), (0.64, -1.13, 2.12)).box((-0.77, -1.05, 1.5), (-0.73, -0.35, 2.1)).box((0.73, -1.05, 1.5), (0.77, -0.35, 2.1)), r)
    shape('hauler_grille', 'dark', lambda s: s.box((-0.58, -2.24, 0.8), (0.58, -2.18, 1.3)).box((-0.88, -2.42, 0.48), (0.88, -2.15, 0.68), bev=0.03), r)
    shape('hauler_lights', 'lamp', lambda s: s.box((-0.72, -2.25, 1.05), (-0.6, -2.2, 1.25)).box((0.6, -2.25, 1.05), (0.72, -2.2, 1.25)).box((-0.5, -1.22, 2.18), (-0.35, -1.18, 2.26)).box((0.35, -1.22, 2.18), (0.5, -1.18, 2.26)), r)
    shape('hauler_extras', 'dark', lambda s: s.cyl((0.55, -1.25, 1.75), 0.06, 0.7, seg=8).box((-1.0, -1.15, 1.75), (-0.92, -1.05, 2.0)).box((0.92, -1.15, 1.75), (1.0, -1.05, 2.0))
          .box((-0.95, -1.12, 1.9), (-0.75, -1.08, 1.93)).box((0.75, -1.12, 1.9), (0.95, -1.08, 1.93)), r)
    shape('hauler_beacon', 'orange', lambda s: s.cyl((0.4, -0.5, 2.42), 0.08, 0.14, seg=10), r)
    for name, x in (('FL', -0.84), ('FR', 0.84)):
        wheel(f'hauler_wheel{name}', r, (x, -1.45, R), R, W, hub='yellow')

    # The rear half: two axles on a bogie and the body.
    r = model('hauler_rear')
    shape('hauler_rearframe', 'dark', lambda s: s.box((-0.36, -0.15, 0.5), (0.36, 3.3, 0.86), bev=0.04).box((-0.28, -0.3, 0.48), (0.28, 0.2, 0.82), bev=0.04)
          .box((-1.0, 1.6, 0.62), (1.0, 3.05, 0.72)), r)
    for name, x, y in (('ML', -0.84, 1.75), ('MR', 0.84, 1.75), ('RL', -0.84, 2.9), ('RR', 0.84, 2.9)):
        wheel(f'hauler_wheel{name}', r, (x, y, R), R, W, hub='yellow')
    shape('hauler_tail', 'redlamp', lambda s: s.box((-0.85, 3.3, 0.75), (-0.65, 3.36, 0.88)).box((0.65, 3.3, 0.75), (0.85, 3.36, 0.88)), r)
    body = empty('hauler_body', r, at=(0, 3.3, 1.0))

    def b(s):
        body_shell(s, -3.35, 0.0, 0.98, 1.05, lip=0.45, rise=0.18)
        body_ribs(s, -3.35, 0.0, 0.98, 1.05, n=4)
    shape('hauler_bin', 'yellow', b, body)
    dirt('hauler_dirt', body, (0, -1.6, 0.32), (0.9, 1.6, 0.6), 12)


def build_rigid():
    r = model('rigid')
    R, W = 0.72, 0.5
    shape('rigid_frame', 'dark', lambda s: s.box((-0.55, -3.9, 0.65), (0.55, 0.7, 1.15), bev=0.05), r)

    def paint(s):
        s.box((-0.85, -4.25, 0.85), (0.85, -3.15, 2.0), bev=0.1)                 # engine
        s.box((-1.35, -4.3, 2.0), (1.35, -2.75, 2.12), bev=0.03)                 # the deck
        s.box((-1.3, -3.75, 2.12), (-0.25, -2.8, 3.15), bev=0.08)                # cab, on the left
        for x in (-1.0, 1.0):
            s.box((x - 0.4, -3.55, 1.6), (x + 0.4, -2.25, 1.7), bev=0.04)       # front arches
    shape('rigid_paint', 'yellow', paint, r, bev=0.02)
    shape('rigid_glass', 'glass', lambda s: s.box((-1.2, -3.78, 2.55), (-0.35, -3.74, 3.05)).box((-1.33, -3.6, 2.5), (-1.29, -2.95, 3.05)), r)
    shape('rigid_grille', 'dark', lambda s: s.box((-0.65, -4.29, 0.95), (0.65, -4.23, 1.85)).box((-1.05, -4.5, 0.6), (1.05, -4.2, 0.85), bev=0.03)
          .box((0.4, -4.45, 0.85), (0.55, -4.35, 2.0)).box((0.3, -4.5, 0.95), (0.65, -4.44, 1.0)).box((0.3, -4.5, 1.4), (0.65, -4.44, 1.45))
          .box((-1.36, -4.3, 2.12), (1.36, -4.24, 2.5)).cyl((0.9, -3.0, 2.5), 0.07, 0.8, seg=8), r)
    shape('rigid_lights', 'lamp', lambda s: s.box((-0.8, -4.32, 1.55), (-0.62, -4.27, 1.8)).box((0.62, -4.32, 1.55), (0.8, -4.27, 1.8)), r)
    shape('rigid_beacon', 'orange', lambda s: s.cyl((-0.75, -3.0, 3.25), 0.09, 0.16, seg=10), r)
    for name, x, y in (('FL', -1.0, -2.9), ('FR', 1.0, -2.9), ('RL', -0.75, 0.0), ('RR', 0.75, 0.0), ('RL2', -1.27, 0.0), ('RR2', 1.27, 0.0)):
        wheel(f'rigid_wheel{name}', r, (x, y, R), R, W if '2' not in name else W * 0.9, hub='yellow')
    body = empty('rigid_body', r, at=(0, 1.05, 1.35))

    def b(s):
        body_shell(s, -3.85, 0.0, 1.4, 1.35, lip=1.25, rise=0.3, front=2.05)
        body_ribs(s, -3.85, 0.0, 1.4, 1.35, n=4)
    shape('rigid_bin', 'yellow', b, body)
    shape('rigid_tail', 'redlamp', lambda s: s.box((-1.2, 0.02, 0.3), (-0.95, 0.08, 0.45)).box((0.95, 0.02, 0.3), (1.2, 0.08, 0.45)), body)
    dirt('rigid_dirt', body, (0, -1.9, 0.42), (1.3, 1.85, 0.8), 13)


def build_loader():
    r = model('loader')
    R, W = 0.55, 0.46
    shape('loader_frame', 'dark', lambda s: s.box((-0.45, -1.5, 0.5), (0.45, 1.9, 0.9), bev=0.05), r)

    def paint(s):
        s.box((-0.85, 0.25, 0.75), (0.85, 1.95, 1.55), bev=0.1)                 # engine, at the back
        s.box((-0.72, -0.45, 0.85), (0.72, 0.4, 2.3), bev=0.1)                  # cab
        s.box((-0.9, 1.75, 0.55), (0.9, 2.1, 1.1), bev=0.06)                   # counterweight
        for x in (-0.84, 0.84):
            for y in (-1.0, 1.1):
                s.box((x - 0.26, y - 0.55, 1.12), (x + 0.26, y + 0.55, 1.2), bev=0.03)
    shape('loader_paint', 'yellow', paint, r, bev=0.02)
    shape('loader_roof', 'white', lambda s: s.box((-0.78, -0.5, 2.28), (0.78, 0.45, 2.38), bev=0.04), r)
    shape('loader_glass', 'glass', lambda s: s.box((-0.62, -0.47, 1.4), (0.62, -0.43, 2.2)).box((-0.74, -0.35, 1.4), (-0.7, 0.3, 2.2)).box((0.7, -0.35, 1.4), (0.74, 0.3, 2.2)), r)
    shape('loader_beacon', 'orange', lambda s: s.cyl((0, 0.2, 2.46), 0.08, 0.14, seg=10), r)
    for name, x, y in (('FL', -0.84, -1.0), ('FR', 0.84, -1.0), ('RL', -0.84, 1.1), ('RR', 0.84, 1.1)):
        wheel(f'loader_wheel{name}', r, (x, y, R), R, W, hub='yellow')
    arm = empty('loader_arm', r, at=(0, -0.55, 1.25))
    shape('loader_arms', 'yellow', lambda s: s.tube([(-0.5, 0, 0), (-0.5, -0.9, -0.15), (-0.5, -1.6, -0.75)], [0.09, 0.08, 0.08], seg=6)
          .tube([(0.5, 0, 0), (0.5, -0.9, -0.15), (0.5, -1.6, -0.75)], [0.09, 0.08, 0.08], seg=6).box((-0.5, -0.9, -0.22), (0.5, -0.75, -0.08)), arm)
    shape('loader_rams', 'steel', lambda s: s.tube([(-0.32, 0.25, -0.45), (-0.32, -0.8, -0.2)], [0.05, 0.05], seg=8).tube([(0.32, 0.25, -0.45), (0.32, -0.8, -0.2)], [0.05, 0.05], seg=8), arm)
    bucket = empty('loader_bucket', arm, at=(0, -1.6, -0.75))

    def bk(s):
        s.box((-1.0, 0.05, -0.1), (1.0, 0.16, 0.6), bev=0.03)
        s.box((-1.0, -0.6, -0.2), (1.0, 0.12, -0.1), bev=0.03)
        s.box((-1.04, -0.6, -0.2), (-0.96, 0.16, 0.6)).box((0.96, -0.6, -0.2), (1.04, 0.16, 0.6))
    shape('loader_scoop', 'yellow', bk, bucket)
    shape('loader_edge', 'steel', lambda s: s.box((-1.0, -0.72, -0.2), (1.0, -0.58, -0.14)), bucket)
    dirt('loader_dirt', bucket, (0, -0.25, 0.05), (0.85, 0.32, 0.25), 14)


def build_drill():
    r = model('drill_rig')

    def tracks(s):
        for x in (-0.65, 0.65):
            s.box((x - 0.24, -1.2, 0.02), (x + 0.24, 1.0, 0.46), bev=0.13)
    shape('drill_tracks', 'rubber', tracks, r, bev=0.03)
    shape('drill_paint', 'yellow', lambda s: s.box((-0.8, -0.6, 0.48), (0.8, 1.1, 1.2), bev=0.08).box((-0.75, -0.5, 1.2), (0.05, 0.35, 2.15), bev=0.08), r, bev=0.02)
    shape('drill_glass', 'glass', lambda s: s.box((-0.68, -0.52, 1.55), (-0.02, -0.48, 2.05)), r)
    shape('drill_mast', 'red', lambda s: s.box((0.3, -1.35, 0.45), (0.6, -1.05, 4.6), bev=0.03).box((0.25, -1.4, 0.4), (0.65, -0.6, 0.55)).tube([(0.45, -0.7, 0.6), (0.45, -1.05, 3.0)], [0.05, 0.05], seg=8), r)
    head = empty('drill_head', r, at=(0.45, -1.2, 3.6))
    shape('drill_motor', 'dark', lambda s: s.box((-0.22, -0.22, -0.3), (0.22, 0.22, 0.3), bev=0.05), head)
    rod = empty('drill_rod', head, at=(0, -0.05, -0.3))
    shape('drill_steel', 'steel', lambda s: s.cyl((0, 0, -1.6), 0.05, 3.2, seg=8).box((-0.08, -0.02, -0.6), (0.08, 0.02, -0.4)), rod)


# ---- The wash plant ----------------------------------------------------------------------------------------
def legs(s, pts, z1, r=0.06):
    for x, y in pts:
        s.box((x - r, y - r, 0), (x + r, y + r, z1))
    return s


def build_plant():
    # The first plant: a wooden sluice box on trestles with a tub at the top end. Origin under the tub; the run
    # goes toward +Y and down.
    r = model('sluice_box')
    shape('sbox_legs', 'woodDark', lambda s: legs(s, [(-0.45, -0.4), (0.45, -0.4), (-0.45, 0.4), (0.45, 0.4)], 1.0).box((-0.5, -0.45, 0.4), (0.5, 0.45, 0.48))
          .box((-0.35, 2.4, 0), (-0.27, 2.5, 0.62)).box((0.27, 2.4, 0), (0.35, 2.5, 0.62)), r)
    shape('sbox_tub', 'wood', lambda s: s.box((-0.55, -0.5, 1.0), (0.55, 0.5, 1.1)).box((-0.55, -0.5, 1.0), (-0.47, 0.5, 1.6)).box((0.47, -0.5, 1.0), (0.55, 0.5, 1.6))
          .box((-0.55, -0.5, 1.0), (0.55, -0.42, 1.6)).box((-0.55, 0.42, 1.0), (0.55, 0.5, 1.25)), r, bev=0.01)
    trough = [(-0.3, 0.45, 1.02), (-0.3, 2.9, 0.58), (-0.3, 2.9, 0.78), (-0.3, 0.45, 1.24)]

    def tr(s):
        s.prism([(x, y, z - 0.06) for x, y, z in [(-0.3, 0.45, 1.06), (-0.3, 2.9, 0.62), (-0.3, 2.9, 0.68), (-0.3, 0.45, 1.12)]], (0.6, 0, 0))
        for x in (-0.33, 0.27):
            s.prism([(x, y, z) for _, y, z in trough], (0.06, 0, 0))
    shape('sbox_trough', 'wood', tr, r)
    shape('sbox_riffles', 'dark', lambda s: [s.box((-0.27, 0.6 + i * 0.3, 1.04 - i * 0.054), (0.27, 0.64 + i * 0.3, 1.08 - i * 0.054)) for i in range(8)] and s, r)
    shape('sbox_water', 'water', lambda s: s.prism([(-0.27, 0.45, 1.075), (-0.27, 2.9, 0.635), (0.27, 2.9, 0.635), (0.27, 0.45, 1.075)], (0, 0, 0.012)), r)

    # The feed hopper: trucks tip on the stockpile, the loader fills this. Origin in the middle under it.
    r = model('hopper')
    shape('hopper_legs', 'steel', lambda s: legs(s, [(-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)], 1.5, 0.08).box((-1.0, -1.0, 1.0), (1.0, 1.0, 1.1)), r)

    def bin_(s):
        s.lathe([(0.45, 1.35), (0.5, 1.45), (1.55, 2.55), (1.6, 2.7), (1.45, 2.7), (0.4, 1.5)], seg=4)
    o = shape('hopper_bin', 'plant', bin_, r)
    o.rotation_euler.z = math.pi / 4
    shape('hopper_grizzly', 'dark', lambda s: [s.cyl((x, 0, 2.66), 0.04, 2.1, axis=(0, 1, 0), seg=6) for x in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75)] and s, r)
    shape('hopper_rail', 'yellow', lambda s: s.box((-1.15, 1.1, 2.7), (1.15, 1.16, 3.4)).box((-1.15, 1.1, 3.35), (1.15, 1.25, 3.42)), r)
    shape('hopper_feeder', 'dark', lambda s: s.box((-0.4, -0.4, 1.0), (0.4, 1.4, 1.35), bev=0.03), r)

    # A metre of conveyor along +Y, belt on top at 0.25 above its origin (posts under it are separate).
    r = model('conveyor')
    shape('conv_frame', 'plant', lambda s: s.box((-0.42, 0, 0), (-0.36, 1.0, 0.2)).box((0.36, 0, 0), (0.42, 1.0, 0.2)), r)
    shape('conv_belt', 'rubber', lambda s: s.box((-0.34, 0, 0.18), (0.34, 1.0, 0.24)), r)
    shape('conv_idlers', 'steel', lambda s: s.cyl((0, 0.5, 0.14), 0.06, 0.72, axis=(1, 0, 0), seg=8), r)
    r = model('post')
    shape('post_steel', 'steel', lambda s: s.box((-0.06, -0.06, 0), (0.06, 0.06, 1.0)).box((-0.4, -0.05, 0.94), (0.4, 0.05, 1.0)), r)

    # The trommel: a turning drum that washes and screens. Origin under the feed end; the drum runs to +Y.
    r = model('trommel')
    shape('trommel_frame', 'plant', lambda s: legs(s, [(-0.9, 0.2), (0.9, 0.2), (-0.9, 3.4), (0.9, 3.4)], 1.0, 0.09).box((-1.0, 0.1, 0.9), (1.0, 3.5, 1.05))
          .box((-0.95, 0.1, 1.05), (-0.85, 3.5, 1.3)).box((0.85, 0.1, 1.05), (0.95, 3.5, 1.3)), r)
    shape('trommel_rollers', 'dark', lambda s: [s.cyl((x, y, 1.12), 0.12, 0.2, axis=(0, 1, 0), seg=10) for x in (-0.6, 0.6) for y in (0.6, 3.0)] and s, r)
    drum = empty('trommel_drum', r, at=(0, 1.8, 1.95))

    def dr(s):
        s.cyl((0, 0, 0), 0.8, 3.4, axis=(0, 1, 0), seg=24)
        for y in (-1.45, -0.5, 0.5, 1.45):
            s.cyl((0, y, 0), 0.86, 0.12, axis=(0, 1, 0), seg=24)
    shape('trommel_shell', 'steel', dr, drum)
    shape('trommel_bars', 'dark', lambda s: [s.box((-0.05, -1.7, 0.78), (0.05, 1.7, 0.86), frame=Matrix.Rotation(2 * math.pi * k / 6, 4, 'Y')) for k in range(6)] and s, drum)
    shape('trommel_spray', 'trim', lambda s: s.tube([(0.5, 0.0, 3.0), (0.5, 3.6, 3.0)], [0.05, 0.05], seg=8).box((0.42, 0.0, 1.0), (0.58, 0.1, 3.0)), r)
    shape('trommel_chute', 'plant', lambda s: s.prism([(-0.6, -0.6, 2.7), (-0.6, 0.3, 2.2), (-0.6, 0.3, 2.5), (-0.6, -0.6, 3.0)], (1.2, 0, 0)), r)

    # A vibrating screen: the deck shakes. Origin under its high end; it slopes down toward +Y.
    r = model('screen')
    shape('screen_frame', 'plant', lambda s: legs(s, [(-0.8, 0.1), (0.8, 0.1), (-0.8, 2.3), (0.8, 2.3)], 1.6, 0.08).box((-0.9, 0.0, 1.0), (0.9, 2.4, 1.1)), r)
    deck = empty('screen_deck', r, at=(0, 1.2, 1.7))

    def dk(s):
        s.prism([(-0.85, -1.2, 0.35), (-0.85, 1.2, -0.25), (-0.85, 1.2, 0.2), (-0.85, -1.2, 0.8)], (0.1, 0, 0))
        s.prism([(0.75, -1.2, 0.35), (0.75, 1.2, -0.25), (0.75, 1.2, 0.2), (0.75, -1.2, 0.8)], (0.1, 0, 0))
        s.prism([(-0.75, -1.2, 0.35), (-0.75, 1.2, -0.25), (-0.75, 1.2, -0.18), (-0.75, -1.2, 0.42)], (1.5, 0, 0))
    shape('screen_box', 'plant', dk, deck)
    shape('screen_mesh', 'dark', lambda s: [s.box((-0.75, -1.15 + i * 0.29, 0.42 - i * 0.073), (0.75, -1.1 + i * 0.29, 0.46 - i * 0.073)) for i in range(8)] and s, deck)
    shape('screen_motor', 'dark', lambda s: s.cyl((1.0, 0, 0.3), 0.2, 0.3, axis=(1, 0, 0), seg=12), deck)

    # A long sluice run: riffles and running water. Origin under its high end; it runs down toward +Y.
    r = model('sluice_run')
    L, z0, z1 = 4.0, 1.25, 0.6
    shape('srun_legs', 'steel', lambda s: legs(legs(legs(s, [(-0.45, 0.2), (0.45, 0.2)], 1.15, 0.05), [(-0.45, 2.0), (0.45, 2.0)], 0.9, 0.05), [(-0.45, 3.8), (0.45, 3.8)], 0.6, 0.05)
          .box((-0.5, 0.15, 1.12), (0.5, 0.25, 1.2)).box((-0.5, 1.95, 0.86), (0.5, 2.05, 0.94)).box((-0.5, 3.75, 0.55), (0.5, 3.85, 0.63)), r)

    def run_(s):
        s.prism([(-0.45, 0, z0), (-0.45, L, z1), (-0.45, L, z1 + 0.06), (-0.45, 0, z0 + 0.06)], (0.9, 0, 0))
        for x in (-0.5, 0.44):
            s.prism([(x, 0, z0), (x, L, z1), (x, L, z1 + 0.3), (x, 0, z0 + 0.3)], (0.06, 0, 0))
    shape('srun_trough', 'steel', run_, r)
    shape('srun_riffles', 'dark', lambda s: [s.box((-0.44, 0.2 + i * 0.32, z0 + 0.06 - (z0 - z1) * (0.2 + i * 0.32) / L), (0.44, 0.24 + i * 0.32, z0 + 0.11 - (z0 - z1) * (0.2 + i * 0.32) / L)) for i in range(12)] and s, r)
    shape('srun_water', 'water', lambda s: s.prism([(-0.44, 0, z0 + 0.09), (-0.44, L, z1 + 0.09), (0.44, L, z1 + 0.09), (0.44, 0, z0 + 0.09)], (0, 0, 0.012)), r)

    r = model('water_tank')
    shape('tank_shell', 'green', lambda s: s.cyl((0, 0, 1.15), 1.3, 2.2, seg=28).cyl((0, 0, 2.3), 1.0, 0.15, seg=28, r2=0.2), r)
    shape('tank_bands', 'dark', lambda s: s.cyl((0, 0, 0.6), 1.32, 0.06, seg=28).cyl((0, 0, 1.6), 1.32, 0.06, seg=28).box((-1.35, -0.15, 0.0), (-1.25, 0.15, 2.3)), r)
    shape('tank_ladder', 'yellow', lambda s: s.box((1.3, -0.25, 0), (1.36, -0.2, 2.5)).box((1.3, 0.2, 0), (1.36, 0.25, 2.5)), r)

    r = model('pump')
    shape('pump_base', 'dark', lambda s: s.box((-0.5, -0.35, 0), (0.5, 0.35, 0.15)), r)
    shape('pump_body', 'trim', lambda s: s.cyl((-0.15, 0, 0.42), 0.25, 0.5, axis=(1, 0, 0), seg=14).cyl((0.3, 0, 0.42), 0.2, 0.3, axis=(0, 0, 1), seg=14), r)

    r = model('gold_room')
    shape('groom_walls', 'concrete', lambda s: s.box((-1.4, -1.1, 0), (1.4, 1.1, 2.3), bev=0.04), r)
    shape('groom_roof', 'steel', lambda s: s.box((-1.55, -1.25, 2.3), (1.55, 1.25, 2.42), bev=0.03), r)
    shape('groom_door', 'dark', lambda s: s.box((-0.4, -1.13, 0), (0.4, -1.08, 1.9)), r)
    shape('groom_stripe', 'yellow', lambda s: s.box((-1.41, -1.11, 2.0), (1.41, 1.11, 2.12)).box((0.6, -1.13, 1.3), (1.2, -1.09, 1.75)), r)
    shape('groom_bars', 'dark', lambda s: [s.box((x - 0.02, -1.14, 1.3), (x + 0.02, -1.1, 1.75)) for x in (0.7, 0.85, 1.0, 1.15)] and s, r)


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




# ---- Buildings and bits around the site ----------------------------------------------------------------------
def build_buildings():
    r = model('workshop')
    W, D, H = 3.2, 2.6, 3.4
    shape('ws_walls', 'steel', lambda s: s.box((-W, -D, 0), (W, D, H), bev=0.05), r)
    shape('ws_roof', 'trim', lambda s: s.prism([(-W - 0.2, -D - 0.2, H), (-W - 0.2, D + 0.2, H), (-W - 0.2, 0, H + 1.0)], (2 * W + 0.4, 0, 0), bev=0.03), r)
    shape('ws_door', 'dark', lambda s: s.box((-2.2, -D - 0.04, 0), (0.6, -D + 0.02, 2.8)), r)
    shape('ws_slats', 'steel', lambda s: [s.box((-2.15, -D - 0.06, 0.2 + i * 0.32), (0.55, -D - 0.03, 0.26 + i * 0.32)) for i in range(8)] and s, r)
    shape('ws_stripe', 'yellow', lambda s: s.box((-2.3, -D - 0.05, 2.8), (0.7, -D + 0.01, 2.95)), r)
    shape('ws_window', 'glass', lambda s: s.box((1.3, -D - 0.04, 1.4), (2.6, -D + 0.02, 2.3)), r)
    shape('ws_door2', 'trim', lambda s: s.box((1.5, -D - 0.04, 0), (2.4, -D + 0.02, 1.1)), r)

    r = model('fuel_tank')
    shape('fuel_saddles', 'dark', lambda s: s.box((-1.3, -0.6, 0), (-1.0, 0.6, 0.6)).box((1.0, -0.6, 0), (1.3, 0.6, 0.6)), r)
    shape('fuel_shell', 'white', lambda s: s.cyl((0, 0, 1.05), 0.75, 3.2, axis=(1, 0, 0), seg=24), r)
    shape('fuel_band', 'red', lambda s: s.cyl((0, 0, 1.05), 0.77, 0.4, axis=(1, 0, 0), seg=24), r)
    shape('fuel_pump', 'red', lambda s: s.box((1.9, -0.3, 0), (2.4, 0.3, 1.4), bev=0.05), r)
    shape('fuel_hose', 'dark', lambda s: s.tube([(1.9, -0.2, 1.1), (1.75, -0.4, 0.6), (1.85, -0.45, 0.2)], [0.03] * 3, seg=6), r)

    r = model('light_tower')
    shape('lt_trailer', 'yellow', lambda s: s.box((-0.55, -0.9, 0.35), (0.55, 0.9, 1.0), bev=0.06).box((-0.08, -1.6, 0.4), (0.08, -0.9, 0.5)), r)
    shape('lt_wheels', 'rubber', lambda s: s.cyl((-0.6, 0.2, 0.3), 0.3, 0.2, axis=(1, 0, 0), seg=14).cyl((0.6, 0.2, 0.3), 0.3, 0.2, axis=(1, 0, 0), seg=14), r)
    shape('lt_mast', 'steel', lambda s: s.box((-0.06, 0.4, 1.0), (0.06, 0.52, 5.2)).box((-0.8, 0.38, 5.1), (0.8, 0.54, 5.2)), r)
    shape('lt_lamps', 'lamp', lambda s: [s.box((x - 0.17, 0.25, 4.85 + dz), (x + 0.17, 0.35, 5.1 + dz)) for x in (-0.55, 0.55) for dz in (0, 0.32)] and s, r)

    r = model('portaloo')
    shape('loo_box', 'trim', lambda s: s.box((-0.55, -0.55, 0), (0.55, 0.55, 2.2), bev=0.05).box((-0.6, -0.6, 2.2), (0.6, 0.6, 2.32), bev=0.04), r)
    shape('loo_door', 'white', lambda s: s.box((-0.4, -0.57, 0.1), (0.4, -0.54, 2.0)), r)

    r = model('stake')
    shape('stake_wood', 'wood', lambda s: s.box((-0.04, -0.04, 0), (0.04, 0.04, 0.75), bev=0.01), r)
    shape('stake_flag', 'orange', lambda s: s.box((-0.05, -0.05, 0.6), (0.05, 0.05, 0.75)).box((0.04, -0.01, 0.6), (0.3, 0.01, 0.72)), r)

    r = model('cone')
    shape('cone_body', 'orange', lambda s: s.cyl((0, 0, 0.3), 0.15, 0.56, r2=0.03, seg=14).box((-0.22, -0.22, 0), (0.22, 0.22, 0.05)), r)
    shape('cone_band', 'white', lambda s: s.cyl((0, 0, 0.34), 0.112, 0.1, r2=0.096, seg=14), r)

    r = model('barrier')
    shape('barrier_concrete', 'concrete', lambda s: s.prism([(-0.9, -0.3, 0), (-0.9, 0.3, 0), (-0.9, 0.12, 0.3), (-0.9, 0.08, 0.75), (-0.9, -0.08, 0.75), (-0.9, -0.12, 0.3)], (1.8, 0, 0), bev=0.02), r)


build_miner()
build_tools()
build_excavator()
build_backhoe()
build_face_shovel('shovel', 'fs', 'shovelPaint', False)
build_face_shovel('eshovel', 'es', 'ePaint', True)
build_bucketwheel()
build_tipper()
build_hauler()
build_rigid()
build_loader()
build_drill()
build_plant()
build_office()
build_buildings()
build_scenery()

# Light and wear, baked into vertex colours.
K.bake_shading(ao_dist=0.6, ao_rays=24, ao=0.7, edge=0.22, grime=0.1, grime_scale=1.6, base=0.92)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
K.export_glb(OUT)
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
