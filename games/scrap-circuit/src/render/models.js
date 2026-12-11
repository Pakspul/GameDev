// Cars made in Blender (blender/scrap-circuit/, see docs/SCRAP-CIRCUIT.md "Cars from Blender"): a .glb per car
// class, read here without a loader from three.js's examples. A file holds one mesh in metres, facing +x with
// its tyres on y = 0, and one primitive per material. The material's name says how it's drawn:
//   paint…  the driver's colour         glass…  dark and glossy
//   lamp…   always lit                  tail…   lit, brighter when braking
//   anything else keeps its own colour (black plastic, chrome, tyres, the gun).
// A class without a file, or whose file doesn't load, keeps its shape made in code (cars.js).
import { THREE } from "./geo.js";

export const MODEL_FILES = { tincan: "cars/tincan.glb" };
export const KINDS = ["body", "glass", "lamp", "tail"];

const models = {};          // class -> the parsed model, once loaded
let loading = null;

/** Load every car model (once). Resolves when all have loaded or failed; a failed one is simply left out. */
export function loadCarModels() {
  if (!loading) loading = Promise.all(Object.entries(MODEL_FILES).map(async ([cls, file]) => {
    try {
      const r = await fetch(file);
      if (!r.ok) throw new Error(r.status + " " + r.statusText);
      models[cls] = parseCarModel(await r.arrayBuffer());
    } catch (e) { console.warn(`Scrap Circuit: no Blender model for ${cls} (${file}: ${e.message})`); }
  }));
  return loading;
}

export const carModel = (cls) => models[cls] || null;

export function kindOf(name) {
  const n = (name || "").toLowerCase();
  return n.startsWith("glass") ? "glass" : n.startsWith("lamp") ? "lamp" : n.startsWith("tail") ? "tail" : "body";
}

const COMPONENTS = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const SIZES = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };

/** A .glb (ArrayBuffer) into { parts: [{ name, kind, paint, color: [r, g, b] (linear), position, normal, index }],
 *  min: [x, y, z], max: [x, y, z] }. Only what the cars need: triangles with positions and normals. */
export function parseCarModel(buf) {
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46546c67) throw new Error("not a .glb");
  let json = null, bin = null;
  for (let o = 12; o < dv.byteLength;) {
    const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true);
    if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, o + 8, len)));
    else if (type === 0x004e4942) bin = buf.slice(o + 8, o + 8 + len);
    o += 8 + len;
  }
  if (!json || !bin) throw new Error("a .glb without its JSON or binary chunk");
  const read = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView], T = COMPONENTS[a.componentType], n = a.count * SIZES[a.type];
    if (v.byteStride && v.byteStride !== SIZES[a.type] * T.BYTES_PER_ELEMENT) throw new Error("interleaved data isn't supported");
    return new T(bin.slice((v.byteOffset || 0) + (a.byteOffset || 0)).slice(0, n * T.BYTES_PER_ELEMENT));
  };
  // Each mesh's node, with its transform (the export normally leaves it at rest).
  const m4 = new THREE.Matrix4(), nm = new THREE.Matrix3(), p = new THREE.Vector3();
  const parts = [], min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  const visit = (ni, parent) => {
    const node = json.nodes[ni], local = new THREE.Matrix4();
    if (node.matrix) local.fromArray(node.matrix);
    else local.compose(new THREE.Vector3(...(node.translation || [0, 0, 0])), new THREE.Quaternion(...(node.rotation || [0, 0, 0, 1])),
      new THREE.Vector3(...(node.scale || [1, 1, 1])));
    const world = parent.clone().multiply(local);
    if (node.mesh !== undefined) {
      nm.getNormalMatrix(world);
      for (const prim of json.meshes[node.mesh].primitives) {
        if ((prim.mode ?? 4) !== 4) continue;
        const mat = json.materials?.[prim.material] || {}, pbr = mat.pbrMetallicRoughness || {};
        const position = read(prim.attributes.POSITION), normal = read(prim.attributes.NORMAL);
        for (let i = 0; i < position.length; i += 3) {
          p.fromArray(position, i).applyMatrix4(world).toArray(position, i);
          for (let k = 0; k < 3; k++) { min[k] = Math.min(min[k], position[i + k]); max[k] = Math.max(max[k], position[i + k]); }
          p.fromArray(normal, i).applyMatrix3(nm).normalize().toArray(normal, i);
        }
        const index = prim.indices !== undefined ? Uint32Array.from(read(prim.indices)) : Uint32Array.from({ length: position.length / 3 }, (_, i) => i);
        const name = mat.name || "", c = pbr.baseColorFactor || [1, 1, 1, 1];
        parts.push({ name, kind: kindOf(name), paint: /^paint/i.test(name), color: [c[0], c[1], c[2]], position, normal, index });
      }
    }
    for (const c of node.children || []) visit(c, world);
  };
  const scene = json.scenes[json.scene || 0];
  for (const n of scene.nodes) visit(n, m4);
  if (!parts.length) throw new Error("a .glb without triangles");
  return { parts, min, max };
}

// One geometry per class (positions, normals, triangles, sorted by kind into groups) shared by every car of
// that class; each car adds its own colours.
const shapes = new Map();
function shapeOf(model) {
  let s = shapes.get(model);
  if (s) return s;
  const order = [...model.parts].sort((a, b) => KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind));
  let nv = 0, ni = 0;
  for (const q of order) { nv += q.position.length / 3; ni += q.index.length; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), idx = new Uint32Array(ni), groups = [];
  let v = 0, i = 0;
  for (const q of order) {
    pos.set(q.position, v * 3); nor.set(q.normal, v * 3);
    for (let k = 0; k < q.index.length; k++) idx[i + k] = q.index[k] + v;
    const g = groups[groups.length - 1];
    if (g && g.kind === q.kind) g.count += q.index.length;
    else groups.push({ kind: q.kind, start: i, count: q.index.length });
    q.from = v; q.to = v + q.position.length / 3;
    v = q.to; i += q.index.length;
  }
  s = { order, groups, nv, position: new THREE.BufferAttribute(pos, 3), normal: new THREE.BufferAttribute(nor, 3), index: new THREE.BufferAttribute(idx, 1) };
  shapes.set(model, s);
  return s;
}

const _c = new THREE.Color();

/** A car's geometry from its class's model, the paint in `color` (hex), and the scale that makes it `length`
 *  long. Groups follow KINDS (a group's materialIndex is its kind's index). */
export function modelGeometry(model, color, length) {
  const s = shapeOf(model), col = new Float32Array(s.nv * 3);
  const paint = _c.set(color).toArray();
  for (const q of s.order) {
    const c = q.paint ? paint : q.color;
    for (let k = q.from; k < q.to; k++) { col[k * 3] = c[0]; col[k * 3 + 1] = c[1]; col[k * 3 + 2] = c[2]; }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", s.position);
  g.setAttribute("normal", s.normal);
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  g.setIndex(s.index);
  for (const gr of s.groups) g.addGroup(gr.start, gr.count, KINDS.indexOf(gr.kind));
  g.userData.shared = true;                   // position, normal and index belong to the class: see disposeModelGeometry
  return { geometry: g, scale: length / (model.max[0] - model.min[0]) };
}

/** Free a car's own colours, not the class's shared buffers. */
export function disposeModelGeometry(g) {
  // geometry.dispose() would also free the shared position, normal and index buffers on the GPU; three.js would
  // upload them again for the next car, so it's only wasteful, but there's no need: drop the colours alone.
  g.deleteAttribute("color");
  g.dispose();
}

let env = null;
/** A soft sky for the cars' paint and glass to reflect: light above, the horizon brightest, dark below. */
export function carEnvironment(renderer) {
  if (env) return env;
  const scene = new THREE.Scene(), geo = new THREE.SphereGeometry(10, 32, 16), col = [], c = new THREE.Color();
  const top = new THREE.Color("#b9c7d6"), horizon = new THREE.Color("#f2f2ee"), ground = new THREE.Color("#3a3936");
  for (let i = 0; i < geo.attributes.position.count; i++) {
    const y = geo.attributes.position.getY(i) / 10;
    if (y >= 0) c.copy(horizon).lerp(top, Math.pow(y, 0.6)); else c.copy(horizon).lerp(ground, Math.min(1, -y * 4));
    col.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  scene.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const pm = new THREE.PMREMGenerator(renderer);
  env = pm.fromScene(scene, 0.04).texture;
  pm.dispose(); geo.dispose();
  return env;
}
