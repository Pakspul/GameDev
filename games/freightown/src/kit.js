// Freightown: what the renderer builds with. Reads the Blender models (town.glb: one geometry per model, no loader
// from three.js needed), the one material they all share, and the geometry made in code: roads, rails and the land.
// One tile is T units; the map's middle is at 0, x is east, z is south, y is up.
import * as THREE from "../../../shared/vendor/three-r186/three.module.js";
import { CONFIG as C, DIRS, TERRAIN as TT } from "./config.js";
import { noise2 } from "./map.js";

export { THREE };
export const T = 4, N = C.size, OUTSIDE = 18;        // tiles of land shown beyond the map
export const wx = (x) => (x - N / 2 + 0.5) * T;      // the middle of tile column x
export const lin = (hex) => new THREE.Color(hex);
export const WATER_Y = -0.55;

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

/** Where something is on a tile: it came in moving in direction `din` and leaves in `dout`, `t` of the way (0..1),
 *  `off` to the right of the middle. Straight on, or a quarter of a circle. Fills o with x, z and the heading. */
export function onTile(cx, cz, din, dout, t, off, o) {
  const [ax, az] = DIRS[din], [bx, bz] = DIRS[dout];
  if (din === dout || ((din + 2) & 3) === dout) { o.x = cx + ax * (t - 0.5) * T - az * off; o.z = cz + az * (t - 0.5) * T + ax * off; o.a = Math.atan2(ax, az); return o; }
  const right = ((din + 1) & 3) === dout, r = T / 2 + (right ? -off : off), th = t * Math.PI / 2, c = Math.cos(th), s = Math.sin(th);
  const px = cx + (bx - ax) * T / 2, pz = cz + (bz - az) * T / 2;
  o.x = px + (-bx * c + ax * s) * r; o.z = pz + (-bz * c + az * s) * r;
  o.a = Math.atan2(bx * s + ax * c, bz * s + az * c);
  return o;
}
const DIR_ANGLE = [-Math.PI / 2, 0, Math.PI / 2, Math.PI];
/** A corner tile's ring: the point it turns round and its two angles. */
function corner(cx, cz, a, b) {
  const px = cx + (DIRS[a][0] + DIRS[b][0]) * T / 2, pz = cz + (DIRS[a][1] + DIRS[b][1]) * T / 2;
  let t0 = DIR_ANGLE[(b + 2) & 3], t1 = DIR_ANGLE[(a + 2) & 3]; while (t1 - t0 > Math.PI) t1 -= 2 * Math.PI; while (t0 - t1 > Math.PI) t1 += 2 * Math.PI;
  return t1 > t0 ? [px, pz, t0, t1] : [px, pz, t1, t0];
}

const ROAD = { asphalt: lin("#5d626b"), avenue: lin("#4f545d"), walk: lin("#cfcabd"), line: lin("#f4f1e6"), yellow: lin("#f0b93a"), deck: lin("#b7b3a8"), rail: lin("#aab4bd"), tie: lin("#7b5a3e"), ballast: lin("#a79c8b"), planks: lin("#6e6a63") };
const dirsOf = (m) => [0, 1, 2, 3].filter((d) => m & (1 << d));

/** Every road as one geometry: asphalt, pavements, lines, zebra crossings, bridges. */
export function roadGeometry(city) {
  const s = new Sheet(), Y = 0.05, W = 0.1;
  const tile = (cx, cz, m, lv, water, cross) => {
    const w = lv === 2 ? 1.62 : 1.2, k = lv === 2 ? 1.92 : 1.62, col = lv === 2 ? ROAD.avenue : ROAD.asphalt, ds = dirsOf(m);
    const arm = (d, a, b, l0, l1, y, c) => { const [dx, dz] = DIRS[d]; s.flat(cx + dx * a - dz * l0, cz + dz * a + dx * l0, cx + dx * b - dz * l1, cz + dz * b + dx * l1, y, c); };
    if (water) {
      s.flat(cx - T / 2, cz - T / 2, cx + T / 2, cz + T / 2, 0.02, ROAD.deck);
      for (let d = 0; d < 4; d++) if (!(m & (1 << d))) { const [dx, dz] = DIRS[d], e = T / 2; s.box(cx + dx * e - Math.abs(dz) * e - 0.09, -0.35, cz + dz * e - Math.abs(dx) * e - 0.09, cx + dx * e + Math.abs(dz) * e + 0.09, 0.42, cz + dz * e + Math.abs(dx) * e + 0.09, ROAD.deck); }
      s.box(cx - 0.5, -2.2, cz - 0.5, cx + 0.5, 0, cz + 0.5, ROAD.deck);
    }
    if (ds.length === 2 && ((ds[0] + 2) & 3) !== ds[1]) {             // a bend
      const [px, pz, a0, a1] = corner(cx, cz, ds[0], ds[1]), h = T / 2;
      s.ring(px, pz, h - w, h + w, a0, a1, Y, col); s.ring(px, pz, h - k, h - w, a0, a1, W, ROAD.walk); s.ring(px, pz, h + w, h + k, a0, a1, W, ROAD.walk);
      if (lv === 2) { s.ring(px, pz, h - 0.09, h - 0.03, a0, a1, Y + 0.02, ROAD.yellow); s.ring(px, pz, h + 0.03, h + 0.09, a0, a1, Y + 0.02, ROAD.yellow); }
      else for (let j = 0; j < 3; j++) { const da = (a1 - a0) / 3; s.ring(px, pz, h - 0.045, h + 0.045, a0 + da * (j + 0.25), a0 + da * (j + 0.75), Y + 0.02, ROAD.line, 2); }
      return;
    }
    s.flat(cx - w, cz - w, cx + w, cz + w, Y, col);
    for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) s.flat(cx + x * w, cz + z * w, cx + x * k, cz + z * k, W, ROAD.walk);
    for (let d = 0; d < 4; d++) {
      if (m & (1 << d)) { arm(d, w, T / 2, -w, w, Y, col); arm(d, k, T / 2, w, k, W, ROAD.walk); arm(d, k, T / 2, -k, -w, W, ROAD.walk); }
      else arm(d, w, k, -w, w, W, ROAD.walk);
    }
    if (cross) return;
    const many = ds.length > 2;
    for (const d of ds) {
      if (many) for (let j = -3; j <= 3; j++) if (Math.abs(j * 0.34) < w - 0.12) arm(d, w + 0.04, Math.min(T / 2 - 0.02, w + 0.4), j * 0.34 - 0.08, j * 0.34 + 0.08, Y + 0.02, ROAD.line);
      const from = many ? Math.min(T / 2, w + 0.45) : 0;
      if (lv === 2) { arm(d, from, T / 2, -0.09, -0.03, Y + 0.02, ROAD.yellow); arm(d, from, T / 2, 0.03, 0.09, Y + 0.02, ROAD.yellow); if (!many) for (const l of [-0.84, 0.84]) for (const a of [0.2, 1.2]) arm(d, a, a + 0.6, l - 0.035, l + 0.035, Y + 0.02, ROAD.line); }
      else if (!many) for (const a of [0.2, 1.2]) arm(d, a, a + 0.6, -0.045, 0.045, Y + 0.02, ROAD.line);
    }
  };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x; if (city.road[i]) tile(wx(x), wx(y), city.mask[i], city.road[i], city.terrain[i] === TT.water, city.cross[i]); }
  // The highway to the rest of the world, from the depot's back.
  for (let k = 1; k < OUTSIDE; k++) tile(wx(-k), wx(city.gate[1]), 10, 2, false, 0);
  return s.geometry();
}

/** Every rail: ballast, sleepers and two rails along each way through a tile. */
export function railGeometry(city) {
  const s = new Sheet(), o = {};
  const way = (cx, cz, a, b, level) => {                              // from side a to side b (b < 0: to the middle)
    const din = (a + 2) & 3, end = b < 0 ? 0.5 : 1, bend = b >= 0 && b !== din, dout = b < 0 ? din : b, n = bend ? 7 : 8, y = level ? 0.09 : 0.1;
    const at = (t, off) => { onTile(cx, cz, din, dout, t, off, o); return [o.x, o.z]; };
    const strip = (l0, l1, h, col, k = n) => { for (let j = 0; j < k; j++) { const t0 = end * j / k, t1 = end * (j + 1) / k, p = at(t0, l0), q = at(t1, l0), r = at(t1, l1), v = at(t0, l1); s.quad([v[0], h, v[1]], [r[0], h, r[1]], [q[0], h, q[1]], [p[0], h, p[1]], col); } };
    if (!level) strip(-0.72, 0.72, 0.06, ROAD.ballast, bend ? 7 : 1); else strip(-0.62, 0.62, 0.085, ROAD.planks, 1);
    if (!level) for (let j = 0; j < n * end; j++) { const t = (j + 0.5) / n, p = at(t - 0.022, -0.56), q = at(t + 0.022, -0.56), r = at(t + 0.022, 0.56), v = at(t - 0.022, 0.56); s.quad([v[0], y, v[1]], [r[0], y, r[1]], [q[0], y, q[1]], [p[0], y, p[1]], ROAD.tie); }
    for (const l of [-0.32, 0.32]) strip(l - 0.045, l + 0.045, 0.17, ROAD.rail, bend ? 7 : 1);
  };
  const tile = (cx, cz, m, level, water) => {
    const ds = dirsOf(m);
    if (water) { s.box(cx - (m & 10 ? T / 2 : 0.9), -0.4, cz - (m & 5 ? T / 2 : 0.9), cx + (m & 10 ? T / 2 : 0.9), 0.03, cz + (m & 5 ? T / 2 : 0.9), ROAD.deck); s.box(cx - 0.4, -2.2, cz - 0.4, cx + 0.4, 0, cz + 0.4, ROAD.deck); }
    if (ds.length < 2) way(cx, cz, ds.length ? ds[0] : 0, ds.length ? -1 : 2, level);
    else for (let i = 0; i < ds.length; i++) for (let j = i + 1; j < ds.length; j++) if (ds.length < 4 || ds[j] === ds[i] + 2) way(cx, cz, ds[i], ds[j], level);
  };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x; if (city.rail[i]) { let m = city.rail[i] & 15; if (y === 0 && x === city.railGate[0]) m |= 1; tile(wx(x), wx(y), m, !!city.cross[i], city.terrain[i] === TT.water); } }
  for (let k = 1; k < OUTSIDE; k++) tile(wx(city.railGate[0]), wx(-k), 5, false, false);
  return s.geometry();
}

// ---- The metro ---------------------------------------------------------------------------------------------------------
export const DECK = 2.75;                             // the height of elevated track
const NN = N * N, PORTAL = 0.72, METRO = { deck: lin("#d3d2ca"), under: lin("#a9a8a0"), slab: lin("#8f8f8b"), rail: lin("#6f7a84"), dark: lin("#15181d"), none: lin("#8d99a6"), grass: lin("#86bd58"), white: lin("#ffffff"), ink: lin("#101820") };
const straight = (m) => m === 5 || m === 10 || !(m & (m - 1));
/** A tile the track may start going down on: nothing under it, and it goes straight on. */
const slopes = (c, i) => !c.road[i] && !c.rail[i] && !c.lotAt[i] && c.terrain[i] !== TT.water && straight(c.tube[i] & 15);
/** How high elevated track lies at side d of tile i. Down to a tunnel it takes one tile, or two when there's room. */
export function metroSide(c, i, d) {
  const r = c.ramp(i); if (r === d) return 0.1;
  const o = c.beyond(i, d);
  if (r >= 0) return o < 0 ? 0.9 : o < NN && slopes(c, o) && c.ramp(o) < 0 ? 0.9 : DECK;
  return o >= 0 && o < NN && c.ramp(o) === ((d + 2) & 3) ? DECK : o >= 0 && o < NN && c.ramp(o) === d && slopes(c, i) ? 0.9 : DECK;
}
/** The height t of the way over a tile, from side a to side b. */
export function metroHeight(c, i, a, b, t) {
  const r = c.ramp(i), h0 = metroSide(c, i, a), h1 = metroSide(c, i, b); let u = t; if (r === b && r >= 0) u = Math.min(1, t / PORTAL); else if (r === a && r >= 0) u = 1 - Math.min(1, (1 - t) / PORTAL);
  u = Math.min(1, Math.max(0, u)); return h0 + (h1 - h0) * (h0 === h1 ? 0 : u * u * (3 - 2 * u) * 0.6 + u * 0.4);
}
/** { over: the viaducts, map: every line as on a metro map, for the layer }. `colorOf(place)` gives a line's colour. */
export function metroGeometry(c, colorOf) {
  const s = new Sheet(), m = new Sheet(), o = {};
  const way = (i, a, b, end, open) => {
    const cx = wx(i % N), cz = wx((i / N) | 0), din = (a + 2) & 3, bend = b !== din, low = metroSide(c, i, a) < DECK || metroSide(c, i, b) < DECK, n = bend ? 7 : low ? 6 : 1, line = colorOf(i) || METRO.none;
    const at = (t, off, up) => { onTile(cx, cz, din, b, t, off, o); return [o.x, metroHeight(c, i, a, b, t) + up, o.z]; };
    const strip = (l0, u0, l1, u1, col, nrm) => { for (let j = 0; j < n; j++) { const t0 = end * j / n, t1 = end * (j + 1) / n, A = at(t0, l0, u0), B = at(t1, l0, u0), C2 = at(t1, l1, u1), D = at(t0, l1, u1); let q = nrm; if (!q) { const sg = Math.sign(l0) || 1, dx = (B[0] - A[0]), dz = (B[2] - A[2]), L = Math.hypot(dx, dz) || 1; q = [-dz / L * sg, 0, dx / L * sg]; } s.face(D, C2, B, A, col, q); } };
    const up = [0, 1, 0];
    strip(-0.95, 0, 0.95, 0, METRO.deck, up); strip(-0.95, -0.35, 0.95, -0.35, METRO.under, [0, -1, 0]);
    for (const k of [-0.46, 0.46]) { strip(k - 0.3, 0.02, k + 0.3, 0.02, METRO.slab, up); for (const l of [-0.17, 0.17]) strip(k + l - 0.03, 0.07, k + l + 0.03, 0.07, METRO.rail, up); }
    if (open) return;
    for (const k of [-1, 1]) { const foot = low ? -DECK : -0.35; strip(k * 0.97, foot, k * 0.97, 0.26, METRO.under); strip(k * 0.97, 0.26, k * 0.87, 0.26, METRO.deck, up); strip(k * 0.87, 0, k * 0.87, 0.26, METRO.deck); strip(k * 0.985, -0.04, k * 0.985, 0.13, line); }
  };
  for (let i = 0; i < NN; i++) if (c.tube[i]) {
    const ds = dirsOf(c.tube[i] & 15), x = wx(i % N), z = wx((i / N) | 0), l = c.lotAt[i] ? c.lots.get(c.lotAt[i]) : null, stop = l && l.zone === "mstop" && l.built > 0.4, r = c.ramp(i), water = c.terrain[i] === TT.water;
    if (!ds.length) { s.box(x - 0.95, DECK - 0.35, z - 0.95, x + 0.95, DECK, z + 0.95, METRO.deck, METRO.under); }
    else if (ds.length === 1) { way(i, ds[0], (ds[0] + 2) & 3, stop || r >= 0 ? 1 : 0.5, !!stop); if (!stop && r < 0) { const [dx, dz] = DIRS[(ds[0] + 2) & 3]; s.box(x + dx * 0.08 - (dz ? 0.7 : 0.1), DECK, z + dz * 0.08 - (dx ? 0.7 : 0.1), x + dx * 0.08 + (dz ? 0.7 : 0.1), DECK + 0.5, z + dz * 0.08 + (dx ? 0.7 : 0.1), lin("#d5483f")); } }
    else for (let a = 0; a < ds.length; a++) for (let b = a + 1; b < ds.length; b++) if (ds.length < 4 || ds[b] === ds[a] + 2) way(i, ds[a], ds[b], 1, !!stop || ds.length > 2);
    // What holds it up: a pillar on open ground and in the water, a frame over a street that runs along under it.
    if (!stop && r < 0 && !ds.some((d) => metroSide(c, i, d) < DECK)) {
      const road = c.road[i], along = road && (c.tube[i] & 15) === c.mask[i] && straight(c.mask[i]) && !c.cross[i];
      if (!road && !c.rail[i]) {
        const turn = ds.length === 2 && !straight(c.tube[i] & 15) ? T / 2 * 0.293 : 0, X = x + turn * ds.reduce((a, d) => a + DIRS[d][0], 0), Z = z + turn * ds.reduce((a, d) => a + DIRS[d][1], 0);
        s.box(X - 0.3, water ? -2.2 : 0, Z - 0.3, X + 0.3, DECK - 0.55, Z + 0.3, METRO.deck, METRO.under); s.box(X - 0.65, DECK - 0.6, Z - 0.65, X + 0.65, DECK - 0.35, Z + 0.65, METRO.deck, METRO.under);
      }
      else if (along) { const ns = c.mask[i] & 5, w = 1.8, q = 0.13; for (const k of [-1, 1]) s.box(x + (ns ? k * w : 0) - q, 0, z + (ns ? 0 : k * w) - q, x + (ns ? k * w : 0) + q, DECK - 0.4, z + (ns ? 0 : k * w) + q, METRO.deck, METRO.under); s.box(x - (ns ? w + q : 0.18), DECK - 0.62, z - (ns ? 0.18 : w + q), x + (ns ? w + q : 0.18), DECK - 0.35, z + (ns ? 0.18 : w + q), METRO.deck, METRO.under); }
    }
    if (r >= 0) {                                       // the mouth of the tunnel
      const [dx, dz] = DIRS[r], p = (PORTAL - 0.5) * T, e = T / 2, w = 1.25, box = (a, b, y0, y1, l, col, side) => s.box(Math.min(x + dx * a, x + dx * b) - Math.abs(dz) * l, y0, Math.min(z + dz * a, z + dz * b) - Math.abs(dx) * l, Math.max(x + dx * a, x + dx * b) + Math.abs(dz) * l, y1, Math.max(z + dz * a, z + dz * b) + Math.abs(dx) * l, col, side);
      box(p, e, -0.2, 1.5, w, METRO.grass, METRO.deck); box(p - 0.03, p, 0.02, 1.18, 0.88, METRO.dark, METRO.dark); box(p - 0.12, p + 0.06, 1.3, 1.62, w + 0.08, METRO.deck, colorOf(i) || METRO.none);
    }
  }
  // The map: tunnels broad with a dark edge, elevated track narrower with a white one, stations as white dots.
  const Y = 0.3, piece = (i, a, b, end, w, col, y) => { const cx = wx(i % N), cz = wx((i / N) | 0), din = (a + 2) & 3, n = b !== din ? 6 : 1, at = (t, off) => { onTile(cx, cz, din, b, t, off, o); return [o.x, y, o.z]; }; for (let j = 0; j < n; j++) m.quad(at(end * j / n, w), at(end * (j + 1) / n, w), at(end * (j + 1) / n, -w), at(end * j / n, -w), col); };
  for (const [lev, w, edge] of [[1, 0.95, METRO.ink], [0, 0.7, METRO.white]]) for (const pass of [0, 1]) for (let i = 0; i < NN; i++) {
    const t = c.tube[i + lev * NN]; if (!t) continue; const ds = dirsOf(t & 15), col = pass ? colorOf(i + lev * NN) || METRO.none : edge, k = pass ? w - 0.25 : w, y = Y + lev * -0.1 + pass * 0.02;
    if (!ds.length) m.flat(wx(i % N) - k, wx((i / N) | 0) - k, wx(i % N) + k, wx((i / N) | 0) + k, y, col);
    for (const d of ds) piece(i, d, (d + 2) & 3, 0.5, k, col, y);
    if (ds.length > 1 || ds.length === 1) m.ring(wx(i % N), wx((i / N) | 0), 0, k, 0, Math.PI * 2, y, col, 10);
  }
  for (const l of c.lots.values()) if (l.zone === "mstop") { const x = wx(l.x), z = wx(l.y), i = l.y * N + l.x, both = c.tube[i] && c.tube[i + NN] ? 0.35 : 0; m.ring(x, z, 0, 1.45 + both, 0, Math.PI * 2, 0.4, METRO.ink, 18); m.ring(x, z, 0, 1.1 + both, 0, Math.PI * 2, 0.42, l.built >= 1 ? METRO.white : lin("#ffc629"), 18); if (both) m.ring(x, z, 0, 0.6, 0, Math.PI * 2, 0.44, METRO.ink, 14); }
  return { over: s.geometry(), map: m.geometry() };
}

// ---- The land ------------------------------------------------------------------------------------------------------
const LAND = { grass: lin("#8cc65c"), grass2: lin("#7bb84f"), dry: lin("#a9cb66"), forest: lin("#5f9c45"), fertile: lin("#a98a4c"), fertile2: lin("#96803f"), ore: lin("#b08366"), ore2: lin("#97604a"), oil: lin("#8f8a6c"), oil2: lin("#5f5c50"), stone: lin("#b9b8ae"), stone2: lin("#9c9b93"), dune: lin("#ecdca4"), dune2: lin("#dcc582"), sand: lin("#e8d7a0"), bed: lin("#4f7f83"), far: lin("#79ad57"), hill: lin("#6b9c55") };
/** The ground, a grid of 3 points a tile, with banks at the water and hills outside the map, in pieces of 22 tiles so
 *  that what's out of sight isn't drawn. Every piece has a second, coarser set of triangles for from far. */
export function landGeometry(city) {
  const sub = 3, L = N + 2 * OUTSIDE, G = L * sub + 1, pos = new Float32Array(G * G * 3), col = new Float32Array(G * G * 3), nor = new Float32Array(G * G * 3), n = noise2(city.seed + 3), n2 = noise2(city.seed + 11), c = new THREE.Color(), blend = new THREE.Color();
  const cl = (v, a, b) => (v < a ? a : v > b ? b : v), W = new Float32Array(8);
  const terr = (x, y) => { const t = city.terrain[cl(y, 0, N - 1) * N + cl(x, 0, N - 1)]; return t === TT.water || (x >= 0 && y >= 0 && x < N && y < N) ? t : 0; };
  const KINDS = [[TT.forest, LAND.forest, null, 0.85], [TT.fertile, LAND.fertile, LAND.fertile2, 1], [TT.ore, LAND.ore, LAND.ore2, 1], [TT.oil, LAND.oil, LAND.oil2, 1], [TT.stone, LAND.stone, LAND.stone2, 1], [TT.sand, LAND.dune, LAND.dune2, 1]];
  const H = new Float32Array(G * G);
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
    const x = i / sub - OUTSIDE, y = j / sub - OUTSIDE, k = j * G + i, out = Math.max(-x, x - N, -y, y - N, 0);
    // How much of each kind of ground there is round this point.
    const X = Math.floor(x - 0.5), Y = Math.floor(y - 0.5), u = x - 0.5 - X, v = y - 0.5 - Y; W.fill(0); W[terr(X, Y)] += (1 - u) * (1 - v); W[terr(X + 1, Y)] += u * (1 - v); W[terr(X, Y + 1)] += (1 - u) * v; W[terr(X + 1, Y + 1)] += u * v;
    const w = W[TT.water], wet = cl((w - 0.42) / 0.5, 0, 1);
    let h = -1.7 * wet * wet * (3 - 2 * wet);
    // Hills outside, leaving the highway, the railway and the river their way.
    if (out > 1) { const lane = Math.min(1, Math.abs(y - city.gate[1] - 0.5) / 5 + (x > -1 ? 1 : 0), Math.abs(x - city.railGate[0] - 0.5) / 5 + (y > -1 ? 1 : 0)); h += Math.min(1, (out - 1) / 9) * (3.5 + 5.5 * (n(x * 0.13, y * 0.13) + 0.55)) * lane * (1 - Math.min(1, w * 2.2)); const rim = cl((out - 11) / 6, 0, 1); if (h > 0 || w < 0.05) h = Math.max(0, h) * (1 - rim) + 3.5 * rim * (1 - Math.min(1, w * 2.2)); }
    H[k] = h; pos[k * 3] = (x - N / 2) * T; pos[k * 3 + 1] = h; pos[k * 3 + 2] = (y - N / 2) * T;
    const g = n(x * 0.23, y * 0.23), g2 = n2(x * 0.9, y * 0.9);
    c.copy(LAND.grass).lerp(LAND.grass2, cl(0.5 + g * 0.8, 0, 1)).lerp(LAND.dry, Math.max(0, g2 * 0.35));
    for (const [t, a, b, q] of KINDS) if (W[t] > 0.25) c.lerp(b ? blend.copy(a).lerp(b, cl(0.5 + g2 * 0.7, 0, 1)) : a, Math.min(1, (W[t] - 0.25) * 1.8) * q);
    if (out > 0) c.lerp(blend.copy(LAND.far).lerp(LAND.hill, cl(h / 4, 0, 1)), Math.min(1, out / 12));
    if (w > 0.12) c.lerp(LAND.sand, Math.min(1, (w - 0.12) * 4)); if (w > 0.55) c.lerp(LAND.bed, Math.min(1, (w - 0.55) * 4));
    col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
  }
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const k = (j * G + i) * 3, dx = H[j * G + Math.max(0, i - 1)] - H[j * G + Math.min(G - 1, i + 1)], dz = H[Math.max(0, j - 1) * G + i] - H[Math.min(G - 1, j + 1) * G + i], y = 2 * T / sub, l = Math.hypot(dx, y, dz); nor[k] = dx / l; nor[k + 1] = y / l; nor[k + 2] = dz / l; }
  const P = new THREE.BufferAttribute(pos, 3), C1 = new THREE.BufferAttribute(col, 3), Q = new THREE.BufferAttribute(nor, 3), S = 22 * sub, pieces = [];
  const faces = (i0, j0, s) => { const a = new Uint32Array((S / s) ** 2 * 6); let q = 0; for (let j = j0; j < j0 + S; j += s) for (let i = i0; i < i0 + S; i += s) { const p = j * G + i; a[q++] = p; a[q++] = p + G * s; a[q++] = p + s; a[q++] = p + s; a[q++] = p + G * s; a[q++] = p + G * s + s; } return new THREE.BufferAttribute(a, 1); };
  for (let j = 0; j + S < G; j += S) for (let i = 0; i + S < G; i += S) {
    const make = (s) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", P); g.setAttribute("normal", Q); g.setAttribute("color", C1); g.setIndex(faces(i, j, s)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3((i + S / 2) / sub * T - L * T / 2, 3, (j + S / 2) / sub * T - L * T / 2), S / sub * T * 0.71 + 8); return g; };
    pieces.push([make(1), make(3)]);
  }
  // Beyond all that: plain country, as far as you can see.
  const E = L * T / 2, F = 1600, rest = new Sheet(); for (const [a, b, c2, d] of [[-F, -F, F, -E], [-F, E, F, F], [-F, -E, -E, E], [E, -E, F, E]]) rest.flat(a, b, c2, d, 3.4, LAND.hill);
  const height = (x, y) => { const i = Math.round((x + OUTSIDE) * sub), j = Math.round((y + OUTSIDE) * sub); return i < 0 || j < 0 || i >= G || j >= G ? 0 : H[j * G + i]; };   // x, y in tiles from the map's corner
  return { pieces, height, rest: rest.geometry() };
}

/** What's yours and what isn't: a veil over land for sale, and a dashed line along the edge of yours. */
export function borderGeometry(city) {
  const s = new Sheet(), v = new Sheet(), P = C.parcel, Q = N / P, own = (x, y) => city.land[y * Q + x], e = (k) => (k * P - N / 2) * T, w = lin("#ffffff");
  for (let y = 0; y < Q; y++) for (let x = 0; x < Q; x++) {
    if (!own(x, y)) v.flat(e(x), e(y), e(x + 1), e(y + 1), 0.1, w);
    for (const [dx, dy] of [[1, 0], [0, 1]]) if (x + dx < Q && y + dy < Q && !!own(x, y) !== !!own(x + dx, y + dy)) for (let k = 0; k < P; k++) { const a = e(dx ? y : x) + k * T, X = e(dx ? x + 1 : y + 1); if (dx) s.flat(X - 0.18, a + 0.9, X + 0.18, a + 3.1, 0.13, w); else s.flat(a + 0.9, X - 0.18, a + 3.1, X + 0.18, 0.13, w); }
  }
  return { veil: v.geometry(), line: s.geometry() };
}

/** A picture drawn on a canvas, as a texture. */
export function picture(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
