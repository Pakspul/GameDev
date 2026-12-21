"""Goldseam's cover: a photograph of the game's own pots on the bench of the workshop (workshop.py), with their gold,
games/goldseam/cover.webp (1080 x 540). Run it through scripts/goldseam-cover.mjs, which first writes the pots' geometry and
paintings to test-results/goldseam-cover/.

    npm run goldseam:cover [-- --preview]

The hub lays its text over the left of the picture, so the pots stand in the right part.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import workshop as W  # noqa: E402

DIR = os.path.join(W.ROOT, 'test-results', 'goldseam-cover')
ALONG = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # the game's up is y, Blender's is z


def glaze(name, path):
    m = W.mat(name, '#ffffff', 0.16, coat=0.5)
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m


def gold():
    m = W.mat('gold', '#ffc54a', 0.2, metal=1)
    nt = m.node_tree
    nz, bump = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeBump')
    nz.inputs['Scale'].default_value = 9
    bump.inputs['Strength'].default_value = 0.12
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    b = nt.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (*W.srgb('#ff9a1e'), 1)
    b.inputs['Emission Strength'].default_value = 0.12
    return m


def pot(name, loc, turn, scale, metal, spread=()):
    """Set a pot on the bench; `spread`: where its loose shards lie ((x, y, turn), ...)."""
    d = json.load(open(os.path.join(DIR, name + '.json')))
    mats = {'glaze': glaze(name, os.path.join(DIR, name + '.png')), 'clay': W.mat(name + 'clay', d['clay'], 0.95), 'gold': metal}
    base = Matrix.Translation(loc) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(scale, 4)
    lying = {}
    for part in d['parts']:
        p, i = part['p'], part['i']
        vs = [Vector(p[k:k + 3]) for k in range(0, len(p), 3)]
        if part.get('place'):
            h = part['place']
            o, ax = Vector(h['p']), [Vector(h[a]) for a in 'xyz']
            key = tuple(h['p'])
            lying.setdefault(key, spread[len(lying) % len(spread)])
            x, y, a = lying[key]
            local = [Vector([(v - o).dot(e) for e in ax]) for v in vs]
            used = [local[k] for k in i]
            low = min(v.z for v in used)
            lay = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.06, 4, 'X') @ Matrix.Scale(scale, 4)
            co = [lay @ (v - Vector((0, 0, low - 0.02))) for v in local]
        else:
            co = [base @ (ALONG @ v) for v in vs]
        me = bpy.data.meshes.new(name)
        me.from_pydata(co, [], [i[k:k + 3] for k in range(0, len(i), 3)])
        if part.get('uv'):
            uv, layer = part['uv'], me.uv_layers.new()
            for l in me.loops:
                layer.data[l.index].uv = uv[l.vertex_index * 2:l.vertex_index * 2 + 2]
        me.materials.append(mats[part['mat']])
        for f in me.polygons:
            f.use_smooth = part['mat'] != 'clay'
        o2 = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o2)


def main():
    sc = W.reset(170)
    W.room()
    g = gold()
    pot('hero', (1.0, -1.0, 0.0), 0.55, 0.47, g)
    pot('bowl', (1.45, -1.72, 0.0), -0.35, 0.3, g)
    pot('open', (0.42, -1.5, 0.0), 0.3, 0.28, g, ((0.72, -1.98, 0.5), (0.98, -2.06, 2.3), (0.42, -2.12, 4.0)))
    # a few lumps of gold
    for x, y, r in ((1.13, -2.2, 0.034), (1.2, -2.14, 0.022), (1.21, -2.24, 0.018)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=(x, y, r * 0.5))
        o = bpy.context.object
        o.scale = (1.15, 1, 0.62)
        t = bpy.data.textures.new('dent', 'CLOUDS')
        t.noise_scale = 0.05
        d = o.modifiers.new('d', 'DISPLACE')
        d.texture, d.strength = t, r * 0.5
        o.data.materials.append(g)
        for f in o.data.polygons:
            f.use_smooth = True
    W.light('key', 'AREA', (-2.2, -4.2, 2.6), (1, -1.5, 0.5), 30, '#fff0dc', 1.3)
    W.light('rim', 'AREA', (3.6, 0.6, 2.2), (1.2, -1.5, 0.6), 60, '#ffb060', 0.9)
    cam = W.camera(sc, (0.42, -4.35, 1.12), (0.42, -1.4, 0.4), 37)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 3.0
    cam.data.dof.aperture_fstop = 0.9
    sc.render.resolution_x, sc.render.resolution_y = 1080, 540
    sc.view_settings.exposure = 0.0
    png = os.path.join(DIR, 'cover.png')
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    if not W.PREVIEW:
        out = os.path.join(W.ROOT, 'games', 'goldseam', 'cover.webp')
        Image.open(png).convert('RGB').save(out, quality=86, method=6)
        print('wrote', out, os.path.getsize(out))


main()
