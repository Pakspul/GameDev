// Freightown: what the 3D view builds with. Reads the Blender models (town.glb: one geometry per model, no loader from
// three.js needed), the one material they all share, and a sheet of loose pieces for what is made in code (draw.js).
import * as THREE from "../../../shared/vendor/three-r186/three.module.js";

export { THREE };
export const lin = (hex) => new THREE.Color(hex);

// ---- Models -------------------------------------------------------------------------------------------------
const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array }, SIZE = { SCALAR: 1, VEC3: 3 };
/** What a material's name says: [how much it takes a copy's own colour, how much it glows at night, glows always]. */
const KIND = (n) => [n === "paint" ? 1 : 0, n === "window" ? 1 : n === "lamp" ? 1.6 : 0, n === "fire" ? 1.5 : n === "lamp" ? 0.25 : 0];

/** town.glb (packed by blender/freightown/pack.py) into { name: geometry }: a model's meshes joined, the material's colour
 *  in the vertices. `name_lo` is the same without its small pieces, for from far. */
export function parseTown(buf) {
  const dv = new DataView(buf); let json, bin = 0;
  if (dv.getUint32(0, true) !== 0x46546c67) throw new Error("not a .glb");
  for (let o = 12; o < dv.byteLength;) { const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true); if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, o + 8, len))); else if (type === 0x004e4942) bin = o + 8; o += 8 + len; }
  const read = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView], A = TYPES[a.componentType], w = SIZE[a.type], b = A.BYTES_PER_ELEMENT, at = bin + (v.byteOffset || 0) + (a.byteOffset || 0), step = (v.byteStride || w * b) / b;
    return { a: new A(buf, at, (a.count - 1) * step + w), n: a.count, step };
  };
  const out = {};
  for (const ni of json.scenes[0].nodes) {
    const root = json.nodes[ni], kids = root.children.map((i) => json.nodes[i]), n = kids.map((k) => json.accessors[json.meshes[k.mesh].primitives[0].attributes.POSITION].count), all = n.reduce((a, b) => a + b, 0);
    const pos = new Float32Array(all * 3), nor = new Int8Array(all * 3), col = new Float32Array(all * 3), kind = new Float32Array(all * 3), idx = []; let base = 0, far = 0;
    kids.forEach((kid, k) => {
      const list = json.meshes[kid.mesh].primitives, at = list[0].attributes, P = read(at.POSITION), Q = read(at.NORMAL), S = read(at._SHADE), f = kid.scale[0];
      for (let i = 0; i < P.n; i++) for (let j = 0; j < 3; j++) { pos[(base + i) * 3 + j] = P.a[i * P.step + j] * f; nor[(base + i) * 3 + j] = Q.a[i * Q.step + j]; }
      for (const p of list) {
        const m = json.materials[p.material], c = m.pbrMetallicRoughness.baseColorFactor, q = KIND(m.name), I = read(p.indices);
        for (let i = 0; i < I.n; i++) { const v = I.a[i], w = (base + v) * 3, s = S.a[v * S.step] / 255; idx.push(base + v); for (let j = 0; j < 3; j++) { col[w + j] = c[j] * s; kind[w + j] = q[j]; } }
      }
      base += P.n; if (!k) far = idx.length;
    });
    const g = new THREE.BufferGeometry(), I = new Uint32Array(idx);
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nor, 3, true)); g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.setAttribute("aKind", new THREE.BufferAttribute(kind, 3)); g.setIndex(new THREE.BufferAttribute(I, 1));
    g.computeBoundingSphere(); g.computeBoundingBox(); out[root.name] = g;
    if (far < idx.length) { const lo = new THREE.BufferGeometry(); for (const k in g.attributes) lo.setAttribute(k, g.attributes[k]); lo.setIndex(new THREE.BufferAttribute(I.slice(0, far), 1)); lo.boundingSphere = g.boundingSphere; lo.boundingBox = g.boundingBox; out[root.name + "_lo"] = lo; }
  }
  return out;
}

/** The material of everything from Blender, and of the roads: vertex colours, a tint per copy, windows that light up at
 *  night (`night`, 0 to 1) and mirror the sky by day (`shine`, its colour). */
export function townMaterial(night, shine, kind = true) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  if (kind) m.onBeforeCompile = (s) => {
    s.uniforms.uNight = night; s.uniforms.uShine = shine;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 aKind;\nuniform float uNight;\nuniform vec3 uShine;\nvarying vec3 vGlow;")
      .replace("#include <color_vertex>", `vColor = vec4(color, 1.0);
        #ifdef USE_INSTANCING_COLOR
          vColor.rgb *= mix(vec3(1.0), instanceColor.rgb, aKind.x);
        #endif
        float on = 1.0; vec3 sky = vec3(0.0);
        #ifdef USE_INSTANCING
          on = step(0.32, fract(sin(dot(floor(position.xyz * 1.1) + floor(instanceMatrix[3].xyz), vec3(12.99, 78.23, 37.7))) * 43758.5));
          if (aKind.y > 0.5 && aKind.y < 1.2) {
            vec3 wn = normalize(mat3(instanceMatrix) * normal), eye = normalize((instanceMatrix * vec4(position, 1.0)).xyz - cameraPosition), r = reflect(eye, wn);
            sky = uShine * (0.1 + 0.75 * pow(1.0 - max(0.0, -dot(eye, wn)), 2.0)) * smoothstep(-0.75, 0.35, r.y + 0.12 * sin(position.y * 1.7 + instanceMatrix[3].x));
          }
        #endif
        vGlow = vec3(1.0, 0.74, 0.36) * aKind.y * uNight * (aKind.y > 1.2 ? 1.0 : on) + vColor.rgb * aKind.z + sky;`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vGlow;").replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance += vGlow;");
  };
  return m;
}

// ---- Geometry in code -------------------------------------------------------------------------------------------
/** Collects flat pieces with a colour each into one geometry. */
export class Sheet {
  constructor() { this.p = []; this.n = []; this.c = []; }
  tri(a, b, c, col, n) { this.p.push(...a, ...b, ...c); this.n.push(...n, ...n, ...n); for (let k = 0; k < 3; k++) this.c.push(col.r, col.g, col.b); }
  quad(a, b, c, d, col, n = [0, 1, 0]) { this.tri(a, b, c, col, n); this.tri(a, c, d, col, n); }
  /** The same, turned round when it would face away from n. */
  face(a, b, c, d, col, n) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], k = (u[1] * v[2] - u[2] * v[1]) * n[0] + (u[2] * v[0] - u[0] * v[2]) * n[1] + (u[0] * v[1] - u[1] * v[0]) * n[2];
    if (k >= 0) this.quad(a, b, c, d, col, n); else this.quad(d, c, b, a, col, n);
  }
  /** A level rectangle at height y. */
  flat(x0, z0, x1, z1, y, col) { if (x1 < x0) [x0, x1] = [x1, x0]; if (z1 < z0) [z0, z1] = [z1, z0]; this.quad([x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0], col); }
  box(x0, y0, z0, x1, y1, z1, col, side = null) {
    const s = side || col.clone().multiplyScalar(0.78);
    this.flat(x0, z0, x1, z1, y1, col);
    this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], s, [0, 0, 1]); this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], s, [0, 0, -1]);
    this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], s, [1, 0, 0]); this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], s, [-1, 0, 0]);
  }
  /** A piece of a ring round (cx, cz) from angle a0 to a1. */
  ring(cx, cz, r0, r1, a0, a1, y, col, seg = 8) {
    for (let k = 0; k < seg; k++) {
      const a = a0 + (a1 - a0) * k / seg, b = a0 + (a1 - a0) * (k + 1) / seg, P = (r, t) => [cx + Math.cos(t) * r, y, cz + Math.sin(t) * r];
      if (a1 > a0) this.quad(P(r0, a), P(r0, b), P(r1, b), P(r1, a), col); else this.quad(P(r1, a), P(r1, b), P(r0, b), P(r0, a), col);
    }
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(this.c, 3));
    return g;
  }
}

/** A picture drawn on a canvas, as a texture. */
export function picture(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
