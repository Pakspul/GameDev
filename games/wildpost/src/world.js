// The land in 3D: tiles, couriers, sea and weather, from the models in models/wild.glb (made in Blender, blender/wildpost).
// three.js: x to the right, y up, z towards the viewer; a map point (x, y) is (x, height, y) here.
import * as THREE from "../../../shared/vendor/three-r186/three.module.js";
import { parse } from "./models.js";
import { TILT, FOV, TOP } from "./camera.js";
import { hash32 } from "./rng.js";
import { look } from "./render.js";
import { ANIMALS } from "./config.js";

const FILE = new URL("../models/wild.glb", import.meta.url);
const HEX = Array.from({ length: 6 }, (_, i) => [Math.sin((Math.PI / 3) * i), Math.cos((Math.PI / 3) * i)]);
const col = (h) => new THREE.Color(h);

/** Light, sea and air per kind of weather. drops: [how many, how fast (x, y, z), size (wide, long), colour, how solid] */
const SKY = {
  clear: { sun: "#fff0d6", power: 3.0, sky: "#cfe6ff", low: "#8aa07a", fill: 1.55, sea: "#4fb9d8", deep: "#2f9ccb", air: "#a9dcea", haze: 0.25, snow: 0, wind: 1, drops: null },
  sun:   { sun: "#ffe9bd", power: 3.5, sky: "#fff3e0", low: "#b09a5c", fill: 1.45, sea: "#4fbfdc", deep: "#2fa0d2", air: "#ffe9bd", haze: 0.3, snow: 0, wind: 0.6, drops: [60, [0.25, 0.16, 0.1], [0.07, 0.07], "#fff2b0", 0.75] },
  frost: { sun: "#eef4ff", power: 2.6, sky: "#dcebff", low: "#a9bdd6", fill: 1.75, sea: "#7fc0d8", deep: "#4f9cc0", air: "#dcecf6", haze: 0.45, snow: 0.62, wind: 0.5, drops: [240, [0.35, -0.9, 0.2], [0.09, 0.09], "#ffffff", 0.95] },
  rain:  { sun: "#c3d3e6", power: 1.5, sky: "#a9bdd3", low: "#5f7480", fill: 1.75, sea: "#4593b0", deep: "#2f7598", air: "#8fb0c2", haze: 0.5, snow: 0, wind: 1.6, drops: [420, [-1.6, -15, 0], [0.028, 0.75], "#e2f2ff", 0.6] },
  wind:  { sun: "#f1ecdf", power: 2.4, sky: "#c4d6e6", low: "#7f9080", fill: 1.6, sea: "#4aa9c6", deep: "#2c84ae", air: "#a6c9d8", haze: 0.35, snow: 0, wind: 4.5, drops: [46, [9, -0.3, 1.2], [0.035, 2.6], "#ffffff", 0.5] },
  fog:   { sun: "#efeee8", power: 1.3, sky: "#dfe6e8", low: "#94a096", fill: 1.9, sea: "#86b9c6", deep: "#6aa3b5", air: "#dbe6e8", haze: 1, snow: 0, wind: 0.5, drops: null },
};
/** Where animals stand round a courier (to the side, to the front), and where they go on the way. */
const ROUND = [[0.6, 0.28], [-0.6, 0.28], [0.7, -0.3], [-0.7, -0.3], [0, 0.62], [0, -0.7]];
const AHEAD = [[0.12, 0.85], [-0.45, 0.62], [0.52, 0.45], [-0.55, -0.1], [0.55, -0.2], [0, -0.6]];
const NUMS = ["power", "fill", "haze", "snow", "wind"], COLS = ["sun", "sky", "low", "sea", "deep", "air"];

const GLSL = {
  // Colours are stored as their square root. fx: about .39 sways, .71 flaps, 1 gives light.
  head: `attribute float aFx; uniform float uTime, uWind, uSnow; varying float vGlow;`,
  color: `vColor = vec4(color.rgb * color.rgb, 1.0); vGlow = step(.9, aFx); vColor.rgb = mix(vColor.rgb, vec3(.9, .95, 1.), uSnow * smoothstep(.3, .8, normal.y) * (1. - vGlow));`,
  move: `vec3 home = vec3(0.);
    #ifdef USE_INSTANCING
      home = instanceMatrix[3].xyz;
    #endif
    if (aFx > .3 && aFx < .5) { float q = position.y * position.y; transformed.x += q * uWind * .035 * (sin(uTime * (1.3 + uWind * .5) + home.x * .9 + home.z * .7 + position.x * 2.) + uWind * .35); transformed.z += q * uWind * .02 * sin(uTime * 1.1 + home.x + position.z * 2.); }
    if (aFx > .6 && aFx < .8) transformed.y += abs(position.x) * .75 * sin(uTime * 9.);`,
};

export class World {
  static async load(canvas) {
    const [buf] = await Promise.all([fetch(FILE).then((r) => { if (!r.ok) throw new Error("no models: " + r.status); return r.arrayBuffer(); })]);
    return new World(canvas, parse(buf));
  }
  constructor(canvas, models) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" });
    this.gl.shadowMap.enabled = true; this.gl.shadowMap.type = THREE.PCFShadowMap; this.gl.shadowMap.autoUpdate = false;
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog(0xffffff, 10, 100);
    this.eye = new THREE.PerspectiveCamera((FOV * 180) / Math.PI, 1, 1, 400);
    this.sun = new THREE.DirectionalLight(0xffffff, 3); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.02; this.sun.shadow.radius = 2.5;
    this.fill = new THREE.HemisphereLight(0xffffff, 0x888888, 1.5);
    this.scene.add(this.sun, this.sun.target, this.fill);
    this.u = { uTime: { value: 0 }, uWind: { value: 1 }, uSnow: { value: 0 }, uSea: { value: col("#4fb9d8") }, uDeep: { value: col("#2f9ccb") } };
    this.geo = {};
    for (const k in models) {
      const m = models[k], g = this.geo[k] = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(m.position, 3)); g.setAttribute("normal", new THREE.BufferAttribute(m.normal, 3, true));
      g.setAttribute("color", new THREE.BufferAttribute(m.tint, 3, true)); g.setAttribute("aFx", new THREE.BufferAttribute(m.fx, 1, true)); g.setIndex(new THREE.BufferAttribute(m.index, 1));
    }
    this.mat = this.stuff(); this.lake = this.water(true);
    this.sets = new Map(); this.pawns = []; this.herd = new Map(); this.key = "";
    this.now = null;
    this.makeSea(); this.makeMarks(); this.makeAir(); this.makeBeam();
  }
  size(w, h, ratio) { this.gl.setPixelRatio(ratio); this.gl.setSize(w, h, false); this.eye.aspect = w / h; this.eye.updateProjectionMatrix(); }
  get shades() { return this.gl.shadowMap.enabled; }
  /** For slow phones: no shadows. */
  plain() { if (this.shades) { this.gl.shadowMap.enabled = false; this.sun.castShadow = false; this.scene.traverse((o) => { if (o.material) o.material.needsUpdate = true; }); } }

  // ---- Materials ------------------------------------------------------------------------------------------------
  /** What all models from Blender are made of. calm: uniforms of its own (nobody who walks gets snowed under). */
  stuff(more = {}, calm = {}) {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, ...more });
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.u, calm);
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + GLSL.head).replace("#include <color_vertex>", GLSL.color).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + GLSL.move);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vGlow;").replace("#include <emissivemap_fragment>", "totalEmissiveRadiance += diffuseColor.rgb * vGlow * .9;");
    };
    return m;
  }
  /** The sea and the lakes: two blues in slow patches, with light running over them. */
  water(lake) {
    const m = new THREE.MeshLambertMaterial({ vertexColors: lake });
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.u);
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vAt; varying float vUp;").replace("#include <color_vertex>", lake ? "vColor = vec4(color.rgb * color.rgb, 1.0);" : "").replace("#include <begin_vertex>", `#include <begin_vertex>
        vAt = transformed; vUp = smoothstep(.2, .6, normal.y);
        #ifdef USE_INSTANCING
          vAt = (instanceMatrix * vec4(transformed, 1.)).xyz;
        #else
          vAt = (modelMatrix * vec4(transformed, 1.)).xyz;
        #endif`);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vAt; varying float vUp; uniform float uTime; uniform vec3 uSea, uDeep;").replace("#include <color_fragment>", `#include <color_fragment>
        { vec2 p = vAt.xz * ${lake ? "1.25" : ".8"}; float t = uTime * .55;
          float a = sin(p.x * 1.1 + t * .5 + sin(p.y * .9 - t * .4) * 1.3) * sin(p.y * 1.3 - t * .3 + sin(p.x * .7) * 1.7);
          vec2 q = p * 2.6 + vec2(sin(p.y * 2.1 + t), cos(p.x * 1.9 - t * .8)) * .8;
          float l = abs(sin(q.x + sin(q.y * .8 + t))) * abs(sin(q.y + sin(q.x * .9 - t * .7)));
          vec3 w = mix(uDeep, uSea, .5 + .5 * a)${lake ? " * vec3(.62, .84, .98)" : ""};
          w += smoothstep(.${lake ? "82, .99" : "86, 1."}, l) * ${lake ? ".13" : ".07"};
          diffuseColor.rgb = ${lake ? "mix(diffuseColor.rgb, w, vUp)" : "w"}; }`);
    };
    return m;
  }

  // ---- The land -------------------------------------------------------------------------------------------------
  top(i, k = look(this.g, i)) { const land = "mwr".includes(k) ? ((hash32(i, 5) % 100) / 100 - 0.4) * 0.07 : 0; return TOP[k] + land; }
  /** How high somebody stands at a map point: between two spots it's something in between. */
  high(x, y) {
    let a = -1, b = -1, da = 1e9, db = 1e9;
    this.P.forEach((p, i) => { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < da) { b = a; db = da; a = i; da = d; } else if (d < db) { b = i; db = d; } });
    da = Math.sqrt(da); db = Math.sqrt(db);
    if (da > 1.2) return 0.5;
    const t = db > 1.75 ? 0 : da / (da + db), e = t * t * (3 - 2 * t);
    return this.top(a) + (this.top(b) - this.top(a)) * e;
  }
  /** Put every model where it belongs; only what changed is made anew. */
  build(g) {
    const want = new Map(), cells = g.map.cells;
    const put = (name, i, h, turn = 0, size = 1) => { if (!want.has(name)) want.set(name, []); want.get(name).push([this.P[i][0], h, this.P[i][1], turn, size]); };
    cells.forEach((c, i) => {
      const k = look(g, i), h = this.top(i, k), v = hash32(i, 77), sixth = ((v >>> 8) % 6) * (Math.PI / 3), n = Math.min(3, Math.max(1, c.c - g.trod[i])), at = i === g.map.finish[0];
      if (c.next.length < 6) put("beach", i, -0.06);
      if (k === "a") { put("water", i, h); put("wave" + n, i, h); }
      else if (k === "ice") put("ice" + (v % 2), i, h, sixth);
      else if (k === "m") put("m" + (v % 4), i, h, sixth);
      else if (k === "x") put("x" + (v % 3), i, h, sixth);
      else if (k === "w" || k === "r") put(k + n + "abc"[v % 3], i, h);
      else put(k === "h" ? "hut" : k === "s" ? "start" : at ? "lighthouse" : "finish", i, h);
      if (g.trod[i] && "wrma".includes(k)) put(k === "a" ? "steps" : "trail", i, h, k === "m" ? 0 : 0);
      if (g.boxes.has(i)) put("parcel", i, h, 0.12);
    });
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    for (const [name, o] of this.sets) if (!want.has(name)) { this.scene.remove(o.mesh); o.mesh.dispose(); this.sets.delete(name); }
    for (const [name, list] of want) {
      const key = JSON.stringify(list), old = this.sets.get(name);
      if (old && old.key === key) continue;
      if (old) { this.scene.remove(old.mesh); old.mesh.dispose(); }
      const mesh = new THREE.InstancedMesh(this.geo[name], name === "water" ? this.lake : this.mat, list.length), low = /beach|water|wave|trail|steps|ice/.test(name);
      list.forEach(([x, y, z, turn, size], n) => mesh.setMatrixAt(n, M.compose(new THREE.Vector3(x, y, z), Q.setFromAxisAngle(up, turn), new THREE.Vector3(size, size, size))));
      mesh.castShadow = !low; mesh.receiveShadow = true;
      this.scene.add(mesh); this.sets.set(name, { key, mesh });
    }
    this.gl.shadowMap.needsUpdate = true;
  }
  makeSea() {
    const sea = this.sea = new THREE.Mesh(new THREE.PlaneGeometry(600, 600).rotateX(-Math.PI / 2), this.water(false));
    sea.position.y = -0.2; sea.receiveShadow = true;
    this.scene.add(sea);
    // Foam along the beach: a hexagon under every outer spot, that breathes.
    const shape = new THREE.Shape(HEX.map(([x, y]) => new THREE.Vector2(x, y)));
    this.foamGeo = new THREE.ShapeGeometry(shape).rotateX(-Math.PI / 2);
    this.foamMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55 });
    this.shoalMat = new THREE.MeshBasicMaterial({ color: 0x9fe3ea, transparent: true, opacity: 0.6 });
    this.foam = this.shoal = null;
  }
  shore(g) {
    for (const o of [this.foam, this.shoal]) if (o) { this.scene.remove(o); o.dispose(); }
    this.rim = g.map.cells.flatMap((c, i) => (c.next.length < 6 ? [i] : []));
    this.foam = new THREE.InstancedMesh(this.foamGeo, this.foamMat, this.rim.length); this.shoal = new THREE.InstancedMesh(this.foamGeo, this.shoalMat, this.rim.length);
    // Overlapping see-through hexagons would show their seams: the first one drawn wins.
    for (const [o, n] of [[this.foam, 1], [this.shoal, 2]]) { Object.assign(o.material, { stencilWrite: false, depthWrite: true }); o.renderOrder = -4 + n; o.frustumCulled = false; this.scene.add(o); }
    this.tide(0);
  }
  tide(time) {
    const M = new THREE.Matrix4(), S = new THREE.Vector3(), Q = new THREE.Quaternion(), V = new THREE.Vector3();
    this.rim.forEach((i, n) => {
      const w = Math.sin(time * 1.1 + this.P[i][0] * 0.5 + this.P[i][1] * 0.3) * 0.018;
      this.foam.setMatrixAt(n, M.compose(V.set(this.P[i][0], -0.165, this.P[i][1]), Q, S.setScalar(1.235 + w)));
      this.shoal.setMatrixAt(n, M.compose(V.set(this.P[i][0], -0.18, this.P[i][1]), Q, S.setScalar(1.42 + w * 2)));
    });
    this.foam.instanceMatrix.needsUpdate = this.shoal.instanceMatrix.needsUpdate = true;
  }

  // ---- Where you can go, and the way there ------------------------------------------------------------------------
  /** A ring on every lit spot. Behind trees and rocks it shows through faintly, so you never miss one. */
  makeMarks() {
    const p = [], c = [], quad = (a, b, k, y, f) => { const [x, z] = HEX[k], [u, v] = HEX[(k + 1) % 6]; for (const [q, r, s] of [[a, x, z], [b, x, z], [b, u, v], [a, x, z], [b, u, v], [a, u, v]]) { p.push(r * q, y, s * q); c.push(...f); } };
    for (let k = 0; k < 6; k++) { quad(0.785, 0.84, k, 0.02, [0.02, 0.04, 0.12, 0.6]); quad(0.84, 0.955, k, 0.022, [1, 1, 1, 1]); quad(0.955, 0.995, k, 0.02, [0.02, 0.04, 0.12, 0.45]); quad(0, 0.785, k, 0.018, [1, 1, 1, 0.09]); }
    const g = this.ringGeo = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 4));
    const mat = (o, more) => new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: o, fog: false, ...more });
    this.lit = [mat(1), mat(0.34, { depthFunc: THREE.GreaterDepth })].map((m, k) => { const o = new THREE.InstancedMesh(g, m, 256); o.count = 0; o.renderOrder = 2 + k; o.frustumCulled = false; this.scene.add(o); return o; });
    this.way = new THREE.Mesh(new THREE.BufferGeometry(), mat(1, { depthTest: false })); this.way.renderOrder = 4; this.way.frustumCulled = false; this.way.visible = false; this.scene.add(this.way);
    this.turn = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.52, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, fog: false })); this.turn.renderOrder = 4; this.scene.add(this.turn);
  }
  mark(v) {
    const lit = v.lit ? [...v.lit] : [], key = lit.join() + this.key;
    if (key !== this.litKey) {
      this.litKey = key;
      const M = new THREE.Matrix4();
      lit.forEach((i, n) => { M.makeTranslation(this.P[i][0], this.top(i), this.P[i][1]); for (const o of this.lit) o.setMatrixAt(n, M); });
      for (const o of this.lit) { o.count = lit.length; o.instanceMatrix.needsUpdate = true; }
    }
    this.lit[0].material.opacity = 0.9 + 0.1 * Math.sin(v.time * 4);
    const way = v.path ? [v.from, ...v.path].join() + this.key : "";
    if (way === this.wayKey) return;
    this.wayKey = way; this.way.visible = !!v.path;
    if (!v.path) return;
    const p = [], c = [], pts = [v.from, ...v.path].map((i) => [this.P[i][0], this.top(i) + 0.04, this.P[i][1]]), end = pts[pts.length - 1];
    const tri = (a, f) => { for (const q of a) { p.push(...q); c.push(...f); } };
    const disc = (o, r, f) => { for (let k = 0; k < 14; k++) { const a = (k / 14) * 6.2832, b = ((k + 1) / 14) * 6.2832; tri([o, [o[0] + Math.cos(b) * r, o[1], o[2] + Math.sin(b) * r], [o[0] + Math.cos(a) * r, o[1], o[2] + Math.sin(a) * r]], f); } };
    const ring = (r, t, f) => { for (let k = 0; k < 6; k++) { const [x, z] = HEX[k], [u, w] = HEX[(k + 1) % 6], at = (q, m, n) => [end[0] + m * q, end[1], end[2] + n * q]; tri([at(r, x, z), at(t, x, z), at(t, u, w), at(r, x, z), at(t, u, w), at(r, u, w)], f); } };
    for (const [w, f] of [[0.17, [0.014, 0.02, 0.045, 1]], [0.1, [1, 0.64, 0.095, 1]]]) {
      for (let k = 1; k < pts.length; k++) { const a = pts[k - 1], b = pts[k], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz), x = (-dz / l) * w, z = (dx / l) * w; tri([[a[0] + x, a[1], a[2] + z], [b[0] + x, b[1], b[2] + z], [b[0] - x, b[1], b[2] - z], [a[0] + x, a[1], a[2] + z], [b[0] - x, b[1], b[2] - z], [a[0] - x, a[1], a[2] - z]], f); disc(b, w, f); }
      ring(0.88 - w * 0.75, 0.88 + w * 0.55, f);
    }
    this.way.geometry.dispose(); this.way.geometry = new THREE.BufferGeometry();
    this.way.geometry.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); this.way.geometry.setAttribute("color", new THREE.Float32BufferAttribute(c, 4));
  }

  // ---- The couriers -----------------------------------------------------------------------------------------------
  /** A model that walks: drawn after the land, with its own colour showing through whatever it's behind. */
  figure(name, ghost, faint = 0.5) {
    const o = new THREE.Group(), a = new THREE.Mesh(this.geo[name], (this.soft ??= this.stuff({ transparent: true }, { uSnow: { value: 0 } })));
    a.castShadow = a.receiveShadow = true; a.renderOrder = 7; o.add(a);
    if (ghost) { const b = new THREE.Mesh(this.geo[name], new THREE.MeshBasicMaterial({ color: ghost, transparent: true, opacity: faint, depthFunc: THREE.GreaterDepth, depthWrite: false, fog: false })); b.renderOrder = 6; o.add(b); }
    this.scene.add(o);
    return o;
  }
  walk(v, view) {
    const grow = Math.max(1, 19 / view.cam.s), GHOST = [0xd8412f, 0xf0b429, 0x7a4fc0, 0x16869a];
    while (this.pawns.length < v.pawns.length) { const i = this.pawns.length; this.pawns.push({ o: this.figure("courier" + i, GHOST[i]), x: 1e9, y: 0, h: 0, dir: 0 }); }
    this.turn.visible = false;
    this.pawns.forEach((q, i) => {
      const p = v.pawns.find((w) => w.i === i);
      q.o.visible = !!p;
      if (!p) return;
      const [x, y] = p.p, dx = x - q.x, dy = y - q.y, mine = i === v.turn, far = Math.hypot(dx, dy), lift = p.lift || 0;
      if (far > 1e-4) { if (far < 1.5) q.to = Math.atan2(dx, dy); this.gl.shadowMap.needsUpdate = true; } else if (!lift) q.to = 0;
      q.x = x; q.y = y;
      let d = (q.to || 0) - q.dir; d = Math.atan2(Math.sin(d), Math.cos(d)); // the short way round
      if (Math.abs(d) > 0.01) { q.dir += d * Math.min(1, (v.dt || 1) * 12); this.gl.shadowMap.needsUpdate = true; }
      const h = this.high(x, y), beat = mine && !lift ? Math.abs(Math.sin(v.time * 3.2)) : 0;
      q.h = h;
      q.o.position.set(x, h + (lift + beat * 0.07) * 1, y); q.o.rotation.y = q.dir;
      q.o.scale.set(grow * (1 - beat * 0.02), grow * (1 + beat * 0.03 + Math.min(0.06, lift * 0.15)), grow * (1 - beat * 0.02));
      if (mine) { this.turn.visible = true; this.turn.position.set(x, h + 0.03, y); this.turn.scale.setScalar(grow * (1 + 0.06 * Math.sin(v.time * 3.2))); this.turn.material.opacity = 0.85; }
    });
  }

  // ---- The animals ------------------------------------------------------------------------------------------------
  /** v.crew: { who, kinds, do, on, land } the animals at work for a courier. They come out from behind them, stand round them,
   *  and on the way the ones that suit the land go in front. Whoever isn't needed any more slips away. */
  beasts(v, view) {
    const crew = v.crew, boss = crew && this.pawns[crew.who], dt = v.dt, grow = Math.max(1, 19 / view.cam.s) * 1.38, ease = (k) => (dt ? 1 - Math.exp(-dt * k) : 1);
    const want = new Set();
    this.busy = false;
    if (boss) {
      const kinds = crew.kinds.slice(0, 6), fit = (k) => { const p = ANIMALS[k].pull; return p && (p[crew.land] || p.y) ? 0 : 1; }, seen = {};
      const list = kinds.map((k) => ({ k, id: `${crew.who} ${k} ${(seen[k] = (seen[k] || 0) + 1)}` }));
      if (crew.on) list.sort((a, b) => fit(a.k) - fit(b.k));
      const dir = crew.on ? boss.dir : 0, sin = Math.sin(dir), cos = Math.cos(dir);
      list.forEach(({ k, id }, n) => {
        want.add(id);
        let b = this.herd.get(id);
        if (!b) { b = { o: this.figure(k, 0xfff6e0, 0.3), x: boss.x, y: boss.y, size: 0, dir, n }; this.herd.set(id, b); }
        const [side, on] = crew.do === "fly" ? [0, 0.05] : (crew.on ? AHEAD : ROUND)[n];
        b.tx = boss.x + (side * cos + on * sin) * Math.min(1.5, grow); b.ty = boss.y + (on * cos - side * sin) * Math.min(1.5, grow);
        b.do = crew.do; b.k = k; b.who = crew.who;
      });
    }
    for (const [id, b] of this.herd) {
      const here = want.has(id), x = b.x, y = b.y;
      b.size += ((here ? 1 : 0) - b.size) * ease(here ? 9 : 12);
      if (!here && b.size < 0.04) { this.scene.remove(b.o); b.o.children[1].material.dispose(); this.herd.delete(id); this.busy = this.gl.shadowMap.needsUpdate = true; continue; }
      const k = b.do === "fly" ? 1 : ease(8);
      b.x += (b.tx - b.x) * k; b.y += (b.ty - b.y) * k;
      const pace = dt ? Math.hypot(b.x - x, b.y - y) / dt : 0, walks = pace > 0.25, wings = !!(ANIMALS[b.k].draw || ANIMALS[b.k].fly);
      let to = walks || b.do === "fly" ? (walks ? Math.atan2(b.x - x, b.y - y) : b.dir) : (b.n % 2 ? 0.45 : -0.45), d = to - b.dir; d = Math.atan2(Math.sin(d), Math.cos(d)); b.dir += d * ease(10);
      const c = this.land(b.x, b.y), wet = c === "a", hop = walks ? Math.abs(Math.sin(v.time * 11 + b.n * 1.7)) * (wet ? 0.03 : 0.13) : 0;
      let h = this.high(b.x, b.y) - (wet && !wings ? 0.07 + 0.02 * Math.sin(v.time * 2.4 + b.n) : 0) + hop;
      if (b.do === "fly") h = this.pawns[b.who].o.position.y + 0.82 * grow; else if (wings) h += 0.75 + 0.08 * Math.sin(v.time * 3 + b.n);
      b.o.position.set(b.x, h, b.y);
      b.o.rotation.set(b.do === "forage" && !wings ? 0.32 * Math.max(0, Math.sin(v.time * 9 + b.n * 2)) : walks && !wings ? 0.1 * Math.sin(v.time * 11 + b.n * 1.7) : 0, b.dir, 0, "YXZ");
      b.o.scale.setScalar(Math.max(0.01, b.size * grow * (b.do === "fly" ? 1.15 : 1)));
      if (walks || b.size < 0.98) this.busy = this.gl.shadowMap.needsUpdate = true;
    }
  }
  /** What's under a map point: a kind of land. */
  land(x, y) { let b = 0, d = 1e9; this.P.forEach((p, i) => { const e = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (e < d) { d = e; b = i; } }); return look(this.g, b); }

  // ---- Weather ----------------------------------------------------------------------------------------------------
  /** Snow, rain, gusts and dust: one set of little strips that fly along and come back on the other side. */
  makeAir() {
    const N = 420, g = new THREE.InstancedBufferGeometry(), seed = new Float32Array(N * 3);
    for (let i = 0; i < N * 3; i++) seed[i] = (hash32(i, 911) % 10007) / 10007;
    g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute("seed", new THREE.InstancedBufferAttribute(seed, 3));
    this.dropU = { uTime: this.u.uTime, uAt: { value: new THREE.Vector3() }, uBox: { value: new THREE.Vector3(20, 8, 24) }, uVel: { value: new THREE.Vector3(0, -1, 0) }, uSize: { value: new THREE.Vector2(0.05, 0.05) }, uTint: { value: col("#fff") }, uSolid: { value: 0 } };
    this.drops = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: this.dropU, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: `attribute vec3 seed; uniform float uTime; uniform vec3 uAt, uBox, uVel; uniform vec2 uSize; varying vec2 vUv; varying float vA;
        void main() { vec3 f = fract(seed + (uVel * uTime * (.8 + .4 * seed.y) - uAt) / uBox); vec3 p = uAt + (f - .5) * uBox; p.x += sin(uTime * 1.3 + seed.x * 40.) * .15 * step(abs(uVel.y), 2.) * step(abs(uVel.x), 2.);
          vUv = position.xy; vA = smoothstep(0., .12, f.x) * smoothstep(1., .88, f.x) * smoothstep(0., .15, f.y) * smoothstep(1., .85, f.y);
          vec3 a = mat3(viewMatrix) * normalize(uVel); vec2 d = normalize(a.xy + 1e-4); vec4 q = viewMatrix * vec4(p, 1.); q.xy += d * position.y * uSize.y * .5 + vec2(-d.y, d.x) * position.x * uSize.x * .5; gl_Position = projectionMatrix * q; }`,
      fragmentShader: `uniform vec3 uTint; uniform float uSolid; varying vec2 vUv; varying float vA; void main() { float a = smoothstep(1., .2, length(vUv)); gl_FragColor = vec4(uTint, a * vA * uSolid); }`,
    }));
    this.drops.frustumCulled = false; this.drops.renderOrder = 9; g.instanceCount = 0; this.scene.add(this.drops);
    // Banks of fog
    const cv = document.createElement("canvas"); cv.width = cv.height = 64;
    const c = cv.getContext("2d"), q = c.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, "rgba(255,255,255,1)"); q.addColorStop(0.5, "rgba(255,255,255,.45)"); q.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = q; c.fillRect(0, 0, 64, 64);
    this.bankMat = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), color: 0xf4f8f8, transparent: true, opacity: 0, depthWrite: false, fog: false });
    this.banks = Array.from({ length: 12 }, () => { const s = new THREE.Sprite(this.bankMat); s.renderOrder = 8; this.scene.add(s); return s; });
  }
  /** The lighthouse's light. */
  makeBeam() {
    const g = new THREE.BufferGeometry(), p = [], c = [], L = 7, W = 1.1;
    for (const s of [-1, 1]) { p.push(0, 0, 0, s * L, 0, -W, s * L, 0, W); c.push(1, 0.9, 0.6, 0.75, 1, 0.9, 0.6, 0, 1, 0.9, 0.6, 0); }
    g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 4));
    this.beam = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false })); this.beam.renderOrder = 8; this.scene.add(this.beam);
  }
  /** Go over to the weather there is; at once when there's no time (dt 0). */
  air(v, D, cam) {
    const to = SKY[v.game.weather], fresh = !this.now, k = fresh || !v.dt ? 1 : 1 - Math.exp(-v.dt * 2.2);
    if (fresh) this.now = Object.fromEntries([...NUMS.map((n) => [n, to[n]]), ...COLS.map((n) => [n, col(to[n])])]);
    const s = this.now;
    for (const n of NUMS) s[n] += (to[n] - s[n]) * k;
    for (const n of COLS) s[n].lerp((this.tints ??= {})[to[n]] ??= col(to[n]), k);
    this.sun.color.copy(s.sun); this.sun.intensity = s.power; this.fill.color.copy(s.sky); this.fill.groundColor.copy(s.low); this.fill.intensity = s.fill;
    this.u.uSea.value.copy(s.sea); this.u.uDeep.value.copy(s.deep); this.u.uWind.value = s.wind; this.u.uSnow.value = s.snow;
    this.scene.fog.color.copy(s.air); this.scene.fog.near = D * (1.12 - 0.2 * s.haze); this.scene.fog.far = D * (2.6 - 0.95 * s.haze);
    // What falls or flies fades out first, then the next kind comes in.
    const u = this.dropU, g = this.drops.geometry, same = this.fall === to.drops;
    if (!same) { u.uSolid.value -= (v.dt || 1) * 1.5; if (u.uSolid.value <= 0 || fresh) { this.fall = to.drops; u.uSolid.value = 0; g.instanceCount = to.drops ? to.drops[0] : 0; if (!v.dt && to.drops) u.uSolid.value = to.drops[4]; if (to.drops) { u.uVel.value.set(...to.drops[1]); u.uSize.value.set(...to.drops[2]); u.uTint.value.copy(col(to.drops[3])); } } }
    else if (to.drops) u.uSolid.value = v.dt ? Math.min(to.drops[4], u.uSolid.value + v.dt * 0.8) : to.drops[4];
    const big = Math.max(1, D / 36);
    u.uAt.value.set(cam.x, 3.2 * big, cam.y); u.uBox.value.set(17 * big, 7 * big, 21 * big);
    const fog = v.game.weather === "fog" ? 0.34 : 0;
    this.bankMat.opacity += (fog - this.bankMat.opacity) * k;
    this.banks.forEach((b, i) => { b.visible = this.bankMat.opacity > 0.01; const w = 20 * big, x = ((((i * 0.381 + v.time * 0.012 * (1 + (i % 3) * 0.4) - cam.x / w) % 1) + 1) % 1 - 0.5) * w; b.position.set(cam.x + x, 1.5, cam.y + ((((i * 0.617 - cam.y / w) % 1) + 1) % 1 - 0.5) * w); b.scale.set(7 * big, 2.6 * big, 1); });
  }

  // ---- A frame ----------------------------------------------------------------------------------------------------
  draw(v, view) {
    const g = v.game, cam = view.cam, D = view.dist();
    this.g = g; this.P = view.P;
    if (this.map !== g.map) { this.map = g.map; this.key = ""; this.pawns.forEach((q) => { q.x = 1e9; q.dir = 0; }); for (const b of this.herd.values()) this.scene.remove(b.o); this.herd.clear(); this.shore(g); }
    const key = `${g.seed} ${g.weather === "frost"} ${g.trod.join("")} ${[...g.boxes.keys()].join()}`;
    if (key !== this.key) { this.key = key; this.build(g); }
    this.u.uTime.value = v.time;
    this.air(view.still ? { ...v, dt: 0 } : v, D, cam);
    if (v.time) this.tide(v.time);
    this.mark(v); this.walk(v, view); this.beasts(v, view);
    const f = g.map.finish[0];
    this.beam.position.set(this.P[f][0], this.top(f) + 2.12, this.P[f][1] - 0.2); this.beam.rotation.y = v.time * 0.7 + 0.5; this.beam.material.opacity = 0.55;
    const e = this.eye;
    e.position.set(cam.x, Math.cos(TILT) * D, cam.y + Math.sin(TILT) * D); e.rotation.set(TILT - Math.PI / 2, 0, 0); e.near = Math.max(1, D * 0.4); e.far = D * 3.2; e.updateProjectionMatrix();
    // The shadows are drawn anew only when something moved, for a bit more land than you see, in steps so they don't crawl.
    const R = Math.max(9, Math.ceil(D / 36 * 13)), sx = Math.round(cam.x / 3) * 3, sz = Math.round(cam.y / 3) * 3, at = `${R} ${sx} ${sz}`;
    if (at !== this.shadeAt) {
      this.shadeAt = at;
      const s = this.sun.shadow.camera; s.left = s.bottom = -R; s.right = s.top = R; s.near = 1; s.far = R * 4 + 20; s.updateProjectionMatrix();
      this.sun.target.position.set(sx, 0, sz); this.sun.position.set(sx - R * 1.3, R * 1.55, sz - R * 0.12); this.gl.shadowMap.needsUpdate = true;
    }
    this.gl.render(this.scene, e);
  }
}
