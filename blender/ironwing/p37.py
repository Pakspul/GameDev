"""Ironwing's base radar (enemy type "radar"), after the P-37 surveillance radar (docs/IRONWING.md, "Earth's buildings").

Builds the model with the style sheet in kit.py, saves blender/ironwing/p37.blend and renders two sprites:
games/ironwing/sprites/radar.png, what stands still (26 x 26 field units: the concrete pad, the turntable, the
equipment cabinets and the generator with their cables), and dish.png, the antenna that turns (30 x 14, its
mast in the middle): the game turns it all the time.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/p37.py [preview.png]

What makes it a P-37 from above: a very wide reflector of open mesh, curved across and leaning back, braced by
a truss behind it, with its row of feed horns on arms in front. The real antenna is about 15 m wide; here 1.75
units a metre, so it is as wide as the code drawing's dish. Light grey mesh, an olive truss, the red warning
light on the feed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
import bmesh  # noqa: E402  (after bpy, which kit imports)
from mathutils import Vector  # noqa: E402

W, H = 26, 26          # what stands still (sprites.js: ["radar", 26, 26, ...])
DW, DH = 30, 14        # the antenna, its mast in the middle (sprites.js: ["dish", 30, 14, ...])

sc = K.setup(W, H)
M = {
    'concrete': K.camo('p37_concrete', '#b9b19d', '#a69e8a', scale=0.025, amount=0.6, rough=0.9),
    'seam': K.mat('p37_seam', '#6f6858', 0.9),
    'olive': K.camo('p37_olive', '#5f6439', '#4a4e2c', scale=0.12, amount=0.62),
    'olive_flat': K.mat('p37_olive_flat', '#666b3e', 0.6),
    'mesh': K.mat('p37_mesh', '#d4d6d2', 0.5, metal=0.3),
    'rib': K.mat('p37_rib', '#7d828a', 0.4, metal=0.6),
    'metal': K.mat('p37_metal', 'gunmetal', 0.4, metal=0.7),
    'dark': K.mat('p37_dark', '#262420', 0.85),
    'red': K.mat('p37_red', '#ff4a5a', 0.3, emit=2.0),
    'white': K.mat('p37_white', 'white', 0.5),
}

# ---- What stands still: the pad, the turntable, cabinets and generator, their cables ----
K.box('pad', (-11.6, 11.6), (-11.6, 11.6), (-0.2, 0.6), M['concrete'], bevel=0.2)
for x in (-3.9, 3.9):
    K.box('seam', (x - 0.1, x + 0.1), (-11.2, 11.2), (0.6, 0.65), M['seam'], bevel=0)
    K.box('seam', (-11.2, 11.2), (x - 0.1, x + 0.1), (0.6, 0.65), M['seam'], bevel=0)
K.cyl('turntable', (0, 0, 0.6), (0, 0, 2.2), 4.6, M['olive_flat'], seg=28)
K.cyl('turntable_top', (0, 0, 2.2), (0, 0, 2.5), 3.6, M['metal'], seg=28)
K.box('cabinet', (-10.6, -6.4), (6.2, 10.6), (0.6, 4.2), M['olive'], bevel=0.2)
K.box('cabinet_door', (-10.7, -10.5), (6.8, 10.0), (1.0, 3.8), M['olive_flat'], bevel=0.02)
K.box('generator', (5.8, 10.8), (-10.8, -7.2), (0.6, 4.0), M['olive'], bevel=0.2)
for k in range(4):
    x = 6.6 + k * 1.1
    K.box('grille', (x, x + 0.6), (-10.2, -7.8), (4.0, 4.15), M['dark'], bevel=0.01)
K.cyl('exhaust', (10.0, -7.6, 4.0), (10.0, -7.6, 5.2), 0.35, M['metal'], seg=8)
for a, b in (((-6.4, 7.0), (-3.4, 2.6)), ((5.8, -8.4), (2.8, -3.0))):
    K.cyl('cable', (*a, 0.75), (*b, 0.75), 0.28, M['dark'], seg=6)

# ---- The antenna: the curved mesh reflector leaning back, its truss, the feed horns on their arms ----
with K.part('antenna', (0, 0)) as T:
    K.cyl('mast', (0, 0, 2.5), (0, 0, 5.0), 1.6, M['olive_flat'], seg=16)
    n, x0 = 26, 13.2
    bm = bmesh.new()
    lo, hi = [], []
    for i in range(n + 1):
        x = -x0 + 2 * x0 * i / n
        y = 0.024 * x * x                 # curved across: the ends come forward (+Y)
        lo.append(bm.verts.new((x, y + 1.6, 5.0)))
        hi.append(bm.verts.new((x, y - 1.8, 11.0)))  # leaning back (-Y), over the mast
    for i in range(n):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lo, hi = [v.co.copy() for v in lo], [v.co.copy() for v in hi]  # the mesh frees its vertices
    refl = K.obj('reflector', bm, M['mesh'], True)
    sol = refl.modifiers.new('thick', 'SOLIDIFY')
    sol.thickness = 0.35
    # Ribs over the mesh, top to bottom, and its top and bottom edges.
    for i in range(0, n + 1, 2):
        K.cyl('rib', lo[i] + Vector((0, 0.2, 0.1)), hi[i] + Vector((0, 0.2, 0.1)), 0.16, M['rib'], seg=6)
    for row in (lo, hi):
        for a, b in zip(row, row[1:]):
            K.cyl('edge', a + Vector((0, 0.2, 0)), b + Vector((0, 0.2, 0)), 0.22, M['rib'], seg=6)
    # The truss behind it, to the mast.
    for x in (-9, -4.5, 0, 4.5, 9):
        K.cyl('truss', (x, 0.024 * x * x - 2.3, 10.6), (0, -1.0, 5.2), 0.22, M['olive_flat'], seg=6)
    K.box('beam', (-10.0, 10.0), (-2.6, -1.9), (8.2, 8.8), M['olive_flat'], bevel=0.05)
    # The feed: horns on a bar in front, on two arms, the red light in the middle.
    for x in (-5.0, 5.0):
        K.cyl('arm', (x, 1.6 + 0.024 * x * x, 5.4), (x * 0.9, 5.0, 7.4), 0.18, M['metal'], seg=6)
    K.cyl('feedbar', (-5.4, 5.0, 7.5), (5.4, 5.0, 7.5), 0.22, M['metal'], seg=8)
    for x in (-3.6, -1.2, 1.2, 3.6):
        K.box('horn', (x - 0.5, x + 0.5), (4.2, 5.0), (7.1, 7.9), M['rib'], bevel=0.04)
    K.cyl('light', (0, 5.2, 7.7), (0, 5.2, 8.3), 0.5, M['red'], seg=10)

K.save_blend('p37')
everything = K.meshes()
K.render_sprite('radar', W, H, hide=T.names)
K.render_part('dish', DW, DH, T, everything)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=60)
