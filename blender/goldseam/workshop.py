"""Goldseam's surroundings, made in Blender: an evening in a small pottery workshop.

    npm run goldseam:art                    # everything, a few minutes
    ... workshop.py --preview [what ...]    # quick and rough, into test-results/goldseam-art/ only

One room, four pictures in games/goldseam/art/:
- room.webp    the view behind the pot, out of focus (the game lays the pot, in three.js, on top)
- light.webp   the same room all round (equirectangular), squeezed from high dynamic range with x / (1 + x):
               the game unpacks it and lights the pots with it, so the gold reflects this very room
- wheel.webp   the wooden wheel the pot stands on, from straight above
- cloth.webp   the indigo cloth with sashiko stitching under the shards

The pots on the shelves are the game's own shapes (vessel.js), read through node.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow numpy   # once
"""
import json
import math
import os
import random
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'games', 'goldseam', 'art')
TMP = os.path.join(ROOT, 'test-results', 'goldseam-art')
PREVIEW = '--preview' in sys.argv
WHAT = [a for a in sys.argv[1:] if a in ('room', 'light', 'wheel', 'cloth')] or ['room', 'light', 'wheel', 'cloth']


def srgb(c):
    c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def reset(samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples // 5 if PREVIEW else samples
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.025, 0.05, 1)
    return sc


def mat(name, color, rough=0.5, metal=0.0, coat=0.0, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if glow:
        b.inputs['Emission Color'].default_value = (*srgb(color), 1)
        b.inputs['Emission Strength'].default_value = glow
    return m


def wood(name, light, dark, scale=(1, 12, 12), rough=0.55):
    m = mat(name, light, rough)
    nt = m.node_tree
    tc, mp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nz, ramp = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeValToRGB')
    nz.inputs['Scale'].default_value = 1.6
    nz.inputs['Detail'].default_value = 9
    nz.inputs['Distortion'].default_value = 1.1
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.7
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*srgb(dark), 1), (*srgb(light), 1)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.15
    b = nt.nodes['Principled BSDF']
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def box(x, y, z, sx, sy, sz, m, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, 2
    return o


def lathe(profile, x, y, z, s, m, seg=48):
    vs, fs = [], []
    for r, h in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append((r * math.cos(a), r * math.sin(a), h))
    for i in range(len(profile) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    me = bpy.data.meshes.new('pot')
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new('pot', me)
    o.location, o.scale = (x, y, z), (s, s, s)
    bpy.context.scene.collection.objects.link(o)
    return o


def profiles():
    """Each form's outer wall, up and over the lip and back down inside, from the game itself."""
    js = ("import('./games/goldseam/src/vessel.js').then(({FORMS,Vessel})=>{const o={};for(const f in FORMS){if(FORMS[f].dish)continue;"
          "const V=new Vessel(f),a=[[0,0]],b=[];for(let i=0;i<=48;i++){const q=V.Q*i/48,p=V.at(0,q),k=V.back(p);a.push([p.p[2],p.p[1]]);b.unshift([k[2],k[1]])}"
          "o[f]=a.concat(b,[[0,b[b.length-1][1]]])}console.log(JSON.stringify(o))})")
    return json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT))


def light(name, kind, loc, target, energy, color, size=1.0, size_y=None):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, srgb(color)
    if kind == 'AREA':
        d.shape, d.size, d.size_y = 'RECTANGLE', size, size_y or size
    elif kind == 'POINT':
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def room():
    """The workshop. x right, y away, z up; the pot stands at the origin, the bench's top is z = 0."""
    R = random.Random(7)
    oak, dark = wood('oak', '#8a5a34', '#4a2c18'), wood('dark', '#4a3020', '#24150d')
    plaster = mat('plaster', '#5d5a66', 0.95)
    beam = wood('beam', '#3a261a', '#1c110b', (12, 12, 1))
    box(0, 0.0, -0.06, 9, 6.4, 0.12, oak, 0.03)                        # the bench
    box(0, 4.6, 1.6, 12, 0.1, 7, plaster, 0)                           # walls, ceiling, floor
    for x in (-5, 5):
        box(x, 0, 1.6, 0.1, 9.4, 7, plaster, 0)
    box(0, -4.6, 1.6, 12, 0.1, 7, plaster, 0)
    box(0, 0, 4.6, 12, 10, 0.1, beam, 0)
    box(0, 0, -1.9, 12, 10, 0.1, dark, 0)
    for x in (-3, -1, 1, 3):
        box(x, 0, 4.45, 0.18, 10, 0.24, beam)
    # The window behind the bench: dusk, a low moon, small panes
    wx, wz, ww, wh = -0.75, 1.75, 2.7, 2.7
    sky = bpy.data.materials.new('dusk')
    sky.use_nodes = True
    nt = sky.node_tree
    nt.nodes.clear()
    tc, sep, ramp, em, out = (nt.nodes.new(n) for n in ('ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeValToRGB', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial'))
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 1.0
    e[0].color, e[1].color = (*srgb('#f2a36b'), 1), (*srgb('#223a78'), 1)
    for p, c in ((0.22, '#e08a86'), (0.45, '#8a78b4'), (0.7, '#4a62a8')):
        n = ramp.color_ramp.elements.new(p)
        n.color = (*srgb(c), 1)
    em.inputs['Strength'].default_value = 2.4
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(wx, 4.52, wz), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.scale = (ww, wh, 1)
    o.data.materials.append(sky)
    hills = mat('hills', '#2a2c54', 1, glow=0.35)
    for k, (h, c) in enumerate(((0.62, hills), (0.42, mat('hills2', '#1a1a38', 1, glow=0.2)))):
        for i in range(6):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(wx - 1.0 + i * 0.4, 4.5 - k * 0.02, wz - wh / 2))
            q = bpy.context.object
            q.scale = (0.35, 0.006, h * (0.6 + 0.5 * R.random()))
            q.data.materials.append(c)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.14, fill_type='NGON', location=(wx - ww / 8, 4.49, wz + wh * 0.375), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(mat('moon', '#fff3d6', 1, glow=6))
    for i in range(5):
        box(wx - ww / 2 + i * ww / 4, 4.44, wz, 0.07 if i % 4 else 0.14, 0.1, wh, beam)
        box(wx, 4.44, wz - wh / 2 + i * wh / 4, ww, 0.1, 0.07 if i % 4 else 0.14, beam)
    box(wx, 4.3, wz - wh / 2 - 0.08, ww + 0.4, 0.4, 0.08, oak)
    box(wx, 4.5, wz - wh / 2 - 0.55, ww + 0.4, 0.1, 0.9, plaster, 0)     # below the sill, over the hills' feet
    # Shelves with pots to the right and left
    P = profiles()
    glazes = [mat(f'g{i}', c, 0.22, coat=0.6) for i, c in enumerate(('#e8e2d2', '#3f6ab0', '#a4c4ac', '#a83a2e', '#d2794a', '#22407a', '#c9a878', '#2c2a30', '#5fa384', '#f0b83a'))]
    names = [n for n in P]
    for side, x0, x1 in ((1, 1.15, 4.6), (-1, -4.6, -2.5)):
        for z in (0.75, 1.75, 2.75):
            box((x0 + x1) / 2, 4.25, z, x1 - x0, 0.55, 0.06, dark)
            x = x0 + 0.3
            while x < x1 - 0.2:
                s = 0.3 + 0.08 * R.random()
                lathe(P[R.choice(names)], x, 4.25, z + 0.03, s, R.choice(glazes))
                x += 0.62 + 0.25 * R.random()
    # On the bench, further back: jars with brushes, a stack of bowls
    brush = mat('brush', '#caa06a', 0.6)
    for x, y in ((2.15, 2.3), (-2.3, 2.5)):
        lathe(P['mug'], x, y, 0, 0.34, glazes[0 if x > 0 else 5])
        for i in range(7):
            a, t = R.random() * 6.28, 0.1 + 0.12 * R.random()
            bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.0, location=(x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), 0.6), rotation=(t * math.sin(a), -t * math.cos(a), 0))
            bpy.context.object.data.materials.append(brush)
    for i in range(4):
        lathe(P['bowl'], 1.45, 2.75, i * 0.12, 0.36, glazes[(i * 3) % 10])
    lathe(P['waterjar'], -1.45, 2.7, 0, 0.42, glazes[2])
    # A paper lantern, a second one out of view, and a high window behind the player: the front light
    paper = mat('paper', '#ffb765', 0.9, glow=4.5)
    for x, y, z, r in ((1.28, 2.6, 2.86, 0.33), (3.4, -2.2, 2.2, 0.5)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=48, ring_count=24)
        o = bpy.context.object
        o.scale = (1, 1, 0.86)
        o.data.materials.append(paper)
        for p in o.data.polygons:
            p.use_smooth = True
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=4.5 - z, location=(x, y, (4.5 + z) / 2))
        bpy.context.object.data.materials.append(dark)
        light('lamp', 'POINT', (x, y - r - 0.15, z - 0.2), (0, 0, 0), 60, '#ffb060', 0.3)
    pane = mat('pane', '#dfe9ff', 1, glow=11)
    for i in range(3):
        for j in range(2):
            box(-3.6 + i * 1.0, -4.5, 1.9 + j * 1.15, 0.9, 0.04, 1.05, pane, 0)
    light('day', 'AREA', (-2.6, -4.2, 2.7), (0, 0, 0.8), 230, '#dfe9ff', 2.8, 2.2)


def save_webp(png, name, quality=84, mode='RGB'):
    im = Image.open(png).convert(mode)
    if PREVIEW:
        print('preview', png)
        return
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    im.save(p, 'WEBP', quality=quality, method=6)
    print(name, im.size, os.path.getsize(p) // 1024, 'KB')


def camera(sc, loc, target, lens=40):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    return cam


def do_room():
    sc = reset(140)
    room()
    cam = camera(sc, (0, -4.3, 1.5), (0, 1.0, 1.0), 30)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 4.2
    cam.data.dof.aperture_fstop = 0.32
    s = 480 if PREVIEW else 1200
    sc.render.resolution_x, sc.render.resolution_y = s, s
    sc.view_settings.exposure = 0.15
    png = os.path.join(TMP, 'room.png')
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    save_webp(png, 'room.webp', 80)


def do_light():
    sc = reset(200)
    room()
    cam = camera(sc, (0, 0, 0.9), (0, 1, 0.9))
    cam.data.type = 'PANO'
    cam.data.panorama_type = 'EQUIRECTANGULAR'
    sc.render.resolution_x, sc.render.resolution_y = 512, 256
    sc.render.image_settings.file_format = 'OPEN_EXR'
    exr = os.path.join(TMP, 'light.exr')
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(exr)
    im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], dtype=np.float32).reshape(256, 512, 4)[::-1, :, :3]
    print('light: mean', a.mean(), 'max', a.max())
    b = np.sqrt(np.clip(a, 0, None) / (1 + np.clip(a, 0, None)))  # a square root: more steps in the dark
    png = os.path.join(TMP, 'light.png')
    Image.fromarray((b * 255 + 0.5).astype(np.uint8)).save(png)
    save_webp(png, 'light.webp', 92)


def do_wheel():
    sc = reset(160)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    w = wood('wheel', '#a8743f', '#5d3819', (1.2, 14, 1), 0.42)
    prof = [(0, 0.1), (0.2, 0.1), (0.21, 0.092), (0.22, 0.1), (0.7, 0.1), (0.71, 0.09), (0.72, 0.1), (0.8, 0.1), (0.81, 0.09), (0.82, 0.1), (0.95, 0.1), (0.975, 0.09), (0.985, 0.07), (0.985, 0)]
    lathe(prof, 0, 0, 0, 1, w, 160)
    light('key', 'AREA', (-3, 3, 5), (0, 0, 0), 260, '#fff2e0', 3)
    light('fill', 'AREA', (3, -3, 5), (0, 0, 0), 90, '#d0dcff', 4)
    cam = camera(sc, (0, 0, 5), (0, 0.0001, 0))
    cam.rotation_euler = (0, 0, 0)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 2
    sc.render.resolution_x = sc.render.resolution_y = 512
    png = os.path.join(TMP, 'wheel.png')
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    save_webp(png, 'wheel.webp', 84, 'RGBA')


def do_cloth():
    """Indigo cotton with rows of running stitch: overlapping waves (seigaiha), the way sashiko does them."""
    W, H = 1536, 768
    R = random.Random(3)
    st = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(st)
    r = 128
    for row in range(-1, H // (r // 2) + 3):
        for i in range(-1, W // (2 * r) + 2):
            cx, cy = i * 2 * r + (r if row % 2 else 0), row * r // 2 + r // 2
            for rr in (r, r * 0.68, r * 0.36):
                n = int(rr / 5)
                for k in range(n):  # stitches: a dash, a gap, a dash; only the part no other wave covers
                    a0 = math.pi + (k + 0.18) / n * math.pi
                    a1 = a0 + 0.62 / n * math.pi
                    p, q = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for a in (a0, a1)]
                    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                    if any(math.hypot(m[0] - cx - dx, m[1] - cy - dy) < r - 2 for dx, dy in ((-r, r / 2), (r, r / 2), (0, r))):
                        continue
                    d.line([p, q], fill=130 + R.randint(0, 50), width=4)
    st = st.filter(ImageFilter.GaussianBlur(0.8))
    os.makedirs(TMP, exist_ok=True)
    stitch = os.path.join(TMP, 'stitch.png')
    st.save(stitch)
    sc = reset(120)
    m = mat('indigo', '#1e2a52', 0.95)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(stitch)
    tex.image.colorspace_settings.name = 'Non-Color'
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 5
    nz.inputs['Detail'].default_value = 5
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*srgb('#18224a'), 1)
    ramp.color_ramp.elements[1].color = (*srgb('#2b3b72'), 1)
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color2'].default_value = (*srgb('#7382b4'), 1)
    weave = nt.nodes.new('ShaderNodeTexChecker')
    weave.inputs['Scale'].default_value = 420
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 0.12
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.01
    for a, z in ((tc.outputs['UV'], tex.inputs['Vector']), (tc.outputs['Object'], nz.inputs['Vector']), (nz.outputs['Fac'], ramp.inputs['Fac']), (ramp.outputs['Color'], mix.inputs['Color1']),
                 (tex.outputs['Color'], mix.inputs['Fac']), (mix.outputs['Color'], b.inputs['Base Color']), (tc.outputs['UV'], weave.inputs['Vector']), (weave.outputs['Fac'], add.inputs[0]),
                 (tex.outputs['Color'], add.inputs[2]), (add.outputs['Value'], bump.inputs['Height']), (bump.outputs['Normal'], b.inputs['Normal'])):
        nt.links.new(a, z)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=300, y_subdivisions=150, size=1)
    o = bpy.context.object
    for v in o.data.vertices:
        x, y = v.co.x * 4, v.co.y * 2
        v.co = (x, y, 0.035 * math.sin(x * 2.2 + 1.5 * math.sin(y * 2.1)) * math.sin(y * 1.7 + 0.6) + 0.02 * math.sin(x * 5.1 - y * 3.3))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    light('key', 'AREA', (-4, 3, 2.6), (0, 0, 0), 420, '#ffe8cc', 2)
    light('fill', 'AREA', (4, -2, 4), (0, 0, 0), 120, '#b8c8ff', 4)
    cam = camera(sc, (0, 0, 5), (0, 0.0001, 0))
    cam.rotation_euler = (0, 0, 0)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 3.9
    sc.render.resolution_x, sc.render.resolution_y = 1200, 600
    png = os.path.join(TMP, 'cloth.png')
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    save_webp(png, 'cloth.webp', 78)


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    for w in WHAT:
        globals()['do_' + w]()
