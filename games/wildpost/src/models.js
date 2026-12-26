// Reads wild.glb, which blender/wildpost/kit.py wrote: one shape per model, no loader from three.js needed.
const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array }, SIZE = { SCALAR: 1, VEC3: 3 };

/** { name: { position, normal, tint, fx, index } }, plain arrays. tint is the square root of the colour; fx: see kit.py. */
export function parse(buf) {
  const dv = new DataView(buf); let json, bin = 0;
  if (dv.getUint32(0, true) !== 0x46546c67) throw new Error("not a .glb");
  for (let o = 12; o < dv.byteLength;) { const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true); if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, o + 8, len))); else if (type === 0x004e4942) bin = o + 8; o += 8 + len; }
  const read = (i, out, f = 1) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView], A = TYPES[a.componentType], w = SIZE[a.type], b = A.BYTES_PER_ELEMENT, step = (v.byteStride || w * b) / b, all = v.byteStride ? new A(buf, bin + v.byteOffset + (a.byteOffset || 0) - ((a.byteOffset || 0) % b), Math.floor((v.byteLength - (a.byteOffset || 0)) / b)) : new A(buf, bin + v.byteOffset, a.count);
    const to = new (out || A)(a.count * w);
    for (let k = 0; k < a.count; k++) for (let j = 0; j < w; j++) to[k * w + j] = all[k * step + j] * f;
    return to;
  };
  return Object.fromEntries(json.scenes[0].nodes.map((n) => {
    const node = json.nodes[n], p = json.meshes[node.mesh].primitives[0], at = p.attributes;
    return [node.name, { position: read(at.POSITION, Float32Array, node.scale[0]), normal: read(at.NORMAL), tint: read(at._TINT), fx: read(at._FX), index: read(p.indices) }];
  }));
}
