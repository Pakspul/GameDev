"""Gates' art, made in Blender: everything the board is drawn with, rendered from straight above and packed
into one picture, games/gates/art/atlas.webp, with a map of where each sprite is (art/atlas.js).

The look is a wooden toy tray: a honey-wood frame with corner posts, dark green felt inside, and pieces of
glossy plastic with a raised square button on every cell. Gates are painted inserts in the frame.

Two kinds of sprite:
- Coloured as they are: the frame, its corners, the felt, the stone.
- Neutral grey, coloured in the game: the pieces and the gates. The game paints them in any of its colours
  with the canvas's 'hard-light' blend, which leaves mid-grey (128) as the colour itself, lighter greys as
  highlights and darker as shade. So every grey sprite is brightened or darkened here until its flat top is 128.

A piece of any shape is put together from quarter cells (the game does this, render.js): each corner of a
cell is an outer corner, an edge, the full middle or an inner corner, depending on its neighbours. A 3 x 3
block has the first three and a 3 x 3 ring the inner corners, so those two are all the pieces need.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow   # once
    npm run gates:art        # (.blender-venv/bin/python blender/gates/art.py), about a minute

Units: 1 Blender unit = one cell. The top of the picture is Blender's +Y. Light from the top left, as in
Ironwing's style sheet (blender/ironwing/kit.py).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'games', 'gates', 'art')
TMP = os.path.join(ROOT, 'test-results', 'gates-art')
PX = 160            # pixels per cell
F = 0.5             # the frame's width, in cells
MARGIN = 0.045      # room between a piece and the next cell
BODY_H = 0.30       # a piece's height
BODY_BEVEL = 0.11   # the rounding of its top edge
CORNER = 0.2        # the rounding of its corners, seen from above
BUTTON = 0.58       # the raised square on every cell
SAMPLES = 96


def srgb(c):
    c = int(c[1:3], 16) / 255, int(c[3:5], 16) / 255, int(c[5:7], 16) / 255
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---- Scene --------------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.film_transparent = True
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.6
    sun.data.angle = math.radians(8)
    sun.rotation_euler = Vector((-0.55, 0.6, 1.0)).normalized().to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.75, 0.78, 0.85, 1)
    bg.inputs['Strength'].default_value = 0.55
    cam = bpy.data.objects.new('top', bpy.data.cameras.new('top'))
    sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.clip_end = 100
    sc.camera = cam
    return sc


def mat(name, color, rough=0.4, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    b.inputs['Specular IOR Level'].default_value = spec
    return m


def wood(name, base, dark, along_x=True):
    """Honey wood: bands along the rail, broken up by noise."""
    m = mat(name, base, rough=0.45, coat=0.35)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 9.0, 1.0) if along_x else (9.0, 1.0, 1.0)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 6
    nz.inputs['Distortion'].default_value = 1.6
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y' if along_x else 'X'
    wave.inputs['Scale'].default_value = 1.4
    wave.inputs['Distortion'].default_value = 5
    wave.inputs['Detail'].default_value = 3
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*srgb(dark), 1)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*srgb(base), 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def felt(name, color):
    m = mat(name, color, rough=0.95, spec=0.2)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 90
    nz.inputs['Detail'].default_value = 8
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = 0.6
    return m


def rounded(x0, y0, x1, y1, r, seg=8):
    """The outline of a rounded rectangle, counter-clockwise, as points."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def slab(name, outlines, z0, height, bevel, material):
    """A flat shape (outlines: the outer one counter-clockwise, holes clockwise) with rounded top and bottom
    edges. Blender's curve bevel grows the shape by `bevel` all round, so the outlines are given inset by it."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = max(0.0, height / 2 - bevel)
    cu.bevel_depth = bevel
    cu.bevel_resolution = 5
    cu.resolution_u = 2
    for pts in outlines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for p, (x, y) in zip(sp.points, pts):
            p.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu)
    o.location = (0, 0, z0 + height / 2)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    return o


# ---- What the sprites show ----------------------------------------------------------------------------------
def loops(cells, ox, oy):
    """The outline of a set of cells as closed loops of corner points (Blender units, y up), each going
    round with the cells on its left: the outside counter-clockwise, any hole clockwise."""
    filled = set(cells)
    edges = {}
    for (x, y) in cells:
        X, Y = ox + x, oy - y - 1  # the cell's bottom-left corner
        if (x, y + 1) not in filled:
            edges[(X, Y)] = (X + 1, Y)
        if (x + 1, y) not in filled:
            edges[(X + 1, Y)] = (X + 1, Y + 1)
        if (x, y - 1) not in filled:
            edges[(X + 1, Y + 1)] = (X, Y + 1)
        if (x - 1, y) not in filled:
            edges[(X, Y + 1)] = (X, Y)
    out = []
    while edges:
        start = next(iter(edges))
        loop, p = [], start
        while True:
            loop.append(p)
            p = edges.pop(p)
            if p == start:
                break
        # keep only the corners
        corners = []
        for k, q in enumerate(loop):
            a, b = loop[k - 1], loop[(k + 1) % len(loop)]
            if (q[0] - a[0]) * (b[1] - q[1]) - (q[1] - a[1]) * (b[0] - q[0]) != 0:
                corners.append(q)
        out.append(corners)
    return out


def smooth_outline(corners, inset, r_out, r_in, seg=7):
    """A loop of corners moved `inset` into the shape, its convex corners rounded by r_out, concave by r_in."""
    n = len(corners)
    moved = []
    for k in range(n):
        a, q, b = corners[k - 1], corners[k], corners[(k + 1) % n]
        d1 = ((q[0] - a[0]) / abs(q[0] - a[0] or q[1] - a[1]), (q[1] - a[1]) / abs(q[0] - a[0] or q[1] - a[1]))
        d2 = ((b[0] - q[0]) / abs(b[0] - q[0] or b[1] - q[1]), (b[1] - q[1]) / abs(b[0] - q[0] or b[1] - q[1]))
        n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])  # left of each edge: into the shape
        moved.append(((q[0] + inset * (n1[0] + n2[0]), q[1] + inset * (n1[1] + n2[1])), d1, d2))
    pts = []
    for (q, d1, d2) in moved:
        convex = d1[0] * d2[1] - d1[1] * d2[0] > 0
        r = r_out if convex else r_in
        p0 = (q[0] - d1[0] * r, q[1] - d1[1] * r)
        p1 = (q[0] + d2[0] * r, q[1] + d2[1] * r)
        for k in range(seg + 1):
            t = k / seg
            # a quadratic curve with the corner as its control point: close to a quarter circle
            pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * q[0] + t * t * p1[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * q[1] + t * t * p1[1]))
    return pts


def piece_cells(cells, ox, oy, material):
    """A piece made of whole cells (x right, y down, as in the game) whose top-left cell is at (ox, oy) in
    Blender (y up): one rounded body, a button on every cell."""
    b = BODY_BEVEL
    outlines = [smooth_outline(lp, MARGIN + b, CORNER - b * 0.4, 0.1) for lp in loops(cells, ox, oy)]
    slab('body', outlines, 0, BODY_H, b, material)
    for (x, y) in cells:
        cx, cy = ox + x + 0.5, oy - y - 0.5
        s = BUTTON / 2 - 0.05
        slab('button', [rounded(cx - s, cy - s, cx + s, cy + s, 0.12)], BODY_H - 0.06, 0.13, 0.05, material)


def render(name, x0, y0, x1, y1, keep_alpha=True):
    """Render the region x0..x1, y0..y1 (Blender units) into TMP/name.png."""
    sc = bpy.context.scene
    cam = sc.camera
    w, h = x1 - x0, y1 - y0
    cam.data.ortho_scale = max(w, h)
    cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 20)
    sc.render.resolution_x = round(w * PX)
    sc.render.resolution_y = round(h * PX)
    sc.render.film_transparent = keep_alpha
    path = os.path.join(TMP, name + '.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('rendered', name, sc.render.resolution_x, 'x', sc.render.resolution_y, flush=True)
    return path


def clear():
    for o in list(bpy.data.objects):
        if o.type not in ('CAMERA', 'LIGHT'):
            bpy.data.objects.remove(o)


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    reset()
    grey = mat('plastic', '#7a7a7a', rough=0.22, coat=0.6)
    sprites = []  # (name, png, kind)

    # Pieces: a full 3 x 3 block and a 3 x 3 ring.
    piece_cells([(x, y) for y in range(3) for x in range(3)], 0, 3, grey)
    sprites.append(('block', render('block', 0, 0, 3, 3), 'tint'))
    clear()
    piece_cells([(x, y) for y in range(3) for x in range(3) if (x, y) != (1, 1)], 0, 3, grey)
    sprites.append(('ring', render('ring', 0, 0, 3, 3), 'tint'))
    clear()

    # The tray: felt floor, the frame round a 3 x 3 board with corner posts. Board cells span 0..3 (y down
    # from 0 to -3 in Blender), the frame lies around it.
    oak = wood('oak', '#d9a35f', '#a8692e')
    oak_y = wood('oak_y', '#d9a35f', '#a8692e', along_x=False)
    post = wood('post', '#b97a3c', '#7c4a1f')
    green = felt('felt', '#1f5a4c')
    seam = mat('seam', '#143f35', rough=0.9, spec=0.1)
    # felt: one cell with a stitched groove round it
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.5, -0.5, 0))
    bpy.context.object.data.materials.append(green)
    for (x0, y0, x1, y1) in ((0, -0.03, 1, 0), (0, -1, 1, -0.97), (0, -1, 0.03, 0), (0.97, -1, 1, 0)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.001))
        o = bpy.context.object
        o.scale = (x1 - x0, y1 - y0, 1)
        o.data.materials.append(seam)
    sprites.append(('felt', render('felt', 0, -1, 1, 0, keep_alpha=False), 'rgb'))
    clear()

    rh, rb = 0.42, 0.12  # the rail's height and rounding
    # rails along the four sides of a 3 x 3 board, longer than shown so no end shows in the middle cell
    slab('top', [rounded(-1 + rb, 0 + rb, 4 - rb, F - rb, 0.02)], 0, rh, rb, oak)
    slab('bottom', [rounded(-1 + rb, -3 - F + rb, 4 - rb, -3 - rb, 0.02)], 0, rh, rb, oak)
    slab('left', [rounded(-F + rb, -4 + rb, 0 - rb, 1 - rb, 0.02)], 0, rh, rb, oak_y)
    slab('right', [rounded(3 + rb, -4 + rb, 3 + F - rb, 1 - rb, 0.02)], 0, rh, rb, oak_y)
    for (cx, cy) in ((-F / 2, F / 2), (3 + F / 2, F / 2), (-F / 2, -3 - F / 2), (3 + F / 2, -3 - F / 2)):
        s = F / 2 + 0.03
        slab('post', [rounded(cx - s + 0.1, cy - s + 0.1, cx + s - 0.1, cy + s - 0.1, 0.08)], 0, rh + 0.12, 0.1, post)
    sprites.append(('frameT', render('frameT', 1, 0, 2, F), 'rgba'))
    sprites.append(('frameB', render('frameB', 1, -3 - F, 2, -3), 'rgba'))
    sprites.append(('frameL', render('frameL', -F, -2, 0, -1), 'rgba'))
    sprites.append(('frameR', render('frameR', 3, -2, 3 + F, -1), 'rgba'))
    c = F + 0.06  # posts overhang the rails a little
    sprites.append(('cornerTL', render('cornerTL', -c, 0 - 0.06, 0.06, c), 'rgba'))
    sprites.append(('cornerTR', render('cornerTR', 3 - 0.06, -0.06, 3 + c, c), 'rgba'))
    sprites.append(('cornerBL', render('cornerBL', -c, -3 - c, 0.06, -3 + 0.06), 'rgba'))
    sprites.append(('cornerBR', render('cornerBR', 3 - 0.06, -3 - c, 3 + c, -3 + 0.06), 'rgba'))
    clear()

    # Gates: a painted insert lying in the rail, as long as the gate, with rounded ends. Three cells long here;
    # the game cuts its first, middle and last cell (and stretches the middle for longer gates).
    gh, gb = 0.2, 0.07
    paint = mat('paint', '#7a7a7a', rough=0.3, coat=0.5)
    i = 0.07
    slab('gT', [rounded(0 + i, i, 3 - i, F - i, 0.14)], rh - 0.05, gh, gb, paint)
    slab('gB', [rounded(0 + i, -3 - F + i, 3 - i, -3 - i, 0.14)], rh - 0.05, gh, gb, paint)
    slab('gL', [rounded(-F + i, -3 + i, -i, 0 - i, 0.14)], rh - 0.05, gh, gb, paint)
    slab('gR', [rounded(3 + i, -3 + i, 3 + F - i, 0 - i, 0.14)], rh - 0.05, gh, gb, paint)
    sprites.append(('gateT', render('gateT', 0, 0, 3, F), 'tint'))
    sprites.append(('gateB', render('gateB', 0, -3 - F, 3, -3), 'tint'))
    sprites.append(('gateL', render('gateL', -F, -3, 0, 0), 'tint'))
    sprites.append(('gateR', render('gateR', 3, -3, 3 + F, 0), 'tint'))
    clear()

    # A stone: a rough grey block that never moves.
    granite = mat('granite', '#8b8f96', rough=0.7)
    nt = granite.node_tree
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 14
    nz.inputs['Detail'].default_value = 6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*srgb('#6b6f77'), 1)
    ramp.color_ramp.elements[1].color = (*srgb('#a7abb2'), 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    s = 0.5 - MARGIN - 0.12
    slab('stone', [rounded(0.5 - s, -0.5 - s, 0.5 + s, -0.5 + s, 0.16)], 0, 0.36, 0.12, granite)
    sprites.append(('stone', render('stone', 0, -1, 1, 0), 'rgba'))
    clear()

    pack(sprites)


# ---- Packing ------------------------------------------------------------------------------------------------
def pack(sprites):
    """Normalise the grey sprites, pack everything into one atlas (shelf packing) and write its map."""
    from PIL import Image
    import numpy as np
    ims = []
    for name, path, kind in sprites:
        im = Image.open(path).convert('RGBA')
        if kind == 'tint':
            a = np.asarray(im).astype(np.float32)
            lum = a[..., :3].mean(axis=2)
            alpha = a[..., 3]
            solid = lum[alpha > 250]
            mid = float(np.median(solid))  # the flat top is most of the picture
            g = np.clip(128 + (lum - mid) * 1.15, 0, 255)
            a[..., 0] = a[..., 1] = a[..., 2] = g
            im = Image.fromarray(a.astype(np.uint8), 'RGBA')
        ims.append((name, im))
    W = 1024
    x = y = row = 0
    places = {}
    for name, im in sorted(ims, key=lambda t: -t[1].size[1]):
        w, h = im.size
        if x + w > W:
            x, y, row = 0, y + row + 2, 0
        places[name] = (x, y, w, h)
        x += w + 2
        row = max(row, h)
    H = y + row
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for name, im in ims:
        px, py, _, _ = places[name]
        atlas.paste(im, (px, py))
    path = os.path.join(OUT, 'atlas.webp')
    atlas.save(path, 'WEBP', quality=88, method=6)
    tints = sorted(n for n, _, k in sprites if k == 'tint')
    with open(os.path.join(OUT, 'atlas.js'), 'w') as f:
        f.write('// Where each sprite is in atlas.webp, made by blender/gates/art.py (npm run gates:art). Do not edit.\n')
        f.write(f'// Pixels per cell: {PX}. Grey sprites (tinted in the game): {", ".join(tints)}.\n')
        f.write(f'export const PX = {PX};\nexport const FRAME = {F};\nexport const SPRITES = {{\n')
        for name in sorted(places):
            f.write(f'  {name}: {list(places[name])},\n')
        f.write('};\n')
    print('atlas', W, 'x', H, os.path.getsize(path) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main()
