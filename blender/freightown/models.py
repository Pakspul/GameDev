"""Freightown's models, built in Blender (docs/FREIGHTOWN.md, "Models from Blender").

One file, games/freightown/models/town.glb, holds every model as a top-level node. The game joins a model's meshes
into one and draws all copies of it in one go (instancing), so a model has no moving parts of its own: what moves
(the oil pump's beam, a truck's crate) is a model by itself.

One tile is 4 units. A model stands on z = 0 round the middle of its lot; Blender's -Y is its front, where the road is.
Materials are named by what they are. Four names mean something to the game:
    paint     tinted per copy (roofs, walls, cars, crates)
    window    glass by day, warm light at night
    lamp      glows at night        fire      always glows
The light is baked into vertex colours (bake_shading from Unscrew's kit), which the game multiplies with the colour.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
    .blender-venv/bin/python blender/freightown/models.py                          # about a minute
    .blender-venv/bin/python blender/freightown/models.py --show out.png sky_      # a picture of some models, nothing exported

shapes.py has the materials and the tools (plans, walls, roofs, windows), town.py homes to skyscrapers, industry.py
factories and raw land, transport.py stations, vehicles and what stands in the street, harbour.py the container terminal,
its ship and the storage; pack.py makes the file small.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapes as S  # noqa: E402  (brings bpy)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from harbour import harbour  # noqa: E402
from industry import industry  # noqa: E402
from pack import pack  # noqa: E402
from town import town  # noqa: E402
from transport import transport_all  # noqa: E402

OUT = os.path.join(S.ROOT, 'games', 'freightown', 'models', 'town.glb')
town(), industry(), transport_all(), harbour()


def tris(root, fine=True):
    return sum(len(p.vertices) - 2 for c in root.children if fine or not c.name.split('.')[0].endswith('_fine') for p in c.data.polygons)


if '--show' in sys.argv:                          # a quick look, without the game
    k = sys.argv.index('--show')
    path, want = sys.argv[k + 1], sys.argv[k + 2:]
    show = [m for m in S.ALL if any(m.name.startswith(w) for w in want)]
    for m in S.ALL:
        if m not in show:
            for c in list(m.root.children):
                bpy.data.objects.remove(c)
    x, tall, wide = 0, 0, 0
    for m in show:
        box = [c.matrix_basis @ Vector(v) for c in m.root.children for v in c.bound_box]
        w = max(p.x for p in box) - min(p.x for p in box)
        m.root.location = (x + w / 2, 0, 0)
        x += w + 0.8
        tall = max(tall, max(p.z for p in box))
        print(m.name, tris(m.root), 'triangles,', tris(m.root, False), 'from far')
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples, sc.cycles.use_denoising = 24, False
    sc.render.resolution_x, sc.render.resolution_y = 1500, int(1500 * min(1.1, max(0.34, (tall + 5) / x)))
    sc.view_settings.view_transform = 'Standard'
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.88, 1, 1)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.rotation_euler = 3.2, (0.8, 0.25, 0.7)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', max(x + 1, 0)
    mid = Vector((x / 2 - 0.4, 0, tall * 0.44))
    cam.location = mid + Vector((-24, -70, 52))
    cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(sun), sc.collection.objects.link(cam)
    sc.camera, sc.render.filepath = cam, os.path.abspath(path)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    sys.exit()

# Light and wear, baked into vertex colours.
S.K.bake_shading(ao_dist=1.3, ao_rays=24, ao=0.72, edge=0.14, grime=0.07, grime_scale=0.9, base=0.95)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
S.K.export_glb(OUT)
pack(OUT)
for m in S.ALL:
    print(f'{m.name:12}', tris(m.root), 'triangles,', tris(m.root, False), 'from far')
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
