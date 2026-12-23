"""Makes town.glb small enough for a phone on the road: positions in 16 bits (1/600 of a unit), normals and the
baked light in 8, and one block of vertices per model instead of one per material. It stays a glTF file (extension
KHR_mesh_quantization), so Blender still opens it; only the baked light has a name of its own, _SHADE.

A model is a node with one or two children: the mesh, and `<name>_fine`, the small pieces the game leaves out from far.
"""
import json
import struct

import numpy as np

DTYPE = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
FINE = 600                                        # steps in a unit: the tallest tower is 45 units, 32767 is the most
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def pack(path):
    raw = open(path, 'rb').read()
    n = struct.unpack('<I', raw[12:16])[0]
    j, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def read(i):
        a, w = j['accessors'][i], SIZE[j['accessors'][i]['type']]
        v = j['bufferViews'][a['bufferView']]
        at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        out = np.frombuffer(data, DTYPE[a['componentType']], a['count'] * w, at).reshape(-1, w)
        return out / np.iinfo(out.dtype).max if a.get('normalized') else out

    nodes, meshes, accs, views, blob = [], [], [], [], bytearray()

    def view(b, **more):
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(b), **more})
        blob.extend(b)
        return len(views) - 1

    def mesh(name, prims):
        rows, faces, base = [], [], 0
        for p in prims:
            at, f = p['attributes'], read(p['indices']).ravel().astype(np.int64)
            pos, nor = read(at['POSITION']), read(at['NORMAL'])
            shade = read(at['COLOR_0'])[:, 0] if 'COLOR_0' in at else np.ones(len(pos))
            r = np.concatenate([np.round(pos * FINE), np.round(nor * 127), np.round(shade * 255)[:, None]], 1).astype(np.int64)
            r, back = np.unique(r, axis=0, return_inverse=True)     # corners that are the same after rounding are one
            rows.append(r)
            faces.append((p['material'], back.ravel()[f] + base))
            base += len(r)
        r = np.concatenate(rows)
        assert len(r) < 65536 and np.abs(r[:, :3]).max() < 32768, name
        v = np.zeros(len(r), np.dtype([('p', '<i2', 3), ('x', '<i2'), ('n', 'i1', 3), ('s', 'u1')]))
        v['p'], v['n'], v['s'] = r[:, :3], r[:, 3:6], r[:, 6]
        bv, at = view(v.tobytes(), byteStride=12, target=34962), {}
        for key, off, kind, size, extra in (('POSITION', 0, 5122, 'VEC3', {'min': r[:, :3].min(0).tolist(), 'max': r[:, :3].max(0).tolist()}), ('NORMAL', 8, 5120, 'VEC3', {'normalized': True}), ('_SHADE', 11, 5121, 'SCALAR', {'normalized': True})):
            accs.append({'bufferView': bv, 'byteOffset': off, 'componentType': kind, 'count': len(r), 'type': size, **extra})
            at[key] = len(accs) - 1
        bi, off, out = view(np.concatenate([f for _, f in faces]).astype('<u2').tobytes(), target=34963), 0, []
        for m, f in faces:
            accs.append({'bufferView': bi, 'byteOffset': off * 2, 'componentType': 5123, 'count': len(f), 'type': 'SCALAR'})
            out.append({'attributes': at, 'indices': len(accs) - 1, 'material': m})
            off += len(f)
        meshes.append({'name': name, 'primitives': out})
        nodes.append({'name': name, 'mesh': len(meshes) - 1, 'scale': [1 / FINE] * 3})
        return len(nodes) - 1

    roots = []
    for ni in j['scenes'][j.get('scene', 0)]['nodes']:
        root = j['nodes'][ni]
        near, fine = [], []
        for c in root.get('children', []):
            c = j['nodes'][c]
            (fine if '_fine' in c['name'] else near).extend(j['meshes'][c['mesh']]['primitives'])
        kids = [mesh(root['name'] + '_mesh', near)] + ([mesh(root['name'] + '_fine', fine)] if fine else [])
        nodes.append({'name': root['name'], 'children': kids})
        roots.append(len(nodes) - 1)
    mats = [{'name': m['name'], 'pbrMetallicRoughness': {'baseColorFactor': [round(x, 4) for x in m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])], 'metallicFactor': 0}} for m in j['materials']]
    out = {'asset': {'version': '2.0', 'generator': 'blender/freightown/pack.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
           'scene': 0, 'scenes': [{'nodes': roots}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    head = json.dumps(out, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    blob.extend(b'\0' * (-len(blob) % 4))
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546c67, 2, 28 + len(head) + len(blob)) + struct.pack('<II', len(head), 0x4e4f534a) + head + struct.pack('<II', len(blob), 0x004e4942) + blob)
