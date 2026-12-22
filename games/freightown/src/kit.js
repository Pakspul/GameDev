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
const TYPES = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const NORM = { 5121: 255, 5123: 65535 };
/** What a material's name says: [how much it takes a copy's own colour, how much it glows at night, glows always]. */
const KIND = (n) => [n === "paint" ? 1 : 0, n === "window" ? 1 : n === "lamp" ? 1.6 : 0, n === "fire" ? 1.5 : n === "lamp" ? 0.25 : 0];

/** A .glb into { name: geometry } for every top-level node, its meshes joined, the material's colour in the vertices. */
export function parseTown(buf) {
  const dv = new DataView(buf); let json, bin;
  if (dv.getUint32(0, true) !== 0x46546c67) throw new Error("not a .glb");
  for (let o = 12; o < dv.byteLength;) { const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true); if (type === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, o + 8, len))); else if (type === 0x004e4942) bin = buf.slice(o + 8, o + 8 + len); o += 8 + len; }
  const read = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView], A = TYPES[a.componentType], n = a.count * SIZE[a.type], at = (v.byteOffset || 0) + (a.byteOffset || 0);
    return { data: new A(bin, at, n), n: a.count, size: SIZE[a.type], by: a.normalized ? NORM[a.componentType] : 1 };
  };
  const out = {};
  for (const ni of json.scenes[json.scene || 0].nodes) {
    const root = json.nodes[ni], pos = [], nor = [], col = [], kind = [], idx = [];
    for (const ci of root.children || []) for (const p of json.meshes[json.nodes[ci].mesh].primitives) {
      const m = json.materials[p.material], c = m.pbrMetallicRoughness.baseColorFactor || [1, 1, 1], k = KIND(m.name), P = read(p.attributes.POSITION), Q = read(p.attributes.NORMAL), S = p.attributes.COLOR_0 !== undefined ? read(p.attributes.COLOR_0) : null, base = pos.length / 3;
      for (let i = 0; i < P.n; i++) {
        pos.push(P.data[i * 3], P.data[i * 3 + 1], P.data[i * 3 + 2]); nor.push(Q.data[i * 3], Q.data[i * 3 + 1], Q.data[i * 3 + 2]);
        const s = S ? S.data[i * S.size] / S.by : 1; col.push(c[0] * s, c[1] * s, c[2] * s); kind.push(...k);
      }
      const I = read(p.indices); for (let i = 0; i < I.n; i++) idx.push(I.data[i] + base);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setAttribute("aKind", new THREE.Float32BufferAttribute(kind, 3)); g.setIndex(idx);
    g.computeBoundingSphere(); g.computeBoundingBox();
    out[root.name] = g;
  }
  return out;
}

/** The material of everything from Blender, and of the roads: vertex colours, a tint per copy, windows that light up. */
export function townMaterial(night, kind = true) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  if (kind) m.onBeforeCompile = (s) => {
    s.uniforms.uNight = night;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec3 aKind;\nuniform float uNight;\nvarying vec3 vGlow;")
      .replace("#include <color_vertex>", `vColor = vec4(color, 1.0);
        #ifdef USE_INSTANCING_COLOR
          vColor.rgb *= mix(vec3(1.0), instanceColor.rgb, aKind.x);
        #endif
        float on = 1.0;
        #ifdef USE_INSTANCING
          on = step(0.32, fract(sin(dot(floor(position.xyz * 1.1) + floor(instanceMatrix[3].xyz), vec3(12.99, 78.23, 37.7))) * 43758.5));
        #endif
        vGlow = vec3(1.0, 0.74, 0.36) * aKind.y * uNight * (aKind.y > 1.2 ? 1.0 : on) + vColor.rgb * aKind.z;`);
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

// ---- The land ------------------------------------------------------------------------------------------------------
const LAND = { grass: lin("#8cc65c"), grass2: lin("#7bb84f"), dry: lin("#a9cb66"), forest: lin("#5f9c45"), fertile: lin("#a98a4c"), fertile2: lin("#96803f"), ore: lin("#b08366"), ore2: lin("#97604a"), oil: lin("#8f8a6c"), oil2: lin("#5f5c50"), sand: lin("#e8d7a0"), bed: lin("#4f7f83"), far: lin("#79ad57"), hill: lin("#6b9c55") };
/** The ground, a grid of `sub` points a tile, with banks at the water and hills outside the map. Also gives how
 *  watery each point is, for the water's colour. */
export function landGeometry(city) {
  const sub = 3, L = N + 2 * OUTSIDE, G = L * sub + 1, pos = new Float32Array(G * G * 3), col = new Float32Array(G * G * 3), n = noise2(city.seed + 3), n2 = noise2(city.seed + 11), c = new THREE.Color();
  const terr = (x, y) => city.terrain[Math.min(N - 1, Math.max(0, y)) * N + Math.min(N - 1, Math.max(0, x))];
  const type = (t) => (x, y) => (terr(x, y) === t && (t === TT.water || (x >= 0 && y >= 0 && x < N && y < N)) ? 1 : 0);
  const smooth = (f, x, y) => { const X = Math.floor(x - 0.5), Y = Math.floor(y - 0.5), u = x - 0.5 - X, v = y - 0.5 - Y; return (f(X, Y) * (1 - u) + f(X + 1, Y) * u) * (1 - v) + (f(X, Y + 1) * (1 - u) + f(X + 1, Y + 1) * u) * v; };
  const water = type(TT.water), forest = type(TT.forest), fertile = type(TT.fertile), ore = type(TT.ore), oil = type(TT.oil);
  const H = new Float32Array(G * G);
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
    const x = i / sub - OUTSIDE, y = j / sub - OUTSIDE, k = j * G + i, w = smooth(water, x, y), out = Math.max(-x, x - N, -y, y - N, 0);
    const wet = Math.min(1, Math.max(0, (w - 0.42) / 0.5));
    let h = -1.7 * wet * wet * (3 - 2 * wet);
    // Hills outside, leaving the highway, the railway and the river their way.
    const lane = Math.min(1, Math.abs(y - city.gate[1] - 0.5) / 5 + (x > -1 ? 1 : 0), Math.abs(x - city.railGate[0] - 0.5) / 5 + (y > -1 ? 1 : 0));
    if (out > 1) h += Math.min(1, (out - 1) / 9) * (3.5 + 5.5 * (n(x * 0.13, y * 0.13) + 0.55)) * lane * (1 - Math.min(1, w * 2.2)) * (out > 1 ? 1 : 0);
    if (out > 1 && h > 0) h = Math.max(0, h);
    H[k] = h; pos[k * 3] = (x - N / 2) * T; pos[k * 3 + 1] = h; pos[k * 3 + 2] = (y - N / 2) * T;
    const g = n(x * 0.23, y * 0.23), g2 = n2(x * 0.9, y * 0.9);
    c.copy(LAND.grass).lerp(LAND.grass2, Math.min(1, Math.max(0, 0.5 + g * 0.8))).lerp(LAND.dry, Math.max(0, g2 * 0.35));
    const mix = (f, a, b, k = 1) => { const m = smooth(f, x, y); if (m > 0) c.lerp(b ? a.clone().lerp(b, Math.min(1, Math.max(0, 0.5 + g2 * 0.7))) : a, Math.min(1, Math.max(0, (m - 0.25) * 1.8)) * k); };
    mix(forest, LAND.forest, null, 0.85); mix(fertile, LAND.fertile, LAND.fertile2); mix(ore, LAND.ore, LAND.ore2); mix(oil, LAND.oil, LAND.oil2);
    if (out > 0) c.lerp(h > 2 ? LAND.hill : LAND.far, Math.min(0.8, out / 6));
    if (w > 0.12) c.lerp(LAND.sand, Math.min(1, (w - 0.12) * 4)); if (w > 0.55) c.lerp(LAND.bed, Math.min(1, (w - 0.55) * 4));
    col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
  }
  const idx = new Uint32Array((G - 1) * (G - 1) * 6); let q = 0;
  for (let j = 0; j < G - 1; j++) for (let i = 0; i < G - 1; i++) { const a = j * G + i; idx[q++] = a; idx[q++] = a + G; idx[q++] = a + 1; idx[q++] = a + 1; idx[q++] = a + G; idx[q++] = a + G + 1; }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
  const height = (x, y) => { const i = Math.round((x + OUTSIDE) * sub), j = Math.round((y + OUTSIDE) * sub); return i < 0 || j < 0 || i >= G || j >= G ? 0 : H[j * G + i]; };   // x, y in tiles from the map's corner
  return { geometry: g, height };
}

/** A picture drawn on a canvas, as a texture. */
export function picture(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
