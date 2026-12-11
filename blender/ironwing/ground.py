"""Ironwing's ground textures (docs/IRONWING.md, "The ground in the units' style").

Tileable textures the ground painters fill with, rendered from above with the units' light, at kit.GPX pixels a
unit into games/ironwing/sprites/ground/<name>.webp. Each repeats every SIZE field units, so the game can repeat
it without a seam: the noises are tile_noise() (on a torus), and what stands at an edge of the tile (a slab, a
pebble) is built again one tile over.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/ground.py [name ...]

- concrete  an air base's apron: slabs cast in squares, their joints, faint hairline cracks, oil and tyre stains
- asphalt   a runway and taxiway: dark, fine aggregate, patches of newer asphalt, sealed cracks
- gravel    the packed ground inside a base's fence: dust with small stones that cast tiny shadows
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

SIZES = {'concrete': 128, 'asphalt': 64, 'gravel': 64}


def scene(size):
    sc = K.setup(size, size)
    sc.cycles.samples = 48
    return sc


def material(name):
    m = K.mat(name, '#808080', 0.85)
    return m, m.node_tree, m.node_tree.nodes['Principled BSDF']


def concrete():
    S, SLAB, GAP = 128, 32, 0.22
    scene(S)
    m, nt, b = material('concrete')
    # Colour: the slab's own shade, large soft blotches, fine aggregate.
    big = K.tile_noise(nt, S, 22, detail=3)
    fine = K.tile_noise(nt, S, 0.7, detail=1, shift=40)
    base = K.ramp_node(nt, big, [(0.25, '#9d9785'), (0.75, '#878170')])
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'SUBTRACT', fine, 0.5), 0.35), base, '#c4bda9', 'MIX')
    base = K.toned(nt, base)
    # Stains: oil and rubber, dark and soft, here and there.
    st = K.tile_noise(nt, S, 7, detail=2, shift=90)
    stain = K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'SUBTRACT', st, 0.56, clamp=False), 4.0, clamp=True)
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', stain, 0.3), base, '#4a453c')
    # Hairline cracks: Voronoi edges, only where a second noise lets them through.
    edge = K.tile_noise(nt, S, 9, kind='edge', shift=7)
    line = K.math_node(nt, 'LESS_THAN', edge, 0.02)
    where = K.math_node(nt, 'GREATER_THAN', K.tile_noise(nt, S, 14, shift=150), 0.66)
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'MULTIPLY', line, where), 0.2), base, '#5d574b')
    nt.links.new(base, b.inputs['Base Color'])
    # Joints: a dark bed under slabs with a small gap; the bevels catch the light from the top left.
    joint = K.mat('joint', '#7a7467', 0.9)
    K.plane('bed', -S, S, -S, S, joint, z=-0.2)
    shades = {}
    rnd = random.Random(3)
    for i in range(S // SLAB):
        for j in range(S // SLAB):
            shades[i, j] = 0.93 + rnd.random() * 0.1
    n = S // SLAB
    for i in range(-n // 2 - 1, n // 2 + 1):
        for j in range(-n // 2 - 1, n // 2 + 1):
            o = K.box('slab', (i * SLAB + GAP, (i + 1) * SLAB - GAP), (j * SLAB + GAP, (j + 1) * SLAB - GAP), (-0.2, 0.3), m, bevel=0.18)
            K.obj_color(o, shades[i % n, j % n])
    K.render_texture('concrete', S)


def asphalt():
    S = 64
    scene(S)
    m, nt, b = material('asphalt')
    big = K.tile_noise(nt, S, 16, detail=2)
    fine = K.tile_noise(nt, S, 0.6, detail=1, shift=30)
    base = K.ramp_node(nt, big, [(0.35, '#4a4945'), (0.65, '#3f3e3b')])
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'SUBTRACT', fine, 0.45, clamp=True), 0.9), base, '#77746c')
    # Patches of newer, darker asphalt with straight-ish edges (Voronoi cells).
    cell = K.tile_noise(nt, S, 14, kind='cell', shift=11)
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(cell, sep.inputs[0])
    patch = K.math_node(nt, 'GREATER_THAN', sep.outputs[0], 0.85)
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', patch, 0.25), base, '#33322f')
    # Sealed cracks: thin black lines of tar.
    edge = K.tile_noise(nt, S, 11, kind='edge', shift=70)
    line = K.math_node(nt, 'LESS_THAN', edge, 0.02)
    where = K.math_node(nt, 'GREATER_THAN', K.tile_noise(nt, S, 10, shift=120), 0.64)
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'MULTIPLY', line, where), 0.45), base, '#1e1d1b')
    nt.links.new(base, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    K.plane('asphalt', -S, S, -S, S, m)
    K.render_texture('asphalt', S)


def gravel():
    S = 64
    scene(S)
    m, nt, b = material('dust')
    big = K.tile_noise(nt, S, 12, detail=3)
    fine = K.tile_noise(nt, S, 0.7, detail=1, shift=50)
    base = K.ramp_node(nt, big, [(0.3, '#a39b85'), (0.7, '#8f8874')])
    base = K.mix_node(nt, K.math_node(nt, 'MULTIPLY', K.math_node(nt, 'SUBTRACT', fine, 0.5), 0.6), base, '#c7bfa8')
    nt.links.new(base, b.inputs['Base Color'])
    K.plane('dust', -S, S, -S, S, m)
    # Stones: small flattened lumps, a little different in shade, copied across the tile's edges.
    stone = K.mat('stone', '#a8a08a', 0.7)
    st_nt = stone.node_tree
    st_nt.links.new(K.toned(st_nt, K.ramp_node(st_nt, K.tile_noise(st_nt, S, 3, shift=5), [(0.3, '#a39b85'), (0.7, '#857d6a')])),
                    st_nt.nodes['Principled BSDF'].inputs['Base Color'])
    rnd = random.Random(5)
    for _ in range(380):
        x, y = rnd.uniform(-S / 2, S / 2), rnd.uniform(-S / 2, S / 2)
        r = rnd.uniform(0.18, 0.55) if rnd.random() < 0.85 else rnd.uniform(0.6, 1.0)
        tone, ang = rnd.uniform(0.75, 1.15), rnd.uniform(0, math.pi)
        for dx in (-S, 0, S):
            for dy in (-S, 0, S):
                px, py = x + dx, y + dy
                if abs(px) > S / 2 + 1.2 or abs(py) > S / 2 + 1.2:
                    continue
                o = K.ellipsoid('stone', (px, py, r * 0.15), (r, r * 0.75, r * 0.45), stone, seg=8, rings=5)
                o.rotation_euler = (0, 0, ang)
                K.obj_color(o, tone)
    K.render_texture('gravel', S)


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in SIZES] or list(SIZES)
    for n in names:
        globals()[n]()
