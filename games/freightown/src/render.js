// Freightown: the 3D view (three.js r186). Reads the city every frame and draws it; it decides nothing. Every kind of
// thing (a house, a tree, a truck) is one instanced mesh, so a whole city is some sixty draw calls. What changes when
// you build (roads, rails, trees) is made again only then (city.ver); buildings when one of them changes; vehicles
// every frame.
import { THREE, T, N, OUTSIDE, WATER_Y, wx, lin, parseTown, townMaterial, roadGeometry, railGeometry, landGeometry, onTile, picture, Sheet } from "./kit.js";
import { CONFIG as C, GOODS, DIRS, TERRAIN as TT } from "./config.js";
import { rng, noise2 } from "./map.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), lerp = (a, b, t) => a + (b - a) * t;
const FACE = [Math.PI, Math.PI / 2, 0, -Math.PI / 2];                    // a building's turn for the side its road is on
const PAINT = {
  home: ["#d9694a", "#c94f45", "#6b7fa8", "#8a6a55", "#4f8f86", "#d98f3e", "#9a5a78"],
  homeB: ["#f0c987", "#e8a08a", "#a9cfd6", "#c9d8a4", "#e9e0cc", "#d9b3cf"],
  town: ["#e8c08a", "#dd8f78", "#9fc4cf", "#c8d3a0", "#e7dccb"],
  tower: ["#e9e4d8", "#d8a98a", "#b9ccd6", "#d9cfa8", "#c9a7a0"],
  shop: ["#d5483f", "#2f8fbf", "#2f9c82", "#8a57b0", "#e08a2e", "#c94f86"],
  lumber: ["#7a5433"], farm: ["#c8443a"], mine: ["#e0a13a"], well: ["#d5483f"], well_arm: ["#d5483f"], sawmill: ["#d8a45a"], foodworks: ["#e07b3a"], steelworks: ["#c9503f"], chemworks: ["#e07fa8"], furnifab: ["#8a5bc7"], elecfab: ["#2fa79c"],
  station: ["#c9503f"], depot: ["#2f6fb0"], airport: ["#2f7fc4"], car: ["#d5483f", "#f2efe6", "#3f7fc4", "#f0b93a", "#4c9a55", "#2c3036", "#9fb4c4", "#e08a2e"],
};
for (const k in PAINT) PAINT[k] = PAINT[k].map(lin);
const GOOD = Object.fromEntries(GOODS.map((g) => [g, lin(C.goods[g].color)]));
const ZONE = { home: "#54c04a", shop: "#3f9be8", ind: "#f2b632", raw: "#b9793e", station: "#c9503f", airport: "#2f7fc4", park: "#54c04a" };
// Where smoke comes out: [x, height, z] from a model's middle (Blender's y is -z), how much, how dark.
const SMOKE = { steelworks: [[3.1, 6.3, 0.5, 1, 0.45], [2.1, 5.5, 0.6, 1, 0.45]], chemworks: [[-0.9, 4.9, -0.9, 0.7, 0.8]], foodworks: [[3.0, 4.3, 0.9, 0.6, 0.95]], furnifab: [[2.9, 4.7, -3.05, 0.6, 0.85]] };
const MAX = { car_a: 90, car_b: 90, truck: 300, truck_load: 300, loco: 24, wagon: 90, wagon_load: 90, plane: 12, crate: 1600, scaffold: 160, crane: 80, lamp_post: 1200, crossing: 200, tree_a: 1800, tree_b: 1800, tree_c: 900, tuft: 900 };
const DAY = 300;                                                         // seconds from one noon to the next
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler(), _c = new THREE.Color(), _o = {}, _o2 = {};

export class View {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.fog = new THREE.Fog("#bfe3f2", 150, 330); this.scene.background = new THREE.Color("#bfe3f2");
    this.cam = new THREE.PerspectiveCamera(32, 1, 2, 900);
    this.target = new THREE.Vector3(wx(9), 0, 6); this.dist = 78; this.az = 0.55; this.goal = null;
    this.night = { value: 0 }; this.mat = townMaterial(this.night); this.flat = townMaterial(this.night, false);
    this.sky = new THREE.HemisphereLight("#dff2ff", "#8aa06a", 1.7); this.scene.add(this.sky);
    this.sun = new THREE.DirectionalLight("#fff2d8", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.12;
    this.scene.add(this.sun, this.sun.target);
    this.inst = {}; this.time = 0; this.clock = 0.12; this.ver = -1; this.sig = ""; this.puffs = []; this.lay = null; this.quality = 1; this.slow = 0;
    this.smooth = new WeakMap(); this.box = new THREE.Group(); this.scene.add(this.box);
    this.makeMarks();
  }
  async load(url) {
    const r = await fetch(url); if (!r.ok) throw new Error("no models: " + r.status);
    this.models = parseTown(await r.arrayBuffer());
  }
  resize(w, h) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio || 1, 2) * this.quality); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.lift(this.lifted || 0); }

  // ---- Instances ----------------------------------------------------------------------------------------------
  mesh(name) {
    let m = this.inst[name]; if (m) return m;
    const geo = this.models && this.models[name]; if (!geo) return null;
    m = new THREE.InstancedMesh(geo, this.mat, MAX[name] || 360); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.setColorAt(0, _c.set("#fff")); m.instanceColor.setUsage(THREE.DynamicDrawUsage);
    m.count = 0; m.frustumCulled = false; m.castShadow = name !== "tuft" && name !== "seep"; m.receiveShadow = true; this.box.add(m); this.inst[name] = m;
    return m;
  }
  begin(...names) { for (const n of names) { const m = this.inst[n]; if (m) m.count = 0; } }
  put(name, x, y, z, turn = 0, color = null, sx = 1, sy = sx, tilt = 0, sz = sx) {
    const m = this.mesh(name); if (!m || m.count >= m.instanceMatrix.count) return;
    _m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(tilt, turn, 0, "YXZ")), _s.set(sx, sy, sz));
    m.setMatrixAt(m.count, _m); m.setColorAt(m.count, color || _c.set("#fff")); m.count++;
  }
  end(...names) { for (const n of names) { const m = this.inst[n]; if (m) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; m.visible = m.count > 0; } } }

  // ---- A new city ------------------------------------------------------------------------------------------------
  build(city) {
    this.city = city; this.ver = -1; this.sig = "";
    for (const k of ["land", "water", "far"]) if (this[k]) { this.scene.remove(this[k]); this[k].geometry.dispose(); }
    const l = landGeometry(city); this.height = l.height;
    this.land = new THREE.Mesh(l.geometry, this.flat); this.land.receiveShadow = true; this.scene.add(this.land);
    const g = new THREE.PlaneGeometry((N + 2 * OUTSIDE) * T, (N + 2 * OUTSIDE) * T); g.rotateX(-Math.PI / 2);
    this.waterU = this.waterU || { uTime: { value: 0 }, uLight: { value: 1 }, uSky: { value: new THREE.Color() }, fogColor: { value: this.scene.fog.color }, fogNear: { value: 0 }, fogFar: { value: 1 } };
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
  network() {
    const c = this.city;
    for (const [k, f] of [["roads", roadGeometry], ["rails", railGeometry]]) { if (this[k]) { this.scene.remove(this[k]); this[k].geometry.dispose(); } this[k] = new THREE.Mesh(f(c), this.flat); this[k].receiveShadow = true; this[k].frustumCulled = false; this.scene.add(this[k]); }
    this.begin("tree_a", "tree_b", "tree_c", "rock_ore", "tuft", "seep", "lamp_post", "crossing");
    const n = noise2(c.seed + 21), G = [lin("#5fae43"), lin("#78bb48"), lin("#4e9a45"), lin("#93bf4c")], P = [lin("#3c7f4b"), lin("#34704a"), lin("#4b8d4e")], W = [lin("#a9c653"), lin("#c9c04e")], S = [lin("#d9b84a"), lin("#a7bd4a")];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, t = c.terrain[i]; if (c.road[i] || c.lotAt[i] || c.rail[i]) continue;
      const r = rng(i * 77 + c.seed), X = wx(x), Z = wx(y), sp = () => (r() - 0.5) * 3.4;
      if (t === TT.forest) { const pine = n(x * 0.17, y * 0.17) > 0; for (let k = 0; k < 3; k++) { const z = 0.75 + r() * 0.5; if (r() < (pine ? 0.75 : 0.15)) this.put("tree_b", X + sp(), 0, Z + sp(), r() * 6, P[k % 3], z); else if (r() < 0.8) this.put("tree_a", X + sp(), 0, Z + sp(), r() * 6, G[(r() * 4) | 0], z); else this.put("tree_c", X + sp(), 0, Z + sp(), r() * 6, W[k % 2], z); } }
      else if (t === TT.fertile) { for (let k = 0; k < 2; k++) this.put("tuft", X + sp(), 0, Z + sp(), r() * 6, S[k], 1.1 + r()); }
      else if (t === TT.ore && r() < 0.42) this.put("rock_ore", X + sp(), 0, Z + sp(), r() * 6, null, 0.8 + r() * 0.8);
      else if (t === TT.oil && r() < 0.35) this.put("seep", X + sp() * 0.6, 0.02, Z + sp() * 0.6, r() * 6, null, 0.7 + r() * 0.7);
    }
    // The land around: trees on the hills, away from the ways out.
    const r = rng(c.seed + 5);
    for (let k = 0; k < 1500; k++) {
      const x = -OUTSIDE + 1 + r() * (N + 2 * OUTSIDE - 2), y = -OUTSIDE + 1 + r() * (N + 2 * OUTSIDE - 2); if (x > -1 && y > -1 && x < N + 1 && y < N + 1) continue;
      const h = this.height(x, y); if (h < -0.05 || n(x * 0.12, y * 0.12) < -0.15 || (x < 0 && Math.abs(y - c.gate[1] - 0.5) < 1.6) || (y < 0 && Math.abs(x - c.railGate[0] - 0.5) < 1.6)) continue;
      const z = 0.9 + r() * 0.7; this.put(r() < 0.55 ? "tree_b" : "tree_a", (x - N / 2) * T, h - 0.1, (y - N / 2) * T, r() * 6, r() < 0.5 ? P[k % 3] : G[k % 3], z);
    }
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, m = c.mask[i]; if (!c.road[i]) continue;
      if (c.cross[i]) { const ns = c.cross[i] === 1; for (const s of [-1, 1]) this.put("crossing", wx(x) + (ns ? s * 1.75 : s * 1.3), 0.05, wx(y) + (ns ? s * 1.3 : -s * 1.75), ns ? (s > 0 ? 0 : Math.PI) : s > 0 ? Math.PI / 2 : -Math.PI / 2); continue; }
      if ((x + y) % 2 === 0 && (m === 5 || m === 10)) { const s = (x + y) % 4 ? 1 : -1, w = c.road[i] === 2 ? 1.8 : 1.42; if (m === 5) this.put("lamp_post", wx(x) + s * w, 0.1, wx(y), s > 0 ? -Math.PI / 2 : Math.PI / 2); else this.put("lamp_post", wx(x), 0.1, wx(y) + s * w, s > 0 ? Math.PI : 0); }
    }
    this.end("tree_a", "tree_b", "tree_c", "rock_ore", "tuft", "seep", "lamp_post", "crossing");
  }

  // ---- Buildings -------------------------------------------------------------------------------------------------------
  /** The model of a lot, and its colour. */
  look(l) {
    const v = l.v, pick = (a) => a[v % a.length];
    if (l.zone === "home") return l.lv === 0 ? [["house_a", PAINT.home], ["house_b", PAINT.homeB], ["house_c", PAINT.homeB]][v % 3].map((q, i) => (i ? pick(q) : q)) : l.lv === 1 ? [["town_a", "town_b"][v % 2], pick(PAINT.town)] : [["tower_a", "tower_b"][v % 2], pick(PAINT.tower)];
    if (l.zone === "shop") return [l.lv === 0 ? ["shop_a", "shop_b"][v % 2] : l.lv === 1 ? ["shop2_a", "shop2_b"][v % 2] : "shop3_a", pick(PAINT.shop)];
    return [l.zone === "depot" ? "depot" : l.k, (PAINT[l.zone === "depot" ? "depot" : l.k] || PAINT.shop)[0]];
  }
  buildings() {
    const names = this.names || (this.names = ["house_a", "house_b", "house_c", "town_a", "town_b", "tower_a", "tower_b", "shop_a", "shop_b", "shop2_a", "shop2_b", "shop3_a", "sawmill", "foodworks", "steelworks", "chemworks", "furnifab", "elecfab", "lumber", "farm", "mine", "well", "station", "depot", "airport", "park", "scaffold", "crane"]);
    this.begin(...names); this.zones.count = 0; this.wells = [];
    for (const l of this.city.lots.values()) {
      const x = wx(l.x + l.s / 2 - 0.5), z = wx(l.y + l.s / 2 - 0.5);
      if (!l.k && l.zone !== "depot") { this.mark(this.zones, x, 0.07, z, l.s * T * 0.94, _c.set(ZONE[l.zone])); continue; }
      const [name, color] = this.look(l), turn = FACE[l.front], b = l.built;
      if (b < 1) {
        const up = clamp(b * 1.15, 0.03, 1); this.put(name, x, 0, z, turn, color, 1, up);
        const h = name.startsWith("tower") || name === "shop3_a" ? 4.4 : l.s > 1 || l.lv ? 1.7 : 1.1; if (b < 0.93 && l.zone !== "park") { this.put("scaffold", x, 0, z, turn, null, l.s > 2 ? 3 : l.s === 2 ? 2.1 : 1.05, h * clamp(b * 1.6 + 0.25, 0, 1)); if (l.s > 1) this.put("crane", x + 3 * (l.s / 2), 0, z - 3 * (l.s / 2), this.time * 0.3 + l.id, null, 1, h > 3 ? 2 : 1.15); }
        this.rising = true;
      } else { this.put(name, x, 0, z, turn, color); if (name === "well") this.wells.push([x, z, turn, l]); if (l.want) this.put("crane", x + 1.4, 0, z - 1.4, l.id + this.time * 0.1, null, 0.7, l.lv ? 1.2 : 0.7); }
    }
    this.end(...names); this.zones.instanceMatrix.needsUpdate = true; this.zones.instanceColor.needsUpdate = true;
  }

  // ---- What moves --------------------------------------------------------------------------------------------------------
  moving(dt) {
    const c = this.city, names = ["car_a", "car_b", "truck", "truck_load", "loco", "wagon", "wagon_load", "plane", "crate", "well_arm"]; this.begin(...names);
    for (const v of c.veh) {
      if (v.state !== "drive") continue;
      const i = v.path[v.i], last = v.i >= v.path.length - 1, next = last ? v.dir : DIRS.findIndex(([x, y]) => y * N + x === v.path[v.i + 1] - i), lv = c.road[i];
      const lane = lv === 2 ? (v.lane ? 1.22 : 0.46) : 0.6; let s = this.smooth.get(v); if (!s) this.smooth.set(v, (s = { off: lane, a: null })); s.off += (lane - s.off) * Math.min(1, dt * 4);
      onTile(wx(i % N), wx((i / N) | 0), v.dir, next, v.t, s.off, _o);
      if (s.a === null) s.a = _o.a; else { let d = _o.a - s.a; d = Math.atan2(Math.sin(d), Math.cos(d)); s.a += d * Math.min(1, dt * 14); }
      const k = v.i === 0 ? clamp((v.t - 0.5) * 6 + 0.15, 0.15, 1) : last ? clamp((0.5 - v.t) * 6 + 0.15, 0.15, 1) : 1;
      if (v.kind === "car") this.put(v.tint % 3 ? "car_a" : "car_b", _o.x, 0.06, _o.z, s.a, PAINT.car[v.tint], k * 1.15);
      else { this.put("truck", _o.x, 0.06, _o.z, s.a, v.n && v.g ? GOOD[v.g] : PAINT.car[1], k * 1.12); if (v.n) this.put("truck_load", _o.x, 0.06, _o.z, s.a, GOOD[v.g], k * 1.12); }
    }
    for (const t of c.trains) this.train(t);
    for (const l of c.lots.values()) {
      if (l.zone === "airport" && l.plane) this.plane(l, l.fly / C.airport.every);
      this.yard(l);
    }
    for (const [x, z, turn, l] of this.wells || []) { const run = !l.full && l.on; l.nod = (l.nod || 0) + (run ? dt * 1.7 : 0); _e.set(0, turn, 0); _p.set(-0.2, 2.5, -1.1).applyEuler(_e); const m = this.mesh("well_arm"); if (!m) continue; _m.makeRotationY(turn).multiply(new THREE.Matrix4().makeRotationZ(Math.sin(l.nod) * 0.24)); _m.setPosition(x + _p.x, 2.5, z + _p.z); m.setMatrixAt(m.count, _m); m.setColorAt(m.count, PAINT.well[0]); m.count++; }
    this.end(...names);
  }
  /** Loads in the yard, as crates: what a place has ready, by its front corner; what waits at a station, on the platform. */
  yard(l) {
    if (l.s < 2 || l.built < 1 || l.zone === "airport" || l.zone === "depot") return;
    const x = wx(l.x + 0.5), z = wx(l.y + 0.5), a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a); let k = 0;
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
    const place = (name, d, color, load) => { if (d < 0.05) return; this.along(t.path, d + 0.26, _o); const ax = _o.x, az = _o.z; this.along(t.path, d - 0.26, _o2); const h = Math.hypot(ax - _o2.x, az - _o2.z) > 0.1 ? Math.atan2(ax - _o2.x, az - _o2.z) : _o.a, x = (ax + _o2.x) / 2, z = (az + _o2.z) / 2; this.put(name, x, 0.14, z, h, color); if (load) this.put("wagon_load", x, 0.14, z, h, load); };
    const cargo = []; for (const c of t.cargo) for (let k = 0; k < c.n; k++) cargo.push(c.g);
    place("loco", t.d, PAINT.station[0]);
    for (let k = 0; k < C.rail.wagons; k++) { const g = cargo[k * C.rail.load]; place("wagon", t.d - 0.85 * (k + 1), null, g ? GOOD[g] : null); }
  }
  /** One visit of a plane: down onto the runway, to the gate, back, and up again. k from 0 to 1. */
  plane(l, k) {
    const x = wx(l.x + 1.5), z = wx(l.y + 1.5), a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a);
    const K = [[0, -60, 26, -5.9], [0.16, -9, 0.1, -5.9], [0.25, 5.9, 0.1, -5.9], [0.3, 5.9, 0.1, -3.5], [0.36, 5.9, 0.1, -0.5], [0.44, 1.2, 0.1, -0.5], [0.62, 1.2, 0.1, -0.5], [0.7, -5.3, 0.1, -0.5], [0.75, -5.3, 0.1, -5.9], [0.8, -5, 0.1, -5.9], [0.88, 4, 0.1, -5.9], [1, 70, 30, -5.9]];
    let i = 1; while (i < K.length - 1 && K[i][0] < k) i++;
    const A = K[i - 1], B = K[i], u = clamp((k - A[0]) / (B[0] - A[0]), 0, 1), e = i === K.length - 1 ? u * u : i === 1 ? 1 - (1 - u) * (1 - u) * 0.5 - (1 - u) * 0.5 : i === 10 ? u * u : u;
    const px = lerp(A[1], B[1], e), py = i === 1 ? lerp(A[2], B[2], 1 - (1 - u) ** 1.6) : lerp(A[2], B[2], i === K.length - 1 ? u ** 1.5 : u), pz = lerp(A[3], B[3], e);
    let h = l.planeA ?? Math.PI / 2; const dx = B[1] - A[1], dz = B[3] - A[3]; if (Math.abs(dx) + Math.abs(dz) > 0.1) { const w = Math.atan2(dx, dz); let d = w - h; d = Math.atan2(Math.sin(d), Math.cos(d)); h += d * 0.12; } l.planeA = h;
    this.put("plane", x + px * cs + pz * sn, py, z - px * sn + pz * cs, h + a, PAINT.airport[0], 1.15, 1.15, i === 1 ? 0.05 : i === K.length - 1 ? -0.3 : 0);
  }

  // ---- Smoke ---------------------------------------------------------------------------------------------------------------
  smoke(dt) {
    if (!this.puff) {
      this.puff = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.5, 1), new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.55, depthWrite: false }), 160); this.puff.frustumCulled = false; this.puff.setColorAt(0, _c.set("#fff")); this.puff.count = 0; this.scene.add(this.puff);
    }
    for (const l of this.city.lots.values()) { const s = SMOKE[l.k]; if (!s || !l.run || l.built < 1) continue; for (const [x, y, z, k, w] of s) if (Math.random() < dt * 2.2 * k && this.puffs.length < 160) { const a = FACE[l.front], cs = Math.cos(a), sn = Math.sin(a); this.puffs.push({ x: wx(l.x + 0.5) + x * cs + z * sn, y, z: wx(l.y + 0.5) - x * sn + z * cs, t: 0, w, r: Math.random() }); } }
    let n = 0;
    for (const p of this.puffs) { p.t += dt; p.y += dt * (1.5 - p.t * 0.2); p.x += dt * (0.7 + p.r * 0.4); const s = (0.5 + p.t * 0.55) * clamp((4 - p.t) * 1.2, 0, 1) * (0.7 + p.r * 0.5); _m.makeScale(s, s, s); _m.setPosition(p.x, p.y, p.z); this.puff.setMatrixAt(n, _m); this.puff.setColorAt(n++, _c.setScalar(p.w)); }
    this.puffs = this.puffs.filter((p) => p.t < 4); this.puff.count = n; this.puff.instanceMatrix.needsUpdate = true; this.puff.instanceColor.needsUpdate = true;
  }

  // ---- Marks on the ground: zones, the plan under your finger, the layers -------------------------------------------------------
  makeMarks() {
    const tex = picture(64, 64, (c) => { c.fillStyle = "rgba(255,255,255,.42)"; c.fillRect(2, 2, 60, 60); c.strokeStyle = "#fff"; c.lineWidth = 5; c.strokeRect(4, 4, 56, 56); });
    const geo = new THREE.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2);
    const layer = (max, order, map = tex) => { const m = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false }), max); m.setColorAt(0, _c.set("#fff")); m.count = 0; m.frustumCulled = false; m.renderOrder = order; this.scene.add(m); return m; };
    this.zones = layer(900, 1); this.ghost = layer(2400, 3); this.over = layer(2400, 2, picture(8, 8, (c) => { c.fillStyle = "rgba(255,255,255,.72)"; c.fillRect(0, 0, 8, 8); }));
    this.pick = layer(4, 3, picture(64, 64, (c) => { c.strokeStyle = "#fff"; c.lineWidth = 6; c.strokeRect(5, 5, 54, 54); }));
    const p = []; for (let k = 0; k <= N; k++) { const a = (k - N / 2) * T, e = N / 2 * T; p.push(a, 0.12, -e, a, 0.12, e, -e, 0.12, a, e, 0.12, a); }
    this.grid = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(p, 3)), new THREE.LineBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.22, depthWrite: false })); this.grid.visible = false; this.scene.add(this.grid);
    this.arrow = new THREE.Mesh(new THREE.ConeGeometry(0.9, 2, 4), new THREE.MeshLambertMaterial({ color: "#ffd23a", emissive: "#7a5a00" })); this.arrow.rotation.x = Math.PI; this.arrow.visible = false; this.scene.add(this.arrow);
  }
  mark(m, x, y, z, size, color) { if (m.count >= m.instanceMatrix.count) return; _m.makeScale(size, 1, size); _m.setPosition(x, y, z); m.setMatrixAt(m.count, _m); m.setColorAt(m.count++, color); }
  /** The plan under your finger: green where it can, red where it can't. */
  preview(p, afford = true) {
    const g = this.ghost; g.count = 0;
    if (p) for (const it of p.items) this.mark(g, wx(it.x + it.s / 2 - 0.5), 0.24, wx(it.y + it.s / 2 - 0.5), it.s * T * 0.96, _c.set(!it.ok || !afford ? "#ff3b30" : ZONE[p.tool] || "#fff3c0"));
    g.instanceMatrix.needsUpdate = true; g.instanceColor.needsUpdate = true;
  }
  select(l, tile) { const g = this.pick; g.count = 0; if (l) this.mark(g, wx(l.x + l.s / 2 - 0.5), 0.2, wx(l.y + l.s / 2 - 0.5), l.s * T * (1.02 + Math.sin(this.time * 4) * 0.02), _c.set("#fff8d0")); else if (tile) this.mark(g, wx(tile[0]), 0.2, wx(tile[1]), T, _c.set("#fff8d0")); g.instanceMatrix.needsUpdate = true; if (g.instanceColor) g.instanceColor.needsUpdate = true; }
  /** The layers: how busy the roads are, how happy the homes, what's in the ground. */
  overlay() {
    const c = this.city, m = this.over, heat = (v) => _c.set("#3fbf4a").lerp(v < 0.5 ? new THREE.Color("#ffd23a") : new THREE.Color("#ff3b30"), v < 0.5 ? v * 2 : 1).lerp(new THREE.Color("#ffd23a"), v < 0.5 ? 0 : (1 - v) * 2); m.count = 0;
    if (this.lay === "traffic") { for (let i = 0; i < N * N; i++) if (c.road[i]) this.mark(m, wx(i % N), 0.2, wx((i / N) | 0), T * 0.98, heat(clamp(c.jam[i] / 1.1, 0, 1))); }
    else if (this.lay === "happy") { for (const l of c.lots.values()) if (l.zone === "home" && l.k) this.mark(m, wx(l.x + l.s / 2 - 0.5), 0.14, wx(l.y + l.s / 2 - 0.5), l.s * T, heat(clamp(1 - (l.happy - 30) / 45, 0, 1))); for (let i = 0; i < N * N; i++) if (c.pollution[i] > 3 && !c.lotAt[i]) this.mark(m, wx(i % N), 0.13, wx((i / N) | 0), T, _c.set("#6a4a7a").lerp(new THREE.Color("#8cc65c"), clamp(1 - c.pollution[i] / 16, 0, 1))); }
    else if (this.lay === "ground") { const g = { [TT.forest]: "#2f8a3a", [TT.fertile]: "#ffd23a", [TT.ore]: "#d5483f", [TT.oil]: "#3b2f5a" }; for (let i = 0; i < N * N; i++) if (g[c.terrain[i]]) this.mark(m, wx(i % N), 0.13, wx((i / N) | 0), T * 0.95, _c.set(g[c.terrain[i]])); }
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
  /** The lot you see at a point of the screen: what stands up covers the ground behind it. */
  lotAt(px, py) {
    const o = this.cam.position, v = _p.set(px / this.w * 2 - 1, 1 - py / this.h * 2, 0.5).unproject(this.cam).sub(o); if (v.y > -0.01) return null;
    for (let h = 16; h >= 0; h -= 0.5) {
      const k = (h - o.y) / v.y, l = this.city.lot(Math.floor((o.x + v.x * k) / T + N / 2), Math.floor((o.z + v.z * k) / T + N / 2)); if (!l) continue;
      const m = l.k && this.models[this.look(l)[0]], top = m && l.zone !== "park" ? Math.min(m.boundingBox.max.y * 0.9, l.zone === "home" ? 99 : l.s * 2.4) * Math.min(1, l.built || 1) : 0;
      if (h <= top || h === 0) return l;
    }
    return null;
  }
  project(x, y, z) { _p.set(x, y, z).project(this.cam); return _p.z > 1 ? null : [(_p.x + 1) / 2 * this.w, (1 - _p.y) / 2 * this.h]; }
  /** Moves the picture up by a part of the screen, for when a card covers the bottom of it. */
  lift(part) { const { w, h } = this; this.lifted = part; if (part) this.cam.setViewOffset(w, h, 0, part * h, w, h); else this.cam.clearViewOffset(); }
  pan(ax, ay, bx, by) { const a = this.ground(ax, ay); const A = a && [...a], b = this.ground(bx, by); if (!A || !b) return; const l = Math.hypot(A[0] - b[0], A[1] - b[1]), k = l > 40 ? 40 / l : 1; this.target.x += (A[0] - b[0]) * k; this.target.z += (A[1] - b[1]) * k; this.goal = null; this.place(); }
  /** Zoom (k > 1 goes further out) and turn about a point of the screen that stays where it is. */
  zoom(k, turn, px, py) { const g = this.ground(px, py), a = g && [...g]; this.dist = clamp(this.dist * k, 26, 230); this.az += turn; this.goal = null; this.place(); const b = this.ground(px, py); if (a && b) { this.target.x += clamp(a[0] - b[0], -30, 30); this.target.z += clamp(a[1] - b[1], -30, 30); this.place(); } }
  goTo(x, y, dist) { this.goal = { x: wx(x), z: wx(y), dist: dist || this.dist }; }

  // ---- Light ------------------------------------------------------------------------------------------------------------------------
  light(dt) {
    this.clock = (this.clock + dt / DAY) % 1;
    const h = Math.cos(this.clock * Math.PI * 2), day = clamp(h * 1.6 + 0.75, 0, 1), low = clamp(1 - Math.abs(h + 0.25) * 2.6, 0, 1);  // noon at 0, night round 0.5
    const a = -0.7 + (this.clock < 0.5 ? this.clock : this.clock - 1) * 2.6;
    this.night.value = clamp(1.15 - day * 1.6, 0, 1);
    this.sun.intensity = 0.55 + 2.25 * day; this.sun.color.set("#8fa8e8").lerp(_c.set("#fff1d6"), day).lerp(_c.set("#ffb070"), low * 0.6);
    this.sky.intensity = 1 + 0.8 * day; this.sky.color.set("#6f86c8").lerp(_c.set("#e2f3ff"), day); this.sky.groundColor.set("#3a4a5a").lerp(_c.set("#93a870"), day);
    const f = this.scene.fog; f.color.set("#24365e").lerp(_c.set("#bfe3f2"), day).lerp(_c.set("#ffc79a"), low * 0.35); this.scene.background.copy(f.color); f.near = this.dist + 110; f.far = this.dist + 330;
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
    if (this.goal) { const g = this.goal, k = Math.min(1, dt * 5); this.target.x += (g.x - this.target.x) * k; this.target.z += (g.z - this.target.z) * k; this.dist += (g.dist - this.dist) * k; if (Math.hypot(g.x - this.target.x, g.z - this.target.z) < 0.3) this.goal = null; }
    if (this.ver !== c.ver) { this.ver = c.ver; this.network(); this.sig = ""; }
    let sig = 0; for (const l of c.lots.values()) sig = (sig * 31 + l.id * 7 + (l.k ? 3 : 0) + l.lv * 5 + (l.built >= 1 ? 1 : 0) + (l.want ? 11 : 0) + l.s) | 0;
    if (this.rising || sig !== this.sig) { this.rising = false; this.sig = sig; this.buildings(); }
    this.moving(dt * speed); this.smoke(dt * Math.min(speed, 2)); this.light(dt * Math.min(speed, 2)); if (this.lay) this.overlay(); else this.over.count = 0;
    if (this.arrow.visible) { this.arrow.position.y = 4.4 + Math.sin(this.time * 4) * 0.6; this.arrow.rotation.y = this.time * 1.5; }
    // The shadows every other frame: they're half of what the scene costs, and nothing moves fast enough to see it.
    this.r.shadowMap.autoUpdate = false; this.odd = !this.odd; if (this.odd) this.r.shadowMap.needsUpdate = true;
    this.place(); this.r.render(this.scene, this.cam);
  }
}
