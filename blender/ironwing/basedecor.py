"""Ironwing's army base decoration (docs/IRONWING.md, "The ground in the units' style").

Stamps: props seen from above with the shadow they cast, rendered at kit.GPX pixels a unit into
games/ironwing/sprites/ground/<name>.png. The game draws them into the ground's strips once (render/regions/
basedecor.js): decoration, not enemies, so they cost nothing per frame and can't be shot. They are never turned
or mirrored, so their light and shadow always come from the top left like the units'; what's needed both ways
(a barrier along a side and along an end) is rendered both ways.

Each stamp is built around its own middle, then moved by its OFFSET so it and its shadow (down and to the right)
fit the picture; render/regions/basedecor.js has the same sizes and offsets in STAMPS.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/basedecor.py [name ...]
Saves blender/ironwing/basedecor.blend with every stamp side by side.

About 2 units a metre (the buildings on a base are smaller than that, the units larger): a truck is 15 units.
Colours of the army (khaki, olive, sand) and of things that are just there (concrete, rust-red containers).
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

M = {}


def materials():
    M.update({
        'sand': K.mat('d_sand', '#c9b48a', 0.95),
        'mesh': K.mat('d_mesh', '#9b916f', 0.8),
        'earth': K.mat('d_earth', '#b39a70', 0.95),
        'olive': K.mat('d_olive', 'olive', 0.7),
        'khaki': K.mat('d_khaki', 'khaki', 0.7),
        'khaki_dark': K.mat('d_khaki_dark', 'khaki_dark', 0.75),
        'canvas': K.mat('d_canvas', '#7c7a52', 0.9),
        'concrete': K.mat('d_concrete', '#b2ac9c', 0.85),
        'roof': K.mat('d_roof', '#9ea294', 0.5, metal=0.3),
        'rust': K.mat('d_rust', '#8e4a34', 0.6, metal=0.2),
        'tan': K.mat('d_tan', '#b8a374', 0.6, metal=0.2),
        'green': K.mat('d_green', '#5d6a4c', 0.6, metal=0.2),
        'steel': K.mat('d_steel', 'steel', 0.4, metal=0.6),
        'dark': K.mat('d_dark', '#2a2724', 0.8),
        'glass': K.mat('d_glass', '#2d4450', 0.15, metal=0.2),
        'wood': K.mat('d_wood', '#a07c4e', 0.9),
        'white': K.mat('d_white', 'white', 0.6),
        'orange': K.mat('d_orange', '#e0702a', 0.7),
        'red': K.mat('d_red', 'red', 0.6),
        'tank': K.mat('d_tankbody', '#c9ccc6', 0.4, metal=0.4),
    })
    ribbed(M['roof'], 1.2, 'X')
    for k in ('rust', 'tan', 'green'):
        ribbed(M[k], 1.0, 'X')


def ribbed(m, period, axis):
    """Corrugation: light and dark bands across `axis` every `period` units (a roof, a container's sides)."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = axis
    w.inputs['Scale'].default_value = math.tau / (20 * period)  # Blender's bands: sin(20 * scale * x)
    w.inputs['Distortion'].default_value = 0
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    base = tuple(b.inputs['Base Color'].default_value)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.22
    mix.inputs[6].default_value = base
    nt.links.new(w.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs['Base Color'])


def basket(x, y, s, h):
    """One HESCO basket: wire mesh round packed sand, the sand a little lower than the mesh's top."""
    K.box('hesco', (x - s / 2, x + s / 2), (y - s / 2, y + s / 2), (0, h), M['mesh'], bevel=0.05)
    K.box('hesco_sand', (x - s / 2 + 0.2, x + s / 2 - 0.2), (y - s / 2 + 0.2, y + s / 2 - 0.2), (h - 0.3, h + 0.02), M['sand'], bevel=0.15)


# ---- The stamps: each builds around (0, 0) and returns nothing; STAMPS gives its picture and offset -----------
def hescoH():
    """Four HESCO baskets in a row along X: the base's wall along its ends."""
    for i in range(4):
        basket(-4.8 + i * 3.2, 0, 3.2, 3.0)


def hescoV():
    """Four HESCO baskets in a row along Y: the base's wall along its sides."""
    for i in range(4):
        basket(0, -4.8 + i * 3.2, 3.2, 3.0)


def tower():
    """A watchtower: four legs, a platform with a sandbag parapet, a sloping tin roof."""
    for sx in (-2.6, 2.6):
        for sy in (-2.6, 2.6):
            K.cyl('leg', (sx, sy, 0), (sx * 0.85, sy * 0.85, 7.0), 0.25, M['wood'], seg=6)
    K.box('floor', (-3.2, 3.2), (-3.2, 3.2), (6.8, 7.2), M['wood'], bevel=0.05)
    for a in range(4):
        ang = a * math.pi / 2
        for k in range(3):
            t = -2.2 + k * 2.2
            x, y = 2.9 * math.cos(ang) - t * math.sin(ang), 2.9 * math.sin(ang) + t * math.cos(ang)
            K.sandbag('bag', x, y, ang + math.pi / 2, (2.3, 0.9, 0.7), M['sand'], z=7.2)
    for sx in (-2.8, 2.8):
        for sy in (-2.8, 2.8):
            K.cyl('post', (sx * 0.85, sy * 0.85, 7.2), (sx * 0.85, sy * 0.85, 9.2), 0.15, M['wood'], seg=6)
    K.prism('roof', [(-2.6, -2.6, 9.0), (2.6, -2.6, 9.0), (2.6, 2.6, 9.5), (-2.6, 2.6, 9.5)],
                [(-2.6, -2.6, 9.15), (2.6, -2.6, 9.15), (2.6, 2.6, 9.65), (-2.6, 2.6, 9.65)], M['roof'], bevel=0.04)


def gatehouse():
    """The guard post at the gate: a small concrete hut with a flat roof, an air conditioner, sandbags at its door."""
    K.box('hut', (-4, 4), (-3, 3), (0, 3.4), M['concrete'], bevel=0.1)
    K.box('roof', (-4.3, 4.3), (-3.3, 3.3), (3.4, 3.7), M['roof'], bevel=0.06)
    K.box('ac', (1.2, 2.8), (-1.4, 0.4), (3.7, 4.4), M['white'], bevel=0.08)
    K.box('window', (-3.0, -0.6), (-3.05, -2.95), (1.6, 2.6), M['glass'], bevel=0.0)
    for k in range(3):
        K.sandbag('bag', -3.2 + k * 1.6, -4.4, 0, (1.5, 0.9, 0.7), M['sand'])
        if k < 2:
            K.sandbag('bag', -2.4 + k * 1.6, -4.4, 0, (1.5, 0.9, 0.7), M['sand'], z=0.6)


def berm():
    """An earth wall round the fuel tanks, open towards the gate (the bottom of the picture), so a fire stays in."""
    o, i, h = 28.0, 23.5, 2.6

    def wall(x0, x1, y0, y1, slope_x, slope_y):
        K.prism('berm', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)],
                [(x0 + slope_x, y0 + slope_y, h), (x1 - slope_x, y0 + slope_y, h), (x1 - slope_x, y1 - slope_y, h), (x0 + slope_x, y1 - slope_y, h)],
                M['earth'], bevel=0.6, smooth=False)
    wall(-o, o, i, o, 1.2, 1.4)            # the far end
    wall(-o, -i, -o, i, 1.4, 1.2)          # the sides
    wall(i, o, -o, i, 1.4, 1.2)
    wall(-i, -6, -o, -i, 1.2, 1.4)         # the near end, with the way in
    wall(6, i, -o, -i, 1.2, 1.4)


def truck():
    """A six-wheeled army lorry (after the Ural-4320), nose down: the cab and bonnet, the bed under a canvas tilt."""
    K.box('bonnet', (-2.4, 2.4), (-7.6, -5.0), (0.8, 3.0), M['olive'], bevel=0.25)
    K.box('cab', (-2.6, 2.6), (-5.0, -2.4), (0.8, 4.4), M['olive'], bevel=0.25)
    K.box('screen', (-2.2, 2.2), (-5.05, -4.95), (3.0, 4.0), M['glass'], bevel=0.0)
    K.box('bed', (-2.8, 2.8), (-2.0, 7.4), (0.8, 2.4), M['khaki_dark'], bevel=0.1)
    K.loft('tilt', [(-2.0, 2.7, 1.5, 3.0), (7.4, 2.7, 1.5, 3.0)], M['canvas'], seg=16, subsurf=0, shape=4)
    for y in (-6.0, 3.0, 5.6):
        for s in (-1, 1):
            K.wheel('wheel', (s * 2.4, y, 1.0), 1.0, 0.8, M['dark'])


def bowser():
    """A fuel bowser, nose down: the same lorry with a tank on its back."""
    K.box('bonnet', (-2.4, 2.4), (-7.6, -5.0), (0.8, 3.0), M['khaki'], bevel=0.25)
    K.box('cab', (-2.6, 2.6), (-5.0, -2.4), (0.8, 4.4), M['khaki'], bevel=0.25)
    K.box('screen', (-2.2, 2.2), (-5.05, -4.95), (3.0, 4.0), M['glass'], bevel=0.0)
    K.box('frame', (-2.4, 2.4), (-2.0, 7.4), (0.8, 1.6), M['dark'], bevel=0.1)
    K.loft('tank', [(-1.8, 2.3, 1.6, 3.2), (-1.6, 2.5, 1.8, 3.2), (7.0, 2.5, 1.8, 3.2), (7.3, 2.3, 1.6, 3.2)], M['tank'], seg=20, subsurf=0)
    K.box('band', (-2.55, 2.55), (5.6, 6.2), (1.5, 5.05), M['red'], bevel=0.05)
    K.box('walk', (-0.5, 0.5), (-1.2, 6.8), (5.0, 5.15), M['steel'], bevel=0.02)
    for y in (-6.0, 3.0, 5.6):
        for s in (-1, 1):
            K.wheel('wheel', (s * 2.4, y, 1.0), 1.0, 0.8, M['dark'])


def jeep():
    """A light four-by-four (after the UAZ-469), nose down, its canvas top on."""
    K.box('body', (-1.9, 1.9), (-4.0, 4.0), (0.7, 2.4), M['olive'], bevel=0.3)
    K.box('top', (-1.8, 1.8), (-1.2, 3.8), (2.4, 3.6), M['canvas'], bevel=0.4)
    K.box('screen', (-1.6, 1.6), (-1.6, -1.2), (2.4, 3.3), M['glass'], bevel=0.05)
    K.cyl('spare', (0, 4.0, 1.6), (0, 4.5, 1.6), 0.9, M['dark'], seg=12)


def container(name, m):
    """A twenty-foot shipping container lying along X, corrugated, its doors at the right end."""
    def build():
        K.box(name, (-6.0, 6.0), (-2.45, 2.45), (0, 5.2), m, bevel=0.12)
        K.box('doors', (5.95, 6.1), (-2.3, 2.3), (0.2, 5.0), K.mat('d_doors_' + name, '#3a3430', 0.6), bevel=0.02)
    return build


def tent():
    """A large army tent, its ridge along Y: olive canvas, guy lines pegged out."""
    K.prism('tent', [(-5.0, -8.0, 0), (5.0, -8.0, 0), (5.0, 8.0, 0), (-5.0, 8.0, 0)],
            [(-0.3, -7.4, 4.4), (0.3, -7.4, 4.4), (0.3, 7.4, 4.4), (-0.3, 7.4, 4.4)], M['canvas'], bevel=0.3)
    K.box('wall', (-5.0, 5.0), (-8.0, 8.0), (0, 1.4), M['canvas'], bevel=0.2)
    for y in (-6, -2, 2, 6):
        for s in (-1, 1):
            K.cyl('guy', (s * 4.6, y, 1.2), (s * 6.8, y, 0.05), 0.06, M['dark'], seg=4)


def barracks():
    """A prefab barracks along X: a low box under a corrugated roof, doors and steps on its near side."""
    K.box('walls', (-15, 15), (-5, 5), (0, 3.6), M['concrete'], bevel=0.1)
    K.prism('roof', [(-15.5, -5.6, 3.5), (15.5, -5.6, 3.5), (15.5, 5.6, 3.5), (-15.5, 5.6, 3.5)],
            [(-15.5, -0.2, 4.6), (15.5, -0.2, 4.6), (15.5, 0.2, 4.6), (-15.5, 0.2, 4.6)], M['roof'], bevel=0.05)
    for x in (-9, 0, 9):
        K.box('step', (x - 1.2, x + 1.2), (-6.4, -5.0), (0, 0.5), M['concrete'], bevel=0.05)
    K.box('ac', (4, 5.6), (1.0, 2.6), (4.2, 5.0), M['white'], bevel=0.08)


def ctower():
    """The control tower by the runway: a two-storey block, the glass cab on top with its gallery, a mast."""
    K.box('base', (-5.5, 5.5), (-5.5, 5.5), (0, 6.0), M['concrete'], bevel=0.12)
    K.box('stripe', (-5.55, 5.55), (-5.55, 5.55), (5.4, 6.0), M['red'], bevel=0.02)
    K.box('gallery', (-5.0, 5.0), (-5.0, 5.0), (6.0, 6.4), M['concrete'], bevel=0.06)
    K.prism('cab', [(-4.0, -4.0, 6.4), (4.0, -4.0, 6.4), (4.0, 4.0, 6.4), (-4.0, 4.0, 6.4)],
            [(-3.0, -3.0, 8.6), (3.0, -3.0, 8.6), (3.0, 3.0, 8.6), (-3.0, 3.0, 8.6)], M['glass'], bevel=0.04)
    K.box('roof', (-3.1, 3.1), (-3.1, 3.1), (8.6, 9.0), M['concrete'], bevel=0.08)
    K.cyl('mast', (1.8, 1.8, 9.0), (1.8, 1.8, 12.5), 0.15, M['steel'], seg=6)
    K.cyl('beacon', (1.8, 1.8, 12.5), (1.8, 1.8, 12.9), 0.35, M['red'], seg=8)
    K.box('stair', (5.5, 7.0), (-4.5, 2.5), (0, 0.3), M['steel'], bevel=0.02)


def windsock():
    """A windsock on its pole, blowing to the right: orange and white bands."""
    K.cyl('pole', (0, 0, 0), (0, 0, 6.0), 0.15, M['steel'], seg=6)
    for k in range(5):
        r0, r1 = 0.8 - k * 0.1, 0.7 - k * 0.1
        K.cyl('sock', (0.3 + k * 1.1, 0, 5.6 - k * 0.12), (1.4 + k * 1.1, 0, 5.5 - k * 0.12), r0, M['orange' if k % 2 == 0 else 'white'], seg=12, r2=r1)


def crates():
    """Stores on pallets: crates of two sizes, one stack under a tarpaulin."""
    rnd = random.Random(4)
    for (x, y, s, h) in ((-2.0, -2.0, 2.6, 1.8), (1.2, -2.2, 2.2, 1.4), (-1.8, 1.4, 2.4, 2.4), (1.6, 1.4, 2.6, 1.8)):
        K.box('pallet', (x - s / 2 - 0.2, x + s / 2 + 0.2), (y - s / 2 - 0.2, y + s / 2 + 0.2), (0, 0.3), M['wood'], bevel=0.02)
        K.box('crate', (x - s / 2, x + s / 2), (y - s / 2, y + s / 2), (0.3, 0.3 + h), M['khaki_dark'] if rnd.random() < 0.5 else M['olive'], bevel=0.1)
    K.box('tarp', (-3.3, -0.3), (0.1, 2.8), (2.6, 2.9), M['canvas'], bevel=0.3)


def net():
    """A camouflage net on poles over a lorry: a draped sheet in sand and olive blobs, its edges pegged down."""
    truck()
    m = K.camo('d_net', '#a8955f', '#6d6a3e', scale=0.022, rough=1.0, amount=0.5)
    bm = __import__('bmesh').new()
    nx, ny, sx, sy = 12, 14, 9.5, 11.5
    vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -sx + 2 * sx * i / nx, -sy + 2 * sy * j / ny
            e = max(abs(x) / sx, abs(y) / sy)
            z = 5.4 * (1 - e ** 3) + 0.15 + 0.35 * math.sin(i * 1.7) * math.cos(j * 1.3) * (1 - e)
            vs[i, j] = bm.verts.new((x + 0.5 * math.sin(j * 2.1), y + 0.5 * math.cos(i * 1.9), z))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    K.obj('net', bm, m, smooth=True)


# name: (builder, picture w x h in field units, offset of the prop's middle from the picture's middle (x, y up))
STAMPS = {
    'hescoH': (hescoH, (14, 8), (-1.0, 1.8)),
    'hescoV': (hescoV, (8, 16), (-1.8, 1.0)),
    'tower': (tower, (22, 22), (-5.0, 5.0)),
    'gatehouse': (gatehouse, (16, 14), (-2.0, 1.6)),
    'berm': (berm, (64, 64), (-2.0, 2.0)),
    'truck': (truck, (12, 22), (-2.0, 1.2)),
    'bowser': (bowser, (12, 22), (-2.0, 1.2)),
    'jeep': (jeep, (8, 12), (-1.2, 0.8)),
    'contR': (container('contR', None), (18, 10), (-2.4, 2.0)),
    'contS': (container('contS', None), (18, 10), (-2.4, 2.0)),
    'tent': (tent, (18, 20), (-1.8, 1.4)),
    'barracks': (barracks, (36, 16), (-2.4, 2.4)),
    'ctower': (ctower, (30, 30), (-6.5, 6.5)),
    'windsock': (windsock, (16, 14), (-4.0, 3.5)),
    'crates': (crates, (12, 12), (-1.4, 1.4)),
    'net': (net, (26, 30), (-2.5, 2.5)),
}


def build_all(names):
    K.setup(10, 10)
    bpy.context.scene.cycles.samples = 48
    materials()
    STAMPS['contR'] = (container('contR', M['rust']), *STAMPS['contR'][1:])
    STAMPS['contS'] = (container('contS', M['tan']), *STAMPS['contS'][1:])
    done = []
    for k, name in enumerate(names):
        fn, (w, h), (ox, oy) = STAMPS[name]
        before = set(bpy.data.objects)
        fn()
        mine = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
        for o in mine:
            if o.parent is None:
                o.location.x += ox
                o.location.y += oy
        K.render_stamp(name, w, h, hide=[o.name for o in done])
        for o in mine:  # out of the way of the next one, side by side in the saved file
            if o.parent is None:
                o.location.x += 70 * (k % 4 + 1) - ox
                o.location.y += 70 * (k // 4) - oy
        done += mine
    if len(names) == len(STAMPS):
        K.save_blend('basedecor')


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in STAMPS] or list(STAMPS)
    build_all(names)
