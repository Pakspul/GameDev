"""Gates' cover: a 3D still of the tray for the hub's card and the top of the game's menu,
games/gates/cover.webp (1080 x 540). Made with the same pieces, wood and felt as the board art (art.py), in
the game's colours, seen at an angle, with a blue block halfway out through its gate.

    npm run gates:cover        # (.blender-venv/bin/python blender/gates/cover.py), about half a minute
    ... cover.py --preview     # a quick low-sample render into test-results/gates-art/cover.png only

The hub lays its text over the left of the picture, so the tray sits in the right part.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art  # noqa: E402  (the same shapes and materials)
from art import F, rounded, slab, piece_cells, wood, felt, mat  # noqa: E402

PALETTE = {1: '#e8453c', 2: '#f59a23', 3: '#f4cf2f', 4: '#47b84f', 5: '#21b8b0', 6: '#3d7cf0', 7: '#9a5ae0', 8: '#ef6aae'}
COLS, ROWS = 6, 5
# pieces: cells (x right, y down), colour, top-left cell
PIECES = [
    ([(0, 0), (1, 0), (0, 1)], 1, 0, 0),
    ([(0, 0), (1, 0), (2, 0)], 3, 2, 0),
    ([(0, 0), (0, 1)], 4, 5, 0),
    ([(0, 0), (1, 0)], 8, 2, 1),
    ([(0, 0), (1, 0), (0, 1), (1, 1)], 5, 1, 2),
    ([(0, 0), (0, 1), (0, 2)], 7, 0, 2),
    ([(1, 0), (0, 1), (1, 1), (2, 1)], 2, 2, 3),
    ([(0, 0)], 3, 4, 2),
]
LEAVING = ([(0, 0), (0, 1)], 6, 5.72, 2)  # the blue block, sliding out through the right-hand gate
GATES = [('right', 2, 3, 6), ('top', 2, 3, 3), ('left', 3, 2, 7), ('bottom', 1, 2, 2)]


def tray():
    oak = wood('oak', '#d9a35f', '#a8692e')
    oak_y = wood('oak_y', '#d9a35f', '#a8692e', along_x=False)
    post = wood('post', '#b97a3c', '#7c4a1f')
    green = felt('felt', '#1f5a4c')
    seam = mat('seam', '#143f35', rough=0.9, spec=0.1)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(COLS / 2, -ROWS / 2, 0))
    bpy.context.object.scale = (COLS, ROWS, 1)
    bpy.context.object.data.materials.append(green)
    for x in range(COLS + 1):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, -ROWS / 2, 0.001))
        bpy.context.object.scale = (0.05, ROWS, 1)
        bpy.context.object.data.materials.append(seam)
    for y in range(ROWS + 1):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(COLS / 2, -y, 0.001))
        bpy.context.object.scale = (COLS, 0.05, 1)
        bpy.context.object.data.materials.append(seam)
    rh, rb = 0.42, 0.12

    def rail(side, a, b):
        """A piece of rail along one side from cell a to cell b (none if too short to have rounded ends)."""
        if b - a < 0.4:
            return
        if side == 'top':
            slab('rail', [rounded(a + rb, rb, b - rb, F - rb, 0.02)], 0, rh, rb, oak)
        elif side == 'bottom':
            slab('rail', [rounded(a + rb, -ROWS - F + rb, b - rb, -ROWS - rb, 0.02)], 0, rh, rb, oak)
        elif side == 'left':
            slab('rail', [rounded(-F + rb, -b + rb, -rb, -a - rb, 0.02)], 0, rh, rb, oak_y)
        else:
            slab('rail', [rounded(COLS + rb, -b + rb, COLS + F - rb, -a - rb, 0.02)], 0, rh, rb, oak_y)

    for side, span in (('top', COLS), ('bottom', COLS), ('left', ROWS), ('right', ROWS)):
        cuts = sorted((g[1], g[1] + g[2]) for g in GATES if g[0] == side)
        a = -0.2
        for g0, g1 in cuts:
            rail(side, a, g0)
            a = g1
        rail(side, a, span + 0.2)
    for (cx, cy) in ((-F / 2, F / 2), (COLS + F / 2, F / 2), (-F / 2, -ROWS - F / 2), (COLS + F / 2, -ROWS - F / 2)):
        s = F / 2 + 0.03
        slab('post', [rounded(cx - s + 0.1, cy - s + 0.1, cx + s - 0.1, cy + s - 0.1, 0.08)], 0, rh + 0.12, 0.1, post)
    # gates: a coloured, lower insert where the rail is cut, with a white arrow
    i = 0.06
    for side, at, ln, colour in GATES:
        paint = mat(f'gate{colour}', PALETTE[colour], rough=0.3, coat=0.5)
        white = mat('arrow', '#ffffff', rough=0.4)
        if side == 'top':
            box, mid, ang = (at + i, i, at + ln - i, F - i), (at + ln / 2, F / 2), 90
        elif side == 'bottom':
            box, mid, ang = (at + i, -ROWS - F + i, at + ln - i, -ROWS - i), (at + ln / 2, -ROWS - F / 2), -90
        elif side == 'left':
            box, mid, ang = (-F + i, -at - ln + i, -i, -at - i), (-F / 2, -at - ln / 2), 180
        else:
            box, mid, ang = (COLS + i, -at - ln + i, COLS + F - i, -at - i), (COLS + F / 2, -at - ln / 2), 0
        slab('gate', [rounded(*box, 0.14)], 0.0, 0.2, 0.07, paint)
        a = 0.13
        pts = [(a * 1.1, 0), (-a * 0.6, a), (-a * 0.6, -a)]
        r = math.radians(ang)
        pts = [(mid[0] + x * math.cos(r) - y * math.sin(r), mid[1] + x * math.sin(r) + y * math.cos(r)) for x, y in pts]
        slab('arrow', [pts], 0.19, 0.03, 0.005, white)


def table():
    """A soft plum table under the tray, and the light."""
    bpy.ops.mesh.primitive_plane_add(size=60, location=(COLS / 2, -ROWS / 2, -0.02))
    m = mat('table', '#4a3584', rough=0.85, spec=0.2)
    bpy.context.object.data.materials.append(m)


def main():
    preview = '--preview' in sys.argv
    sc = art.reset()
    sc.render.film_transparent = False
    sc.cycles.samples = 24 if preview else 160
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.5, 0.75, 1)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
    table()
    tray()
    for cells, colour, x, y in PIECES:
        piece_cells(cells, x, -y, mat(f'p{colour}', PALETTE[colour], rough=0.22, coat=0.6))
    cells, colour, x, y = LEAVING
    piece_cells(cells, x, -y, mat(f'p{colour}', PALETTE[colour], rough=0.22, coat=0.6))
    for o in bpy.data.objects:
        if o.type == 'CURVE':
            o.data.bevel_resolution = 6
    cam = sc.camera
    cam.data.type = 'PERSP'
    cam.data.lens = 42
    target = Vector((COLS / 2 + 0.3, -ROWS / 2 + 0.3, 0))
    cam.location = target + Vector((-3.0, -8.6, 10.0))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.shift_x = -0.2
    sc.render.resolution_x, sc.render.resolution_y = 1080, 540
    os.makedirs(art.TMP, exist_ok=True)
    path = os.path.join(art.TMP, 'cover.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if not preview:
        from PIL import Image
        out = os.path.join(art.ROOT, 'games', 'gates', 'cover.webp')
        Image.open(path).convert('RGB').save(out, 'WEBP', quality=82, method=6)
        print('cover', os.path.relpath(out, art.ROOT), os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    main()
