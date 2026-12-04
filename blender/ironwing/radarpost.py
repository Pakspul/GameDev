"""Ironwing's radar post (enemy type "radarpost") on a mountain summit (docs/IRONWING.md, "Earth's buildings").

Builds the model with the style sheet in kit.py, saves blender/ironwing/radarpost.blend and renders two sprites:
games/ironwing/sprites/radarpost.png, what stands still (30 x 30 field units: an eight-sided concrete platform
with its railing, the equipment hut with its warning light, the stair down the mountain, the mast), and
radardish.png, the antenna that turns (30 x 26, its mast in the middle, the dish out along +X).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/radarpost.py [preview.png]

A small mountain radar station, the kind that sits on a summit to watch the valleys: a round, deep dish tilted to
the sky on an arm, the feed held in front of it on three struts. About 9 m across, 3.2 units a metre. Pale grey
concrete and a white dish, so it reads on rock and on snow; olive steel.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
import bmesh  # noqa: E402  (after bpy, which kit imports)
from mathutils import Vector  # noqa: E402

W, H = 30, 30          # what stands still (sprites.js: ["radarpost", 30, 30, ...])
DW, DH = 30, 26        # the antenna, its mast in the middle (sprites.js: ["radardish", 30, 26, ...])

sc = K.setup(W, H)
M = {
    'concrete': K.camo('rp_concrete', '#c4beb1', '#aea798', scale=0.025, amount=0.6, rough=0.9),
    'edge': K.mat('rp_edge', '#9c968a', 0.9),
    'rail': K.mat('rp_rail', '#e2b83a', 0.5),
    'olive': K.camo('rp_olive', '#5f6439', '#4a4e2c', scale=0.12, amount=0.62),
    'olive_flat': K.mat('rp_olive_flat', '#666b3e', 0.6),
    'roof': K.mat('rp_roof', '#7b7f62', 0.6, metal=0.2),
    'metal': K.mat('rp_metal', 'gunmetal', 0.4, metal=0.7),
    'dish': K.mat('rp_dish', '#f2f1ea', 0.4),
    'dish_back': K.mat('rp_dish_back', '#a9adb2', 0.5, metal=0.3),
    'dark': K.mat('rp_dark', '#262420', 0.85),
    'red': K.mat('rp_red', '#ff4a5a', 0.3, emit=2.0),
}

# ---- What stands still: the platform, its railing, the hut, the stair, the mast ----
R8 = 12.6
K.cyl('platform', (0, 0, -0.4), (0, 0, 1.4), R8, M['edge'], seg=8)
K.cyl('deck', (0, 0, 1.4), (0, 0, 1.7), R8 - 0.7, M['concrete'], seg=8)
for k in range(8):
    a, b = (k + 0.5) * math.tau / 8, (k + 1.5) * math.tau / 8
    pa = Vector(((R8 - 0.9) * math.cos(a), (R8 - 0.9) * math.sin(a), 0))
    pb = Vector(((R8 - 0.9) * math.cos(b), (R8 - 0.9) * math.sin(b), 0))
    if k == 5:  # the gap for the stair (bottom right)
        continue
    K.cyl('rail', pa + Vector((0, 0, 4.0)), pb + Vector((0, 0, 4.0)), 0.16, M['rail'], seg=5)
    for t in (0.0, 0.5):
        p = pa.lerp(pb, t)
        K.cyl('post', p + Vector((0, 0, 1.7)), p + Vector((0, 0, 4.0)), 0.14, M['rail'], seg=5)
# The stair down the mountain, through the gap.
for k in range(3):
    d = R8 - 0.2 + k * 0.6
    a = 5.5 * math.tau / 8 + 0.18
    o = K.box('step', (-0.3, 0.3), (-1.6, 1.6), (1.2 - k * 0.3, 1.45 - k * 0.3), M['metal'], bevel=0.02)
    o.location = (d * math.cos(a), d * math.sin(a), 0)
    o.rotation_euler = (0, 0, a)
# The hut: a container for the equipment, its door, a vent, the warning light on its roof.
hut = K.box('hut', (-10.0, -3.2), (3.6, 9.4), (1.7, 7.0), M['olive'], bevel=0.25)
hut.rotation_euler = (0, 0, math.radians(-22))
roof = K.box('hut_roof', (-10.2, -3.0), (3.4, 9.6), (7.0, 7.3), M['roof'], bevel=0.1)
roof.rotation_euler = (0, 0, math.radians(-22))
vent = K.box('hut_vent', (-8.6, -7.2), (5.0, 6.4), (7.3, 7.9), M['metal'], bevel=0.05)
vent.rotation_euler = (0, 0, math.radians(-22))
K.cyl('warning', (-3.6, 10.0, 7.3), (-3.6, 10.0, 8.1), 0.6, M['red'], seg=10)
K.box('cabinet', (6.0, 9.4), (-6.6, -4.2), (1.7, 4.6), M['olive_flat'], bevel=0.15)
K.cyl('mast', (0, 0, 1.7), (0, 0, 6.5), 1.8, M['olive_flat'], seg=16)

# ---- The antenna: the arm out to +X, a deep round dish tilted to the sky, the feed on three struts ----
with K.part('antenna', (0, 0)) as T:
    K.cyl('bearing', (0, 0, 6.5), (0, 0, 7.6), 2.4, M['metal'], seg=20)
    K.box('arm', (0, 6.0), (-0.9, 0.9), (7.2, 8.4), M['olive'], bevel=0.12)
    el = math.radians(40)                 # the dish looks 40 degrees above the horizon, along +X
    ax = Vector((math.cos(el), 0, math.sin(el)))
    e1 = Vector((0, 1, 0))
    e2 = ax.cross(e1)
    c = Vector((5.4, 0, 11.0))            # the middle of the dish
    R, f = 9.2, 6.4                      # its radius and focal length
    bm = bmesh.new()
    rings, seg = 6, 32
    mid = bm.verts.new(c)
    rows = []
    for i in range(1, rings + 1):
        r = R * i / rings
        rows.append([bm.verts.new(c + ax * (r * r / (4 * f)) + e1 * (r * math.cos(t)) + e2 * (r * math.sin(t)))
                     for t in (math.tau * j / seg for j in range(seg))])
    for j in range(seg):
        bm.faces.new((mid, rows[0][j], rows[0][(j + 1) % seg]))
    for a, b in zip(rows, rows[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((a[j], b[j], b[k], a[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    dish = K.obj('dish', bm, M['dish'], True)
    sol = dish.modifiers.new('thick', 'SOLIDIFY')
    sol.thickness = 0.4
    rim = [c + ax * (R * R / (4 * f)) + e1 * (R * math.cos(t)) + e2 * (R * math.sin(t)) for t in (math.tau * j / seg for j in range(seg + 1))]
    for a, b in zip(rim, rim[1:]):
        K.cyl('rim', a, b, 0.3, M['dish_back'], seg=6)
    K.cyl('hub', c - ax * 1.2, c + ax * 0.3, 1.4, M['dish_back'], seg=14)
    # The feed at the focus, on three struts from the rim.
    feed = c + ax * f
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        K.cyl('strut', c + ax * (R * R / (4 * f) * 0.7) + (e1 * math.cos(t) + e2 * math.sin(t)) * R * 0.85, feed, 0.14, M['metal'], seg=5)
    K.cyl('feed', feed - ax * 0.6, feed + ax * 0.6, 0.8, M['dark'], seg=12)

K.save_blend('radarpost')
everything = K.meshes()
K.render_sprite('radarpost', W, H, hide=T.names)
K.render_part('radardish', DW, DH, T, everything)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=60)
