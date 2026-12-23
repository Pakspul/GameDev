// Freightown: the 3D view (three.js r186). Reads the city every frame and draws it; it decides nothing. Every kind of
// thing (a house, a tree, a truck) is one instanced mesh, so a whole city is some hundred draw calls. What stands still
// (Crowd) is kept per piece of the map: only the pieces in sight are drawn, and those far off without their small parts.
// It's made again when you build (city.netVer) or a building changes; vehicles, trains and people every frame.
import { THREE, T, N, OUTSIDE, WATER_Y, DECK, wx, lin, parseTown, townMaterial, roadGeometry, railGeometry, landGeometry, metroGeometry, metroSide, metroHeight, borderGeometry, onTile, picture } from "./kit.js";
import { CONFIG as C, GOODS, DIRS, TERRAIN as TT } from "./config.js";
import { rng, noise2 } from "./map.js";

const NN = N * N, STEP = [-N, 1, N, -1];
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), lerp = (a, b, t) => a + (b - a) * t, wrap = (d) => Math.atan2(Math.sin(d), Math.cos(d));
const FACE = [Math.PI, Math.PI / 2, 0, -Math.PI / 2];                    // a building's turn for the side its road is on
const PAINT = {
  roof: ["#d9694a", "#c94f45", "#6b7fa8", "#8a6a55", "#4f8f86", "#d98f3e", "#9a5a78"],
  home: ["#f0c987", "#e8a08a", "#a9cfd6", "#c9d8a4", "#f3ead6", "#d9b3cf"],
  town: ["#e8c08a", "#dd8f78", "#9fc4cf", "#c8d3a0", "#e7dccb", "#e3a96b"],
  tower: ["#f1ece0", "#dfae8e", "#b9ccd6", "#dfd3a6", "#d3b0a8", "#a9c3b4"],
  sky: ["#f2f3f1", "#e8d8c0", "#d2dde4", "#e3c7b4", "#c5d3d0"],
  office: ["#f0f1ee", "#d9c7ae", "#a8bccb", "#c98b6b", "#dfe3e6"],
  shop: ["#d5483f", "#2f8fbf", "#2f9c82", "#8a57b0", "#e08a2e", "#c94f86"],
  mall: ["#eadbc3", "#e2b9a0", "#c3d3da", "#d9d2ea", "#efd9a0"],
  school: ["#c9563f"], clinic: ["#2f9cae"], mstop: ["#1d64b0"],
  lumber: ["#7a5433"], farm: ["#c8443a"], mine: ["#e0a13a"], well: ["#d5483f"], sawmill: ["#d8a45a"], foodworks: ["#e07b3a"], steelworks: ["#c9503f"], chemworks: ["#e07fa8"], furnifab: ["#8a5bc7"], elecfab: ["#2fa79c"],
  quarry: ["#e0a13a"], sandpit: ["#e08a2e"], cementworks: ["#4f86b8"], glassworks: ["#2f9cae"], carworks: ["#d5483f"],
  station: ["#c9503f"], depot: ["#2f6fb0"], airport: ["#2f7fc4"], car: ["#d5483f", "#f2efe6", "#3f7fc4", "#f0b93a", "#4c9a55", "#2c3036", "#9fb4c4", "#e08a2e"],
  person: ["#d5483f", "#2f7fc4", "#f0b93a", "#f2efe6", "#4c9a55", "#8a57b0", "#e08a2e", "#2c3036", "#e58fb0"],
};
for (const k in PAINT) PAINT[k] = PAINT[k].map(lin);
const LINE = C.metro.colors.map(lin), WHITE = lin("#ffffff"), SALE = lin("#0b6b4b");
const GOOD = Object.fromEntries(GOODS.map((g) => [g, lin(C.goods[g].color)]));
const ZONE = { home: "#54c04a", shop: "#3f9be8", office: "#12a5a5", ind: "#f2b632", raw: "#b9793e", station: "#c9503f", airport: "#2f7fc4", park: "#54c04a", school: "#f07820", clinic: "#e0559a", mstop: "#4a86f0", metro: "#4a86f0", subway: "#4a86f0" };
// The models a building of a zone and level can have, each with its colours.
const LOOKS = {
  home: [[["house_a", "roof"], ["house_b", "home"], ["house_c", "home"], ["house_d", "roof"], ["house_e", "roof"], ["house_f", "roof"]], [["town_a", "town"], ["town_b", "town"], ["town_c", "town"], ["town_d", "town"]], [["tower_a", "tower"], ["tower_b", "tower"], ["tower_c", "tower"], ["tower_d", "tower"]], [["sky_a", "sky"], ["sky_b", "sky"], ["sky_c", "sky"]]],
  shop: [[["shop_a", "shop"], ["shop_b", "shop"], ["shop_c", "shop"], ["shop_d", "shop"]], [["shop2_a", "shop"], ["shop2_b", "shop"], ["shop2_c", "shop"]], [["shop3_a", "mall"], ["shop3_b", "mall"]]],
  office: [[["office_a", "office"], ["office_b", "office"]], [["office2_a", "office"], ["office2_b", "office"]], [["office3_a", "office"], ["office3_b", "office"]], [["office4_a", "sky"], ["office4_b", "sky"], ["office4_c", "sky"]]],
};
// Where smoke comes out: [x, height, z] from a model's middle (Blender's y is -z), how much, how dark.
const SMOKE = { steelworks: [[3.1, 6.3, 0.5, 1, 0.45], [2.1, 5.5, 0.6, 1, 0.45]], chemworks: [[-0.9, 4.9, -0.9, 0.7, 0.8]], foodworks: [[3.0, 4.3, 0.9, 0.6, 0.95]], furnifab: [[2.9, 4.7, -3.05, 0.6, 0.85]], cementworks: [[3.3, 6.7, -3.2, 0.9, 0.85]], glassworks: [[2.6, 5.6, -1.9, 0.6, 0.7]] };
const DAY = 300;                                                         // seconds from one noon to the next
const NEAR = 165;                                                        // from this far, buildings lose their small parts
const CELL = 12, CELLS = Math.ceil((N + 2 * OUTSIDE) / CELL);            // the pieces of the map, in tiles
const cellAt = (x, z) => clamp(Math.floor((z / T + N / 2 + OUTSIDE) / CELL), 0, CELLS - 1) * CELLS + clamp(Math.floor((x / T + N / 2 + OUTSIDE) / CELL), 0, CELLS - 1);
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler(), _c = new THREE.Color(), _o = {}, _o2 = {}, _b = new THREE.Box3(), _f = new THREE.Frustum();
const compose = (x, y, z, turn, sx, sy, sz, tilt = 0) => _m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(tilt, turn, 0, "YXZ")), _s.set(sx, sy, sz));

/** Copies of models that stand still. */
class Crowd {
  constructor(view) { this.view = view; this.kinds = {}; this.meshes = {}; this.tall = new Float32Array(CELLS * CELLS); this.dirty = true; }
  clear() { this.kinds = {}; this.tall.fill(0); this.dirty = true; }
  /** `near` leaves it out from far. */
  put(name, x, y, z, turn = 0, color = null, sx = 1, sy = sx, near = false) {
    const geo = this.view.models[name]; if (!geo) return; const c = cellAt(x, z), key = near ? name + "~" : name, k = this.kinds[key] || (this.kinds[key] = []), p = k[c] || (k[c] = { m: [], c: [] });
    compose(x, y, z, turn, sx, sy, sx); p.m.push(..._m.elements); const q = color || WHITE; p.c.push(q.r, q.g, q.b); this.tall[c] = Math.max(this.tall[c], geo.boundingBox.max.y * sy);
  }
  /** Fills the meshes with what's in the pieces in sight (sight: 0 no, 1 near, 2 far). */
  show(sight) {
    this.dirty = false; for (const n in this.meshes) this.meshes[n].count = 0;
    for (const key in this.kinds) {
      const near = key.endsWith("~"), name = near ? key.slice(0, -1) : key, lo = !!this.view.models[name + "_lo"], list = [[], []]; let n0 = 0, n1 = 0;
      this.kinds[key].forEach((p, c) => { if (!sight[c] || (near && sight[c] > 1)) return; if (p.m.push) { p.m = new Float32Array(p.m); p.c = new Float32Array(p.c); } if (sight[c] > 1 && lo) { list[1].push(p); n1 += p.m.length / 16; } else { list[0].push(p); n0 += p.m.length / 16; } });
      if (n0) this.fill(name, list[0], n0); if (n1) this.fill(name + "_lo", list[1], n1);
    }
    for (const n in this.meshes) { const m = this.meshes[n]; m.visible = m.count > 0; }
  }
  fill(name, list, n) {
    const m = this.view.grown(this.meshes, name, (this.meshes[name] ? this.meshes[name].count : 0) + n, name.replace(/_lo$/, "")); let o = m.count;
    for (const p of list) { m.instanceMatrix.array.set(p.m, o * 16); m.instanceColor.array.set(p.c, o * 3); o += p.m.length / 16; }
    m.count = o; for (const [a, w] of [[m.instanceMatrix, 16], [m.instanceColor, 3]]) { a.clearUpdateRanges(); a.addUpdateRange(0, o * w); a.needsUpdate = true; }
  }
}

export class View {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.fog = new THREE.Fog("#bfe3f2", 150, 330); this.scene.background = new THREE.Color("#bfe3f2");
    this.cam = new THREE.PerspectiveCamera(32, 1, 2, 1100);
    this.target = new THREE.Vector3(wx(9), 0, 6); this.dist = 78; this.az = 0.55; this.goal = null;
    this.night = { value: 0 }; this.shine = { value: new THREE.Color("#bfe3f2") }; this.mat = townMaterial(this.night, this.shine); this.flat = townMaterial(this.night, this.shine, false);
    this.sky = new THREE.HemisphereLight("#dff2ff", "#8aa06a", 1.7); this.scene.add(this.sky);
    this.sun = new THREE.DirectionalLight("#fff2d8", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.12;
    this.scene.add(this.sun, this.sun.target);
    this.inst = {}; this.time = 0; this.clock = 0.12; this.ver = -1; this.sig = ""; this.puffs = []; this.lay = null; this.quality = 1; this.slow = 0;
    this.smooth = new WeakMap(); this.box = new THREE.Group(); this.scene.add(this.box); this.sight = new Uint8Array(CELLS * CELLS); this.wild = new Crowd(this); this.town = new Crowd(this); this.walk = [];
    this.makeMarks();
  }
  async load(url) {
    const r = await fetch(url); if (!r.ok) throw new Error("no models: " + r.status);
    this.models = parseTown(await r.arrayBuffer());
  }
  resize(w, h) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio || 1, 2) * this.quality); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.lift(this.lifted || 0); }
  /** How far out you can go: all of the map, also on an upright phone. */
  get farthest() { return this.w < this.h ? 430 : 330; }

  // ---- Instances ----------------------------------------------------------------------------------------------
  /** The instanced mesh of a model in a set, with room for n copies (what it held is kept). */
  grown(set, name, n, kind = name) {
    let m = set[name]; if (m && m.instanceMatrix.count >= n) return m;
    const o = new THREE.InstancedMesh(this.models[name], this.mat, Math.max(16, Math.ceil(n * 1.5)));
    o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.setColorAt(0, WHITE); o.instanceColor.setUsage(THREE.DynamicDrawUsage); o.count = 0;
    if (m) { o.instanceMatrix.array.set(m.instanceMatrix.array); o.instanceColor.array.set(m.instanceColor.array); o.count = m.count; this.box.remove(m); m.dispose(); }
    o.frustumCulled = false; o.castShadow = kind !== "tuft" && kind !== "seep"; o.receiveShadow = true; this.box.add(o); set[name] = o;
    return o;
  }
  put(name, x, y, z, turn = 0, color = null, sx = 1, sy = sx, tilt = 0, sz = sx) {
    if (!this.models[name]) return; const have = this.inst[name], m = this.grown(this.inst, name, (have ? have.count : 0) + 1);
    m.setMatrixAt(m.count, compose(x, y, z, turn, sx, sy, sz, tilt)); m.setColorAt(m.count, color || WHITE); m.count++;
  }
  begin() { for (const n in this.inst) this.inst[n].count = 0; }
  end() { for (const n in this.inst) { const m = this.inst[n]; m.visible = m.count > 0; if (m.count) for (const [a, w] of [[m.instanceMatrix, 16], [m.instanceColor, 3]]) { a.clearUpdateRanges(); a.addUpdateRange(0, m.count * w); a.needsUpdate = true; } } }
  /** Is this place on the map in sight? */
  seen(x, z) { return this.sight[cellAt(x, z)] > 0; }
  /** Which pieces of the map are in sight, their shadows included. True when that changed. */
  look4() {
    _f.setFromProjectionMatrix(_m.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse)); let changed = false; const o = this.cam.position, S = CELL * T, half = CELLS * S / 2, off = (CELLS * CELL - N - 2 * OUTSIDE) * T / 2, sx = -Math.sin(this.sunAt || 0) * 0.82, sz = 0.5;
    for (let j = 0; j < CELLS; j++) for (let i = 0; i < CELLS; i++) {
      const k = j * CELLS + i, x = i * S - half + off, z = j * S - half + off, h = Math.max(6, this.wild.tall[k], this.town.tall[k]), sh = this.sun.castShadow ? h : 0;
      _b.min.set(x - 5 + Math.min(0, sx * sh), -2, z - 5); _b.max.set(x + S + 5 + Math.max(0, sx * sh), h + 1, z + S + 5 + sz * sh);
      const v = !_f.intersectsBox(_b) ? 0 : Math.hypot(x + S / 2 - o.x, o.y, z + S / 2 - o.z) > NEAR ? 2 : 1; if (v !== this.sight[k]) { this.sight[k] = v; changed = true; }
    }
    return changed;
  }

  // ---- A new city ------------------------------------------------------------------------------------------------
  build(city) {
    this.city = city; this.ver = -1; this.sig = ""; this.metroKey = ""; this.walk = [];
    if (this.land) { this.scene.remove(this.land); for (const m of this.land.children) for (const g of m.lod) g.dispose(); }
    const l = landGeometry(city); this.height = l.height; this.land = new THREE.Group();
    for (const lod of l.pieces) { const m = new THREE.Mesh(lod[0], this.flat); m.lod = lod; m.receiveShadow = true; this.land.add(m); } this.scene.add(this.land); this.sheet("rest", l.rest, this.flat);
    if (this.water) return;
    const g = new THREE.PlaneGeometry((N + 2 * OUTSIDE) * T, (N + 2 * OUTSIDE) * T); g.rotateX(-Math.PI / 2);
    this.waterU = { uTime: { value: 0 }, uLight: { value: 1 }, uSky: { value: new THREE.Color() }, fogColor: { value: this.scene.fog.color }, fogNear: { value: 0 }, fogFar: { value: 1 } };
    const m = new THREE.ShaderMaterial({ transparent: true, uniforms: this.waterU,
      vertexShader: "varying vec3 vP; varying float vD; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vec4 v = viewMatrix * w; vD = -v.z; gl_Position = projectionMatrix * v; }",
      fragmentShader: `varying vec3 vP; varying float vD; uniform float uTime, uLight, fogNear, fogFar; uniform vec3 uSky, fogColor;
        float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
        float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
        void main() {
          float a = n(vP.xz * 0.35 + uTime * vec2(0.12, 0.3)), b = n(vP.xz * 0.9 - uTime * vec2(0.2, 0.42) + a * 2.0);
          vec3 c = mix(vec3(0.045, 0.30, 0.42), vec3(0.11, 0.48, 0.58), a) + smoothstep(0.78, 0.92, b) * 0.22;
          c = mix(c, uSky, 0.18) * uLight;
          gl_FragColor = vec4(mix(c, fogColor, smoothstep(fogNear, fogFar, vD)), 0.86);
          #include <colorspace_fragment>
        }` });
    this.water = new THREE.Mesh(g, m); this.water.position.y = WATER_Y; this.scene.add(this.water);
  }

  // ---- What only changes when you build -----------------------------------------------------------------------------
  /** One mesh made in code, in place of the last one of that name. */
  sheet(key, geometry, material, order = 0) { const o = this[key]; if (o) { this.scene.remove(o); o.geometry.dispose(); } const m = this[key] = new THREE.Mesh(geometry, material); m.receiveShadow = material === this.flat; m.frustumCulled = false; m.renderOrder = order; this.scene.add(m); return m; }
  network() {
    const c = this.city, w = this.wild; this.sheet("roads", roadGeometry(c), this.flat); this.sheet("rails", railGeometry(c), this.flat);
    const b = borderGeometry(c); this.sheet("veil", b.veil, this.veilM, 1); this.sheet("edge", b.line, this.edgeM, 1);
    w.clear();
    const n = noise2(c.seed + 21), G = [lin("#5fae43"), lin("#78bb48"), lin("#4e9a45"), lin("#93bf4c")], P = [lin("#3c7f4b"), lin("#34704a"), lin("#4b8d4e")], W = [lin("#a9c653"), lin("#c9c04e")], S = [lin("#d9b84a"), lin("#a7bd4a")], R = lin("#8a8f94"), D = [lin("#cdbb6a"), lin("#9fb05a")];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, t = c.terrain[i]; if (t < 2 || c.road[i] || c.lotAt[i] || c.rail[i]) continue;
      const r = rng(i * 77 + c.seed), X = wx(x), Z = wx(y), sp = () => (r() - 0.5) * 3.4, low = c.tube[i];
      if (t === TT.forest) { if (low) continue; const pine = n(x * 0.17, y * 0.17) > 0; for (let k = 0; k < 3; k++) { const z = 0.75 + r() * 0.5, u = r(), v = r(), a = X + sp(), b2 = Z + sp(), o = k === 2; if (u < (pine ? 0.75 : 0.15)) w.put("tree_b", a, 0, b2, v * 6, P[k % 3], z, z, o); else if (v < 0.8) w.put("tree_a", a, 0, b2, u * 6, G[(v * 5) | 0], z, z, o); else w.put("tree_c", a, 0, b2, u * 6, W[k % 2], z, z, o); } }
      else if (t === TT.fertile) { for (let k = 0; k < 2; k++) w.put("tuft", X + sp(), 0, Z + sp(), r() * 6, S[k], 1.1 + r(), undefined, true); }
      else if (t === TT.ore) { if (r() < 0.42) { const z = 0.8 + r() * 0.8; w.put("rock_ore", X + sp(), 0, Z + sp(), r() * 6, null, z, z, z < 1.2); } }
      else if (t === TT.oil) { if (r() < 0.35) w.put("seep", X + sp() * 0.6, 0.02, Z + sp() * 0.6, r() * 6, null, 0.7 + r() * 0.7); }
      else if (t === TT.stone) { if (r() < 0.5) { const z = 0.7 + r() * 1.3; w.put("rock", X + sp(), -0.05, Z + sp(), r() * 6, R, z, z * (0.7 + r() * 0.7), z < 1.2); } }
      else if (t === TT.sand && r() < 0.5) w.put("tuft", X + sp(), 0, Z + sp(), r() * 6, D[(r() * 2) | 0], 1 + r(), undefined, true);
    }
    // The land around: trees on the hills, away from the ways out.
    const r = rng(c.seed + 5);
    for (let k = 0; k < 2200; k++) {
      const x = -OUTSIDE + 1 + r() * (N + 2 * OUTSIDE - 2), y = -OUTSIDE + 1 + r() * (N + 2 * OUTSIDE - 2); if (x > -1 && y > -1 && x < N + 1 && y < N + 1) continue;
      const h = this.height(x, y); if (h < -0.05 || n(x * 0.12, y * 0.12) < -0.15 || (x < 0 && Math.abs(y - c.gate[1] - 0.5) < 1.6) || (y < 0 && Math.abs(x - c.railGate[0] - 0.5) < 1.6)) continue;
      const z = 0.9 + r() * 0.7; w.put(r() < 0.55 ? "tree_b" : "tree_a", (x - N / 2) * T, h - 0.1, (y - N / 2) * T, r() * 6, r() < 0.5 ? P[k % 3] : G[k % 3], z, z, k % 3 === 0);
    }
    for (let i = 0; i < NN; i++) if (c.road[i]) {
      const x = i % N, y = (i / N) | 0, m = c.mask[i];
      if (c.cross[i]) { const ns = c.cross[i] === 1; for (const s of [-1, 1]) w.put("crossing", wx(x) + (ns ? s * 1.75 : s * 1.3), 0.05, wx(y) + (ns ? s * 1.3 : -s * 1.75), ns ? (s > 0 ? 0 : Math.PI) : s > 0 ? Math.PI / 2 : -Math.PI / 2); continue; }
      if ((x + y) % 2 === 0 && (m === 5 || m === 10) && !c.lotAt[i]) { const s = (x + y) % 4 ? 1 : -1, d = c.road[i] === 2 ? 1.8 : 1.42; if (m === 5) w.put("lamp_post", wx(x) + s * d, 0.1, wx(y), s > 0 ? -Math.PI / 2 : Math.PI / 2, null, 1, 1, true); else w.put("lamp_post", wx(x), 0.1, wx(y) + s * d, s > 0 ? Math.PI : 0, null, 1, 1, true); }
    }
    // Land for sale: a sign in the middle of what you can buy next.
    for (let y = 0; y < N; y += C.parcel) for (let x = 0; x < N; x += C.parcel) { const p = c.parcel(x, y); if (p.owned || !p.open) continue; const at = this.dry(x + C.parcel / 2, y + C.parcel / 2); w.put("forsale", wx(at[0]) - T / 2, 0, wx(at[1]), 0, SALE, 1.9); }
  }
  /** The nearest tile to this one that isn't water. */
  dry(x, y) { for (let d = 0; d < 10; d++) for (let j = -d; j <= d; j++) for (let i = -d; i <= d; i++) if (Math.max(Math.abs(i), Math.abs(j)) === d && this.city.terrain[(y + j) * N + x + i] !== TT.water) return [x + i, y + j]; return [x, y]; }
  /** Metro track, and the map of it. */
  metro() {
    const c = this.city, of = new Map(); for (const l of c.lines) for (const t of l.tiles) of.set(t, LINE[l.color]);
    const g = metroGeometry(c, (t) => of.get(t)); this.sheet("deck", g.over, this.flat).castShadow = true; this.sheet("map", g.map, this.mapM, 12);
  }

  // ---- Buildings -------------------------------------------------------------------------------------------------------
  /** The model of a lot, and its colour. */
  look(l) {
    const v = l.v, a = LOOKS[l.zone]; if (a) { const [name, p] = a[l.lv][v % a[l.lv].length]; return [name, PAINT[p][((v / 7) | 0) % PAINT[p].length]]; }
    const k = l.zone === "depot" ? "depot" : l.k; return [k === "mstop" ? "metro_up" : k, (PAINT[k] || PAINT.shop)[0]];
  }
  /** A metro station: over the street, under it, or both: [model, turn] each, and the way its line runs. */
  stop(l) {
    const c = this.city, i = l.y * N + l.x, up = c.tube[i], down = c.tube[i + NN], ew = (m) => !!(m & 10) && !(m & 5), out = [];
    if (!c.road[i]) out.push(["metro_plaza", 0]); if (up) out.push(["metro_up", ew(up & 15) ? Math.PI / 2 : 0]); if (down || !up) out.push(["metro_in", (c.road[i] ? ew(c.mask[i]) : ew(down & 15)) ? Math.PI / 2 : 0]);
    return out;
  }
  stopColor(l) { const n = l.lines && this.city.lineOf && this.city.lineOf.get(l.lines[0]); return n ? LINE[n.color] : PAINT.mstop[0]; }
  buildings() {
    this.names = ["house_a", "house_b", "house_c", "house_d", "house_e", "house_f", "town_a", "town_b", "town_c", "town_d", "tower_a", "tower_b", "tower_c", "tower_d", "sky_a", "sky_b", "sky_c", "office_a", "office_b", "office2_a", "office2_b", "office3_a", "office3_b", "office4_a", "office4_b", "office4_c", "shop_a", "shop_b", "shop_c", "shop_d", "shop2_a", "shop2_b", "shop2_c", "shop3_a", "shop3_b", "school", "clinic", "sawmill", "foodworks", "steelworks", "chemworks", "furnifab", "elecfab", "cementworks", "glassworks", "carworks", "lumber", "farm", "mine", "well", "quarry", "sandpit", "station", "depot", "airport", "park", "metro_up", "metro_in", "metro_plaza"];
    this.town.clear(); this.zones.count = 0; this.wells = []; this.rising = [];
    for (const l of this.city.lots.values()) {
      const x = wx(l.x + l.s / 2 - 0.5), z = wx(l.y + l.s / 2 - 0.5);
      if (!l.k && l.zone !== "depot") { this.mark(this.zones, x, 0.07, z, l.s * T * 0.94, _c.set(ZONE[l.zone])); continue; }
      if (l.built < 1 || l.want) this.rising.push(l);
      if (l.built < 1) continue;
      if (l.zone === "mstop") { for (const [name, turn] of this.stop(l)) this.town.put(name, x, 0, z, turn, this.stopColor(l)); continue; }
      const [name, color] = this.look(l), turn = FACE[l.front]; this.town.put(name, x, 0, z, turn, color); if (name === "well") this.wells.push([x, z, turn, l]);
    }
    this.zones.instanceMatrix.needsUpdate = true; this.zones.instanceColor.needsUpdate = true;
  }
  /** Building sites, every frame: they go up while you watch. */
  sites() {
    for (const l of this.rising) {
      const x = wx(l.x + l.s / 2 - 0.5), z = wx(l.y + l.s / 2 - 0.5), b = l.built, turn = FACE[l.front]; if (!this.seen(x, z)) continue;
      if (l.zone === "mstop") {
        for (const [name, t] of this.stop(l)) if (name === "metro_plaza" || b > 0) this.put(name, x, 0, z, t, this.stopColor(l), 1, clamp(b * 1.15, 0.03, 1));
        this.put("crane", x + 1.7, 0, z - 1.7, l.id + this.time * 0.15, null, 0.7, 0.9); if (b < 0.9) this.put("scaffold", x, 0, z, 0, null, 1.2, 1.2 * clamp(b * 1.6 + 0.35, 0, 1)); continue;
      }
      if (b >= 1) { const high = l.lv === 2; this.put("crane", x + 1.4 * l.s, 0, z - 1.4 * l.s, l.id + this.time * 0.1, null, high ? 1 : 0.7, high ? 2.6 : l.lv ? 1.2 : 0.7); continue; }
      const [name, color] = this.look(l), up = clamp(b * 1.15, 0.03, 1), top = this.models[name].boundingBox.max.y; this.put(name, x, 0, z, turn, color, 1, up); if (l.zone === "park") continue;
      const sky = top > 20, h = sky ? top * 0.36 : clamp(top * 0.38, 1.1, 4.4); if (b < 0.93) { if (!sky) this.put("scaffold", x, 0, z, turn, null, l.s > 2 ? 3 : l.s === 2 ? 2.1 : 1.05, h * clamp(b * 1.6 + 0.25, 0, 1)); if (l.s > 1) { const y = sky ? Math.max(1.6, top * up / 6 + 0.7) : h > 3 ? 2 : 1.15; this.put("crane", x + 3 * (l.s / 2), 0, z - 3 * (l.s / 2), this.time * 0.3 + l.id, null, sky ? 1.4 : 1, y); if (sky) this.put("crane", x - 3, 0, z + 3, -this.time * 0.2 + l.id, null, 1.2, y * 0.8); } }
    }
  }

  // ---- What moves --------------------------------------------------------------------------------------------------------
  moving(dt) {
    const c = this.city; this.begin(); this.sites();
    for (const v of c.veh) {
      if (v.state !== "drive") continue;
      const i = v.path[v.i], X = wx(i % N), Z = wx((i / N) | 0); if (!this.seen(X, Z)) continue;
      const last = v.i >= v.path.length - 1, next = last ? v.dir : STEP.indexOf(v.path[v.i + 1] - i), lv = c.road[i];
      const lane = lv === 2 ? (v.lane ? 1.22 : 0.46) : 0.6; let s = this.smooth.get(v); if (!s) this.smooth.set(v, (s = { off: lane, a: null })); s.off += (lane - s.off) * Math.min(1, dt * 4);
      onTile(X, Z, v.dir, next, v.t, s.off, _o);
      if (s.a === null) s.a = _o.a; else s.a += wrap(_o.a - s.a) * Math.min(1, dt * 14);
      const k = v.i === 0 ? clamp((v.t - 0.5) * 6 + 0.15, 0.15, 1) : last ? clamp((0.5 - v.t) * 6 + 0.15, 0.15, 1) : 1;
      if (v.kind === "car") this.put(v.tint % 3 ? "car_a" : "car_b", _o.x, 0.06, _o.z, s.a, PAINT.car[v.tint], k * 1.15);
      else { this.put("truck", _o.x, 0.06, _o.z, s.a, v.n && v.g ? GOOD[v.g] : PAINT.car[1], k * 1.12); if (v.n) this.put("truck_load", _o.x, 0.06, _o.z, s.a, GOOD[v.g], k * 1.12); }
    }
    for (const t of c.trains) this.train(t);
    this.tags.count = 0; for (const n of c.lines) for (const t of n.trains) this.metroTrain(n, t); this.tags.instanceMatrix.needsUpdate = true; this.tags.visible = this.lay === "metro";
    for (const l of c.lots.values()) {
      if (l.zone === "airport" && l.plane) this.plane(l, l.fly / C.airport.every);
      if (this.dist < 210) { if (l.zone === "mstop") this.platform(l); else this.yard(l); }
    }
    for (const [x, z, turn, l] of this.wells || []) { const run = !l.full && l.on; l.nod = (l.nod || 0) + (run ? dt * 1.7 : 0); if (!this.seen(x, z)) continue; _e.set(0, turn, 0); _p.set(-0.2, 2.5, -1.1).applyEuler(_e); const ax = x + _p.x, az = z + _p.z; this.put("well_arm", ax, 2.5, az, turn, PAINT.well[0]); const m = this.inst.well_arm; _m.makeRotationY(turn).multiply(new THREE.Matrix4().makeRotationZ(Math.sin(l.nod) * 0.24)); _m.setPosition(ax, 2.5, az); m.setMatrixAt(m.count - 1, _m); }
    this.walkers(dt);
    this.end();
  }
  /** Loads in the yard, as crates: what a place has ready, by its front corner; what waits at a station, on the platform. */
  yard(l) {
    if (l.s < 2 || l.built < 1 || (l.zone !== "raw" && l.zone !== "ind" && l.zone !== "station")) return;
    const x = wx(l.x + 0.5), z = wx(l.y + 0.5), a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a); let k = 0; if (!this.seen(x, z)) return;
    const drop = (g, n, px, pz, w) => { for (let j = 0; j < Math.min(n, 24); j++, k++) { const ux = px + (k % w) * 0.5, uz = pz - ((k / w | 0) % 2) * 0.5, y = (k / (w * 2) | 0) * 0.43; this.put("crate", x + ux * cs + uz * sn, 0.06 + y + (l.zone === "station" ? 0.36 : 0), z - ux * sn + uz * cs, a, GOOD[g], 1.1); } };
    if (l.zone === "station") { for (const w of l.wait) drop(w.g, Math.floor(w.n), -3.4, -2.6, 13); for (const g in l.out) drop(g, Math.floor(l.out[g]), -3.4, -2.6, 13); }
    else { for (const g in l.out) drop(g, Math.floor(l.out[g]), 1.75, 3.55, 4); }
  }
  /** A point on a train's way, d tiles from its start. */
  along(p, d, o) {
    const i = clamp(Math.floor(d + 0.5), 0, p.length - 1), a = p[Math.max(0, i - 1)], b = p[i], c = p[Math.min(p.length - 1, i + 1)], dir = (u, v) => DIRS.findIndex(([x, y]) => v[0] - u[0] === x && v[1] - u[1] === y);
    let din = i > 0 ? dir(a, b) : -1, out = i < p.length - 1 ? dir(b, c) : -1; if (din < 0) din = out < 0 ? 0 : out; if (out < 0) out = din;
    return onTile(wx(b[0]), wx(b[1]), din, out, clamp(d + 0.5 - i, 0, 1), 0, o);
  }
  train(t) {
    // Two points per wagon (its two bogies), so it leans into a bend as real ones do.
    const place = (name, d, color, load) => { if (d < 0.05) return; this.along(t.path, d + 0.26, _o); const ax = _o.x, az = _o.z; this.along(t.path, d - 0.26, _o2); const h = Math.hypot(ax - _o2.x, az - _o2.z) > 0.1 ? Math.atan2(ax - _o2.x, az - _o2.z) : _o.a, x = (ax + _o2.x) / 2, z = (az + _o2.z) / 2; if (!this.seen(x, z)) return; this.put(name, x, 0.14, z, h, color); if (load) this.put("wagon_load", x, 0.14, z, h, load); };
    const cargo = []; for (const c of t.cargo) for (let k = 0; k < c.n; k++) cargo.push(c.g);
    place("loco", t.d, PAINT.station[0]);
    for (let k = 0; k < C.rail.wagons; k++) { const g = cargo[k * C.rail.load]; place("wagon", t.d - 0.85 * (k + 1), null, g ? GOOD[g] : null); }
  }

  // ---- The metro -----------------------------------------------------------------------------------------------------------
  /** A point of a metro train, e tiles ahead of its middle (d along the line's round). Where the line turns back, the
   *  cars ahead run on straight past the end, and the train slides over to the other track. Fills o; `in` is in a tunnel. */
  ride(tour, d, e, o) {
    const c = this.city, L = tour.length, at = (k) => tour[((k % L) + L) % L], dir = (a, b) => STEP.indexOf(b % NN - a % NN), turns = (k) => at(k - 1) % NN === at(k + 1) % NN;
    let near = 1; for (const k of [Math.floor(d), Math.ceil(d)]) if (turns(k)) near = Math.min(near, Math.abs(d - k)); const off = 0.46 * near * near * (3 - 2 * near);
    let k, t, din, dout; const up = Math.ceil(d - 1e-6), dn = Math.floor(d + 1e-6);
    if (e > 0 && up <= d + e && turns(up)) { k = up; din = dout = dir(at(k - 1), at(k)); t = 0.5 + d + e - k; }
    else if (e < 0 && dn >= d + e && turns(dn)) { k = dn; din = dout = dir(at(k), at(k + 1)); t = 0.5 + d + e - k; }
    else { k = Math.floor(d + e + 0.5); t = d + e + 0.5 - k; din = dir(at(k - 1), at(k)); dout = dir(at(k), at(k + 1)); }
    const p = at(k), i = p % NN; if (din === ((dout + 2) & 3)) { if (t > 0.5) din = dout; else dout = din; } onTile(wx(i % N), wx((i / N) | 0), din, dout, clamp(t, -0.1, 1.1), off, o);
    if (p >= NN) { o.y = 0; o.in = true; return o; }
    const a = (din + 2) & 3, r = c.ramp(i); o.y = c.tube[i] ? metroHeight(c, i, a, dout, clamp(t, 0, 1)) + 0.07 : DECK; o.in = r >= 0 && ((r === dout && t > 0.76) || (r === a && t < 0.24)); return o;
  }
  metroTrain(n, t) {
    const color = LINE[n.color], map = this.lay === "metro";
    for (const k of [-1, 0, 1]) {
      const A = this.ride(n.tour, t.d, k * 0.375 + 0.16, _o), ax = A.x, ay = A.y, az = A.z, hid = A.in, B = this.ride(n.tour, t.d, k * 0.375 - 0.16, _o2), x = (ax + B.x) / 2, z = (az + B.z) / 2, h = Math.atan2(ax - B.x, az - B.z), w = Math.hypot(ax - B.x, az - B.z);
      if (map) { if (this.tags.count < this.tags.instanceMatrix.count) this.tags.setMatrixAt(this.tags.count++, compose(x, 0.5, z, h, 0.62, 1, 1.36)); continue; }
      if (hid || B.in || !this.seen(x, z)) continue; this.put(k ? "mcar_end" : "mcar", x, (ay + B.y) / 2, z, h + (k < 0 ? Math.PI : 0), color, 1, 1, (k < 0 ? 1 : -1) * Math.atan2(ay - B.y, w));
    }
  }
  /** People waiting for the metro. */
  platform(l) {
    let q = 0; for (const r of l.q || []) q += r.n; if (!q || l.built < 1) return; const x = wx(l.x), z = wx(l.y); if (!this.seen(x, z)) return;
    const parts = this.stop(l), up = parts.find((p) => p[0] === "metro_up"), a = (up || parts[parts.length - 1])[1], cs = Math.cos(a), sn = Math.sin(a), r = rng(l.id * 97);
    for (let k = 0; k < Math.min(14, Math.ceil(q / 8)); k++) { const s = k % 2 ? 1 : -1, u = up ? s * (1.18 + r() * 0.35) : s * (1.3 + r() * 0.35), v = up ? (r() - 0.5) * 3.4 : s * (0.1 + r() * 1.2); this.put("person", x + u * cs + v * sn, up ? DECK + 0.22 : 0.1, z - u * sn + v * cs, a + (up ? -s * Math.PI / 2 : r() * 6), PAINT.person[(r() * 9) | 0], 1.05); }
  }
  /** People on the pavements, near where you look: more by day, and more where more happens. */
  walkers(dt) {
    const c = this.city, W = this.walk, most = this.dist > 170 || !dt ? 0 : Math.min(170, c.pop / 5) * (this.night.value > 0.5 ? 0.45 : 1), R = 26 + this.dist * 0.45, at = this.target;
    if (dt && W.length < most) {
      if (!this.homes || this.homesAt !== this.sig) { this.homesAt = this.sig; this.homes = [...c.lots.values()].filter((l) => l.k && l.built >= 1 && l.doors.length && l.zone !== "raw" && l.zone !== "ind"); }
      for (let k = 0; k < 6 && this.homes.length && W.length < most; k++) {
        const l = this.homes[(Math.random() * this.homes.length) | 0]; if (Math.hypot(wx(l.x) - at.x, wx(l.y) - at.z) > R) continue; const i = l.doors[(Math.random() * l.doors.length) | 0]; if (!c.mask[i] || c.cross[i]) continue;
        const ds = [0, 1, 2, 3].filter((d) => c.mask[i] & (1 << d)), d = ds[(Math.random() * ds.length) | 0]; W.push({ i, din: d, out: d, t: 0.5, s: Math.random() < 0.5 ? 1 : -1, v: 0.16 + Math.random() * 0.1, c: (Math.random() * 9) | 0, left: 5 + Math.random() * 14, k: 0, w: Math.random() * 0.22 - 0.05 });
      }
    }
    for (const p of W) {
      p.k = Math.min(1, p.k + dt * 2); p.t += dt * p.v; if (p.left < 1) p.k = Math.min(p.k, p.left * 2); p.left -= dt * p.v;
      if (p.t >= 1) { const j = p.i + STEP[p.out]; if (!c.road[j] || c.cross[j] || !(c.mask[p.i] & (1 << p.out))) { p.left = 0; continue; } p.i = j; p.din = p.out; p.t -= 1; const ds = [0, 1, 2, 3].filter((d) => c.mask[j] & (1 << d) && d !== ((p.din + 2) & 3)); if (!ds.length) { p.left = 0; continue; } p.out = ds.includes(p.din) && Math.random() < 0.6 ? p.din : ds[(Math.random() * ds.length) | 0]; }
      const X = wx(p.i % N), Z = wx((p.i / N) | 0); if (Math.hypot(X - at.x, Z - at.z) > R * 1.4) { p.left = 0; continue; } if (!this.seen(X, Z)) continue;
      onTile(X, Z, p.din, p.out, p.t, p.s * ((c.road[p.i] === 2 ? 1.74 : 1.36) + p.w * (c.road[p.i] === 2 ? 0.5 : 1)), _o); this.put("person", _o.x, 0.1 + Math.abs(Math.sin(this.time * 7 + p.c)) * 0.025, _o.z, _o.a, PAINT.person[p.c], Math.max(0.05, p.k) * 1.05);
    }
    this.walk = W.filter((p) => p.left > 0);
  }
  /** One visit of a plane: down onto the runway, to the gate, back, and up again. k from 0 to 1. */
  plane(l, k) {
    const x = wx(l.x + 1.5), z = wx(l.y + 1.5), a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a);
    const K = [[0, -60, 26, -5.9], [0.16, -9, 0.1, -5.9], [0.25, 5.9, 0.1, -5.9], [0.3, 5.9, 0.1, -3.5], [0.36, 5.9, 0.1, -0.5], [0.44, 1.2, 0.1, -0.5], [0.62, 1.2, 0.1, -0.5], [0.7, -5.3, 0.1, -0.5], [0.75, -5.3, 0.1, -5.9], [0.8, -5, 0.1, -5.9], [0.88, 4, 0.1, -5.9], [1, 70, 30, -5.9]];
    let i = 1; while (i < K.length - 1 && K[i][0] < k) i++;
    const A = K[i - 1], B = K[i], u = clamp((k - A[0]) / (B[0] - A[0]), 0, 1), e = i === K.length - 1 ? u * u : i === 1 ? 1 - (1 - u) * (1 - u) * 0.5 - (1 - u) * 0.5 : i === 10 ? u * u : u;
    const px = lerp(A[1], B[1], e), py = i === 1 ? lerp(A[2], B[2], 1 - (1 - u) ** 1.6) : lerp(A[2], B[2], i === K.length - 1 ? u ** 1.5 : u), pz = lerp(A[3], B[3], e);
    let h = l.planeA ?? Math.PI / 2; const dx = B[1] - A[1], dz = B[3] - A[3]; if (Math.abs(dx) + Math.abs(dz) > 0.1) h += wrap(Math.atan2(dx, dz) - h) * 0.12; l.planeA = h;
    this.put("plane", x + px * cs + pz * sn, py, z - px * sn + pz * cs, h + a, PAINT.airport[0], 1.15, 1.15, i === 1 ? 0.05 : i === K.length - 1 ? -0.3 : 0);
  }

  // ---- Smoke ---------------------------------------------------------------------------------------------------------------
  smoke(dt) {
    if (!this.puff) {
      this.puff = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.5, 1), new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.55, depthWrite: false }), 160); this.puff.frustumCulled = false; this.puff.setColorAt(0, WHITE); this.puff.count = 0; this.scene.add(this.puff);
    }
    if (this.dist < 260) for (const l of this.city.lots.values()) { const s = SMOKE[l.k]; if (!s || !l.run || l.built < 1 || !this.seen(wx(l.x), wx(l.y))) continue; for (const [x, y, z, k, w] of s) if (Math.random() < dt * 2.2 * k && this.puffs.length < 160) { const a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a); this.puffs.push({ x: wx(l.x + 0.5) + x * cs + z * sn, y, z: wx(l.y + 0.5) - x * sn + z * cs, t: 0, w, r: Math.random() }); } }
    let n = 0;
    for (const p of this.puffs) { p.t += dt; p.y += dt * (1.5 - p.t * 0.2); p.x += dt * (0.7 + p.r * 0.4); const s = (0.5 + p.t * 0.55) * clamp((4 - p.t) * 1.2, 0, 1) * (0.7 + p.r * 0.5); _m.makeScale(s, s, s); _m.setPosition(p.x, p.y, p.z); this.puff.setMatrixAt(n, _m); this.puff.setColorAt(n++, _c.setScalar(p.w)); }
    this.puffs = this.puffs.filter((p) => p.t < 4); this.puff.count = n; this.puff.instanceMatrix.needsUpdate = true; this.puff.instanceColor.needsUpdate = true;
  }

  // ---- Marks on the ground: zones, the plan under your finger, the layers -------------------------------------------------------
  makeMarks() {
    const tex = picture(64, 64, (c) => { c.fillStyle = "rgba(255,255,255,.42)"; c.fillRect(2, 2, 60, 60); c.strokeStyle = "#fff"; c.lineWidth = 5; c.strokeRect(4, 4, 56, 56); });
    const geo = new THREE.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2);
    const layer = (max, order, map = tex) => { const m = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false }), max); m.setColorAt(0, WHITE); m.count = 0; m.frustumCulled = false; m.renderOrder = order; this.scene.add(m); return m; };
    this.zones = layer(NN, 2); this.ghost = layer(NN, 20); this.over = layer(NN, 3, picture(8, 8, (c) => { c.fillStyle = "rgba(255,255,255,.72)"; c.fillRect(0, 0, 8, 8); }));
    this.pick = layer(4, 21, picture(64, 64, (c) => { c.strokeStyle = "#fff"; c.lineWidth = 6; c.strokeRect(5, 5, 54, 54); }));
    this.wide = layer(1, 21, picture(256, 256, (c) => { c.fillStyle = "rgba(255,255,255,.16)"; c.fillRect(0, 0, 256, 256); c.strokeStyle = "#fff"; c.lineWidth = 5; c.strokeRect(3, 3, 250, 250); }));
    this.tags = layer(120, 13, picture(16, 32, (c) => { c.fillStyle = "#101820"; c.fillRect(0, 0, 16, 32); c.fillStyle = "#fff"; c.fillRect(2.5, 2.5, 11, 27); })); this.tags.material.depthTest = false;
    this.veilM = new THREE.MeshBasicMaterial({ color: "#20404a", transparent: true, opacity: 0.2, depthWrite: false }); this.edgeM = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.85, depthWrite: false });
    // The metro layer: everything else dims, and the lines lie on top.
    this.mapM = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthTest: false, depthWrite: false, fog: false, side: THREE.DoubleSide });
    this.dim = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#0c1c26", transparent: true, opacity: 0.58, depthTest: false, depthWrite: false, fog: false })); this.dim.renderOrder = 11; this.dim.visible = false; this.scene.add(this.dim);
    const p = []; for (let k = 0; k <= N; k++) { const a = (k - N / 2) * T, e = N / 2 * T; p.push(a, 0.12, -e, a, 0.12, e, -e, 0.12, a, e, 0.12, a); }
    this.grid = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(p, 3)), new THREE.LineBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.22, depthWrite: false })); this.grid.visible = false; this.scene.add(this.grid);
    this.arrow = new THREE.Mesh(new THREE.ConeGeometry(0.9, 2, 4), new THREE.MeshLambertMaterial({ color: "#ffd23a", emissive: "#7a5a00" })); this.arrow.rotation.x = Math.PI; this.arrow.visible = false; this.scene.add(this.arrow);
  }
  mark(m, x, y, z, size, color) { if (m.count >= m.instanceMatrix.count) return; _m.makeScale(size, 1, size); _m.setPosition(x, y, z); m.setMatrixAt(m.count, _m); m.setColorAt(m.count++, color); }
  /** The plan under your finger: green where it can, red where it can't. */
  preview(p, afford = true) {
    const g = this.ghost; g.count = 0; g.material.depthTest = !(p && (p.tool === "subway" || p.tool === "metro" || p.tool === "mstop"));
    if (p) for (const it of p.items) this.mark(g, wx(it.x + it.s / 2 - 0.5), 0.24, wx(it.y + it.s / 2 - 0.5), it.s * T * 0.96, _c.set(!it.ok || !afford ? "#ff3b30" : ZONE[p.tool] || "#fff3c0"));
    g.instanceMatrix.needsUpdate = true; g.instanceColor.needsUpdate = true;
  }
  select(l) { const g = this.pick, w = this.wide; g.count = w.count = 0; if (l) this.mark(l.s > 4 ? w : g, wx(l.x + l.s / 2 - 0.5), 0.2, wx(l.y + l.s / 2 - 0.5), l.s > 4 ? l.s * T : l.s * T * (1.02 + Math.sin(this.time * 4) * 0.02), _c.set(l.s > 4 ? "#ffd23a" : "#fff8d0")); for (const m of [g, w]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } }
  /** The layers: how busy the roads are, how happy the homes, what's in the ground. */
  overlay() {
    const c = this.city, m = this.over, heat = (v) => _c.set("#3fbf4a").lerp(v < 0.5 ? new THREE.Color("#ffd23a") : new THREE.Color("#ff3b30"), v < 0.5 ? v * 2 : 1).lerp(new THREE.Color("#ffd23a"), v < 0.5 ? 0 : (1 - v) * 2); m.count = 0;
    if (this.lay === "traffic") { for (let i = 0; i < NN; i++) if (c.road[i]) this.mark(m, wx(i % N), 0.2, wx((i / N) | 0), T * 0.98, heat(clamp(c.jam[i] / 1.1, 0, 1))); }
    else if (this.lay === "happy") { for (const l of c.lots.values()) if (l.zone === "home" && l.k) this.mark(m, wx(l.x + l.s / 2 - 0.5), 0.14, wx(l.y + l.s / 2 - 0.5), l.s * T, heat(clamp(1 - (l.happy - 30) / 45, 0, 1))); for (let i = 0; i < NN; i++) if (c.pollution[i] > 3 && !c.lotAt[i]) this.mark(m, wx(i % N), 0.13, wx((i / N) | 0), T, _c.set("#6a4a7a").lerp(new THREE.Color("#8cc65c"), clamp(1 - c.pollution[i] / 16, 0, 1))); }
    else if (this.lay === "ground") { const g = { [TT.forest]: "#2f8a3a", [TT.fertile]: "#ffd23a", [TT.ore]: "#d5483f", [TT.oil]: "#3b2f5a", [TT.stone]: "#e9ecef", [TT.sand]: "#ff9d3a" }; for (let i = 0; i < NN; i++) if (g[c.terrain[i]]) this.mark(m, wx(i % N), 0.13, wx((i / N) | 0), T * 0.95, _c.set(g[c.terrain[i]])); }
    m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true;
  }

  // ---- The camera -----------------------------------------------------------------------------------------------------------------
  place() {
    const d = this.dist, pitch = lerp(0.72, 1.02, clamp((d - 30) / 170, 0, 1)), y = Math.sin(pitch) * d, f = Math.cos(pitch) * d, E = N / 2 * T;
    this.target.x = clamp(this.target.x, -E, E); this.target.z = clamp(this.target.z, -E, E);
    this.cam.position.set(this.target.x + Math.sin(this.az) * f, y, this.target.z + Math.cos(this.az) * f); this.cam.lookAt(this.target); this.cam.updateMatrixWorld();
  }
  /** Where on the ground a point of the screen is, in world units. */
  ground(px, py) { const v = _p.set(px / this.w * 2 - 1, 1 - py / this.h * 2, 0.5).unproject(this.cam).sub(this.cam.position); if (v.y > -0.01) return null; const k = -this.cam.position.y / v.y; return [this.cam.position.x + v.x * k, this.cam.position.z + v.z * k]; }
  tile(px, py) { const g = this.ground(px, py); if (!g) return null; const x = Math.floor(g[0] / T + N / 2), y = Math.floor(g[1] / T + N / 2); return x >= 0 && y >= 0 && x < N && y < N ? [x, y] : null; }
  /** How high a lot stands, as far as a tap is concerned: a spire is too thin to count. */
  tall(l) { const m = l.k && l.zone !== "park" && this.models[this.look(l)[0]]; if (!m || (l.zone === "mstop" && !this.city.tube[l.y * N + l.x])) return 0; const h = m.boundingBox.max.y; return Math.min(h > 20 ? h * 0.75 : h * 0.9, l.zone === "home" || l.zone === "office" || l.zone === "shop" ? 99 : l.s * 2.4) * Math.min(1, l.built || 1); }
  /** The lot you see at a point of the screen: what stands up covers the ground behind it. */
  lotAt(px, py) {
    const o = this.cam.position, v = _p.set(px / this.w * 2 - 1, 1 - py / this.h * 2, 0.5).unproject(this.cam).sub(o); if (v.y > -0.01) return null;
    for (let h = 36; h >= 0; h -= 0.5) { const k = (h - o.y) / v.y, l = this.city.lot(Math.floor((o.x + v.x * k) / T + N / 2), Math.floor((o.z + v.z * k) / T + N / 2)); if (l && (h === 0 || h <= this.tall(l))) return l; }
    return null;
  }
  project(x, y, z) { _p.set(x, y, z).project(this.cam); return _p.z > 1 ? null : [(_p.x + 1) / 2 * this.w, (1 - _p.y) / 2 * this.h]; }
  /** Moves the picture up by a part of the screen, for when a card covers the bottom of it. */
  lift(part) { const { w, h } = this; this.lifted = part; if (part) this.cam.setViewOffset(w, h, 0, part * h, w, h); else this.cam.clearViewOffset(); }
  pan(ax, ay, bx, by) { const a = this.ground(ax, ay); const A = a && [...a], b = this.ground(bx, by); if (!A || !b) return; const l = Math.hypot(A[0] - b[0], A[1] - b[1]), top = Math.max(40, this.dist * 0.5), k = l > top ? top / l : 1; this.target.x += (A[0] - b[0]) * k; this.target.z += (A[1] - b[1]) * k; this.goal = null; this.place(); }
  /** Zoom (k > 1 goes further out) and turn about a point of the screen that stays where it is. */
  zoom(k, turn, px, py) { const g = this.ground(px, py), a = g && [...g]; this.dist = clamp(this.dist * k, 26, this.farthest); this.az += turn; this.goal = null; this.place(); const b = this.ground(px, py); if (a && b) { this.target.x += clamp(a[0] - b[0], -30, 30); this.target.z += clamp(a[1] - b[1], -30, 30); this.place(); } }
  goTo(x, y, dist) { this.goal = { x: wx(x), z: wx(y), dist: dist || this.dist }; }

  // ---- Light ------------------------------------------------------------------------------------------------------------------------
  light(dt) {
    this.clock = (this.clock + dt / DAY) % 1;
    const h = Math.cos(this.clock * Math.PI * 2), day = clamp(h * 1.6 + 0.75, 0, 1), low = clamp(1 - Math.abs(h + 0.25) * 2.6, 0, 1);  // noon at 0, night round 0.5
    const a = this.sunAt = -0.7 + (this.clock < 0.5 ? this.clock : this.clock - 1) * 2.6;
    this.night.value = clamp(1.15 - day * 1.6, 0, 1);
    this.sun.intensity = 0.55 + 2.25 * day; this.sun.color.set("#8fa8e8").lerp(_c.set("#fff1d6"), day).lerp(_c.set("#ffb070"), low * 0.6);
    this.sky.intensity = 1 + 0.8 * day; this.sky.color.set("#6f86c8").lerp(_c.set("#e2f3ff"), day); this.sky.groundColor.set("#3a4a5a").lerp(_c.set("#93a870"), day);
    const f = this.scene.fog; f.color.set("#24365e").lerp(_c.set("#bfe3f2"), day).lerp(_c.set("#ffc79a"), low * 0.35); this.scene.background.copy(f.color); f.near = this.dist + 110; f.far = this.dist + 330;
    this.shine.value.set("#cfeaf8").lerp(_c.set("#ffc48a"), low * 0.7).multiplyScalar(0.08 + 0.62 * day);
    const R = clamp(this.dist * 0.75, 30, 125), s = this.sun; s.position.set(this.target.x + Math.sin(a) * 90, 110, this.target.z - 55); s.target.position.copy(this.target);
    // Move the shadow in whole steps, or its edges would crawl while you pan.
    const cam = s.shadow.camera; if (Math.abs(cam.right - R) > 3) { cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.near = 10; cam.far = 330; cam.updateProjectionMatrix(); }
    const st = 2 * R / 2048 * 8; for (const v of [s.position, s.target.position]) { v.x = Math.round(v.x / st) * st; v.z = Math.round(v.z / st) * st; } s.castShadow = this.dist < 190;
    const u = this.waterU; u.uTime.value = this.time; u.uLight.value = 0.35 + 0.65 * day; u.uSky.value.copy(f.color); u.fogNear.value = f.near; u.fogFar.value = f.far;
  }

  // ---- A frame ----------------------------------------------------------------------------------------------------------------------
  draw(dt, speed = 1) {
    const c = this.city; if (!c || !this.models) return;
    this.time += dt;
    if (this.goal) { const g = this.goal, k = Math.min(1, dt * 5); this.target.x += (g.x - this.target.x) * k; this.target.z += (g.z - this.target.z) * k; this.dist += (g.dist - this.dist) * k; if (Math.hypot(g.x - this.target.x, g.z - this.target.z) < 0.3 && Math.abs(g.dist - this.dist) < 1) this.goal = null; }
    this.light(dt * Math.min(speed, 2)); this.place();
    if (this.ver !== c.netVer) { this.ver = c.netVer; this.network(); this.sig = ""; this.metroKey = ""; }
    let sig = 0, key = "m"; for (const l of c.lots.values()) sig = (sig * 31 + l.id * 7 + (l.k ? 3 : 0) + l.lv * 5 + (l.built >= 1 ? 1 : 0) + (l.want ? 11 : 0) + l.s) | 0;
    for (const n of c.lines) key += n.id + ":" + n.color + ":" + n.tiles.length + ";"; if (key !== this.metroKey) { this.metroKey = key; this.metro(); sig++; }
    if (sig !== this.sig) { this.sig = sig; this.buildings(); }
    const moved = this.look4(); for (const w of [this.wild, this.town]) if (moved || w.dirty) w.show(this.sight);
    for (const m of this.land.children) { const g = m.lod[this.dist > 200 ? 1 : 0]; if (m.geometry !== g) m.geometry = g; }
    this.moving(dt * speed); this.smoke(dt * Math.min(speed, 2)); if (this.lay) this.overlay(); else this.over.count = 0;
    this.dim.visible = this.map.visible = this.lay === "metro";
    if (this.arrow.visible) { this.arrow.position.y = 4.4 + Math.sin(this.time * 4) * 0.6; this.arrow.rotation.y = this.time * 1.5; }
    // The shadows every other frame: they're half of what the scene costs, and nothing moves fast enough to see it.
    this.r.shadowMap.autoUpdate = false; this.odd = !this.odd; if (this.odd) this.r.shadowMap.needsUpdate = true;
    this.r.render(this.scene, this.cam);
  }
}
