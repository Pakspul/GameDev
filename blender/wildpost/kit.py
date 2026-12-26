"""What Wildpost's models are built with (docs/WILDPOST.md, "The look").

A Model collects pieces (boxes, cones, balls, tubes, lathed shapes), each with a colour. finish() bakes soft shading into the
vertex colours, and write() puts all models in one small .glb: positions in 16 bits, normals and colours in 8.

Units: a spot on the map is a hexagon with radius 1, pointy top. Blender's -Y is the side the camera looks from, +Z is up. A tile's
walkable top is z = 0 and its sides go down from there. Animals and couriers look towards -Y and stand on z = 0.

fx says what the game may do with a piece: SWAY (moves in the wind, the more the higher it is), GLOW (gives light),
FLAP (a wing: goes up and down, the more the further from the middle).
"""
import json
import math
import os
import random
import struct

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SWAY, GLOW, FLAP = 'sway', 'glow', 'flap'
MODELS = []
bpy.ops.wm.read_factory_settings(use_empty=True)


def lin(h):
    """'#rrggbb' as linear light."""
    return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))])


def mix(a, b, t):
    a, b = (lin(x) if isinstance(x, str) else x for x in (a, b))
    return a + (b - a) * min(1, max(0, t))


def fade(a, b, z0, z1):
    """A colour that goes from a at height z0 to b at z1."""
    return lambda p, n: mix(a, b, (p.z - z0) / (z1 - z0))


def rough(p, scale, seed=0):
    return noise.noise(Vector((p[0] * scale + seed * 7.1, p[1] * scale + seed * 3.3, p[2] * scale + seed)))


class Model:
    def __init__(self, name):
        self.name, self.parts, self.at = name, [], Matrix.Identity(4)
        MODELS.append(self)

    def place(self, x=0, y=0, z=0, turn=0, size=1, tip=0, lean=0):
        """Where the pieces that follow go. Degrees; size may be one number or three."""
        s = size if isinstance(size, tuple) else (size,) * 3
        self.at = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X') @ Matrix.Rotation(math.radians(lean), 4, 'Y') @ Matrix.Diagonal((*s, 1))
        return self

    def add(self, bm, color, at=(0, 0, 0), rot=(0, 0, 0), size=(1, 1, 1), bevel=0, smooth=False, fx=None, seg=1, facet=False):
        """Take a bmesh in. color: a hex, or a function of (place, normal) in the model;
        facet: asked once per triangle, for crisp edges between colours."""
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('m')
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        o = bpy.data.objects.new('o', me)
        bpy.context.scene.collection.objects.link(o)
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width, b.segments, b.limit_method, b.harden_normals = bevel, seg, 'ANGLE', False
        m = self.at @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Diagonal((*size, 1))
        self.parts.append((o, m, color, fx, facet))
        return self

    # ---- pieces -------------------------------------------------------------------------------------------------
    def box(self, w, d, h, color, at=(0, 0, 0), bevel=.02, **k):
        """Stands on at."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, h / 2)) @ Matrix.Diagonal((w, d, h, 1)))
        return self.add(bm, color, at, bevel=bevel, **k)

    def cone(self, r1, r2, h, color, at=(0, 0, 0), seg=10, **k):
        """Stands on at; r1 below, r2 on top."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=max(r2, .001), depth=h, matrix=Matrix.Translation((0, 0, h / 2)))
        return self.add(bm, color, at, **k)

    def ball(self, r, color, at=(0, 0, 0), size=(1, 1, 1), seg=12, rings=8, smooth=True, **k):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
        return self.add(bm, color, at, size=size, smooth=smooth, **k)

    def lump(self, r, color, at=(0, 0, 0), size=(1, 1, 1), seed=0, amount=.25, fine=2, smooth=False, **k):
        """A bush or a stone: a ball with dents."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=r)
        for v in bm.verts:
            v.co *= 1 + amount * rough(v.co / r, 1.4, seed)
        return self.add(bm, color, at, size=size, smooth=smooth, **k)

    def lathe(self, prof, color, at=(0, 0, 0), seg=16, smooth=True, **k):
        """[(radius, height), ...] from below to the top, turned round."""
        bm = bmesh.new()
        rows = [[bm.verts.new((r * math.cos(t * 2 * math.pi / seg), r * math.sin(t * 2 * math.pi / seg), z)) for t in range(seg)] for r, z in prof]
        for a, b in zip(rows, rows[1:]):
            for t in range(seg):
                bm.faces.new((a[t], a[(t + 1) % seg], b[(t + 1) % seg], b[t]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        return self.add(bm, color, at, smooth=smooth, **k)

    def tube(self, pts, radii, color, seg=7, smooth=True, **k):
        """Along points, with a radius at each (or one for all). For tails, necks, horns, legs."""
        pts = [Vector(p) for p in pts]
        radii = radii if isinstance(radii, (list, tuple)) else [radii] * len(pts)
        bm, rows, side = bmesh.new(), [], None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else t.orthogonal().normalized()
            b = t.cross(side)
            rows.append([bm.verts.new(p + (side * math.cos(a) + b * math.sin(a)) * radii[i]) for a in (2 * math.pi * q / seg for q in range(seg))])
        for a, b in zip(rows, rows[1:]):
            for q in range(seg):
                bm.faces.new((a[q], a[(q + 1) % seg], b[(q + 1) % seg], b[q]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        return self.add(bm, color, smooth=smooth, **k)

    def slab(self, outline, h, color, at=(0, 0, 0), bevel=0, **k):
        """A flat outline [(x, y), ...] with thickness h, standing on at."""
        bm = bmesh.new()
        a, b = [bm.verts.new((x, y, 0)) for x, y in outline], [bm.verts.new((x, y, h)) for x, y in outline]
        bm.faces.new(a[::-1])
        bm.faces.new(b)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
        return self.add(bm, color, at, bevel=bevel, **k)

    # ---- done ---------------------------------------------------------------------------------------------------
    def finish(self, dg, rays=40, far=.8, dark=.8):
        pos, nor, col, fxs, tri = [], [], [], [], []
        for o, m, color, fx, facet in self.parts:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.calc_loop_triangles()
            nm, flip = m.to_3x3().inverted().transposed(), m.determinant() < 0
            cn, vs = me.corner_normals, [m @ v.co for v in me.vertices]
            for t in me.loop_triangles:
                k = len(pos)
                mid = sum((vs[i] for i in t.vertices), Vector()) / 3
                for li in t.loops:
                    p, n = vs[me.loops[li].vertex_index], (nm @ Vector(cn[li].vector)).normalized()
                    pos.append(p)
                    nor.append(n)
                    col.append(color(mid if facet else p, n) if callable(color) else lin(color))
                    fxs.append(fx)
                tri.append((k, k + 2, k + 1) if flip else (k, k + 1, k + 2))
        tree = BVHTree.FromPolygons(pos, tri)
        rnd = random.Random(1)
        dirs = []
        for i in range(rays):                    # more rays straight out than along the surface
            u, a = (i + .5) / rays, i * 2.399963 + rnd.random() * .2
            r = math.sqrt(u)
            dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
        seen = {}
        for i, (p, n) in enumerate(zip(pos, nor)):
            if fxs[i] == GLOW:
                continue
            key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in seen:
                x = n.orthogonal().normalized()
                y, s = n.cross(x), 0
                for a, b, c in dirs:
                    hit = tree.ray_cast(p + n * .004, x * a + y * b + n * c, far)[3]
                    if hit is not None:
                        s += 1 - hit / far
                seen[key] = 1 - dark * s / rays
            s = seen[key]
            col[i] = col[i] * np.array([s ** 1.25, s ** 1.1, s ** .95])   # shade is a little blue
        self.pos, self.nor, self.col, self.fx = np.array(pos), np.array(nor), np.clip(np.array(col), 0, 1), fxs
        return len(tri)


FINE = 4000                                     # steps in a unit
FXCODE = {None: 0, SWAY: 100, FLAP: 180, GLOW: 255}


def write(path):
    """All models in one .glb. A colour is stored as its square root, so dark ones keep their steps (_TINT); _FX is what fx says."""
    dg = bpy.context.evaluated_depsgraph_get()
    nodes, meshes, accs, views, blob = [], [], [], [], bytearray()

    def view(b, **more):
        blob.extend(b'\0' * (-len(blob) % 4))
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(b), **more})
        blob.extend(b)
        return len(views) - 1

    for m in MODELS:
        n = m.finish(dg)
        big = np.abs(m.pos).max()
        fine = min(FINE, int(32000 / big))
        # glTF is Y up: (x, z, -y)
        P, N = m.pos[:, [0, 2, 1]] * [1, 1, -1], m.nor[:, [0, 2, 1]] * [1, 1, -1]
        r = np.concatenate([np.round(P * fine), np.round(N * 127), np.array([[FXCODE[f]] for f in m.fx]), np.round(np.sqrt(m.col) * 255)], 1).astype(np.int64)
        r, back = np.unique(r, axis=0, return_inverse=True)
        assert len(r) < 65536, m.name
        v = np.zeros(len(r), np.dtype([('p', '<i2', 3), ('n', 'i1', 3), ('f', 'u1'), ('c', 'u1', 3), ('x', 'u1')]))
        v['p'], v['n'], v['f'], v['c'] = r[:, :3], r[:, 3:6], r[:, 6], r[:, 7:]
        bv, at = view(v.tobytes(), byteStride=v.itemsize, target=34962), {}
        for key, off, kind, size, extra in (('POSITION', 0, 5122, 'VEC3', {'min': r[:, :3].min(0).tolist(), 'max': r[:, :3].max(0).tolist()}), ('NORMAL', 6, 5120, 'VEC3', {'normalized': True}), ('_FX', 9, 5121, 'SCALAR', {'normalized': True}), ('_TINT', 10, 5121, 'VEC3', {'normalized': True})):
            accs.append({'bufferView': bv, 'byteOffset': off, 'componentType': kind, 'count': len(r), 'type': size, **extra})
            at[key] = len(accs) - 1
        accs.append({'bufferView': view(back.ravel().astype('<u2').tobytes(), target=34963), 'componentType': 5123, 'count': n * 3, 'type': 'SCALAR'})
        meshes.append({'name': m.name, 'primitives': [{'attributes': at, 'indices': len(accs) - 1}]})
        nodes.append({'name': m.name, 'mesh': len(meshes) - 1, 'scale': [1 / fine] * 3})
        print(f'{m.name:12}{n:6} triangles{len(r):7} points')
    out = {'asset': {'version': '2.0', 'generator': 'blender/wildpost/kit.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
           'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    head = json.dumps(out, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    blob.extend(b'\0' * (-len(blob) % 4))
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546c67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4e4f534a) + head + struct.pack('<II', len(blob), 0x004e4942) + blob)
    print('wrote', path, os.path.getsize(path) // 1024, 'KB')
