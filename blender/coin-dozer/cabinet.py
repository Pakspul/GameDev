"""Coin Dozer's cabinet, built in Blender (docs/COIN-DOZER.md, "The cabinet from Blender").

The still parts of the machine around the board: the shelf, the rails and their chrome posts, the gutters
and the payout chute, the cabinet's sloping sides, the front apron, the back tower that frames the neon
panel, the header and the marquee's bezel, and (under the node "pins") the pin wall's frame. Every edge is
bevelled and the light is baked into the vertex colours (Unscrew's bake_shading: darker where parts meet,
lighter on outer edges), which is what the flat boxes drawn in code were missing.

What moves, glows or changes per theme stays in code (games/coin-dozer/src/render.js): the pusher, the
coins, the neon panel and the marquee's picture, the bulbs, the light strips, the pins, the glass and the
slot lights. The game multiplies the baked shading with its own materials, picked by material name:

    lacquer   the cabinet's colour (the theme's `cabinet`)
    dark      the black inside the machine: gutters, the chute, the back plate
    shelf     the brushed steel shelf (the only mesh with texture coordinates, for the steel's grain)
    chrome    the rail posts

Every size comes from the game's own config (games/coin-dozer/src/config.js, read with node), so the
cabinet always fits the physics. The numbers it was built from are stored in the file (extras.built_from),
and tests/coin-dozer/rules.test.mjs fails when config.js has changed since: run this script again.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once
    .blender-venv/bin/python blender/coin-dozer/cabinet.py                          # writes games/coin-dozer/models/cabinet.glb
"""
import json
import math
import os
import subprocess
import sys

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'blender', 'unscrew'))
import unscrew_kit as K  # noqa: E402  (bevel, bake_shading, materials)

OUT = os.path.join(ROOT, 'games', 'coin-dozer', 'models', 'cabinet.glb')

# ---- The game's numbers ----------------------------------------------------------------------------------
cfg = json.loads(subprocess.check_output(
    ['node', '-e', 'import("./games/coin-dozer/src/config.js").then(m => console.log(JSON.stringify({ board: m.CONFIG.board, pinWall: m.CONFIG.pinWall })))'],
    cwd=ROOT))
B, PW = cfg['board'], cfg['pinWall']
# The same derived sizes as render.js (keep the two in step).
W, D = B['width'], B['depth']
BACK, FRONT = -D / 2, D / 2
SHELF_BACK = BACK - B['stroke'] - 2
OUTER = W / 2 + 0.7                 # the inside of the cabinet's sides
GUT = OUTER - W / 2
CHUTE, PIT_Y = 0.9, -2.4
PANEL_TOP = PW['top'] + 2.3
MARQUEE = 1.5
SIDE_BACK, SIDE_FRONT, H_BACK, H_FRONT, FOOT, SIDE_T = BACK - 1.2, FRONT + CHUTE + 0.4, 4.2, 1.1, -3.4, 0.45
TOWER = W / 2 + 0.3                 # the back tower's cheeks start here (the neon panel is W + 0.6 wide)
BUILT_FROM = {k: B[k] for k in ('width', 'depth', 'stroke', 'pusherHeight', 'sideOpenFrom', 'railHeight')}
BUILT_FROM.update({'pinTop': PW['top'], 'pinBottom': PW['bottom'], 'pinZ': PW['z']})


def V(x, y, z):
    """The game's axes (y up, +z toward the player) to Blender's (z up, -y toward the viewer); the glTF
    export turns them back."""
    return Vector((x, -z, y))


# Where the game's camera can be (render.js resize: phones, tablets, desktop, both machines), with a margin.
CAMERAS = [V(x, y, z) for x in (-0.4, 0.4) for y, z in ((5.0, 9.0), (7.5, 12.0), (9.5, 14.5))]


# ---- Building blocks --------------------------------------------------------------------------------------
def hexa(name, c, material, step=0.4, bev=0.05, uv=None):
    """A six-sided solid from its eight corners (game axes), c[i][j][k] with i along x, j along y, k along z,
    each face a grid of quads about `step` apart, so the baked shading has vertices to live on. Bevelled."""
    bm = bmesh.new()
    P = lambda i, j, k: V(*c[i][j][k])
    mid = sum((P(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)), Vector()) / 8

    def face(a, b, cc, d):
        # a, b, cc, d go round the face; a grid by bilinear interpolation
        nu = max(1, math.ceil(max((b - a).length, (cc - d).length) / step))
        nv = max(1, math.ceil(max((d - a).length, (cc - b).length) / step))
        at = lambda u, v: a.lerp(b, u / nu).lerp(d.lerp(cc, u / nu), v / nv)
        centre = (a + b + cc + d) / 4
        n = (b - a).cross(d - a).normalized()
        if n.dot(centre - mid) < 0:
            n = -n
        if not any(n.dot(cam - centre) > 0 for cam in CAMERAS):
            # A face no camera ever sees (a bottom, the outside of a side): one polygon through the same edge
            # points as its neighbours, so the mesh stays closed, with nothing inside to shade.
            ring = [(u, 0) for u in range(nu)] + [(nu, v) for v in range(nv)] + [(u, nv) for u in range(nu, 0, -1)] + [(0, v) for v in range(nv, 0, -1)]
            bm.faces.new([bm.verts.new(at(u, v)) for u, v in ring])
            return
        grid = [[bm.verts.new(at(u, v)) for u in range(nu + 1)] for v in range(nv + 1)]
        for v in range(nv):
            for u in range(nu):
                bm.faces.new((grid[v][u], grid[v][u + 1], grid[v + 1][u + 1], grid[v + 1][u]))

    face(P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1))   # bottom
    face(P(0, 1, 0), P(0, 1, 1), P(1, 1, 1), P(1, 1, 0))   # top
    face(P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0))   # -x
    face(P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1))   # +x
    face(P(0, 0, 0), P(0, 1, 0), P(1, 1, 0), P(1, 0, 0))   # back (-z)
    face(P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1))   # front (+z)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uv:
        layer = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for loop in f.loops:
                p = loop.vert.co
                loop[layer].uv = uv(p.x, p.z, -p.y)
    obj = K.mesh_obj(name, bm, material)
    if bev:
        K.bevel(obj, width=bev, segments=2, angle=30)
    return obj


def box(name, x0, x1, y0, y1, z0, z1, material, **kw):
    c = [[[(x, y, z) for z in (z0, z1)] for y in (y0, y1)] for x in (x0, x1)]
    return hexa(name, c, material, **kw)


def post(name, x, z, r, y0, y1, material, seg=32):
    """An upright cylinder with a rounded top edge."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=y1 - y0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(x, (y0 + y1) / 2, z))
    # rings along the height, for the shading
    edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-4]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=max(1, int((y1 - y0) / 0.25)), use_grid_fill=False)
    obj = K.mesh_obj(name, bm, material)
    K.bevel(obj, width=0.06, segments=3, angle=40)
    return obj


# ---- The cabinet --------------------------------------------------------------------------------------------
K.reset_scene()
lacquer = K.mat('lacquer', '#7a1f2b', rough=0.38, metal=0.05)
dark = K.mat('dark', '#09080c', rough=0.9)
shelf_m = K.mat('shelf', '#d4d9e0', rough=0.55, metal=0.9)
chrome = K.mat('chrome', '#f0f3f7', rough=0.12, metal=1.0)

parts = []
# The shelf: brushed steel on top of a dark body, ending exactly where the physics shelf ends.
L = FRONT - SHELF_BACK
parts.append(box('shelf', -W / 2, W / 2, -0.08, 0, SHELF_BACK, FRONT, shelf_m, step=0.4, bev=0.02,
                 uv=lambda x, y, z: ((x + W / 2) / W, (z - SHELF_BACK) / L)))
parts.append(box('shelf_body', -W / 2, W / 2, -1, -0.08, SHELF_BACK, FRONT, dark, step=1, bev=0))
# The payout chute below the front edge, and the gutters along the open sides with their outer walls.
parts.append(box('chute', -OUTER, OUTER, PIT_Y - 0.1, PIT_Y + 0.1, FRONT, FRONT + CHUTE, dark, step=0.5, bev=0))
gut_from = B['sideOpenFrom']
for sx in (-1, 1):
    a, b = sorted((sx * W / 2, sx * OUTER))
    parts.append(box(f'gutter_{sx}', a, b, PIT_Y - 0.1, PIT_Y + 0.1, gut_from, FRONT + CHUTE, dark, step=0.5, bev=0))
    a, b = sorted((sx * (OUTER - 0.04), sx * OUTER))
    parts.append(box(f'gutter_wall_{sx}', a, b, PIT_Y, 0, SHELF_BACK, FRONT + CHUTE, dark, step=0.5, bev=0))
# The front apron below the chute, with a rounded top.
parts.append(box('apron', -OUTER - 0.45, OUTER + 0.45, -3.35, -0.35, FRONT + CHUTE, FRONT + CHUTE + 0.4, lacquer, step=0.4, bev=0.1))
# The rails, from the back to where the gutters open, each ended by a chrome post.
for sx in (-1, 1):
    a, b = sorted((sx * W / 2, sx * OUTER))
    parts.append(box(f'rail_{sx}', a, b, -1, B['railHeight'], SHELF_BACK, gut_from, lacquer, step=0.4, bev=0.06))
    parts.append(post(f'post_{sx}', sx * (W / 2 + GUT / 2), gut_from, GUT / 2, 0, B['railHeight'] + 0.2, chrome))
# The cabinet's sides: tall at the back, sloping down toward the player.
for sx in (-1, 1):
    x0, x1 = (OUTER, OUTER + SIDE_T) if sx > 0 else (-OUTER - SIDE_T, -OUTER)
    prof = {(0, 0): (FOOT, SIDE_BACK), (0, 1): (FOOT, SIDE_FRONT), (1, 0): (H_BACK, SIDE_BACK), (1, 1): (H_FRONT, SIDE_FRONT)}
    c = [[[(x, *prof[(j, k)]) for k in (0, 1)] for j in (0, 1)] for x in (x0, x1)]
    parts.append(hexa(f'side_{sx}', c, lacquer, step=0.45, bev=0.12))
# The back: a dark plate behind the neon panel, and a tower of lacquered cheeks that frame it and stand out
# toward the player, so the panel sits in a recess instead of on a flat wall.
parts.append(box('back_plate', -OUTER - 0.4, OUTER + 0.4, -2, PANEL_TOP, BACK - 0.65, BACK - 0.25, dark, step=0.5, bev=0))
for sx in (-1, 1):
    a, b = sorted((sx * TOWER, sx * (OUTER + 0.4)))
    parts.append(box(f'cheek_{sx}', a, b, B['railHeight'], PANEL_TOP, BACK - 0.65, BACK + 0.55, lacquer, step=0.4, bev=0.08))
# The header under the marquee (its bulbs and trim rod are drawn in code), and the marquee's box with a bezel
# standing out around the lit sign.
parts.append(box('header', -OUTER - 0.4, OUTER + 0.4, PANEL_TOP, PANEL_TOP + 0.5, BACK - 0.65, BACK + 0.25, lacquer, step=0.4, bev=0.08))
mq0, mq1 = PANEL_TOP + 0.5, PANEL_TOP + 0.5 + MARQUEE
parts.append(box('marquee_box', -OUTER - 0.4, OUTER + 0.4, mq0, mq1, BACK - 0.65, BACK + 0.05, lacquer, step=0.4, bev=0.06))
sx_in, sy_in = (W + 1.6) / 2, (MARQUEE - 0.24) / 2     # the lit sign's half size (render.js)
cy = (mq0 + mq1) / 2
for name, x0, x1, y0, y1 in (('bezel_top', -OUTER - 0.4, OUTER + 0.4, cy + sy_in, mq1 + 0.08),
                             ('bezel_bottom', -OUTER - 0.4, OUTER + 0.4, mq0 - 0.02, cy - sy_in),
                             ('bezel_left', -OUTER - 0.4, -sx_in, cy - sy_in, cy + sy_in),
                             ('bezel_right', sx_in, OUTER + 0.4, cy - sy_in, cy + sy_in)):
    parts.append(box(name, x0, x1, y0, y1, BACK + 0.05, BACK + 0.25, lacquer, step=0.35, bev=0.06))

# The pin wall's frame (shown only on that machine): columns beside the glass and the slot plate on top.
pins = bpy.data.objects.new('pins', None)
K.link(pins)
back_pins = []
h0, h1 = PW['bottom'], PW['top'] + 1
for sx in (-1, 1):
    a, b = sorted((sx * W / 2, sx * (W / 2 + 0.34)))
    back_pins.append(box(f'pin_column_{sx}', a, b, h0, h1, BACK - 0.05, BACK + 0.45, lacquer, step=0.35, bev=0.05))
back_pins.append(box('slot_plate', -W / 2 - 0.34, W / 2 + 0.34, PW['top'] + 0.54, PW['top'] + 0.96, PW['z'] - 0.26, PW['z'] + 0.36, lacquer, step=0.35, bev=0.05))
for o in back_pins:
    o.parent = pins

# Light and wear, baked: a longer reach than Unscrew's (1.4 instead of 0.32), so the shelf darkens toward
# the rails and the back, and the panel's recess reads as a recess. Little grime: it's a polished machine.
K.bake_shading(ao_dist=1.4, ao_rays=28, ao=0.85, edge=0.3, grime=0.06, grime_scale=0.7, base=0.9)

scene_extras = bpy.context.scene
scene_extras['built_from'] = json.dumps(BUILT_FROM, sort_keys=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_apply=True,
                          export_yup=True, export_texcoords=True, export_normals=True,
                          export_materials='EXPORT', export_cameras=False, export_lights=False,
                          export_animations=False, export_skins=False, export_morph=False,
                          export_vertex_color='NAME', export_vertex_color_name=K.SHADE)
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
