// Freightown: the 3D view (three.js r186). Reads the town every frame and draws it; it decides nothing. The models
// are those of the game (town.glb) plus the simple pieces of props.js. What stands still is kept in lists and only what's
// in sight is sent to the screen, without its small parts from far away; roads, rails, fields and land are made in draw.js.
//
// Below the ground (`level` under 0) it draws one level: what lies on it solid, the levels right above and below it as
// glass, and on the floor a map of the city. In the view from above the ground is open where a cutting goes down (a
// stencil), and `peek` shows the tunnels through the ground while you hold a tool that needs them.
import { THREE, lin, parseTown, townMaterial, picture } from "./kit.js";
import { CONFIG, GOODS, LEVELS } from "./config.js";
import { rng, noise2 } from "./map.js";
import { LOTS, ST, STORE, HEAP, SIZE, trackAt } from "./town.js";
import { TRAIN, LOCO, WAGON, WAGONS, LOAD } from "./trains.js";
import { SHIP, stowage } from "./ships.js";
import { HIGH, COVER, levelOf } from "./net.js";
import { props } from "./props.js";
import { roadGeometry, railGeometry, metroGeometry, areaGeometry, landGeometry, planGeometry, holeGeometry, darkGeometry, floorGeometry, stretchGeometry, borderGeometry, platforms } from "./draw.js";

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), lerp = (a, b, t) => a + (b - a) * t, wrap = (d) => Math.atan2(Math.sin(d), Math.cos(d)), soft = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const DAY = 300, FAR = 140, CELL = 32;                // seconds a day; from this far, things lose their small parts; what stands still is kept in squares this size
// The game's colours, a touch calmer.
const hues = (...a) => a.map((h) => { const c = lin(h), o = {}; c.getHSL(o); return c.setHSL(o.h, o.s * 0.82, o.l); });
const PAINT = {
  home: hues("#d9694a", "#c94f45", "#6b7fa8", "#8a6a55", "#4f8f86", "#d98f3e", "#9a5a78"), wall: hues("#f0c987", "#e8a08a", "#a9cfd6", "#c9d8a4", "#f3ead6", "#d9b3cf"), flats: hues("#e8c08a", "#dd8f78", "#9fc4cf", "#c8d3a0", "#e7dccb", "#e3a96b"), tower: hues("#f1ece0", "#dfae8e", "#b9ccd6", "#dfd3a6", "#d3b0a8", "#a9c3b4"), sky: hues("#f2f3f1", "#e8d8c0", "#d2dde4", "#e3c7b4"),
  office: hues("#f0f1ee", "#d9c7ae", "#a8bccb", "#c98b6b", "#dfe3e6"), shop: hues("#d5483f", "#2f8fbf", "#2f9c82", "#8a57b0", "#e08a2e", "#c94f86"), mall: hues("#eadbc3", "#e2b9a0", "#c3d3da", "#efd9a0"), car: hues("#d5483f", "#f2efe6", "#3f7fc4", "#f0b93a", "#4c9a55", "#2c3036", "#9fb4c4", "#e08a2e"), person: hues("#d5483f", "#2f7fc4", "#f0b93a", "#f2efe6", "#4c9a55", "#8a57b0", "#e08a2e", "#2c3036"),
  school: hues("#c9563f"), clinic: hues("#2f9cae"), lumber: hues("#7a5433"), farmyard: hues("#b8453a", "#a9583a", "#7f4a3a"), mine: hues("#e0a13a"), well: hues("#d5483f"), quarry: hues("#e0a13a"), sandpit: hues("#e08a2e"), airport: hues("#2f7fc4"), port: hues("#2f7fc4", "#d5483f", "#2f9c82"), hull: hues("#2f5f9c", "#a83a34", "#2c6b5c", "#2c3642", "#c07a2c"), sawmill: hues("#d8a45a"), foodworks: hues("#e07b3a"), steelworks: hues("#c9503f"), depot: hues("#c9503f", "#2f7fc4", "#e08a2e", "#2f9c82", "#8a6cb7"), chemworks: hues("#d98aa8"), furnifab: hues("#8a6cb7"), elecfab: hues("#2fa79c"), cementworks: hues("#4f86b8"), glassworks: hues("#2f9cae"), carworks: hues("#d5483f"),
};
PAINT.office3 = PAINT.office4 = PAINT.office;
const GOOD = Object.fromEntries(GOODS.map((g) => [g, lin(CONFIG.goods[g].color)])), LINE = CONFIG.metro.colors.map(lin), WHITE = lin("#ffffff"), LEAF = ["#6dae52", "#7fb858", "#5c9c50", "#93bb5c"].map(lin), PINE = ["#46805a", "#3f7553", "#558d5c"].map(lin), STREET = ["#7db45c", "#8dbb62", "#6fa656"].map(lin);
const LAWN = lin("#cfe0ac"), PLOT = { home: lin("#4fae45"), shop: lin("#3a8fd6"), office: lin("#16a0a0") }, ROCK = { ore: ["#a85c42", "#8f4c38", "#b9705a"].map(lin), stone: ["#b4b4ae", "#9c9c97", "#c6c5bd"].map(lin) };   // land that waits for a building; what lies on the ground where there's something in it
const SOIL = { forest: "#1f9e3a", fertile: "#ffd21f", ore: "#ff3d25", oil: "#7d35d8", stone: "#ffffff", sand: "#ff9d1f" };   // in the ground layer
const QUAY = { wall: lin("#a9a79e"), yard: lin("#777b80"), apron: lin("#b7b5ac"), edge: lin("#efb62f"), rail: lin("#4a4f55"), line: lin("#f1efe6") }, EMPTY = ["#c9503f", "#2f7fc4", "#e0a13a", "#efe9db", "#4c9a55"].map(lin), ROPE = lin("#30363c"), FOAM = lin("#d5eef2");   // the harbour
const GO = lin("#3dff7a"), STOP = lin("#ff3b2f"), SMOKE = { steelworks: [[3.1, 6.3, 0.5, 1, 0.45], [2.1, 5.5, 0.6, 1, 0.45]], chemworks: [[-0.9, 4.9, -0.9, 0.7, 0.8]], foodworks: [[3.0, 4.3, 0.9, 0.6, 0.95]], furnifab: [[2.9, 4.7, -3.05, 0.6, 0.85]], cementworks: [[3.3, 6.7, -3.2, 0.9, 0.85]], glassworks: [[2.6, 5.6, -1.9, 0.6, 0.7]] };
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler(), _c = new THREE.Color(), _o = {}, _o2 = {}, _f = new THREE.Frustum(), _b = new THREE.Sphere();
const compose = (x, y, z, turn, sx, sy, sz, tilt = 0) => _m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(tilt, turn, 0, "YXZ")), _s.set(sx, sy, sz));

/** Ways seen by level. `solid`: only what lies on the level at uY. `glass`: only what lies on the levels next to it, warm
 *  when it's above and blue when it's below. `peek`: what's hidden in the ground down to uLo, through everything. */
function levelMaterial(kind, u) {
  return new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, transparent: kind !== "solid", depthWrite: kind === "solid", depthTest: kind !== "peek",
    vertexShader: "attribute vec3 color; varying vec3 vC; varying float vY; void main() { vC = color * (0.66 + 0.5 * max(0.0, dot(normal, vec3(0.32, 0.86, 0.4)))); vY = position.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `varying vec3 vC; varying float vY; uniform float uY, uLo; void main() { float d = vY - uY - 0.25; vec3 c = vC; float a = 1.0;
      ${kind === "solid" ? "if (abs(d) > 1.3) discard;" : kind === "glass" ? "if (abs(d) <= 1.3) discard; a = 0.4 * (1.0 - smoothstep(3.6, 4.5, abs(d))); if (a < 0.01) discard; c = mix(c, d > 0.0 ? vec3(1.0, 0.72, 0.36) : vec3(0.2, 0.55, 1.0), 0.45);" : "if (vY > -0.9 || vY < uLo) discard; a = 0.42; c = mix(c, vec3(0.16, 0.5, 1.0), 0.5);"}
      gl_FragColor = vec4(c, a);
      #include <colorspace_fragment>
    }` });
}

/** Cuts a geometry of loose triangles into squares of land. */
function pieces(g, size) {
  const A = ["position", "normal", "color"].map((n) => g.attributes[n].array), p = A[0], T = p.length / 9, of = new Map(); for (let t = 0; t < T; t++) { const k = t * 9, i = Math.floor((p[k] + p[k + 3] + p[k + 6]) / 3 / size) * 64 + Math.floor((p[k + 2] + p[k + 5] + p[k + 8]) / 3 / size); let l = of.get(i); if (!l) of.set(i, (l = [])); l.push(t); }
  const out = [...of.values()].map((l) => { const q = new THREE.BufferGeometry(); ["position", "normal", "color"].forEach((n, i) => { const a = new Float32Array(l.length * 9); l.forEach((t, k) => a.set(A[i].subarray(t * 9, t * 9 + 9), k * 9)); q.setAttribute(n, new THREE.BufferAttribute(a, 3)); }); return q; }); g.dispose(); return out;
}

/** A building from very far: a few blocks on top of each other, as wide as it is at that height, each side in its average
 *  colour. About a hundred triangles instead of thousands. */
function blocks(g) {
  const P = g.attributes.position.array, C = g.attributes.color.array, K = g.attributes.aKind.array, I = g.index ? g.index.array : null, T = (I ? I.length : P.length / 3) / 3, H = g.boundingBox.max.y, n = clamp(Math.round(H / 1.3), 3, 14), S = Array.from({ length: n }, () => ({ e: new Array(8).fill(-1e9), side: new Float64Array(7), top: new Float64Array(7) })), D = Array.from({ length: 8 }, (_, k) => [Math.cos(k * Math.PI / 4), Math.sin(k * Math.PI / 4)]);
  for (let t = 0; t < T; t++) {
    const v = [0, 1, 2].map((k) => (I ? I[t * 3 + k] : t * 3 + k) * 3), a = v.map((k) => [P[k], P[k + 1], P[k + 2]]), u = [0, 1, 2].map((k) => a[1][k] - a[0][k]), w = [0, 1, 2].map((k) => a[2][k] - a[0][k]), nx = u[1] * w[2] - u[2] * w[1], ny = u[2] * w[0] - u[0] * w[2], nz = u[0] * w[1] - u[1] * w[0], A = Math.hypot(nx, ny, nz); if (A < 1e-6 || ny < -0.5 * A) continue; const lo = Math.min(a[0][1], a[1][1], a[2][1]), hi = Math.max(a[0][1], a[1][1], a[2][1]), i0 = clamp(Math.floor((lo + 0.02) / H * n), 0, n - 1), i1 = clamp(Math.floor((hi - 0.02) / H * n), i0, n - 1);
    for (let i = i0; i <= i1; i++) {
      const s = S[i], y0 = i * H / n, y1 = (i + 1) * H / n, put = (x, z) => { for (let k = 0; k < 8; k++) { const d = x * D[k][0] + z * D[k][1]; if (d > s.e[k]) s.e[k] = d; } }; for (let k = 0; k < 3; k++) { const p = a[k], q = a[(k + 1) % 3]; if (p[1] >= y0 - 0.01 && p[1] <= y1 + 0.01) put(p[0], p[2]); for (const y of [y0, y1]) if ((p[1] - y) * (q[1] - y) < 0) { const f = (y - p[1]) / (q[1] - p[1]); put(p[0] + (q[0] - p[0]) * f, p[2] + (q[2] - p[2]) * f); } }
      const o = ny > 0.5 * A ? s.top : s.side, W = A / (i1 - i0 + 1), k = v[0]; for (let j = 0; j < 3; j++) { o[j] += C[k + j] * W; o[j + 3] += K[k + j] * W; } o[6] += W;
    }
  }
  // Blocks of the same width become one.
  const L = []; S.forEach((s, i) => { if (s.e[0] < -1e8) return; const b = L[L.length - 1], y0 = i * H / n, y1 = (i + 1) * H / n; if (b && Math.abs(b.y1 - y0) < 0.01 && b.e.every((v, k) => Math.abs(v - s.e[k]) < 0.28)) { b.y1 = y1; for (let k = 0; k < 7; k++) { b.side[k] += s.side[k]; b.top[k] += s.top[k]; } b.e = b.e.map((v, k) => Math.max(v, s.e[k])); } else L.push({ e: s.e, side: s.side, top: s.top, y0, y1 }); });
  const p = [], nn = [], c = [], kk = [], tri = (a, b, d, N, o) => { p.push(...a, ...b, ...d); for (let k = 0; k < 3; k++) { nn.push(...N); c.push(o[0] / o[6], o[1] / o[6], o[2] / o[6]); kk.push(o[3] / o[6], o[4] / o[6], o[5] / o[6]); } };
  for (const b of L) {
    const side = b.side[6] ? b.side : b.top, top = b.top[6] ? b.top : b.side, Q = []; for (let k = 0; k < 8; k += 2) { const a = b.e[k], q = b.e[(k + 2) % 8], g2 = b.e[k + 1], [ax, az] = D[k], [bx, bz] = D[(k + 2) % 8], cut = a + q - g2 * Math.SQRT2; if (cut > 0.35) { const m = Math.min(cut, a + b.e[(k + 4) % 8], q + b.e[(k + 6) % 8]); Q.push([ax * a + bx * (q - m), az * a + bz * (q - m)], [ax * (a - m) + bx * q, az * (a - m) + bz * q]); } else Q.push([ax * a + bx * q, az * a + bz * q]); }
    for (let i = 0; i < Q.length; i++) { const u = Q[i], v = Q[(i + 1) % Q.length], dx = v[0] - u[0], dz = v[1] - u[1], l = Math.hypot(dx, dz); if (l < 0.02) continue; const N = [dz / l, 0, -dx / l], A = [u[0], b.y0, u[1]], B = [v[0], b.y0, v[1]], E = [v[0], b.y1, v[1]], F = [u[0], b.y1, u[1]]; tri(A, F, E, N, side); tri(A, E, B, N, side); if (i > 0 && i < Q.length - 1) tri([Q[0][0], b.y1, Q[0][1]], E, F, [0, 1, 0], top); }
  }
  const o = new THREE.BufferGeometry(); for (const [k, a] of [["position", p], ["normal", nn], ["color", c], ["aKind", kk]]) o.setAttribute(k, new THREE.Float32BufferAttribute(a, 3)); o.computeBoundingBox(); o.computeBoundingSphere(); return o;
}

export class View {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: true, stencil: true, powerPreference: "high-performance" }); this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.fog = new THREE.Fog("#c6e3ee", 150, 330); this.scene.background = new THREE.Color("#c6e3ee"); this.cam = new THREE.PerspectiveCamera(32, 1, 4, 1700);
    this.target = new THREE.Vector3(-10, 0, 0); this.dist = 150; this.az = 0.5; this.goal = null; this.night = { value: 0 }; this.shine = { value: new THREE.Color("#c6e3ee") };
    this.mat = townMaterial(this.night, this.shine); this.flat = townMaterial(this.night, this.shine, false); this.landM = this.opened(townMaterial(this.night, this.shine, false)); this.sky = new THREE.HemisphereLight("#dff2ff", "#8aa06a", 1.7);
    this.sun = new THREE.DirectionalLight("#fff2d8", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.1; this.scene.add(this.sky, this.sun, this.sun.target);
    this.inst = {}; this.cells = new Map(); this.meshes = {}; this.box = new THREE.Group(); this.scene.add(this.box); this.time = 0; this.clock = 0.06; this.seenAt = ""; this.puffs = []; this.walk = []; this.quality = 1; this.lay = null; this.geoVer = -1; this.ver = -1; this.level = 0; this.peek = 0; this.lu = { uY: { value: 0 }, uLo: { value: -99 } }; this.lm = { solid: levelMaterial("solid", this.lu), glass: levelMaterial("glass", this.lu), peek: levelMaterial("peek", this.lu) }; this.marks();
  }
  async load(url) { const r = await fetch(url); if (!r.ok) throw new Error("no models: " + r.status); const m = this.models = Object.assign(parseTown(await r.arrayBuffer()), props()); for (const n of Object.keys(m)) { const g = m[n], lo = m[n + "_lo"] || g; if (!n.endsWith("_lo") && (lo.index ? lo.index.count : lo.attributes.position.count) > 1200 && !/^(car|person|loco|wagon|m?car|plane|crane|truck)/.test(n)) m[n + "_far"] = blocks(lo); } }
  resize(w, h) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(devicePixelRatio || 1, 2) * this.quality); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.seenAt = ""; this.lift(this.lifted || 0); }
  /** Moves what you look at up by this part of the screen, to make room for the menu below it. */
  lift(part) { this.lifted = part; if (part) this.cam.setViewOffset(this.w, this.h, 0, part * this.h, this.w, this.h); else this.cam.clearViewOffset(); this.seenAt = ""; }

  /** A material of the ground: not drawn where a cutting goes down into it. */
  opened(m) { m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = THREE.NotEqualStencilFunc; return m; }

  // ---- Levels ---------------------------------------------------------------------------------------------------------------
  get under() { return this.level < 0; }
  /** Which level you look at: 0 and up is the city as it is, below 0 the ground is gone. */
  setLevel(n) { if (n === this.level) return; this.level = n; this.heatT = 0; this.seenAt = ""; this.planned && (this.planM.depthTest = !this.under); }
  /** The same roads, rails and tunnels once more, in the materials of the levels: they share their geometry. */
  twins() {
    if (this.twinVer === this.geoVer) return; this.twinVer = this.geoVer; for (const k in this.twin || {}) this.scene.remove(this.twin[k]); this.twin = { solid: new THREE.Group(), glass: new THREE.Group(), peek: new THREE.Group() };
    for (const from of [this.roads, this.rails, this.deck]) for (const m of from.children) { m.geometry.computeBoundingBox(); const y = m.geometry.boundingBox; for (const k in this.twin) { if (k === "peek" && y.min.y > -0.9) continue; const o = new THREE.Mesh(m.geometry, this.lm[k]); o.renderOrder = k === "solid" ? 0 : k === "glass" ? 1 : 6; this.twin[k].add(o); } } for (const k in this.twin) this.scene.add(this.twin[k]);
  }
  /** The floor of the level: a dark ground with a line every ten units, and the city's map on it. */
  floor() {
    const Y = this.level * HIGH - 0.08; if (!this.ground3) {
      this.ground3 = new THREE.Mesh(new THREE.PlaneGeometry(2 * SIZE.x, 2 * SIZE.z).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: "varying vec2 vP; void main() { vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
        fragmentShader: `varying vec2 vP; float line(float s, float w) { vec2 q = vP / s, f = fwidth(q), g = abs(fract(q - 0.5) - 0.5) / f; return (1.0 - smoothstep(0.0, w, min(g.x, g.y))) * (1.0 - smoothstep(0.15, 0.5, max(f.x, f.y))); }
          void main() { gl_FragColor = vec4(mix(vec3(0.026, 0.036, 0.047), vec3(0.10, 0.135, 0.165), max(line(10.0, 1.2) * 0.55, line(50.0, 1.6))), 1.0);
            #include <colorspace_fragment>
          }` })); this.ground3.renderOrder = -6; this.scene.add(this.ground3); this.mapM = new THREE.MeshBasicMaterial({ vertexColors: true, depthTest: false, depthWrite: false, fog: false });
    }
    const key = this.town.ver + "/" + (this.level < -1); if (this.mapVer !== key) { this.mapVer = key; if (this.map3) { this.scene.remove(this.map3); this.map3.geometry.dispose(); } this.map3 = new THREE.Mesh(floorGeometry(this.town, this.level < -1), this.mapM); this.map3.renderOrder = -5; this.map3.frustumCulled = false; this.scene.add(this.map3); } this.ground3.position.y = this.map3.position.y = Y;
  }
  /** Shows what belongs to the level you look at, and hides the rest. */
  levels() {
    const U = this.under, Y = this.lu.uY.value = this.level * HIGH; this.twins(); if (U) this.floor(); if (this.ground3) this.ground3.visible = this.map3.visible = U; for (const o of [this.land, this.roads, this.rails, this.deck, this.fields, this.water, this.outer, this.holes, this.dark, this.edge]) if (o) o.visible = !U; if (U) { for (const n in this.meshes) this.meshes[n].visible = false; this.glow.visible = this.beams.visible = false; } if (this.puff) this.puff.visible = !U;
    this.twin.solid.visible = this.twin.glass.visible = U; this.twin.peek.visible = !U && !!this.peek; this.lu.uLo.value = this.peek; if (U) for (const g of [this.twin.solid, this.twin.glass]) for (const m of g.children) { const b = m.geometry.boundingBox; m.visible = b.max.y > Y - 4.3 && b.min.y < Y + 4.8; }
  }
  /** Is something at this height on the level you look at? From above: is it out of a tunnel? */
  onLevel(h) { return this.under ? Math.abs(h - this.level * HIGH) < 1.6 : h > -4; }

  // ---- Copies of models ----------------------------------------------------------------------------------------------------
  grown(set, name, n) {
    let m = set[name]; if (m && m.instanceMatrix.count >= n) return m; const o = new THREE.InstancedMesh(this.models[name], this.mat, Math.max(16, Math.ceil(n * 1.5)));
    o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.setColorAt(0, WHITE); o.instanceColor.setUsage(THREE.DynamicDrawUsage); o.count = 0; if (m) { o.instanceMatrix.array.set(m.instanceMatrix.array); o.instanceColor.array.set(m.instanceColor.array); o.count = m.count; this.box.remove(m); m.dispose(); }
    o.frustumCulled = false; o.castShadow = !/^(level|pool|person|tuft|shrub|bin|planter|bench|hedge)/.test(name); o.receiveShadow = true; this.box.add(o); set[name] = o; return o;
  }
  /** One that moves: again every frame. */
  put(name, x, y, z, turn = 0, color = null, sx = 1, sy = sx, tilt = 0, sz = sx) { const have = this.inst[name], m = this.grown(this.inst, name, (have ? have.count : 0) + 1); m.setMatrixAt(m.count, compose(x, y, z, turn, sx, sy, sz, tilt)); m.setColorAt(m.count, color || WHITE); m.count++; }
  /** One that stands still. `near`: not worth drawing from far. */
  stand(name, x, y, z, turn = 0, color = null, sx = 1, sy = sx, near = false, sz = sx) { if (!this.models[name]) return; compose(x, y, z, turn, sx, sy, sz); this.keep(name, x, z, _m.elements, color || WHITE, near); }
  /** Kept per square of land and per model, ready to be copied to the screen in one go. */
  keep(name, x, z, m, c, near) {
    const i = Math.floor(x / CELL), j = Math.floor(z / CELL), k = i * 4096 + j; let q = this.cells.get(k); if (!q) this.cells.set(k, (q = { x: (i + 0.5) * CELL, z: (j + 0.5) * CELL, top: 4, list: new Map() })); const id = near ? name + "~" : name; let b = q.list.get(id);
    if (!b) q.list.set(id, (b = { name, near, n: 0, m: new Float32Array(64), c: new Float32Array(12) })); if (b.n * 16 === b.m.length) for (const a of ["m", "c"]) { const w = new Float32Array(b[a].length * 2); w.set(b[a]); b[a] = w; } b.m.set(m, b.n * 16); b.c[b.n * 3] = c.r; b.c[b.n * 3 + 1] = c.g; b.c[b.n * 3 + 2] = c.b; b.n++; q.top = Math.max(q.top, m[13] + this.models[name].boundingBox.max.y * m[5]);
  }
  flush(set) { for (const n in set) { const m = set[n]; m.visible = m.count > 0; if (m.count) for (const [a, w] of [[m.instanceMatrix, 16], [m.instanceColor, 3]]) { a.clearUpdateRanges(); a.addUpdateRange(0, m.count * w); a.needsUpdate = true; } } }
  /** Sends the squares in sight. Only after the camera or the town moved. */
  show() {
    const o = this.cam.position, key = [o.x, o.y, o.z, this.az, this.w, this.h].map((v) => v.toFixed(1)).join() + this.dirty + this.quality; if (key === this.seenAt) return; this.seenAt = key; this.dirty = 0; for (const n in this.meshes) this.meshes[n].count = 0; const f1 = FAR * (0.4 + 0.6 * this.quality), f2 = f1 * 2.4, f3 = this.dist > 380 ? 0 : Math.max(f1 * 2.1, this.dist * 1.2 + 40);
    for (const q of this.cells.values()) {
      _b.center.set(q.x, q.top / 2, q.z); _b.radius = CELL * 0.71 + q.top / 2 + 5; if (!_f.intersectsSphere(_b)) continue; const d = Math.max(0, Math.hypot(q.x - o.x, q.z - o.z, o.y * 0.9) - CELL * 0.4), far = d > f1;
      for (const b of q.list.values()) { if (b.near && d > f2) continue; if (b.near && far && !/^tree/.test(b.name)) continue; const nm = d > f3 && this.models[b.name + "_far"] ? b.name + "_far" : far && this.models[b.name + "_lo"] ? b.name + "_lo" : b.name, have = this.meshes[nm], n = have ? have.count : 0, m = this.grown(this.meshes, nm, n + b.n); m.instanceMatrix.array.set(b.m.subarray(0, b.n * 16), n * 16); m.instanceColor.array.set(b.c.subarray(0, b.n * 3), n * 3); m.count += b.n; }
    }
    this.flush(this.meshes);
  }
  seen(x, z, r = 3) { _b.center.set(x, this.under ? this.level * HIGH : 1, z); _b.radius = r; return _f.intersectsSphere(_b); }

  // ---- A town ------------------------------------------------------------------------------------------------------------------------
  /** Ground, roads, rails: cut into squares, so that only those in sight are drawn. */
  sheet(key, g, mat, cast = false) {
    const old = this[key]; if (old) { this.scene.remove(old); for (const m of old.children) m.geometry.dispose(); } const box = this[key] = new THREE.Group(), list = Array.isArray(g) ? g : pieces(g, 110); for (const q of list) { q.computeBoundingSphere(); const m = new THREE.Mesh(q, mat); m.receiveShadow = mat === this.flat || mat === this.landM; m.castShadow = cast; box.add(m); } this.scene.add(box); return box;
  }
  build(town) {
    this.town = town; this.ver = this.geoVer = -1; this.walk = []; this.walkVer = -1; this.puffs = []; this.mapVer = this.seenAt = ""; this.border = null; this.heatT = 0; this.goal = null; this.sheetOf = undefined; const l = landGeometry(town); this.height = l.height; this.sheet("land", l.pieces, this.landM); this.wild = null; if (this.water) return;
    const g = new THREE.PlaneGeometry(2 * SIZE.x + 180, 2 * SIZE.z + 180).rotateX(-Math.PI / 2), far = this.outer = new THREE.Mesh(new THREE.PlaneGeometry(4400, 4400).rotateX(-Math.PI / 2), this.opened(new THREE.MeshLambertMaterial({ color: "#86ad66" }))); far.position.y = -2.6; this.scene.add(far);
    this.wu = { uTime: { value: 0 }, uLight: { value: 1 }, uSky: { value: new THREE.Color() }, fogColor: { value: this.scene.fog.color }, fogNear: { value: 0 }, fogFar: { value: 1 } };
    this.water = new THREE.Mesh(g, this.opened(new THREE.ShaderMaterial({ transparent: true, uniforms: this.wu, vertexShader: "varying vec3 vP; varying float vD; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vec4 v = viewMatrix * w; vD = -v.z; gl_Position = projectionMatrix * v; }",
      fragmentShader: `varying vec3 vP; varying float vD; uniform float uTime, uLight, fogNear, fogFar; uniform vec3 uSky, fogColor;
        float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
        float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
        void main() { float a = n(vP.xz * 0.3 + uTime * vec2(0.1, 0.26)), b = n(vP.xz * 0.8 - uTime * vec2(0.18, 0.36) + a * 2.0); vec3 c = mix(vec3(0.07, 0.33, 0.43), vec3(0.13, 0.47, 0.56), a) + smoothstep(0.8, 0.94, b) * 0.16; c = mix(c, uSky, 0.18) * uLight; gl_FragColor = vec4(mix(c, fogColor, smoothstep(fogNear, fogFar, vD)), 0.88);
          #include <colorspace_fragment>
        }` }))); this.water.position.y = -0.62; this.scene.add(this.water);
  }
  /** What's taken, on a grid of small squares: for trees that grow where nothing else is, and what stands on open ground. */
  ground() {
    const t = this.town, S = 1.2, W = Math.ceil(SIZE.x * 2 / S), H = Math.ceil(SIZE.z * 2 / S), g = new Uint8Array(W * H), home = new Uint8Array(W * H), at = (x, z) => { const i = Math.floor((x + SIZE.x) / S), j = Math.floor((z + SIZE.z) / S); return i < 0 || j < 0 || i >= W || j >= H ? -1 : j * W + i; };
    const spot = (x, z, r, a, v = 1) => { const i0 = Math.max(0, Math.round((x - r + SIZE.x) / S - 0.5)), i1 = Math.min(W - 1, Math.round((x + r + SIZE.x) / S - 0.5)), j0 = Math.max(0, Math.round((z - r + SIZE.z) / S - 0.5)), j1 = Math.min(H - 1, Math.round((z + r + SIZE.z) / S - 0.5)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (a[j * W + i] < v) a[j * W + i] = v; };
    for (const r of t.solids()) { for (let u = -r.w / 2; u <= r.w / 2 + 1; u += 1.1) for (let v = -r.d / 2; v <= r.d / 2 + 1; v += 1.1) { const [x, z] = t.world(r, Math.min(u, r.w / 2), Math.min(v, r.d / 2)); spot(x, z, 0.3, g, 2); spot(x, z, 1, g); } if (r.kind === "home" || r.kind === "flats" || r.kind === "shop") spot(r.x, r.z, 8, home); }
    for (const n of [t.roads, t.rails, t.metro]) for (const e of n.edges.values()) for (let i = 0; i <= e.curve.n; i++) { if (n.h(e, i * e.curve.ds) < -COVER) continue; spot(e.curve.x[i], e.curve.z[i], n === t.metro ? 0.6 : e.k.half * 0.85, g, 2); spot(e.curve.x[i], e.curve.z[i], e.k.half + 1.2, g); }
    return { taken: (x, z) => { const k = at(x, z); return k < 0 || g[k] > 0; }, full: (x, z) => { const k = at(x, z); return k < 0 || g[k] > 1; }, homes: (x, z) => { const k = at(x, z); return k >= 0 && home[k] > 0; } };
  }
  /** Everything that stands still, again. */
  town3() {
    const t = this.town, G = this.ground(), D = this.density(), paved = this.paved = D.paved, cut = t.carless(); t.noCars = (x, z) => cut.some((e) => x > e.curve.x0 - 14 && x < e.curve.x1 + 14 && z > e.curve.z0 - 14 && z < e.curve.z1 + 14); this.cells = new Map(); this.dirty = 1; this.busy = []; this.smokers = []; this.wells = []; this.planes = []; this.docks = [];
    const key = [t.roads.ver, t.rails.ver, t.metro.ver, t.stops.size, [...t.stops.keys()].join(), [...t.areas.keys()].join(), [...t.stations.values()].map((q) => q.id + "/" + q.slots.length + "/" + q.n).join(), D.big >> 3].join("|"); if (this.geoVer !== key) {
      this.geoVer = key; t.near = G.homes; t.paved = paved; t.over = (x, z) => { const q = t.metro.snap(x, z, 1.3, { lo: 0 }); return !!(q.node || q.edge) || [...t.stops.values()].some((s) => !s.deep && Math.hypot(s.x - x, s.z - z) < 3); };
      const r = roadGeometry(t); this.sheet("roads", r.pieces, this.flat, true); this.street = r; const q = railGeometry(t); this.sheet("rails", q.pieces.concat(pieces(q.geometry, 110)), this.flat); this.track = q; this.sheet("deck", metroGeometry(t, LINE), this.flat, true); this.sheet("fields", areaGeometry(t), this.flat);
      // Where the ground is open: marked before anything else is drawn, so that the ground stays away there.
      for (const m of [this.holes, this.dark]) if (m) { this.scene.remove(m); m.geometry.dispose(); } this.holeM ||= new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide, stencilWrite: true, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp }); this.darkM ||= new THREE.MeshBasicMaterial({ color: "#0b0f12", side: THREE.DoubleSide });
      this.holes = new THREE.Mesh(holeGeometry(r.holes.concat(q.holes)), this.holeM); this.holes.renderOrder = -10; this.dark = new THREE.Mesh(darkGeometry(r.dark.concat(q.dark)), this.darkM); for (const m of [this.holes, this.dark]) { m.frustumCulled = false; this.scene.add(m); }
    }
    const s = this.street; for (const [x, z, a, y, k] of s.trees) this.stand("tree_a", x, y, z, a, STREET[Math.floor(Math.abs(x + z)) % 3], k * 0.9, k * 1.15, true); for (const [x, z, a, y] of s.lamps) this.stand("lamp_post", x, y, z, a, null, 1, 1, true); for (const [x, z, a, y, c] of s.cars) this.stand(c % 3 ? "car_a" : "car_b", x, y, z, a, PAINT.car[c], 0.92, 0.92, true);
    for (const [x, z, a, y] of s.lights) this.stand("light", x, y, z, a, null, 1, 1, true); this.tint(D); this.fence();
    for (const [x, z, a, h] of this.track.buffers) this.stand("buffer", x, 0.1 + h, z, a);
    for (const l of t.lots.values()) this.lot(l); this.pools(s.lamps.concat(this.docks.flatMap((d) => d.lights)));
    for (const a of t.areas.values()) if (a.type === "wood") { const r = rng(a.id * 31), n = Math.floor(a.w * a.d / 5.2); for (let k = 0; k < n; k++) { const [x, z] = t.world(a, (r() - 0.5) * (a.w - 1), (r() - 0.5) * (a.d - 1)), y = 0.75 + r() * 0.5; this.stand("tree_b", x, 0, z, r() * 6, PINE[k % 3], y, y, k % 3 === 2); } }
    for (const st of t.stations.values()) if (!st.world) this.station(st);
    for (const q of t.stops.values()) { const l = t.lines.find((n) => n.stops.some((o) => o.s === q)); if (q.deep) { this.stand("subway_in", q.ent.x, q.ent.plaza ? 0.02 : 0.1, q.ent.z, q.ent.a, l ? LINE[l.color % 8] : LINE[1]); continue; } if (q.tram) { const e = q.on && t.roads.edges.get(q.on.e.road), w = e ? e.k.asph + 0.42 : 1.1; for (const m of [-1, 1]) this.stand("tram_stop", q.x - Math.cos(q.a) * m * w, 0.11, q.z + Math.sin(q.a) * m * w, m > 0 ? q.a : q.a + Math.PI, l ? LINE[l.color % 8] : LINE[1]); continue; } const up = Math.max(0, q.h - HIGH); if (up > 0.5) this.stand("metro_leg", q.x, 0, q.z, q.a, null, 1, up); else if (q.plaza) this.stand("metro_plaza", q.x, 0, q.z, q.a, l ? LINE[l.color % 8] : null); this.stand("metro_up", q.x, up, q.z, q.a, l ? LINE[l.color % 8] : LINE[1]); }
    for (const q of this.wild ||= this.seedTrees()) { if (q.in && ((q.m < (G.homes(q.x, q.z) ? -0.22 : 0.16) && q.u > 0.07) || G.taken(q.x, q.z) || paved(q.x, q.z) > 0.3)) continue; this.keep(q.name, q.x, q.z, q.mat, q.c, q.near); }
    this.squares(G);
    for (const g of t.gates) if (g.node.x < 0) this.stand("sign", g.node.x + 16, 0, g.node.z + 4.6, Math.PI / 2 * -1);
  }
  /** Light on the ground below every lamp at night, and in front of what drives. */
  pools(lamps) {
    if (!this.glowM) { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,255,255,.9)"); g.addColorStop(0.45, "rgba(255,255,255,.4)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); this.glowM = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: "#ffc977" }); this.glowG = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2); this.beams = new THREE.InstancedMesh(this.glowG, this.glowM, 400); this.beams.frustumCulled = false; this.beams.count = 0; this.beams.renderOrder = 3; this.scene.add(this.beams); }
    if (this.glow) { this.scene.remove(this.glow); this.glow.dispose(); } const m = this.glow = new THREE.InstancedMesh(this.glowG, this.glowM, Math.max(1, lamps.length)); lamps.forEach(([x, z, a, y], k) => m.setMatrixAt(k, compose(x + Math.sin(a) * 0.6, y + 0.06, z + Math.cos(a) * 0.6, 0, 4.6, 1, 4.6))); m.count = lamps.length; m.frustumCulled = false; m.renderOrder = 3; this.scene.add(m);
  }
  /** How built up every place is: { paved(x, z) } from 0 (land) to 1 (city), and the same for gardens. */
  density() {
    const S = 4, W = Math.ceil(SIZE.x * 2 / S) + 1, H = Math.ceil(SIZE.z * 2 / S) + 1, city = new Float32Array(W * H), home = new Float32Array(W * H), HOW = { tower: 1.5, sky: 1.6, office: 0.75, office3: 1.5, office4: 1.6, mall: 1.5, shop: 0.7, flats: 0.52, factory: 1.3, depot: 1.3, clinic: 0.8 }; let big = 0;
    for (const l of this.town.lots.values()) { const w = HOW[l.kind] || 0, a = w ? city : l.kind === "home" || l.kind === "park" || l.kind === "school" ? home : null; if (!a) continue; if (w) big++; const R = l.w > 6 ? 12 : 10, i0 = (l.x + SIZE.x) / S, j0 = (l.z + SIZE.z) / S; for (let j = Math.ceil(j0 - R / S); j <= j0 + R / S; j++) for (let i = Math.ceil(i0 - R / S); i <= i0 + R / S; i++) if (i >= 0 && j >= 0 && i < W && j < H) { const d = Math.hypot(i - i0, j - j0) * S; if (d < R) a[j * W + i] += (w || 0.5) * (1 - d / R); } }
    for (const s of this.town.stations.values()) if (!s.world && s.pax) for (let u = -s.rect.w / 2 + 8; u < s.rect.w / 2 - 6; u += 4) for (let v = 0; v < s.rect.d / 2 + 4; v += 3) { const [x, z] = this.town.world(s.rect, u, v), k = Math.round((z + SIZE.z) / S) * W + Math.round((x + SIZE.x) / S); if (k >= 0 && k < city.length) city[k] += 1; }
    const at = (a) => (x, z) => { const u = (x + SIZE.x) / S, v = (z + SIZE.z) / S, i = Math.floor(u), j = Math.floor(v); if (i < 0 || j < 0 || i >= W - 1 || j >= H - 1) return 0; const s = u - i, t = v - j, k = j * W + i; return (a[k] * (1 - s) + a[k + 1] * s) * (1 - t) + (a[k + W] * (1 - s) + a[k + W + 1] * s) * t; }, c = at(city), h = at(home);
    return { big, homes: h, paved: (x, z) => clamp((c(x, z) - h(x, z) * 0.8 - 0.32) * 4, 0, 1) };
  }
  /** A dashed line round the land that's yours. */
  fence() {
    const t = this.town, key = t.free ? "" : t.land.join(""); if (key === this.border) return; this.border = key; if (this.edge) { this.scene.remove(this.edge); this.edge.geometry.dispose(); this.edge = null; } if (!key) return;
    this.edgeM ||= new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.85, depthWrite: false }); this.edge = new THREE.Mesh(borderGeometry(t), this.edgeM); this.edge.frustumCulled = false; this.edge.renderOrder = 2; this.scene.add(this.edge);
  }
  /** The colour of the ground: paving in the city, mown lawn round the houses, grass elsewhere. */
  tint(D) {
    const T = this.town, all = T.free, P = this.tones ||= [lin("#c9c4b7"), lin("#b9b4a8"), lin("#8cc061"), lin("#a9b5a4")]; for (const m of this.land.children) {
      const g = m.geometry, p = g.attributes.position.array, c = g.attributes.color, b = g.userData.base ||= c.array.slice(); let same = true;
      for (let k = 0; k < b.length; k += 3) { const x = p[k], z = p[k + 2], f = all || T.owned(x, z) ? 0 : 0.42, q = D.paved(x, z) * 0.97, r = clamp(D.homes(x, z) * 1.2, 0, 0.6) * (1 - q), u = q ? 0.5 + 0.5 * Math.sin(x * 0.21) * Math.cos(z * 0.17) : 0; for (let i = 0; i < 3; i++) { const o = i === 0 ? "r" : i === 1 ? "g" : "b", v = b[k + i] * (1 - q - r) + (P[0][o] * (1 - u) + P[1][o] * u) * q + P[2][o] * r + (P[3][o] - b[k + i]) * f; if (Math.abs(v - c.array[k + i]) > 1e-4) { c.array[k + i] = v; same = false; } } } if (!same) c.needsUpdate = true;
    }
  }
  /** What fills the open places between the buildings of the city: parked cars, planters, benches, stalls and trees. */
  squares(G) {
    const t = this.town, r = rng(77), P = this.paved; for (let x = -SIZE.x + 2; x < SIZE.x; x += 2.3) for (let z = -SIZE.z + 2; z < SIZE.z; z += 2.3) {
      const u = r(), v = r(), w = r(); if (P(x, z) < 0.95) continue; const X = x + (u - 0.5) * 0.7, Z = z + (v - 0.5) * 0.7; if (G.full(X - 0.6, Z - 0.5) || G.full(X + 0.6, Z + 0.5) || G.full(X - 0.6, Z + 0.5) || G.full(X + 0.6, Z - 0.5)) continue; const a = Math.floor(w * 4) * Math.PI / 2, k = Math.floor(w * 997);
      if (u < 0.34 && t.noCars(X, Z)) this.stand(k % 2 ? "box" : "planter", X, 0.02, Z, a, GOOD[GOODS[k % GOODS.length]], 1, 1, true); else if (u < 0.34) this.stand(k % 3 ? "car_a" : "car_b", X, 0.02, Z, k % 2 ? a : a + Math.PI, PAINT.car[k % 8], 0.92, 0.92, true); else if (u < 0.5) this.stand("planter", X, 0.02, Z, a, null, 1, 1, true); else if (u < 0.62) this.stand("bench", X, 0.02, Z, a, null, 1, 1, true); else if (u < 0.68) this.stand("stall", X, 0.02, Z, a, PAINT.shop[k % 6], 1, 1, true); else if (u < 0.86) this.stand("tree_a", X, 0, Z, w * 6, LEAF[k % 4], 0.62, 0.72);
    }
  }
  /** Where trees could grow, in clumps and some alone: worked out once, because only what's built changes. */
  seedTrees() {
    const t = this.town, out = [], n = noise2(21), r = rng(5), add = (o, name, x, y, z, turn, c, sx, sy, near = false) => { compose(x, y, z, turn, sx, sy, sx); out.push({ ...o, name, x, z, mat: Float32Array.from(_m.elements), c, near }); };
    for (let k = 0; k < 17000; k++) { const x = (r() - 0.5) * 2 * SIZE.x, z = (r() - 0.5) * 2 * SIZE.z, u = r(), v = r(), m = n(x * 0.03, z * 0.03); if ((m < -0.22 && u > 0.07) || t.wet(x, z) > -2 || (t.soil && t.soil(x, z))) continue; const y = 0.75 + v * 0.55, o = { m, u, in: true }; if (n(x * 0.02 + 9, z * 0.02) > 0.05) add(o, "tree_b", x, 0, z, u * 60, PINE[k % 3], y, y, k % 3 === 0); else add(o, k % 7 ? "tree_a" : "tree_c", x, 0, z, u * 60, LEAF[k % 4], y, y, k % 3 === 0); }
    // What's in the ground shows: a dense wood on forest, rocks where there's ore or stone.
    for (const q of t.ground?.spots || []) { const n = q.type === "forest" ? q.r * q.r / 3.2 : ROCK[q.type] ? q.r * 1.5 : 0; for (let k = 0; k < n; k++) { const a = r() * 6.283, d = Math.sqrt(r()) * q.r * 1.2, x = q.x + Math.cos(a) * d, z = q.z + Math.sin(a) * d, v = r(); if (t.soil(x, z) !== q.type) continue; const o = { m: 1, u: 0, in: true }, y = 0.8 + v * 0.5; if (q.type === "forest") add(o, k % 4 ? "tree_b" : "tree_a", x, 0, z, v * 60, k % 4 ? PINE[k % 3] : LEAF[k % 4], y, y, k % 3 === 0); else add(o, "rock", x, 0, z, v * 60, ROCK[q.type][k % 3], 0.6 + v * 1.1, 0.6 + v * 0.8, true); } }
    for (let k = 0; k < 2600; k++) { const x = (r() - 0.5) * 2 * (SIZE.x + 86), z = (r() - 0.5) * 2 * (SIZE.z + 86); if (Math.abs(x) < SIZE.x + 2 && Math.abs(z) < SIZE.z + 2) continue; const h = this.height(x, z); if (h < 0.4 || n(x * 0.03, z * 0.03) < -0.2) continue; const y = 0.9 + r() * 0.7; add({}, k % 3 ? "tree_b" : "tree_a", x, h - 0.15, z, k, k % 3 ? PINE[k % 3] : LEAF[k % 4], y, y); }
    return out;
  }
  color(l) { const p = l.model === "house_b" || l.model === "house_c" ? PAINT.wall : PAINT[l.model] || PAINT[l.kind] || PAINT.shop; return p[Math.floor(l.v / 7) % p.length]; }
  lot(l) {
    const t = this.town, K = LOTS[l.kind], g = this.models[l.model]; if (!g) return; const deep = l.kind === "port" ? 5.6 : l.kind === "airport" ? 15.8 : l.kind === "farm" ? 7.8 : l.w > 6 ? 7.8 : 3.8, [x, z] = t.world(l, 0, l.d / 2 - deep / 2 - 0.05); l.at = [x, z]; if (l.kind === "port") this.dock(l); if (l.built < 1) { this.busy.push(l); return; }
    this.stand(l.model, x, 0, z, l.a, this.color(l)); if (SMOKE[l.model]) this.smokers.push(l); if (l.model === "well") this.wells.push(l); if (l.kind === "airport") this.planes.push(l);
    if (l.d > 5.5 && l.w < 5 && this.paved(l.x, l.z) > 0.5) {                // the yard behind flats in the city
      const put = (n, u, v, a, c, sx = 1) => { const [p, q] = t.world(l, u, v); this.stand(n, p, 0.02, q, l.a + a, c, sx, sx, true); }, b = -l.d / 2; if (l.v % 3) put(l.v % 2 ? "car_a" : "car_b", -1, b + 0.8, l.v % 5 ? 0 : Math.PI, PAINT.car[l.v % 8], 0.92); if (l.v % 4) put("car_a", 0.1, b + 0.8, 0, PAINT.car[(l.v >> 3) % 8], 0.92); put("tree_a", 1.45, b + 0.7, l.v, LEAF[l.v % 4], 0.55);
    } else if (l.d > 5.5 && l.w < 5) {                                         // the garden behind the house
      const r = rng(l.id * 17 + l.v), P = (u, v) => t.world(l, u, v), b = -l.d / 2, put = (n, u, v, a, c, sx, sy, near = true, sz) => { const [p, q] = P(u, v); this.stand(n, p, 0, q, l.a + a, c, sx, sy, near, sz); }; put("hedge", 0, b + 0.14, 0, null, l.w - 0.3, 1, true, 1); for (const m of [-1, 1]) put("hedge", m * (l.w / 2 - 0.1), b + 0.85, Math.PI / 2, null, 1.5, 0.9, true, 1);
      const w = r(); put("tree_a", -1.3 + w * 0.8, b + 0.85, w * 6, LEAF[l.v % 4], 0.62 + w * 0.2, undefined, false); if (l.v % 5 === 0) put("pool", 0.8, b + 0.95, 0, null, 0.95); else if (l.v % 5 < 3) put("shed", 1.35, b + 0.7, 0, PAINT.home[l.v % 7]); else put("tree_c", 1.2, b + 0.8, w * 9, LEAF[(l.v + 1) % 4], 0.6);
    } else if (l.kind === "tower" || l.kind === "sky" || l.kind === "office4" || l.kind === "office3") for (const [u, v] of [[-3.9, -4], [0, -4.05], [3.9, -4]]) { const [p, q] = t.world(l, u, v); this.stand("tree_a", p, 0, q, u, LEAF[(l.v + 2) % 4], 0.6, 0.75, true); }
  }
  station(st) {
    if (st.pax) return this.halls(st);
    const t = this.town, r = st.rect, f = r.d / 2, L = st.len / 2, P = (n, u, v, y = 0, a = 0, c = null) => { const [x, z] = t.world(r, u, v); this.stand(n, x, y, z, r.a + a, c); }, W = r.w / 2 - ST.fan;
    P("office", -W - 5.2, f - 2.2); const v = f - ST.yard - ST.store - ST.plat / 2; for (let k = 0; k < Math.floor(st.len / 4.4); k++) if (k % 2 === 0) P("canopy", -L + 2.4 + k * 4.4, v, 0, 0, LINE[1]); for (const u of [-W - 3, W + 3]) for (const q of [0]) P("lamp_post", u, f - 0.4 - q, 0, Math.PI); for (const m of [-1, 1]) P("signal", m * (L + ST.fan * 0.62), f - ST.first + 0.95);
  }

  /** A station for passengers: the hall at the road, trees and stalls on its square, roofs over the platforms. */
  halls(st) {
    const t = this.town, r = st.rect, f = r.d / 2, L = st.len / 2, W = r.w / 2, P = (n, u, v, y = 0, a = 0, c = null, k = 1, near = false) => { const [x, z] = t.world(r, u, v); this.stand(n, x, y, z, r.a + a, c, k, k, near); }; P("hall", 0, f - 3);
    for (const m of [-1, 1]) { for (let u = 8.6; u < W - 1.5; u += 2.9) P("tree_a", m * u, f - 1.6, 0, u, LEAF[Math.floor(u) % 4], 0.7); for (let u = 8; u < W - 3; u += 1.15) if (Math.floor(u * 7) % 4 && !t.noCars(r.x, r.z)) P(Math.floor(u * 3) % 3 ? "car_a" : "car_b", m * u, f - 4, 0.03, 0, PAINT.car[Math.floor(u * 5) % 8], 0.92, true); P("stall", m * 3.4, f - 0.6, 0.02, 0, PAINT.shop[m > 0 ? 0 : 2], 1, true); P("bench", m * 4.8, f - 0.6, 0.02, 0, null, 1, true); for (const u of [7.4, W - 4]) P("lamp_post", m * u, f - 0.4, 0, Math.PI, null, 1, true); P("signal", m * (L + ST.fan * 0.62), f - ST.first + 0.95); }
    for (const [v0, v1] of platforms(st)) for (let k = 0; k < Math.floor(st.len / 4.4); k++) { const u = -L + 2.4 + k * 4.4; if (Math.abs(u) > 1.2) P("canopy", u, f - (v0 + v1) / 2, 0, 0, LINE[2]); }
  }
  /** Who waits on the platforms, one by one. */
  crowd(st) {
    if (this.dist > 170 || !this.seen(st.rect.x, st.rect.z, 26)) return; const r = st.rect, f = r.d / 2, n = Math.min(90, st.q.reduce((a, g) => a + g.n, 0)), Q = platforms(st); for (let k = 0; k < n; k++) { const h = (k * 0.618) % 1, g = (k * 0.377) % 1, [v0, v1] = Q[k % Q.length], [x, z] = this.town.world(r, (h - 0.5) * (st.len - 1), f - v0 - 0.18 - g * (v1 - v0 - 0.36)); this.put("person", x, 0.32, z, r.a + g * 6, PAINT.person[k % 8], 0.95); }
  }

  // ---- What moves --------------------------------------------------------------------------------------------------------------------------
  crates(g, n, x, z, a, w = 4) { const c = Math.cos(a), s = Math.sin(a); for (let j = 0; j < Math.min(n, 16); j++) { const u = (j % w) * 0.48, v = -(Math.floor(j / w) % 2) * 0.48; this.put("crate", x + u * c + v * s, 0.05 + Math.floor(j / (w * 2)) * 0.43, z - u * s + v * c, a, GOOD[g], 1); } }
  /** The storage of a station: what you see is what's there. */
  store(st) {
    const t = this.town, r = st.rect, f = r.d / 2, v0 = f - ST.yard - ST.store / 2, a = r.a, most = t.most(st), P = (n, u, v, y, turn, c, sx, sy, sz) => { const [x, z] = t.world(r, u, v); this.put(n, x, y, z, a + turn, c, sx, sy, 0, sz); }; if (!this.seen(r.x, r.z, 30)) return;
    st.slots.forEach((s, k) => this.pile(s, this.slotAt(st, k), v0, P, k));
    // The crane goes to where something changes.
    const moved = st.slots.findIndex((s) => Math.round(s.n) !== s.show); if (moved >= 0) { st.slots[moved].show = Math.round(st.slots[moved].n); st.aim = this.slotAt(st, moved); st.busyT = 2; } st.crane = lerp(st.crane ?? 0, st.aim ?? 0, 0.03); st.busyT = Math.max(0, (st.busyT || 0) - 1 / 60); st.trol = lerp(st.trol ?? 0, st.busyT > 0 ? Math.sin(this.time * 1.6) * 1.9 : 0, 0.06); P("gantry", st.crane, v0, 0.05, 0, null, 1); P("trolley", st.crane, v0 + st.trol, 0.05, 0, null, 1); void most;
  }
  /** One piece of storage, with (u, v0) its middle: containers, logs, a heap, a tank or a silo, as full as it is. `P` puts something there. */
  pile(s, u, v0, P, k) {
    const kind = (s.g && STORE[s.g]) || "box", n = Math.round(s.n); s.show = s.show === undefined ? n : s.show; if (!s.g) return; const c = GOOD[s.g];
    if (kind === "box") for (let j = 0; j < n; j++) { const tint = j % 3 === 1 ? _c.copy(c).multiplyScalar(0.82) : c; P("box", u - 0.93 + (j % 2) * 1.86, v0 - 1.2 + (Math.floor(j / 2) % 4) * 0.8, 0.08 + Math.floor(j / 8) * 0.63, 0, tint, 1); }
    else if (kind === "logs") for (let j = 0; j < n; j++) { const y = Math.floor(j / 8); P("log", u, v0 - 1.4 + (j % 8) * 0.38 + (y % 2) * 0.19, 0.08 + y * 0.32, 0, c, 1.25, 1.05, 1.05); }
    else if (kind === "heap") { P("bunker", u, v0, 0.07, 0, null, 1); const q = Math.cbrt(Math.max(0.02, s.n / HEAP)); P("heap", u, v0 - 0.05, 0.08, k, c, q * 1.02, q * 1.05, q * 0.92); }
    else if (kind === "tank") { P("tank", u, v0, 0.07, 0, null, 1); P("level", u, v0 + 1.58, 0.2, 0, c, 1.6, Math.max(0.03, 1.25 * s.n / HEAP), 1); }
    else if (kind === "silo") { P("silo", u, v0, 0.07, 0, null, 1); for (const m of [-0.92, 0.92]) P("level", u + m, v0 + 0.83, 0.36, 0, c, 1, Math.max(0.03, 2.5 * s.n / HEAP), 1); }
  }
  /** Storage along the street: two bays, seen from close by. */
  bays(l) {
    if (!this.seen(l.x, l.z, 6)) return; const t = this.town, P = (n, u, v, y, turn, c, sx, sy, sz) => { const [x, z] = t.world(l, u, v); this.put(n, x, y, z, l.a + turn, c, sx, sy, 0, sz); }; l.slots.forEach((s, k) => this.pile(s, k ? 2 : -2, l.d / 2 - 3.45, P, k));
  }

  // ---- The container terminal -------------------------------------------------------------------------------------------------------------
  // Seen from the road (v runs to it, the water is at -v): the gate and the office, two rows of stacks each with its own crane,
  // and the quay with two cranes that reach over the ship.
  dock(l) {
    const t = this.town, w = l.w / 2, f = l.d / 2, S = (n, u, v, y, c, sx, sy, sz, a = 0, near = false) => { const [x, z] = t.world(l, u, v); this.stand(n, x, y, z, l.a + a, c, sx, sy, near, sz); }, flat = (u0, v0, u1, v1, y, c, near = true) => S("block", (u0 + u1) / 2, (v0 + v1) / 2, y - 0.03, c, u1 - u0, 0.03, v1 - v0, 0, near);
    S("block", 0, 0, -2.5, QUAY.wall, l.w, 2.55, l.d); flat(-w + 0.15, -f + 4.9, w - 0.15, f - 0.1, 0.075, QUAY.yard, false); flat(-w + 0.15, -f + 0.5, w - 0.15, -f + 4.9, 0.075, QUAY.apron, false); S("block", 0, -f + 0.12, 0.05, QUAY.edge, l.w, 0.12, 0.24);
    for (const v of [-f + 1, -f + 4.6]) flat(-w + 0.5, v - 0.07, w - 0.5, v + 0.07, 0.1, QUAY.rail); for (let u = -w + 1.5; u < w; u += 3) { S("fender", u, -f, 0, null, 1, 1, 1, 0, true); S("bollard", u + 1.5, -f + 0.42, 0.07, null, 1, 1, 1, 0, true); }
    const d = { l, lights: [], rows: [-f + 8.2, f - 9.2], cranes: [], rtg: [], slot: (k) => [(k % 5 - 2) * 4.45 - 1.2, d.rows[k < 5 ? 0 : 1]] }, was = l.dock; if (was) Object.assign(d, { cranes: was.cranes, rtg: was.rtg, tug: was.tug }); l.dock = d; this.docks.push(d);
    for (let k = 0; k < 10; k++) { const [u, v] = d.slot(k); for (const m of [-1, 1]) { flat(u + m * 2.08 - 0.04, v - 1.75, u + m * 2.08 + 0.04, v + 1.75, 0.09, QUAY.line); flat(u - 2.08, v + m * 1.75 - 0.04, u + 2.08, v + m * 1.75 + 0.04, 0.09, QUAY.line); } }
    const mid = (d.rows[0] + d.rows[1]) / 2; if (d.rows[1] - d.rows[0] > 5.5) for (let u = -w + 1.5; u < w - 1.5; u += 1.6) flat(u, mid - 0.05, u + 0.8, mid + 0.05, 0.09, QUAY.line); for (let u = 3.2; u < 13; u += 2.4) flat(u + 0.36, f - 6.3, u + 0.44, f - 5.2, 0.09, QUAY.line);
    if (l.built >= 1) { for (const [u, v] of [[-w + 0.8, -f + 5.6], [w - 0.8, -f + 5.6], [-w + 0.8, f - 6.6], [w - 0.8, f - 6.6]]) { S("port_light", u, v, 0.05, null, 1, 1, 1); for (const [p, q] of [[0, 0], [-Math.sign(u) * 3.5, 0], [-Math.sign(u) * 2, 3]]) { const [x, z] = t.world(l, u + p, v + q); d.lights.push([x, z, 0, 0.1]); } } }
    // Empty containers at the end of the rows, and two pairs of buoys that show the way.
    for (let k = 0; l.built >= 1 && k < 9; k++) { const j = k % 3, n = Math.floor(k / 3); if ((l.v + k) % 4 || n < 2) S("box", w - 2.7, d.rows[0] - 1 + j * 0.75, 0.08 + n * 0.63, EMPTY[(l.v + k * 3) % EMPTY.length]); }
    const b = t.ships.quay(l), R = t.river.curve; if (b) for (const m of [-1, 1]) { const s = b.s + m * 27, o = R.at(s); if (s > 0 && s < R.len) for (const side of [-1, 1]) { const x = o.x - o.tz * side * 7.6, z = o.z + o.tx * side * 7.6; if (t.wet(x, z) > 0.6) this.stand(side > 0 ? "buoy_green" : "buoy_red", x, -0.66, z, 0, null, 1, 1, true); } }
  }
  /** What moves there: the stacks, the cranes and the cars that drive themselves, the ship and its tug. */
  harbour(d, dt, k) {
    const t = this.town, l = d.l, f = l.d / 2, ship = t.ships.at(l), P = (n, u, v, y, turn = 0, c = null, sx = 1, sy = 1, sz = 1, tilt = 0) => { const [x, z] = t.world(l, u, v); this.put(n, x, y, z, l.a + turn, c, sx, sy, tilt, sz); }; if (ship) this.sail(ship, d, dt, k); if (l.built < 1 || !this.seen(l.x, l.z, 22)) return; const near = this.dist < 260;
    if (near) l.slots.forEach((s, i) => { const [u, v] = d.slot(i); this.pile(s, u, v, P, i); });
    // The cranes over the stacks go to where something changes.
    for (const r of [0, 1]) {
      const c = d.rtg[r] ||= { u: r * 4 - 2, to: r * 4 - 2, t: 0, v: 0, n: [] }; for (let i = r * 5; i < r * 5 + 5; i++) { const n = Math.round(l.slots[i].n); if (c.n[i] !== undefined && c.n[i] !== n && c.t <= 0.4) { c.to = d.slot(i)[0]; c.t = 2.2; } c.n[i] = n; } c.t = Math.max(0, c.t - dt); c.u += clamp(c.to - c.u, -dt * 2.6, dt * 2.6); c.v = lerp(c.v, c.t > 0 ? Math.sin(this.time * 1.6 + r) * 1.4 : 0, Math.min(1, dt * 4)); P("rtg", c.u, d.rows[r], 0.07); P("trolley", c.u, d.rows[r] + c.v, 0.02);
    }
    // On the quay: a crane lifts one container at a time, takes it over the side and puts it where it belongs in the hold.
    const there = ship && ship.moor > 0.98 && (ship.phase === "load" || ship.phase === "unload"), color = PAINT.port[Math.floor(l.v / 7) % PAINT.port.length], bow = ship ? (Math.cos(ship.a - l.a - Math.PI / 2) > 0 ? 1 : -1) : 1;
    for (const i of [0, 1]) {
      const c = d.cranes[i] ||= { u: i * 9 - 4.5, up: 1, tv: 0, y: 3.6 }; let bay = null, ph = null; if (there && ship.go) { const n = ship.n + Math.min(0.999, ship.work), m = Math.floor((n - i) / 2), j = ship.go > 0 ? ship.cargo.length + ((ship.n + i) % 2) : ship.cargo.length - 1 - ((ship.n + i) % 2); void m; ph = ((n + i) / 2) % 1; bay = stowage(Math.max(0, j)); if (bay[3] !== i) bay = null; }
      const put = (q) => [bow * (SHIP.len / 2 - 4.2 - q[0] * 1.9) , -f - 0.3 - SHIP.wide / 2 + (q[1] - 1.5) * 0.72 * bow, 0.33 + q[2] * 0.62]; const home = there && bay ? put(bay)[0] : there ? c.u : i * 9 - 4.5; c.u += clamp(clamp(home, -12.6, 12.6) - c.u, -dt * 2.4, dt * 2.4); c.up += clamp((there || (ship && ship.phase === "moor" && ship.moor > 0.7) ? 0 : 1) - c.up, -dt * 0.35, dt * 0.35);
      const e = c.up * c.up * (3 - 2 * c.up), H = [c.u, -f + 0.55, 5.57]; P("port_crane", c.u, -f + 2.8, 0.07, 0, color); P("port_boom", H[0], H[1] + 0.2, H[2], 0, color, 1, 1, 1, e * 1.32); if (e < 0.02) P("port_stay", H[0], H[1] + 0.2, H[2]);
      // One round: down to the car on the quay, up, over, down into the hold, and back (the other way round when it unloads).
      let tv = -f + 2.8, y = 3.7, box = null; const at = bay && put(bay), g = bay && (ship.go > 0 ? this.next(l, t, ship) : ship.cargo[ship.cargo.length - 1]); if (at && Math.abs(home - c.u) < 0.25 && c.up < 0.05) { const p = ship.go > 0 ? ph : 1 - ph, q = soft, over = p < 0.2 ? 0 : p < 0.52 ? q((p - 0.2) / 0.32) : p < 0.72 ? 1 : 1 - q((p - 0.72) / 0.28), low = at[2] + 0.62, ground = 0.98; tv = lerp(-f + 2.8, at[1], over); y = p < 0.06 ? ground : p < 0.24 ? lerp(ground, 3.7, q((p - 0.06) / 0.18)) : p < 0.48 ? 3.7 : p < 0.62 ? lerp(3.7, low, q((p - 0.48) / 0.14)) : p < 0.74 ? lerp(low, 3.7, q((p - 0.62) / 0.12)) : p < 0.86 ? 3.7 : lerp(3.7, ground, q((p - 0.86) / 0.14)); if (p < 0.62) box = g; }
      c.tv = c.tv ? c.tv + clamp(tv - c.tv, -dt * 14, dt * 14) : tv; c.y += clamp(y - c.y, -dt * 16, dt * 16); P("port_trolley", c.u, c.tv, 5.5); if (near) { P("port_spread", c.u, c.tv, c.y, 0, null, 0.5); for (const m of [-0.4, 0.4]) P("block", c.u + m, c.tv, c.y + 0.2, 0, ROPE, 0.03, 5.2 - c.y, 0.03); if (box) P("box", c.u, c.tv, c.y - 0.62, 0, GOOD[box]); }
      // The car that brings the next one, from the stacks to under the crane.
      const p = ph === null ? 0 : ship.go > 0 ? ph : 1 - ph, way = ph === null ? 1 : p < 0.1 ? 0 : p < 0.5 ? soft((p - 0.1) / 0.4) : 1 - soft((p - 0.5) / 0.5); if (near) { const u = c.u + way * (i ? 5 : -5) * 0.5, v = lerp(-f + 2.8, d.rows[0] - 2.45, way); P("agv", u, v, 0.07, Math.PI / 2); if (g && (p < 0.04 || p > 0.5)) P("box", u, v, 0.37, 0, GOOD[g]); }
    }
  }
  /** What goes aboard next. */
  next(l, t) { let g = null; const n = {}; for (const s of l.slots) if (s.g && s.n >= 1 && t.bySeaToo(s.g)) { n[s.g] = (n[s.g] || 0) + s.n; if (!g || n[s.g] > n[g]) g = s.g; } return g; }
  /** A ship with what's in its hold, the white water behind it, and the tug that helps it at the quay. */
  sail(q, d, dt, k) {
    if (q.phase === "away") { d.tug = null; return; } const jump = q.x0 === undefined || Math.hypot(q.x - q.x0, q.z - q.z0) > 3, x = jump ? q.x : lerp(q.x0, q.x, k), z = jump ? q.z : lerp(q.z0, q.z, k), a = jump ? q.a : q.a0 + wrap(q.a - q.a0) * k, s = Math.sin(a), c = Math.cos(a), Y = -0.62 + Math.sin(this.time * 0.9 + q.tint) * 0.025, at = (u, v) => [x + u * c + v * s, z - u * s + v * c];
    if (this.seen(x, z, 12)) {
      this.put("ship", x, Y, z, a, PAINT.hull[q.tint % PAINT.hull.length]); if (this.dist < 330) q.cargo.forEach((g, j) => { const [bay, row, tier] = stowage(j), [p, r] = at((row - 1.5) * 0.72, SHIP.len / 2 - 4.2 - bay * 1.9); this.put("box", p, Y + 0.95 + tier * 0.62, r, a + Math.PI / 2, (j * 7) % 5 === 1 ? _c.copy(GOOD[g]).multiplyScalar(0.85) : GOOD[g]); });
      const v = q.phase === "in" || q.phase === "out" ? clamp(q.v / SHIP.fast, 0, 1) : 0; if (v > 0.12) for (const m of [-1, 1]) for (let i = 0; i < 5; i++) { const [p, r] = at(m * (1.9 + i * 0.5 * (0.5 + v)), -SHIP.len / 2 + 6 - i * 3.1 * (0.5 + v)); this.put("block", p, -0.645, r, a - m * 0.16, FOAM, 0.42 - i * 0.07, 0.03, 0, 3.5 * (0.5 + v)); }
    }
    // The tug keeps close: at the side that's towards the river, pushing while the ship comes alongside or turns round.
    const b = this.town.ships.quay(d.l), side = Math.sign(b.lat) * q.dir, push = q.phase === "moor" || q.phase === "turn" || q.phase === "back" || q.phase === "cast", near = Math.abs(q.s - b.s) < 58, [hx, hz] = this.town.world(d.l, -d.l.w / 2 - 3.2, -d.l.d / 2 - 1.6), [px, pz] = at(side * (push ? 4.4 : 5), push ? -5.4 : -9), to = near && q.phase !== "load" && q.phase !== "unload" ? [px, pz, push ? a - side * Math.PI / 2 : a] : [hx, hz, d.l.a + Math.PI / 2], g = d.tug ||= { x: to[0], z: to[1], a: to[2] };
    const dx = to[0] - g.x, dz = to[1] - g.z, r = Math.hypot(dx, dz), go = Math.min(r, dt * Math.min(5, 0.6 + r * 0.8)); if (r > 0.01) { g.x += dx / r * go; g.z += dz / r * go; } g.a += wrap((r > 1.6 ? Math.atan2(dx, dz) : to[2]) - g.a) * Math.min(1, dt * 1.6); if (this.seen(g.x, g.z, 4)) this.put("tug", g.x, -0.62 + Math.sin(this.time * 1.7) * 0.03, g.z, g.a, PAINT.port[1]);
  }
  slotAt(st, k) { const n = this.town.most(st); return -st.len / 2 + ST.slot * (k + 0.5) + (st.len - n * ST.slot) / 2; }
  /** Between two steps of the rules: `k` is how far, from the one before (0) to the last (1), so that nothing stutters. */
  moving(dt, k = 1) {
    const t = this.town; for (const n in this.inst) this.inst[n].count = 0; const near = this.dist < 230;
    for (const v of t.traffic.list) {
      if (!this.seen(v.x, v.z) || !this.onLevel(v.h)) continue; if (v.state === "gone" || v.state === "enter") continue; const jump = v.x0 === undefined || Math.abs(v.x - v.x0) + Math.abs(v.z - v.z0) > 2.5, x0 = jump ? v.x : v.x0, z0 = jump ? v.z : v.z0, h0 = jump ? v.h : v.h0, go = Math.hypot(v.x - x0, v.z - z0), X = lerp(x0, v.x, k), Z = lerp(z0, v.z, k), H = lerp(h0, v.h, k) + 0.05, a = jump ? v.a : v.a0 + wrap(v.a - v.a0) * k; v.tilt = lerp(v.tilt || 0, go > 0.01 ? -Math.atan2(v.h - h0, go) : v.tilt || 0, 0.2); v.sa = v.sa === undefined ? a : v.sa + wrap(a - v.sa) * Math.min(1, dt * 16 + 0.02); v.vx = X; v.vz = Z; v.vh = H;
      if (v.kind === "car") { const w = v.state === "in" ? clamp((1 - v.k) * 4, 0.02, 1) : v.state === "out" ? clamp(v.k * 4, 0.02, 1) : 1; this.put(v.tint % 3 ? "car_a" : "car_b", X, H, Z, v.sa, PAINT.car[v.tint || 0], 0.95 * w, 0.95 * w, v.tilt); }
      else { this.put("truck", X, H, Z, v.sa, v.n ? GOOD[v.g] : PAINT.car[1], 0.98, 0.98, v.tilt); if (v.n) this.put("truck_load", X, H, Z, v.sa, GOOD[v.g], 0.98, 0.98, v.tilt); }
    }
    const dark = this.night.value > 0.15 && !this.under, lit = dark && this.dist < 230; this.glow.visible = lit; this.beams.visible = lit; this.glowM.opacity = clamp(this.night.value * 1.1 - 0.1, 0, 0.62); if (lit) { let n = 0; for (const v of t.traffic.list) { if (n >= 400 || v.state === "gone" || v.state === "in" || v.state === "enter" || !this.seen(v.x, v.z)) continue; this.beams.setMatrixAt(n++, compose((v.vx ?? v.x) + Math.sin(v.sa || 0) * 1.25, (v.vh ?? v.h) + 0.08, (v.vz ?? v.z) + Math.cos(v.sa || 0) * 1.25, v.sa || 0, 1.5, 1, 2.7)); } this.beams.count = n; this.beams.instanceMatrix.needsUpdate = true; }
    if (this.dist < 130 && !this.under) for (const [x, z, a, y, n, id] of this.street.lights) { const L = n.light; if (!L || !this.seen(x, z)) continue; const go = L.of.get(id) === L.now && L.gap <= 0; this.put("bulb", x, y + (go ? 1.16 : 1.38), z, a, go ? GO : STOP); }
    for (const r of t.trains.list) this.train(r, k); for (const l of t.lines) for (const m of l.trains) this.metro(l, m, k); if (this.under) { this.flush(this.inst); return; }
    for (const [x, z, a, c] of this.track.gates) { if (!this.seen(x, z)) continue; c.open = lerp(c.open ?? 1, c.shut ? 0 : 1, Math.min(1, dt * 2)); this.put("crossing", x, 0.05, z, a, null, 1); }
    if (near) { for (const st of t.stations.values()) if (st.pax) this.crowd(st); else if (!st.world) this.store(st); for (const l of t.lots.values()) { if (l.kind === "depot" && l.built >= 1) this.bays(l); const g = t.makes(l); if (!g || l.out < 1 || l.built < 1 || !this.seen(l.x, l.z, 6)) continue; const [x, z] = t.world(l, -l.w / 2 + 0.8, l.d / 2 - 0.5); this.crates(g, Math.floor(l.out), x, z, l.a); } }
    for (const l of this.busy) if (this.seen(l.x, l.z, 8)) { if (!t.free && LEVELS[l.kind] && !l.go) { const f = LEVELS[l.kind][0]; this.put("plot", l.x, 0.02, l.z, l.a, PLOT[f], l.w - 0.25, 1, 0, l.d - 0.25); this.put("plot", l.x, 0.05, l.z, l.a, LAWN, l.w - 0.75, 1, 0, l.d - 0.75); this.put("post", ...this.corner(l), l.a, PLOT[f]); continue; } const b = l.built, [x, z] = l.at, h = this.models[l.model].boundingBox.max.y; this.put(l.model, x, 0, z, l.a, this.color(l), 1, clamp(b * 1.15, 0.03, 1)); if (h > 1.2 && b < 0.93) { const w = l.w > 6, [sx, sz] = l.kind === "port" ? t.world(l, -10.6, l.d / 2 - 2.9) : [x, z]; this.put("scaffold", sx, 0, sz, l.a, null, w ? 2.1 : 1.05, clamp(h * 0.38, 0.6, 4) * clamp(b * 1.6 + 0.25, 0, 1)); if (w) this.put("crane", x + 3, 0, z - 3, this.time * 0.3 + l.id, null, 1, clamp(h / 6 + 0.5, 1.1, 5)); } }
    for (const l of this.wells) { if (!this.seen(l.x, l.z, 6)) continue; l.nod = (l.nod || 0) + (l.run ? dt * 1.7 : 0); const [x, z] = t.world({ x: l.at[0], z: l.at[1], a: l.a }, -0.2, -1.1); this.put("well_arm", x, 2.5, z, l.a, PAINT.well[0]); const m = this.inst.well_arm; _m.makeRotationY(l.a).multiply(new THREE.Matrix4().makeRotationZ(Math.sin(l.nod) * 0.24)); _m.setPosition(x, 2.5, z); m.setMatrixAt(m.count - 1, _m); }
    for (const l of this.planes) this.plane(l); for (const d of this.docks) this.harbour(d, dt, k); this.walkers(dt); this.commuters(k); this.flush(this.inst);
  }
  corner(l) { const [x, z] = this.town.world(l, 0, l.d / 2 - 0.8); return [x, 0, z]; }
  train(r, k = 1) {
    const T = this.town.trains, head = lerp(r.head0 ?? r.head, r.head, k), end = T.end(r), place = (name, d, color, load, back) => { if (d > end + 0.1) return; T.pos(r, d + 0.9, _o); T.pos(r, d - 0.9, _o2); const x = (_o.x + _o2.x) / 2, z = (_o.z + _o2.z) / 2; if (!this.seen(x, z) || !this.onLevel(_o.h)) return; const w = Math.hypot(_o.x - _o2.x, _o.z - _o2.z), a = Math.atan2(_o.x - _o2.x, _o.z - _o2.z) + (back ? Math.PI : 0), y = (_o.h + _o2.h) / 2 + 0.13, tilt = (back ? 1 : -1) * Math.atan2(_o.h - _o2.h, w); this.put(name, x, y, z, a, color, 0.88, 0.88, tilt); if (load) this.put("wagon_load", x, y + 0.02, z, a, load[0], 0.86, 0.86 * (0.35 + 0.65 * load[1]), tilt); };
    if (r.pax) { place("cab", head - LOCO / 2); for (let i = 0; i < WAGONS; i++) place("coach", head - LOCO - WAGON * (i + 0.5)); place("cab", head - TRAIN + LOCO / 2, null, null, true); return; }
    const red = PAINT.steelworks[0]; place("loco", head - LOCO / 2, red); for (let k = 0; k < WAGONS; k++) { const c = r.cargo[r.flip ? WAGONS - 1 - k : k]; place("wagon", head - LOCO - WAGON * (k + 0.5), null, c && c.n > 0 ? [GOOD[c.g], c.n / LOAD] : null); } place("loco", head - TRAIN + LOCO / 2, red, null, true);
  }
  /** Each car stands on two points of the track, so it turns and tilts with every bend and slope. */
  metro(l, m, k = 1) {
    const T = this.town, d = lerp(m.d0 ?? m.d, m.d, k), at = (u, o) => { T.along(l, u, o); const q = T.offset(l, u, m.dir); o.x -= o.tz * q; o.z += o.tx * q; return o; };
    for (const i of [-1, 0, 1]) { at(d + i * 1.5 + 0.45, _o); at(d + i * 1.5 - 0.45, _o2); const x = (_o.x + _o2.x) / 2, z = (_o.z + _o2.z) / 2; if (!this.seen(x, z) || !this.onLevel(_o.h)) continue; const w = Math.hypot(_o.x - _o2.x, _o.z - _o2.z), a = w > 0.02 ? Math.atan2(_o.x - _o2.x, _o.z - _o2.z) : Math.atan2(_o.tx, _o.tz), back = i < 0; this.put(i ? "mcar_end" : "mcar", x, (_o.h + _o2.h) / 2 + 0.07, z, a + (back ? Math.PI : 0), LINE[l.color % 8], l.tram ? 0.84 : 1, 1, (back ? 1 : -1) * Math.atan2(_o.h - _o2.h, w || 1), 1); }
  }
  /** Those who walk between a station and where they work or live. */
  commuters(k) {
    if (this.dist > 190) return; for (const w of this.town.walkers) {
      const { P, L } = w.path, s = lerp(w.s0 ?? w.s, w.s, k); let i = Math.min(w.i || 0, L.length - 2); while (i < L.length - 2 && L[i + 1] < s) i++; w.i = i; const a = P[i], b = P[i + 1], u = clamp((s - L[i]) / Math.max(0.01, L[i + 1] - L[i]), 0, 1), x = lerp(a[0], b[0], u), z = lerp(a[1], b[1], u); if (!this.seen(x, z)) continue;
      const g = Math.atan2(b[0] - a[0], b[1] - a[1]), y = lerp(a[2], b[2], u) + 0.1; for (let j = 0; j < w.n; j++) { const e = (j - (w.n - 1) / 2) * 0.24, q = j % 2 ? 0.16 : 0; this.put("person", x + Math.cos(g) * e - Math.sin(g) * q, y + Math.abs(Math.sin(this.time * 7 + w.c + j)) * 0.025, z - Math.sin(g) * e - Math.cos(g) * q, g, PAINT.person[(w.c + j * 3) % 8], 0.95); }
    }
  }
  /** People on the pavements, near where you look. */
  walkers(dt) {
    const t = this.town, W = this.walk, most = this.dist > 150 || !dt ? 0 : this.night.value > 0.5 ? 60 : 170, R = 24 + this.dist * 0.4; if (this.walkVer !== t.roads.ver) { this.walkVer = t.roads.ver; this.walk = []; this.paths = [...t.roads.edges.values()].filter((e) => e.k.front && t.roads.h(e, 0) > -0.1 && t.roads.h(e, e.curve.len) > -0.1); return; }
    for (let k = 0; k < 9 && W.length < most && this.paths.length; k++) { const e = this.paths[Math.floor(Math.random() * this.paths.length)], s = e.ta + Math.random() * (e.curve.len - e.ta - e.tb); e.curve.at(s, _o); if (Math.hypot(_o.x - this.target.x, _o.z - this.target.z) > R || (this.ground0 && !this.ground0(_o.x, _o.z))) continue; W.push({ e, s, dir: Math.random() < 0.5 ? 1 : -1, m: Math.random() < 0.5 ? 1 : -1, v: 0.55 + Math.random() * 0.4, c: Math.floor(Math.random() * 8), left: 10 + Math.random() * 30, k: 0, o: Math.random() * 0.24 }); }
    for (const p of W) { p.left -= dt; p.s += p.dir * p.v * dt; const c = p.e.curve; if (p.s < p.e.ta + 0.2 || p.s > c.len - p.e.tb - 0.2) p.left = Math.min(p.left, 0); p.k = clamp(p.k + (p.left > 0.4 ? dt * 3 : -dt * 3), 0, 1); if (p.left <= -0.4) continue; c.at(p.s, _o); const l = p.m * (p.e.k.half - 0.12 - p.o); const x = _o.x - _o.tz * l, z = _o.z + _o.tx * l; if (this.seen(x, z)) this.put("person", x, t.roads.h(p.e, p.s) + 0.1 + Math.abs(Math.sin(this.time * 7 + p.c)) * 0.025, z, Math.atan2(_o.tx * p.dir, _o.tz * p.dir), PAINT.person[p.c], Math.max(0.05, p.k) * 0.95); }
    this.walk = W.filter((p) => p.left > -0.4);
  }
  /** One visit of a plane: down onto the runway, to the gate, back, and up again. */
  plane(l) {
    const k = l.fly || 0, [x, z] = l.at, cs = Math.cos(l.a), sn = Math.sin(l.a), K = [[0, -60, 26, -5.9], [0.16, -9, 0.1, -5.9], [0.25, 5.9, 0.1, -5.9], [0.3, 5.9, 0.1, -3.5], [0.36, 5.9, 0.1, -0.5], [0.44, 1.2, 0.1, -0.5], [0.62, 1.2, 0.1, -0.5], [0.7, -5.3, 0.1, -0.5], [0.75, -5.3, 0.1, -5.9], [0.8, -5, 0.1, -5.9], [0.88, 4, 0.1, -5.9], [1, 70, 30, -5.9]]; let i = 1; while (i < K.length - 1 && K[i][0] < k) i++;
    const A = K[i - 1], B = K[i], u = clamp((k - A[0]) / (B[0] - A[0]), 0, 1), e = i === K.length - 1 || i === 10 ? u * u : u, px = lerp(A[1], B[1], e), py = i === 1 ? lerp(A[2], B[2], 1 - (1 - u) ** 1.6) : lerp(A[2], B[2], i === K.length - 1 ? u ** 1.5 : u), pz = lerp(A[3], B[3], e); let h = l.pa ?? Math.PI / 2; const dx = B[1] - A[1], dz = B[3] - A[3]; if (Math.abs(dx) + Math.abs(dz) > 0.1) h += wrap(Math.atan2(dx, dz) - h) * 0.12; l.pa = h;
    this.put("plane", x + px * cs + pz * sn, py, z - px * sn + pz * cs, h + l.a, PAINT.airport[0], 1.1, 1.1, i === 1 ? 0.05 : i === K.length - 1 ? -0.3 : 0);
  }
  smoke(dt) {
    if (!this.puff) { this.puff = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.5, 1), new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.5, depthWrite: false }), 140); this.puff.frustumCulled = false; this.puff.setColorAt(0, WHITE); this.puff.count = 0; this.scene.add(this.puff); }
    if (this.dist < 260) for (const l of this.smokers) { if (!l.run || !this.seen(l.x, l.z, 9)) continue; for (const [x, y, z, k, w] of SMOKE[l.model]) if (Math.random() < dt * 2 * k && this.puffs.length < 140) { const [p, q] = this.town.world({ x: l.at[0], z: l.at[1], a: l.a }, x, z); this.puffs.push({ x: p, y, z: q, t: 0, w, r: Math.random() }); } }
    let n = 0; for (const p of this.puffs) { p.t += dt; p.y += dt * (1.5 - p.t * 0.2); p.x += dt * (0.7 + p.r * 0.4); const s = (0.5 + p.t * 0.55) * clamp((4 - p.t) * 1.2, 0, 1) * (0.7 + p.r * 0.5); _m.makeScale(s, s, s); _m.setPosition(p.x, p.y, p.z); this.puff.setMatrixAt(n, _m); this.puff.setColorAt(n++, _c.setScalar(p.w)); } this.puffs = this.puffs.filter((p) => p.t < 4); this.puff.count = n; this.puff.instanceMatrix.needsUpdate = true; this.puff.instanceColor.needsUpdate = true;
  }

  // ---- Marks: the plan under your finger, what you tapped, how busy the roads are ----------------------------------------------------------------
  marks() {
    const tex = picture(128, 128, (c) => { c.fillStyle = "rgba(255,255,255,.4)"; c.fillRect(0, 0, 128, 128); c.strokeStyle = "#fff"; c.lineWidth = 7; c.strokeRect(4, 4, 120, 120); }), geo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), M = (map) => new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false });
    this.ghosts = Array.from({ length: 3 }, () => { const m = new THREE.Mesh(geo, M(tex)); m.visible = false; m.renderOrder = 20; this.scene.add(m); return m; }); this.flaw = new THREE.Mesh(geo, M(picture(128, 128, (c) => { c.strokeStyle = "#fff"; c.lineWidth = 16; c.beginPath(); c.arc(64, 64, 52, 0, 7); c.moveTo(42, 42); c.lineTo(86, 86); c.moveTo(86, 42); c.lineTo(42, 86); c.stroke(); }))); this.flaw.material.color.set("#ff2a1c"); this.flaw.material.depthTest = false; this.flaw.visible = false; this.flaw.renderOrder = 22; this.scene.add(this.flaw); this.pick = new THREE.Mesh(geo, M(picture(128, 128, (c) => { c.strokeStyle = "#fff"; c.lineWidth = 8; c.strokeRect(5, 5, 118, 118); }))); this.pick.visible = false; this.pick.renderOrder = 21; this.scene.add(this.pick);
    this.arrow = new THREE.Mesh(new THREE.ConeGeometry(1.5, 3.4, 4), new THREE.MeshLambertMaterial({ color: "#ffd23a", emissive: "#8a6200" })); this.arrow.rotation.x = Math.PI; this.arrow.visible = false; this.scene.add(this.arrow);
    this.planM = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.72, depthWrite: false, fog: false, side: THREE.DoubleSide }); this.heatM = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.7, depthWrite: false });
  }
  plan(p, half, one = false) { if (this.planned) { this.scene.remove(this.planned); this.planned.geometry.dispose(); this.planned = null; } this.flaw.visible = !!p && !p.ok && p.flaw !== null && p.flaw !== undefined; if (this.flaw.visible) { const o = p.curve.at(p.flaw), k = clamp(this.dist * 0.03, 2.4, 9); this.flaw.position.set(o.x, p.a.h + (p.b.h - p.a.h) * p.flaw / p.curve.len + 0.4, o.z); this.flaw.scale.set(k, 1, k); } if (!p) return; this.planM.depthTest = !(this.under || p.a.h < -0.5 || p.b.h < -0.5); const m = this.planned = new THREE.Mesh(planGeometry(p.curve, half, p.a.h, p.b.h, p.ok, one), this.planM); m.renderOrder = 20; m.frustumCulled = false; this.scene.add(m); }
  /** Marks a stretch of road or track that's being changed. */
  stretch(net, list) { if (this.long) { this.scene.remove(this.long); this.long.geometry.dispose(); this.long = null; } if (!list || !list.length) return; this.longM ||= new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.5, depthWrite: false, fog: false, side: THREE.DoubleSide }); this.longM.depthTest = !(this.under || list.some(([e]) => net.h(e, e.curve.len / 2) < -0.3)); const m = this.long = new THREE.Mesh(stretchGeometry(net, list), this.longM); m.renderOrder = 19; m.frustumCulled = false; this.scene.add(m); }
  /** Points at what's in the way, for a moment. */
  point(p) { clearTimeout(this.pointT); this.flaw.visible = !!p; if (!p) return; const k = clamp(this.dist * 0.035, 2.6, 10); this.flaw.position.set(p.x, (p.h || 0) + 0.4, p.z); this.flaw.scale.set(k, 1, k); this.pointT = setTimeout(() => { this.flaw.visible = false; }, 3200); }
  /** Shows rectangles: green where it fits, red where it doesn't. */
  ghost(list) { this.ghosts.forEach((m, k) => { const r = list && list[k]; m.visible = !!r; if (r) { m.position.set(r.x, (r.h < 0 ? r.h : 0) + 0.3, r.z); m.material.depthTest = !(r.h < 0); m.rotation.y = r.a; m.scale.set(r.w, 1, r.d); m.material.color.set(r.ok ? "#7ff08a" : "#ff4a3d"); } }); }
  select(r) { this.pick.visible = !!r; if (r) { this.pick.position.set(r.x, (this.under && r.h < 0 ? r.h : 0) + 0.25, r.z); this.pick.rotation.y = r.a || 0; this.pick.scale.set(r.w + 0.4, 1, r.d + 0.4); } }

  // ---- The camera -----------------------------------------------------------------------------------------------------------------------------------
  place() { const d = this.dist, pitch = lerp(0.62, 1.0, clamp((d - 26) / 180, 0, 1)), f = Math.cos(pitch) * d; this.target.x = clamp(this.target.x, -SIZE.x, SIZE.x); this.target.z = clamp(this.target.z, -SIZE.z, SIZE.z); this.cam.position.set(this.target.x + Math.sin(this.az) * f, this.target.y + Math.sin(pitch) * d, this.target.z + Math.cos(this.az) * f); this.cam.lookAt(this.target); this.cam.updateMatrixWorld(); _f.setFromProjectionMatrix(_m.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse)); }
  get farthest() { return this.w < this.h ? 760 : 560; }
  /** The place under a point of the screen, at a height: by default that of the level you look at. */
  ground2(px, py, y = this.target.y) { const v = _p.set(px / this.w * 2 - 1, 1 - py / this.h * 2, 0.5).unproject(this.cam).sub(this.cam.position); if (v.y > -0.01) return null; const k = (y - this.cam.position.y) / v.y; return [this.cam.position.x + v.x * k, this.cam.position.z + v.z * k]; }
  /** What you see at a point of the screen: what stands up covers the ground behind it. */
  over(px, py) { const pad = Math.min(1.6, this.dist * 0.007); if (this.under) { const g = this.ground2(px, py, this.level * HIGH); return g && this.town.at(g[0], g[1], this.level, pad); } for (let h = 30; h > 0; h -= 1) { if (h === 5 || h === 2) { const l = h === 5 ? 2 : 1, g = this.ground2(px, py, l * HIGH), o = g && this.town.at(g[0], g[1], l, pad); if (o) return o; } const g = this.ground2(px, py, h); if (!g) return null; for (const l of this.town.around(g[0], g[1], 9)) if ( this.town.away({ ...l, w: l.w * 0.85, d: l.d * 0.85 }, g[0], g[1]) === 0 && this.models[l.model].boundingBox.max.y * 0.85 > h && LOTS[l.kind].w < 10) return { lot: l }; } const g = this.ground2(px, py); return g && this.town.at(g[0], g[1], 0, pad, HIGH / 2); }
  project(x, y, z) { _p.set(x, y, z).project(this.cam); return _p.z > 1 ? null : [(_p.x + 1) / 2 * this.w, (1 - _p.y) / 2 * this.h]; }
  pan(ax, ay, bx, by) { const a = this.ground2(ax, ay), A = a && [...a], b = this.ground2(bx, by); if (!A || !b) return; const l = Math.hypot(A[0] - b[0], A[1] - b[1]), top = Math.max(40, this.dist * 0.5), k = l > top ? top / l : 1; this.target.x += (A[0] - b[0]) * k; this.target.z += (A[1] - b[1]) * k; this.goal = null; this.place(); }
  zoom(k, turn, px, py) { const g = this.ground2(px, py), a = g && [...g]; this.dist = clamp(this.dist * k, 20, this.farthest); this.az += turn; this.goal = null; this.place(); const b = this.ground2(px, py); if (a && b) { this.target.x += clamp(a[0] - b[0], -30, 30); this.target.z += clamp(a[1] - b[1], -30, 30); this.place(); } }

  light(dt) {
    this.clock = (this.clock + dt / DAY) % 1; const h = Math.cos(this.clock * Math.PI * 2), day = clamp(h * 1.6 + 0.75, 0, 1), low = clamp(1 - Math.abs(h + 0.25) * 2.6, 0, 1), a = -0.7 + (this.clock < 0.5 ? this.clock : this.clock - 1) * 2.6; this.night.value = clamp(1.15 - day * 1.6, 0, 1);
    this.sun.intensity = 0.55 + 2.1 * day; this.sun.color.set("#8fa8e8").lerp(_c.set("#fff1d6"), day).lerp(_c.set("#ffb070"), low * 0.6); this.sky.intensity = 1 + 0.75 * day; this.sky.color.set("#6f86c8").lerp(_c.set("#e2f0fa"), day); this.sky.groundColor.set("#3a4a5a").lerp(_c.set("#9aa67c"), day);
    const f = this.scene.fog; f.color.set("#24365e").lerp(_c.set("#c6e3ee"), day).lerp(_c.set("#ffc79a"), low * 0.35); this.scene.background.copy(f.color); f.near = this.dist * 1.1 + 120; f.far = this.dist * 1.35 + 400; this.shine.value.set("#cfeaf8").lerp(_c.set("#ffc48a"), low * 0.7).multiplyScalar(0.08 + 0.62 * day);
    const R = clamp(this.dist * 0.75, 26, 130), s = this.sun; s.position.set(this.target.x + Math.sin(a) * 90, 110, this.target.z - 55); s.target.position.copy(this.target); const cam = s.shadow.camera; if (Math.abs(cam.right - R) > 3) { cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.near = 10; cam.far = 330; cam.updateProjectionMatrix(); } const st = 2 * R / 2048 * 8; for (const v of [s.position, s.target.position]) { v.x = Math.round(v.x / st) * st; v.z = Math.round(v.z / st) * st; } s.castShadow = this.dist < 210;
    if (this.under) { this.sun.intensity = 1.7; this.sun.color.set("#ffffff"); this.sky.intensity = 1.9; this.sky.color.set("#ffffff"); this.sky.groundColor.set("#9aa6b0"); this.night.value = 0; f.color.set("#0b1014"); this.scene.background.copy(f.color); f.near = 5000; f.far = 9000; s.castShadow = false; }
    const u = this.wu; u.uTime.value = this.time; u.uLight.value = 0.35 + 0.65 * day; u.uSky.value.copy(f.color); u.fogNear.value = f.near; u.fogFar.value = f.far;
  }
  draw(dt, speed = 1, k = 1) {
    const t = this.town; if (!t || !this.models) return; this.time += dt; if (this.goal) { const g = this.goal, k = Math.min(1, dt * 5); this.target.x += (g.x - this.target.x) * k; this.target.z += (g.z - this.target.z) * k; this.dist += ((g.dist || this.dist) - this.dist) * k; if (g.az !== undefined) this.az += wrap(g.az - this.az) * k; if (Math.hypot(g.x - this.target.x, g.z - this.target.z) < 0.3 && Math.abs((g.dist || this.dist) - this.dist) < 1) this.goal = null; }
    const deep = Math.min(0, this.level) * HIGH, dy = deep - this.target.y; this.target.y = Math.abs(dy) < 0.02 ? deep : this.target.y + dy * Math.min(1, dt * 9); this.light(dt * Math.min(speed, 2)); this.place(); if (this.ver !== t.ver && (this.ver < 0 || this.time - this.madeAt > 0.25)) { this.ver = t.ver; this.madeAt = this.time; this.town3(); } this.levels(); if (!this.under) this.show(); this.moving(dt * speed, k); this.smoke(dt * Math.min(speed, 2)); this.heat(dt); if (this.arrow.visible) { const k = clamp(this.dist / 150, 0.6, 2); this.arrow.position.y = (4.6 + Math.sin(this.time * 4) * 0.7) * k; this.arrow.rotation.y = this.time * 1.5; this.arrow.scale.setScalar(k); }
    this.r.shadowMap.autoUpdate = false; this.odd = !this.odd; if (this.odd) this.r.shadowMap.needsUpdate = true; this.r.render(this.scene, this.cam);
  }
  /** Squares on the ground in a colour: how happy people are and where the smoke hangs, or what's in the ground. */
  spots() {
    const t = this.town, P = [], C = [], quad = (r, y, c, a) => { const v = t.corners(r).map(([x, z]) => [x, y, z]); for (const k of [0, 2, 1, 0, 3, 2]) { P.push(...v[k]); C.push(c.r, c.g, c.b, a); } };
    if (this.lay === "ground") { this.soilC ||= Object.fromEntries(Object.entries(SOIL).map(([k, v]) => [k, lin(v)])); const S = 4; for (const q of t.ground?.spots || []) for (let x = Math.floor((q.x - q.r * 1.25) / S) * S; x < q.x + q.r * 1.25; x += S) for (let z = Math.floor((q.z - q.r * 1.25) / S) * S; z < q.z + q.r * 1.25; z += S) if (t.soil(x + S / 2, z + S / 2) === q.type) quad({ x: x + S / 2, z: z + S / 2, a: 0, w: S - 0.5, d: S - 0.5 }, 0.14, this.soilC[q.type], 0.62); }
    else {
      const lo = _c.set("#ff3b30").clone(), mid = lin("#ffd23a"), hi = lin("#2fbf55"), dirt = lin("#7a2fb8"), S = 8; if (t.smoke) for (let x = -SIZE.x + S / 2; x < SIZE.x; x += S) for (let z = -SIZE.z + S / 2; z < SIZE.z; z += S) { const v = t.look(t.smoke, x, z); if (v > 2) quad({ x, z, a: 0, w: S, d: S }, 0.13, dirt, clamp(v / 34, 0.08, 0.6)); }
      for (const l of t.lots.values()) { const f = LEVELS[l.kind]; if (!f || f[0] !== "home" || !l.go || l.happy === undefined) continue; const h = clamp((l.happy - 25) / 45, 0, 1), c = h < 0.5 ? lo.clone().lerp(mid, h * 2) : mid.clone().lerp(hi, h * 2 - 1); quad({ x: l.x, z: l.z, a: l.a, w: l.w + 0.2, d: l.d + 0.6 }, 0.2, c, 0.95); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 4)); return g;
  }
  /** The layers: how busy the roads are (green flows, red is stuck), how people like it, what's in the ground. */
  heat(dt) {
    const kind = this.lay === "ground" || this.lay === "happy" ? this.lay : null; if (this.sheetOf !== kind || (kind === "happy" && (this.sheetT = (this.sheetT || 0) - dt) < 0)) { this.sheetOf = kind; this.sheetT = 1.5; if (this.spotMesh) { this.scene.remove(this.spotMesh); this.spotMesh.geometry.dispose(); this.spotMesh = null; } if (kind) { this.spotM ||= new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }); this.spotMesh = new THREE.Mesh(this.spots(), this.spotM); this.spotMesh.frustumCulled = false; this.spotMesh.renderOrder = 4; this.scene.add(this.spotMesh); } } if (this.spotMesh) this.spotMesh.visible = !this.under;
    if (this.lay !== "traffic") { if (this.jam) { this.scene.remove(this.jam); this.jam.geometry.dispose(); this.jam = null; } return; } if ((this.heatT = (this.heatT || 0) - dt) > 0 && this.jam) return; this.heatT = 0.8; const t = this.town, P = [], C = []; const col = (v) => _c.set("#3fbf4a").lerp(new THREE.Color("#ffd23a"), clamp(v * 2, 0, 1)).lerp(new THREE.Color("#ff3b30"), clamp(v * 2 - 1, 0, 1)).clone();
    for (const e of t.roads.edges.values()) { const c = e.curve, two = !e.k.oneway; for (const d of two ? [1, -1] : [1]) { const q = col(clamp(t.traffic.jam(e, d) / 2.2, 0, 1)), l0 = two ? 0.06 * d : -e.k.asph, l1 = two ? e.k.asph * d : e.k.asph; for (let i = 0; i < c.n; i++) { if (this.under && !this.onLevel(t.roads.h(e, i * c.ds))) continue; const V = (k, l) => [c.x[k] - c.tz[k] * l, t.roads.h(e, k * c.ds) + 0.2, c.z[k] + c.tx[k] * l], a = V(i, l0), b = V(i + 1, l0), g = V(i + 1, l1), h = V(i, l1); for (const v of d > 0 ? [a, b, g, a, g, h] : [a, g, b, a, h, g]) { P.push(...v); C.push(q.r, q.g, q.b); } } } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); if (this.jam) { this.scene.remove(this.jam); this.jam.geometry.dispose(); } this.heatM.side = THREE.DoubleSide; this.jam = new THREE.Mesh(g, this.heatM); this.jam.frustumCulled = false; this.jam.renderOrder = 5; this.scene.add(this.jam);
  }
}
export { HIGH, levelOf };
