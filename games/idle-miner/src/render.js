// Idle Miner: the 3D scene (three.js r128, the global THREE, with GLTFLoader for the Blender models).
// It reads the simulation every frame and draws it: the ground as one height map (grass, yards, the dig sites with
// their benches, cut from the simulation's grid of depths, the roads), water in flooded pits, the models from blender/idle-miner/models.py (workers,
// excavators, haulers, the wash plants, buildings, trees), dirt flying and dust, and the camera, which you pan
// with a finger. Labels are HTML, drawn by game.js.
import { CONFIG } from "./config.js";
import { layerAt } from "./sim.js";
import { heightOf, shownDepth, crewSpots, plantLayout, plantRect, PLANT, local, path, along, dist, route, obstacles, OFFICE, officeRect } from "./site.js";

const C = CONFIG, S = C.site;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const ease = (t) => t * t * (3 - 2 * t);
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const turnTo = (a, b, k) => a + wrap(b - a) * clamp(k, 0, 1);
const LAYER_COLOR = Object.fromEntries(C.layers.map((l) => [l.id, new THREE.Color(l.color)]));
const TOOL = C.tools.name;
const CELL = C.ground.cell;  // the ground's grid: the simulation's, point for point
const BANDS = 8;             // a full repaint after the first is spread over this many frames

/** Keyframes: [[t, value], …] with t from 0 to 1, eased between. */
function keys(k, t) {
  for (let i = 1; i < k.length; i++) if (t <= k[i][0]) return lerp(k[i - 1][1], k[i][1], ease((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0] || 1)));
  return k[k.length - 1][1];
}

// The trucks' measures: where the axles are relative to the model's origin (forward is +Z in the game).
const TRUCK = {
  dumper: { model: "tipper", wheelbase: 2.0, r: 0.42, half: 1.0 },
  hauler: { model: "hauler", front: 1.45, back: 2.32, r: 0.56, half: 0 },
  rigid: { model: "rigid", wheelbase: 2.9, r: 0.72, half: 1.45 },
};

export class View {
  constructor(canvas) {
    this.canvas = canvas;
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.gl.outputEncoding = THREE.sRGBEncoding;
    this.gl.shadowMap.enabled = true;
    this.gl.shadowMap.type = THREE.PCFSoftShadowMap;
    this.gl.setClearColor(0x9fd6f5);
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog(0x9fd6f5, 45, 110);
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.5, 420);
    this.camTarget = V3(S.start[0] + 2, 0, S.start[1] - 2);
    this.zoom = 0;                     // where the zoom is heading: 0 close, 1 the whole site
    this.zoomK = 0;
    this.shake = 0;
    this.t = 0;
    this.models = null;
    this.floating = [];                // "+$12" texts, drawn as labels by game.js
    this.bits = [];                    // flying lumps of dirt
    this.puffs = [];                   // dust
    this.workers = [];
    this.exc = [];
    this.big = [];                     // mining shovels, by the simulation's order
    this.wheels = [];                  // bucket-wheel excavators
    this.haulers = [];
    this.sites = [];                   // per dig site: stakes, heap
    this.plants = [];                  // per wash plant: its group and moving parts
    this.key = {};
    this.ray = new THREE.Raycaster();
    this.lights();
    this.textures();
  }

  lights() {
    this.scene.add(new THREE.HemisphereLight(0xeaf6ff, 0x6c7a4a, 0.75));
    const sun = new THREE.DirectionalLight(0xfff1dc, 0.95);
    sun.position.set(-8, 18, 10);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.bias = -0.0008;
    this.sun = sun;
    this.scene.add(sun, sun.target);
    this.flash = new THREE.PointLight(0xffb060, 0, 24, 2);
    this.scene.add(this.flash);
  }

  /** A soft grain for the ground, and a round puff for dust. */
  textures() {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d");
    g.fillStyle = "#e8e8e8"; g.fillRect(0, 0, 128, 128);
    let seed = 3;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 1400; i++) {
      const v = 200 + Math.floor(rnd() * 55);
      g.fillStyle = `rgb(${v},${v},${v})`;
      const r = 1 + rnd() * 2.5;
      g.fillRect(rnd() * 128, rnd() * 128, r, r);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.encoding = THREE.sRGBEncoding;
    this.groundMat = new THREE.MeshLambertMaterial({ map: tex, vertexColors: true });
    const d = document.createElement("canvas");
    d.width = d.height = 64;
    const h = d.getContext("2d"), grd = h.createRadialGradient(32, 32, 2, 32, 32, 31);
    grd.addColorStop(0, "rgba(255,255,255,.9)"); grd.addColorStop(0.5, "rgba(255,255,255,.45)"); grd.addColorStop(1, "rgba(255,255,255,0)");
    h.fillStyle = grd; h.fillRect(0, 0, 64, 64);
    this.puffTex = new THREE.CanvasTexture(d);
  }

  // ---- Models ---------------------------------------------------------------------------------------------
  async load(url) {
    const gltf = await new THREE.GLTFLoader().loadAsync(url);
    const models = {};
    for (const o of [...gltf.scene.children]) {
      o.position.set(0, 0, 0);
      o.traverse((m) => {
        if (!m.isMesh) return;
        m.castShadow = true;
        m.receiveShadow = true;
        const mat = m.material;
        if (mat) { mat.metalness = Math.min(mat.metalness, 0.3); if (mat.emissive && mat.name !== "lamp" && mat.name !== "redlamp") mat.emissive.set(0); }
        if (mat && mat.name === "water") { this.waterMat = mat; mat.emissive = new THREE.Color(0x1a5a7a); }
      });
      models[o.name] = o;
    }
    this.models = models;
  }

  /** A copy of a model (shared geometry); materials named in `tint` get their own copy in that colour. */
  clone(name, tint = {}) {
    const src = this.models && this.models[name];
    if (!src) return new THREE.Group();
    const o = src.clone(true);
    o.traverse((m) => {
      if (m.isMesh && m.material && tint[m.material.name]) {
        m.material = m.material.clone();
        m.material.color.set(tint[m.material.name]);
      }
    });
    return o;
  }

  part(o, name) { return o.getObjectByName(name) || o.getObjectByName(name + "001") || null; }
  parts(o, test) { const out = []; o.traverse((m) => { if (test(m.name)) out.push(m); }); return out; }

  /** Many copies of a model in one draw call per mesh (trees, fences). */
  instances(name, matrices) {
    const src = this.models && this.models[name];
    const g = new THREE.Group();
    if (!src || !matrices.length) return g;
    src.updateMatrixWorld(true);
    src.traverse((m) => {
      if (!m.isMesh) return;
      const im = new THREE.InstancedMesh(m.geometry, m.material, matrices.length);
      const local = m.matrixWorld.clone();
      matrices.forEach((mx, i) => im.setMatrixAt(i, mx.clone().multiply(local)));
      im.castShadow = true; im.receiveShadow = true;
      g.add(im);
    });
    return g;
  }

  /** Put a model somewhere on the ground (x, z), turned by rot; returns it. */
  place(name, x, z, rot = 0, parent = this.scene, y = 0) {
    const m = this.clone(name);
    m.position.set(x, y, z);
    m.rotation.y = rot;
    parent.add(m);
    return m;
  }

  // ---- The ground -----------------------------------------------------------------------------------------
  /** The height map over the land inside the fence (and a margin), on the simulation's grid. Built again when
   *  land is bought; heights and colours change where needed. */
  buildGround(sim) {
    const b = sim.fence, m = 5, G = sim.ground;
    if (this.ground) { this.scene.remove(this.ground, this.far); this.ground.geometry.dispose(); this.far.geometry.dispose(); }
    // Line the grid up with the simulation's: vertex (i, j) is ground point (i + oi, j + oj).
    this.oi = Math.max(0, Math.floor((b.x0 - m - G.x0) / CELL)); this.oj = Math.max(0, Math.floor((b.z0 - m - G.z0) / CELL));
    this.gx0 = G.x0 + this.oi * CELL; this.gz0 = G.z0 + this.oj * CELL;
    const nx = this.nx = Math.min(G.nx - this.oi, Math.round((b.x1 + m - this.gx0) / CELL) + 1);
    const nz = this.nz = Math.min(G.nz - this.oj, Math.round((b.z1 + m - this.gz0) / CELL) + 1);
    const pos = new Float32Array(nx * nz * 3), col = new Float32Array(nx * nz * 3), nor = new Float32Array(nx * nz * 3), uv = new Float32Array(nx * nz * 2);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i, x = this.gx0 + i * CELL, z = this.gz0 + j * CELL;
      pos[k * 3] = x; pos[k * 3 + 2] = z; nor[k * 3 + 1] = 1;
      uv[k * 2] = x / 4; uv[k * 2 + 1] = z / 4;
    }
    const idx = new Uint32Array((nx - 1) * (nz - 1) * 6);
    let n = 0;
    for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) {
      const a = j * nx + i, b2 = a + 1, c = a + nx, d = c + 1;
      idx[n++] = a; idx[n++] = c; idx[n++] = b2; idx[n++] = b2; idx[n++] = c; idx[n++] = d;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    this.heights = new Float32Array(nx * nz);
    this.roadD = new Float32Array(nx * nz).fill(Infinity);
    this.ground = new THREE.Mesh(geo, this.groundMat);
    this.ground.receiveShadow = true;
    this.scene.add(this.ground);
    // Grass to the horizon, with a hole where the height map is.
    const g0 = [this.gx0 + 0.5, this.gz0 + 0.5], g1 = [this.gx0 + (nx - 1) * CELL - 0.5, this.gz0 + (nz - 1) * CELL - 0.5];
    const ring = new THREE.Shape([[-400, -400], [400, -400], [400, 400], [-400, 400]].map(([x, y]) => new THREE.Vector2(x, y)));
    ring.holes.push(new THREE.Path([[g0[0], -g0[1]], [g0[0], -g1[1]], [g1[0], -g1[1]], [g1[0], -g0[1]]].map(([x, y]) => new THREE.Vector2(x, y))));
    const far = this.far = new THREE.Mesh(new THREE.ShapeGeometry(ring), new THREE.MeshLambertMaterial({ color: 0x6fb43f }));
    far.rotation.x = -Math.PI / 2;
    far.position.y = -0.03;
    far.receiveShadow = true;
    this.scene.add(far);
    this.paintAll = true;
    this.painted = false;
    this.key.segs = null;
  }

  /** The roads: from each working site's heap to its plant (a footpath while the dirt goes by wheelbarrow). */
  roads(sim) {
    const s = sim.s, segs = [], circles = obstacles(sim.shapes);
    s.sites.forEach((site, i) => {
      if (site.off || !sim.manned(i)) return;
      const heap = sim.heap(i), w = sim.nearestWasher(heap), stop = sim.stopAt(w);
      const pts = route(heap, stop, circles, sim.fence);
      if (!sim.byHand()) pts.push(local(w, PLANT.tip));
      for (let k = 1; k < pts.length; k++) segs.push([pts[k - 1], pts[k]]);
    });
    return segs;
  }

  /** How far each vertex is from the nearest road (only near the roads; the rest stays Infinity). */
  rasterRoads(segs, reach) {
    const D = this.roadD, nx = this.nx, nz = this.nz;
    D.fill(Infinity);
    for (const [a, b] of segs) {
      const i0 = clamp(Math.floor((Math.min(a[0], b[0]) - reach - this.gx0) / CELL), 0, nx - 1), i1 = clamp(Math.ceil((Math.max(a[0], b[0]) + reach - this.gx0) / CELL), 0, nx - 1);
      const j0 = clamp(Math.floor((Math.min(a[1], b[1]) - reach - this.gz0) / CELL), 0, nz - 1), j1 = clamp(Math.ceil((Math.max(a[1], b[1]) + reach - this.gz0) / CELL), 0, nz - 1);
      const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz || 1;
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const x = this.gx0 + i * CELL, z = this.gz0 + j * CELL;
        const t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / l2, 0, 1);
        const d = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t), k = j * nx + i;
        if (d < D[k]) D[k] = d;
      }
    }
  }

  /** Repaint the ground where it changed: heights, colours and normals in a box (or everywhere). */
  paintGround(sim, box) {
    const s = sim.s, G = sim.ground, g = G.g, gnx = G.nx, geo = this.ground.geometry, pos = geo.attributes.position.array, col = geo.attributes.color.array;
    const nor = geo.attributes.normal.array, H = this.heights, nx = this.nx, nz = this.nz, oi = this.oi, oj = this.oj;
    const trucks = !sim.byHand(), roadW = trucks ? 1.8 + 0.15 * s.road : 0.6, RD = this.roadD;
    const rects = s.washers.map((_, i) => sim.rect(i));
    const grass = new THREE.Color(0x74b843), grass2 = new THREE.Color(0x67a83a), yard = new THREE.Color(0xc9a46e);
    const roadC = new THREE.Color(s.road >= 3 ? 0x6f6c68 : 0x9d8a70), foot = new THREE.Color(0xb39368), c = new THREE.Color();
    const hash = (x, z) => { const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return v - Math.floor(v); };
    const i0 = box ? clamp(Math.floor((box.x0 - this.gx0) / CELL), 0, nx - 1) : 0, i1 = box ? clamp(Math.ceil((box.x1 - this.gx0) / CELL), 0, nx - 1) : nx - 1;
    const j0 = box ? clamp(Math.floor((box.z0 - this.gz0) / CELL), 0, nz - 1) : 0, j1 = box ? clamp(Math.ceil((box.z1 - this.gz0) / CELL), 0, nz - 1) : nz - 1;
    const bounds = sim.fence, of = s.office, yd = [of[0] + OFFICE.yard[0], of[1] + OFFICE.yard[1]];
    const dAt = (i, j) => (i < 0 || j < 0 || i >= gnx || j >= G.nz ? 0 : g[j * gnx + i]);
    // Is there a pit within 1.5 m (the bare rim round it)?
    const rim = (gi, gj) => dAt(gi + 3, gj) > 0.05 || dAt(gi - 3, gj) > 0.05 || dAt(gi, gj + 3) > 0.05 || dAt(gi, gj - 3) > 0.05
      || dAt(gi + 2, gj + 2) > 0.05 || dAt(gi - 2, gj + 2) > 0.05 || dAt(gi + 2, gj - 2) > 0.05 || dAt(gi - 2, gj - 2) > 0.05;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const k = j * nx + i, x = this.gx0 + i * CELL, z = this.gz0 + j * CELL, gi = i + oi, gj = j + oj;
      const d = dAt(gi, gj), h = heightOf(d);
      H[k] = h; pos[k * 3 + 1] = h;
      if (d > 0.03) {
        // In a pit: the layer this bit of ground was dug down to, darker the deeper it is.
        const frac = clamp(shownDepth(d) / 40, 0, 1);
        c.copy(LAYER_COLOR[layerAt(d).id]).multiplyScalar(0.98 - 0.35 * frac);
      } else {
        const inside = x > bounds.x0 && x < bounds.x1 && z > bounds.z0 && z < bounds.z1;
        const rd = inside ? RD[k] : Infinity;
        const inYard = rects.some((r) => x > r.x0 - 1.2 && x < r.x1 + 1.2 && z > r.z0 - 1.2 && z < r.z1 + 1.2);
        if (rd < roadW / 2) c.copy(trucks ? roadC : foot);
        else if (rim(gi, gj) || inYard || rd < roadW / 2 + (trucks ? 1.2 : 0.15) || Math.hypot(x - of[0], z - of[1] - 1) < S.officeR + 0.8 || Math.hypot(x - yd[0], z - yd[1] - 1) < 4) c.copy(yard);
        else c.copy(hash(Math.floor(x / 2), Math.floor(z / 2)) < 0.5 ? grass : grass2);
      }
      const n = 0.94 + hash(x, z) * 0.1;
      col[k * 3] = c.r * n; col[k * 3 + 1] = c.g * n; col[k * 3 + 2] = c.b * n;
    }
    // Normals from the grid's neighbours.
    for (let j = Math.max(0, j0 - 1); j <= Math.min(nz - 1, j1 + 1); j++) for (let i = Math.max(0, i0 - 1); i <= Math.min(nx - 1, i1 + 1); i++) {
      const k = j * nx + i;
      const hl = H[j * nx + Math.max(0, i - 1)], hr = H[j * nx + Math.min(nx - 1, i + 1)];
      const hu = H[Math.max(0, j - 1) * nx + i], hd = H[Math.min(nz - 1, j + 1) * nx + i];
      const ax = (hl - hr) / (2 * CELL), az = (hu - hd) / (2 * CELL), l = Math.hypot(ax, 1, az);
      nor[k * 3] = ax / l; nor[k * 3 + 1] = 1 / l; nor[k * 3 + 2] = az / l;
    }
    geo.attributes.position.needsUpdate = true;
    geo.attributes.color.needsUpdate = true;
    geo.attributes.normal.needsUpdate = true;
    if (!box) geo.computeBoundingSphere();
  }

  /** Repaint what changed since the last time: everywhere when the roads, plants or land changed, else where the
   *  ground was dug. At most a few times a second. */
  syncGround(sim, dt) {
    const s = sim.s, fk = JSON.stringify(sim.fence);
    if (fk !== this.key.fence) { this.key.fence = fk; this.buildGround(sim); this.buildFence(sim); }
    this.paintT = (this.paintT || 0) - dt;
    if (this.paintT > 0 && !this.paintAll) return;
    const roadKey = [s.fleet > 0, s.road, s.office.join(), ...s.washers.map((w) => `${w.x},${w.z}`), s.plant.rate, s.plant.rec, ...s.sites.map((site, i) => !site.off && sim.manned(i))].join();
    if (this.paintAll || roadKey !== this.key.roads || (this.roadT = (this.roadT || 0) + 1) > 8) {
      this.roadT = 0;
      const segs = this.roads(sim);
      const sk = segs.map(([a, b]) => `${Math.round(a[0] / 1.5)},${Math.round(a[1] / 1.5)},${Math.round(b[0] / 1.5)},${Math.round(b[1] / 1.5)}`).join();
      if (sk !== this.key.segs || roadKey !== this.key.roads) {
        this.key.segs = sk; this.key.roads = roadKey; this.segs = segs; this.paintAll = true;
        this.rasterRoads(segs, 3.5);
      }
    }
    if (this.paintAll) {
      this.paintAll = false;
      sim.ground.takeDirty();
      this.paintT = 0.3;
      if (!this.painted) { this.painted = true; this.bands = null; this.paintGround(sim, null); return; }
      // The site is big: after the first time, repaint it in bands, one a frame, so a new road doesn't stall a frame.
      const n = BANDS, x0 = this.gx0, x1 = this.gx0 + this.nx * CELL, z0 = this.gz0, h = this.nz * CELL / n;
      this.bands = Array.from({ length: n }, (_, k) => ({ x0, x1, z0: z0 + k * h - CELL, z1: z0 + (k + 1) * h + CELL }));
    }
    if (this.bands && this.bands.length) { this.paintGround(sim, this.bands.shift()); this.paintT = 0; return; }
    // Only where the ground was dug.
    const box = sim.ground.takeDirty();
    if (box) { this.paintGround(sim, { x0: box.x0 - 2, x1: box.x1 + 2, z0: box.z0 - 2, z1: box.z1 + 2 }); this.paintT = 0.25; }
  }

  /** The ground's height (as drawn) at (x, z). */
  y(sim, x, z) { return sim.ground.height(x, z); }

  // ---- The site: everything that doesn't move, built when something new was bought -------------------------
  build(sim) {
    const s = sim.s;
    if (!this.scenery) this.buildScenery();
    if (!this.ground) { this.key.fence = JSON.stringify(sim.fence); this.buildGround(sim); this.buildFence(sim); }
    const key = [s.fleet > 0, s.haulers.length >= 4, s.blast > 0, s.plant.rate >= 4, s.office.join()].join();
    if (key !== this.key.site) { this.key.site = key; this.buildExtras(sim); }
  }

  /** The fence and the trees outside it (again when land is bought: the trees on it are cleared). */
  buildFence(sim) {
    const b = sim.fence, G = new THREE.Group();
    if (this.fenceG) this.scene.remove(this.fenceG);
    this.fenceG = G;
    this.scene.add(G);
    let seed = 11;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const kinds = { tree_round: [], tree_pine: [], bush: [], rock: [] };
    const m4 = (x, z, r, sc) => new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), r), V3(sc, sc, sc));
    // The same trees every time, round the most land there can be; those inside the fence are gone.
    const M = { x0: S.bounds.x0 - 60, x1: S.bounds.x1 + 60, z0: S.bounds.z0 - 60, z1: S.bounds.z1 + 20 };
    for (let i = 0; i < 1700; i++) {
      const x = lerp(M.x0 - 45, M.x1 + 45, rnd()), z = lerp(M.z0 - 45, M.z1 + 35, rnd());
      const r = rnd(), k = rnd(), sc = 0.9 + rnd() * 0.7;
      if (x > b.x0 - 1.5 && x < b.x1 + 1.5 && z > b.z0 - 1.5 && z < b.z1 + 1.5) continue;
      const kind = k < 0.42 ? "tree_round" : k < 0.8 ? "tree_pine" : k < 0.92 ? "bush" : "rock";
      kinds[kind].push(m4(x, z, r * 6.28, sc));
    }
    for (const k in kinds) G.add(this.instances(k, kinds[k]));
    const fence = [];
    for (let z = b.z0 + 1; z < b.z1; z += 2) for (const x of [b.x0, b.x1]) fence.push(new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.PI / 2), V3(1, 1, 1)));
    for (let x = b.x0 + 1; x < b.x1; x += 2) for (const z of [b.z0, b.z1]) fence.push(new THREE.Matrix4().makeTranslation(x, 0, z));
    G.add(this.instances("fence_seg", fence));
  }

  buildScenery() {
    this.scenery = true;
    // The preview of a new site or a plant's new spot, and the ring round what's selected.
    this.ghostMat = new THREE.MeshBasicMaterial({ color: 0x5cff6a, transparent: true, opacity: 0.4, depthWrite: false });
    this.ghost = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.ghostMat);
    this.ghost.rotation.x = -Math.PI / 2;
    this.ghost.visible = false;
    this.ghostRing = new THREE.Mesh(new THREE.RingGeometry(0.82, 1, 40), this.ghostMat);
    this.ghostRing.rotation.x = -Math.PI / 2;
    this.ghostRing.visible = false;
    this.selRing = new THREE.Mesh(new THREE.RingGeometry(0.94, 1, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false }));
    this.selRing.rotation.x = -Math.PI / 2;
    this.selRing.visible = false;
    this.selBox = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([V3(0, 0, 0), V3(1, 0, 0), V3(1, 0, 1), V3(0, 0, 1)]), new THREE.LineBasicMaterial({ color: 0xffffff }));
    this.selBox.visible = false;
    this.scene.add(this.ghost, this.ghostRing, this.selRing, this.selBox);
  }

  /** The office compound (the office and a toilet, which you start with; the fuel tank and a light for trucks; the
   *  workshop), wherever the office stands, on the grass or an old pit's floor. Things that come with what's
   *  bought: more lights, the drill rig. */
  buildExtras(sim) {
    const s = sim.s, o = s.office;
    if (this.extras) this.scene.remove(this.extras);
    const g = this.extras = new THREE.Group();
    this.scene.add(g);
    const c = new THREE.Group();
    c.position.set(o[0], this.y(sim, o[0], o[1]), o[1]);
    g.add(c);
    this.place("office", 0, 0, 0, c);
    this.place("portaloo", 3.2, 0.4, -0.3, c);
    this.place("cone", -2.6, 2.2, 0, c);
    this.place("cone", -3.4, 2.4, 0, c);
    if (s.fleet > 0) {
      this.place("fuel_tank", OFFICE.fuel[0], OFFICE.fuel[1], 0.1, c);
      this.place("light_tower", OFFICE.light[0], OFFICE.light[1], 2.4, c);
    }
    if (s.haulers.length >= 4 && s.fleet > 0) this.place("workshop", OFFICE.workshop[0], OFFICE.workshop[1], 0, c);
    if (s.plant.rate >= 4) {
      this.place("light_tower", 30, -14, 3.0, g);
      this.place("light_tower", -14, 12, 0.7, g);
    }
    this.drill = null;
    if (s.blast > 0) {
      const m = this.place("drill_rig", 0, 0, 0, g);
      this.drill = { m, head: this.part(m, "drill_head"), rod: this.part(m, "drill_rod") };
    }
  }

  /** A heap of dirt: a lumpy cone, scaled by how much is on it. */
  pile(r) {
    const geo = new THREE.ConeGeometry(r, r * 0.75, 14, 4);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i), y = p.getY(i);
      const n = 1 + 0.12 * Math.sin(x * 7.1 + z * 3.3) + 0.08 * Math.cos(z * 9.2 - x * 2.1);
      if (y < r * 0.37) p.setXYZ(i, x * n, y, z * n);
    }
    geo.translate(0, r * 0.375, 0);
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x8a6040 }));
    m.castShadow = true; m.receiveShadow = true;
    m.visible = false;
    m.userData.layer = "";
    return m;
  }

  // ---- Wash plants ---------------------------------------------------------------------------------------------
  /** A wash plant at its level, in its own space (the hopper at 0, 0): a sluice box at first, then a hopper,
   *  conveyors, trommels, screens and sluice runs, more lines, a water tank, a loader, gold rooms. */
  buildPlant(level, rec) {
    const g = new THREE.Group(), P = { g, drums: [], decks: [], belts: [], sprays: [], out: [], loader: null, level, rec };
    const E = -Math.PI / 2, L = plantLayout(level, rec), line = (k) => -k * PLANT.line;
    if (level === 0) {
      this.place("sluice_box", PLANT.byHand0[0], PLANT.byHand0[1] - 0.9, 0, g);
      P.out.push(V3(0, 0.8, PLANT.byHand0[1] - 3.8));
    } else {
      this.place("hopper", 0, 0, E, g);
      for (let k = 0; k < L.lines; k++) {
        const z = line(k), big = L.big;
        if (k > 0) this.conveyor(g, V3(1.3, 1.2, -0.5), V3(2.6, 1.6, z), false, P.belts);
        this.conveyor(g, V3(k ? 2.6 : 1.3, k ? 1.6 : 1.2, z), V3(4.4, 2.75 * big, z), true, P.belts);
        const tr = this.place("trommel", 4.6, z, E, g);
        tr.scale.setScalar(big);
        P.drums.push(this.part(tr, "trommel_drum"));
        P.sprays.push(V3(4.6 + 1.8 * big, 3.1 * big, z));
        let x = 4.6 + 3.6 * big;
        if (level >= 3) {
          const sc = this.place("screen", x + 0.1, z, E, g);
          sc.scale.setScalar(big);
          P.decks.push(this.part(sc, "screen_deck"));
          x += 2.5 * big;
        }
        const runs = level >= 2 ? 2 : 1;
        for (let r = 0; r < runs; r++) {
          const rz = z + (runs > 1 ? (r - 0.5) * 1.1 : 0);
          this.place("sluice_run", x + 0.1, rz, E, g).scale.setScalar(big);
          P.out.push(V3(x + 4.2 * big, 0.6, rz));
        }
      }
      this.place("pump", 3.4, 2.0, 0.2, g);
      if (level >= 2) {
        this.place("water_tank", 7.2, 3.4, 0, g);
        const m = this.place("loader", PLANT.pile[0] + 2, PLANT.pile[1], 0, g);
        P.loader = { m, t: 0, arm: this.part(m, "loader_arm"), bucket: this.part(m, "loader_bucket"), dirt: this.part(m, "loader_dirt"),
          wheels: this.parts(m, (n) => n.includes("_wheel") && !n.includes("hub")) };
      }
    }
    if (rec >= 2) this.place("gold_room", 1.0, 4.6, 0, g);
    if (rec >= 4) this.place("gold_room", 4.4, 4.6, 0, g);
    P.stock = this.pile(2.6);
    P.stock.position.set(PLANT.pile[0], 0, PLANT.pile[1]);
    g.add(P.stock);
    return P;
  }

  /** A conveyor from a to b (belt height), on posts. */
  conveyor(g, a, b, posts = true, belts = []) {
    const d = b.clone().sub(a), len = Math.hypot(d.x, d.z), n = Math.max(1, Math.round(len));
    const yaw = Math.atan2(d.x, d.z) + Math.PI, pitch = Math.atan2(d.y, len);
    for (let i = 0; i < n; i++) {
      const m = this.clone("conveyor");
      m.rotation.order = "YXZ";
      m.rotation.y = yaw;
      m.rotation.x = pitch;
      m.scale.set(1, 1, len / n);
      m.position.copy(a).addScaledVector(d, i / n).add(V3(0, -0.24, 0));
      g.add(m);
      if (posts && i % 2 === 0) {
        const p = this.clone("post"), at = m.position;
        p.position.set(at.x, 0, at.z);
        p.scale.set(1, Math.max(0.2, at.y), 1);
        p.rotation.y = yaw;
        g.add(p);
      }
    }
    belts.push({ a, b });
  }

  syncPlants(sim, dt) {
    const s = sim.s, layer = sim.layer().id;
    s.washers.forEach((w, i) => {
      let P = this.plants[i];
      if (!P || P.level !== s.plant.rate || P.rec !== s.plant.rec) {
        if (P) this.scene.remove(P.g);
        P = this.plants[i] = this.buildPlant(s.plant.rate, s.plant.rec);
        this.scene.add(P.g);
        P.x = null;
      }
      if (P.x !== w.x || P.z !== w.z) {
        P.x = w.x; P.z = w.z;
        P.g.position.set(w.x, 0, w.z);
        this.paintAll = true;
      }
      // Being moved: it drops into place (on the grass, or on the floor of an old pit).
      const mv = w.move > 0 ? w.move / C.plant.move : 0;
      P.g.position.y = this.y(sim, w.x, w.z) + (mv > 0 ? ease(mv) * 3 : 0);
      P.g.visible = true;
      const on = w.feed.t > 1e-6 && !w.move;
      P.on = lerp(P.on || 0, on ? 1 : 0, Math.min(1, dt * 2));
      for (const d of P.drums) if (d) d.rotation.z += dt * 2.2 * P.on;
      for (const d of P.decks) if (d) d.position.y = 1.7 + Math.sin(this.t * 40) * 0.025 * P.on;
      if (this.waterMat) this.waterMat.emissiveIntensity = 0.6 + 0.4 * Math.sin(this.t * 6) * P.on;
      const at = P.g.position;
      if (P.on > 0.5 && P.sprays.length && Math.random() < dt * 6 * P.sprays.length && this.near(at)) {
        const sp = P.sprays[Math.floor(Math.random() * P.sprays.length)];
        this.dust(sp.clone().add(at).add(V3((Math.random() - 0.5) * 2.6, 0, (Math.random() - 0.5) * 0.6)), 1, 0xeaf6ff, 0.45);
      }
      // Lumps riding the belts.
      if (!P.bits && this.models) {
        P.bits = [];
        for (const b of P.belts) for (let k = 0; k < 4; k++) { const m = this.clone("ore"); m.scale.setScalar(1.3); P.g.add(m); P.bits.push({ m, b, k }); }
      }
      if (P.bits) for (const bb of P.bits) {
        bb.m.visible = P.on > 0.3;
        bb.m.position.lerpVectors(bb.b.a, bb.b.b, (this.t * 0.35 + bb.k / 4) % 1).add(V3(0, 0.05, 0));
      }
      // The stockpile.
      const st = w.feed.t / Math.max(1e-6, sim.feedCap());
      P.stock.visible = s.plant.rate > 0 && st > 0.01;
      P.stock.scale.setScalar(0.3 + 0.8 * Math.sqrt(st));
      this.tint(P.stock, layer);
      // The loader shuttles between the stockpile and the hopper while there's something to wash.
      const L = P.loader;
      if (L) {
        if (on || L.t % 1 > 0.02) L.t += dt / 9;
        const t = L.t % 1, pile = PLANT.pile, A = [pile[0] + 2.6, pile[1] - 0.2], M = [pile[0] + 3.6, pile[1] + 1.4], B = [-3.0, 0.3];
        const pt = (q, r, u) => [lerp(q[0], r[0], ease(u)), lerp(q[1], r[1], ease(u))];
        let p, face, arm = -0.2, bucket = 0;
        if (t < 0.15) { p = A; face = Math.atan2(pile[0] - A[0], pile[1] - A[1]); arm = 0.25; bucket = keys([[0, 0.3], [1, -0.4]], t / 0.15); }
        else if (t < 0.35) { p = pt(A, M, (t - 0.15) / 0.2); face = Math.atan2(pile[0] - A[0], pile[1] - A[1]); arm = 0; bucket = -0.5; }
        else if (t < 0.55) { p = pt(M, B, (t - 0.35) / 0.2); face = Math.atan2(B[0] - M[0], B[1] - M[1]); arm = -0.3; bucket = -0.5; }
        else if (t < 0.72) { p = B; face = Math.atan2(-B[0], -B[1]); arm = keys([[0, -0.3], [0.4, -1.0], [1, -1.0]], (t - 0.55) / 0.17); bucket = keys([[0, -0.5], [0.5, -0.5], [0.8, 1.0], [1, 1.0]], (t - 0.55) / 0.17); }
        else if (t < 0.86) { p = pt(B, M, (t - 0.72) / 0.14); face = Math.atan2(-B[0], -B[1]); arm = -0.4; bucket = 0.3; }
        else { p = pt(M, A, (t - 0.86) / 0.14); face = Math.atan2(A[0] - M[0], A[1] - M[1]); arm = 0.1; bucket = 0.3; }
        const before = L.m.position.clone();
        L.m.position.set(p[0], 0, p[1]);
        L.face = turnTo(L.face ?? face, face, dt * 4);
        L.m.rotation.y = L.face;
        if (L.arm) L.arm.rotation.x = arm;
        if (L.bucket) L.bucket.rotation.x = bucket;
        if (L.dirt) L.dirt.visible = t > 0.12 && t < 0.66;
        const mvd = before.distanceTo(L.m.position);
        for (const wh of L.wheels) wh.rotation.x += mvd / 0.55;
      }
    });
    while (this.plants.length > s.washers.length) this.scene.remove(this.plants.pop().g);
  }

  // ---- Every frame ----------------------------------------------------------------------------------------
  sync(sim, dt) {
    this.t += dt;
    this.dt = dt;
    this.build(sim);
    for (const e of sim.events) this.event(sim, e);
    this.syncPlants(sim, dt);
    this.syncGround(sim, dt);
    this.syncSites(sim, dt);
    this.syncCrew(sim, dt);
    this.syncHaulers(sim, dt);
    this.syncDrill(sim, dt);
    this.syncBits(dt);
    this.syncPuffs(dt);
    this.syncCamera(sim, dt);
    this.flash.intensity = Math.max(0, this.flash.intensity - dt * 7);
  }

  tint(m, layer) {
    if (m.userData.layer === layer) return;
    m.userData.layer = layer;
    m.material.color.copy(LAYER_COLOR[layer]).multiplyScalar(0.8);
  }

  /** Each dig site: stakes round it while it's new, its spoil heap. */
  syncSites(sim) {
    const s = sim.s, dry = sim.water().dry;
    if (!this.waterMat2) this.waterMat2 = new THREE.MeshLambertMaterial({ color: 0x3f8fb8, transparent: true, opacity: 0.6, depthWrite: false, emissive: new THREE.Color(0x0d3350) });
    s.sites.forEach((site, i) => {
      let v = this.sites[i];
      const sh = sim.shapes[i];
      if (!v) {
        v = this.sites[i] = { stakes: new THREE.Group(), heap: this.pile(1.5) };
        for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; this.place("stake", sh.x + Math.cos(a) * 1.05, sh.z + Math.sin(a) * 1.05, a, v.stakes); }
        this.scene.add(v.stakes, v.heap);
      }
      v.stakes.visible = sh.D < 0.35 && !site.off;
      const fill = site.heap.t / Math.max(1e-6, sim.heapCap()), at = sim.heap(i);
      v.heap.visible = fill > 0.01 || (sh.D > 0.3 && !site.off);
      // Water on the floor of a flooded pit: the more the pumps fall behind, the higher it stands.
      const fl = sim.flood(i, dry);
      v.wet = lerp(v.wet || 0, fl, 0.05);
      if (v.wet > 0.02) {
        if (!v.water) { v.water = new THREE.Mesh(new THREE.CircleGeometry(1, 40), this.waterMat2); v.water.rotation.x = -Math.PI / 2; this.scene.add(v.water); }
        const floor = this.y(sim, sh.x, sh.z), r = sh.rf + 0.15;
        v.water.visible = true;
        v.water.position.set(sh.x, floor + 0.05 + v.wet * 0.22, sh.z);
        v.water.scale.setScalar(r);
      } else if (v.water) v.water.visible = false;
      v.heap.position.set(at[0], 0, at[1]);
      v.heap.scale.setScalar(0.35 + 0.8 * Math.sqrt(Math.max(fill, 0.08)));
      this.tint(v.heap, layerAt(sh.d).id);
    });
  }

  // ---- Miners ---------------------------------------------------------------------------------------------
  miner(tint) {
    const root = this.clone("miner", tint);
    const p = (n) => this.part(root, n);
    return {
      root, hips: p("miner_hips"), body: p("miner_body"), head: p("miner_head"), sack: p("miner_sack"),
      legL: p("miner_legL"), legR: p("miner_legR"), shinL: p("miner_shinL"), shinR: p("miner_shinR"),
      armL: p("miner_armL"), armR: p("miner_armR"), foreL: p("miner_foreL"), foreR: p("miner_foreR"), hand: p("miner_handR"),
      tool: null, toolName: "", phase: Math.random() * 6, face: 0, seed: Math.random(),
    };
  }

  setTool(m, name) {
    if (m.toolName === name || !m.hand) return;
    if (m.tool) m.hand.remove(m.tool);
    m.tool = this.clone("tool_" + name);
    m.hand.add(m.tool);
    m.toolName = name;
  }

  /** Pose a miner: "walk", "dig", "idle"; carrying shows the sack and changes the walk. */
  pose(m, kind, dt, carrying, speed = 1) {
    const rate = kind === "walk" ? 8.5 * speed : kind === "dig" ? (m.toolName === "jackhammer" || m.toolName === "drill" ? 1 : 1) : 1.6;
    m.phase += dt * rate;
    const r = (o, x, y = 0, z = 0) => { if (o) o.rotation.set(x, y, z); };
    if (m.sack) m.sack.visible = !!carrying;
    if (m.hips) m.hips.position.y = 0.62;
    let toolX = 0;
    if (kind === "walk") {
      const s = Math.sin(m.phase), c = Math.cos(m.phase);
      const lean = carrying ? 0.22 : 0.08;
      r(m.legL, -s * 0.6); r(m.legR, s * 0.6);
      r(m.shinL, Math.max(0, -c) * 0.9 + 0.1); r(m.shinR, Math.max(0, c) * 0.9 + 0.1);
      if (carrying) { r(m.armL, -0.5, 0, 0.25); r(m.armR, -0.5, 0, -0.25); r(m.foreL, -1.5); r(m.foreR, -1.5); }
      else { r(m.armL, s * 0.55, 0, 0.08); r(m.armR, -s * 0.35 - 0.2, 0, -0.08); r(m.foreL, -0.35 + Math.min(0, s) * 0.3); r(m.foreR, -0.5); }
      r(m.body, lean, s * 0.12, 0);
      if (m.hips) { m.hips.position.y = 0.62 + Math.abs(c) * 0.045 - 0.02; m.hips.rotation.set(0, -s * 0.08, s * 0.04); }
      r(m.head, -lean * 0.6, 0, 0);
      toolX = -1.1;
    } else if (kind === "dig") {
      const t = (m.phase % 1 + 1) % 1, tn = m.toolName;
      if (tn === "jackhammer" || tn === "drill") {
        // Hold the machine at the hips and lean on it; it shakes everything.
        const j = Math.sin(this.t * 90 + m.seed * 9) * 0.03;
        if (m.hips) { m.hips.position.y = 0.58 + j * 0.5; m.hips.rotation.set(0, 0, 0); }
        r(m.legL, -0.35, 0, 0.05); r(m.legR, 0.15, 0, -0.05); r(m.shinL, 0.45); r(m.shinR, 0.25);
        r(m.body, 0.35 + j, 0, 0); r(m.head, -0.25 + j, 0, 0);
        r(m.armL, -0.55 + j, 0, -0.25); r(m.armR, -0.55 - j, 0, 0.25); r(m.foreL, -0.7); r(m.foreR, -0.7);
        toolX = 0.55 + 0.35 + 0.7 - 0.6;
      } else if (tn === "pick") {
        // Up over the head, a step into it, and down hard.
        const up = keys([[0, 0], [0.5, 1], [0.62, 1], [0.78, 0], [1, 0]], t);
        const crouch = keys([[0, 0.35], [0.5, 0.05], [0.7, 0.05], [0.8, 0.45], [1, 0.35]], t);
        if (m.hips) { m.hips.position.y = 0.62 - crouch * 0.12; m.hips.rotation.set(0, 0, 0); }
        r(m.legL, -0.35 - crouch * 0.4); r(m.legR, 0.25); r(m.shinL, 0.2 + crouch * 0.7); r(m.shinR, 0.2 + crouch * 0.4);
        r(m.body, lerp(0.55, -0.15, up), 0, 0); r(m.head, lerp(-0.2, 0.1, up));
        r(m.armR, lerp(-0.7, -2.9, up), 0, 0.1); r(m.armL, lerp(-0.6, -2.6, up), 0, -0.1);
        r(m.foreR, lerp(-0.2, -0.6, up)); r(m.foreL, lerp(-0.2, -0.5, up));
        toolX = lerp(-0.6, -0.2, up);
      } else {
        // The shovel: push it in with bent knees, lift, turn and throw the dirt aside, turn back.
        const push = keys([[0, 0], [0.25, 1], [0.38, 1], [0.55, 0.3], [0.75, 0.1], [1, 0]], t);
        const lift = keys([[0, 0], [0.3, 0], [0.5, 1], [0.68, 1.2], [0.85, 0.2], [1, 0]], t);
        const turn = keys([[0, 0], [0.42, 0], [0.62, 0.75], [0.74, 0.8], [0.92, 0.05], [1, 0]], t);
        if (m.hips) { m.hips.position.y = 0.62 - push * 0.14; m.hips.rotation.set(0, turn * 0.25, 0); }
        r(m.legL, -0.45 - push * 0.45); r(m.legR, 0.3 - push * 0.15); r(m.shinL, 0.25 + push * 0.8); r(m.shinR, 0.3 + push * 0.5);
        r(m.body, 0.25 + push * 0.45 - lift * 0.2, turn * 0.6, 0);
        r(m.head, -0.2 - push * 0.2 + lift * 0.1, -turn * 0.3);
        r(m.armR, -0.75 - push * 0.35 - lift * 0.6, 0, -0.05); r(m.armL, -1.0 - push * 0.2 - lift * 0.5, 0, 0.2);
        r(m.foreR, -0.35 + push * 0.15); r(m.foreL, -0.9 + lift * 0.2);
        toolX = 0.15 + push * 0.2 - lift * 0.35;
      }
    } else {
      // Idle: breathe, shift the weight now and then, look about.
      const b = Math.sin(m.phase * 1.3), look = Math.sin(m.phase * 0.37 + m.seed * 6);
      if (m.hips) { m.hips.position.y = 0.62; m.hips.rotation.set(0, 0, Math.sin(m.phase * 0.23) * 0.03); }
      r(m.legL, 0.02); r(m.legR, -0.02); r(m.shinL, 0.04); r(m.shinR, 0.04);
      r(m.body, 0.03 + b * 0.02, 0, 0); r(m.head, b * 0.02, look * 0.5, 0);
      if (carrying) { r(m.armL, -0.4, 0, 0.25); r(m.armR, -0.4, 0, -0.25); r(m.foreL, -1.4); r(m.foreR, -1.4); }
      else { r(m.armL, 0.05 + b * 0.03, 0, 0.1); r(m.armR, -0.25, 0, -0.1); r(m.foreL, -0.15); r(m.foreR, -0.6); }
      toolX = -1.0;
    }
    if (m.tool) { m.tool.rotation.set(toolX, 0, 0); m.tool.visible = !carrying || kind === "dig"; }
  }

  /** Put a miner at (x, z) on the ground, turning smoothly toward `face`. */
  stand(m, sim, x, z, face, dt, k = 10) {
    m.root.position.set(x, this.y(sim, x, z), z);
    m.face = turnTo(m.face, face, dt * k);
    m.root.rotation.y = m.face;
  }

  /** Where the crew of each site stands now: their spots by order of arrival. */
  spots(sim) {
    const out = new Map();
    sim.s.sites.forEach((_, i) => {
      const at = (list) => list.filter((u) => u.site === i && u.s === "dig");
      const w = at(sim.s.workers), e = at(sim.s.exc), b = at(sim.s.big), wh = at(sim.s.wheels);
      const sp = crewSpots(sim.shapes[i], w.length, e.length, b.length, wh.length);
      w.forEach((u, k) => out.set(u, sp.workers[k]));
      e.forEach((u, k) => out.set(u, sp.excavators[k]));
      b.forEach((u, k) => out.set(u, sp.big[k]));
      wh.forEach((u, k) => out.set(u, sp.wheel[k]));
    });
    return out;
  }

  syncCrew(sim, dt) {
    const s = sim.s, tool = TOOL[s.tools], spots = this.spots(sim), tier = sim.excTier();
    // Workers.
    while (this.workers.length < s.workers.length) {
      const hats = ["#ffd23a", "#ffffff", "#ffd23a", "#ff8a3a", "#ffd23a", "#9fd3ff"];
      const m = this.miner({ paint: "#f28a1e", hat: hats[this.workers.length % hats.length] });
      this.scene.add(m.root);
      this.workers.push(m);
    }
    let digT = this.digT = (this.digT || 0) - dt;
    s.workers.forEach((u, i) => {
      const m = this.workers[i], sp = spots.get(u);
      this.setTool(m, tool);
      if (sp) {
        this.stand(m, sim, sp[0], sp[1], sp[2], dt);
        const st = sim.status(u.site), working = st === "dig" || st === "widen";
        this.pose(m, working ? "dig" : "idle", dt, false);
        if (working && digT <= 0 && this.near(m.root.position)) {
          digT = this.digT = 0.12;
          this.burst(m.root.position.clone().add(V3(Math.sin(sp[2]) * 0.7, 0.1, Math.cos(sp[2]) * 0.7)), layerAt(sim.shapes[u.site].d).id, 2, 2.2);
        }
        return;
      }
      const p = path(u.pts), a = along(p, p.len * clamp(u.t / u.dur, 0, 1));
      const moving = p.len > 0.01 && (u.s === "go" || u.s === "home") && u.t < u.dur;
      this.stand(m, sim, a.x, a.z, moving ? Math.atan2(a.dx, a.dz) : m.face, dt);
      this.pose(m, moving ? "walk" : "idle", dt, false, C.worker.walk / 3);
    });
    // Excavators.
    while (this.exc.length < s.exc.length) {
      const m = this.clone("excavator");
      this.scene.add(m);
      this.exc.push({ root: m, house: this.part(m, "exc_house"), boom: this.part(m, "exc_boom"), stick: this.part(m, "exc_stick"), bucket: this.part(m, "exc_bucket"),
        tracks: this.parts(m, (n) => n.includes("track")), yaw: 0, last: 0, pop: 0, phase: Math.random(), face: 0 });
    }
    s.exc.forEach((u, i) => {
      const v = this.exc[i], sp = spots.get(u);
      v.pop = Math.min(1, v.pop + dt * 2);
      v.root.scale.setScalar(tier.scale * (0.6 + 0.4 * ease(v.pop)));
      let x, z, face, working = false;
      if (sp) { [x, z, face] = sp; const st = sim.status(u.site); working = st === "dig" || st === "widen"; }
      else {
        const p = path(u.pts), a = along(p, p.len * clamp(u.t / u.dur, 0, 1));
        x = a.x; z = a.z; face = p.len > 0.01 && u.t < u.dur ? Math.atan2(a.dx, a.dz) : v.face;
      }
      v.face = turnTo(v.face, face, dt * 3);
      v.root.position.set(x, this.y(sim, x, z), z);
      v.root.rotation.y = v.face;
      if (working) v.phase += dt / (C.excavator.cycle * sim.hard(u.site));
      const f = working ? v.phase % 1 : 0.42;
      // Dig the wall in front, swing toward the heap, dump, swing back.
      const heap = sim.heap(u.site >= 0 ? u.site : 0) || [x, z];
      const want = wrap(Math.atan2(heap[0] - x, heap[1] - z) - v.face);
      const swing = keys([[0, 0], [0.3, 0], [0.48, 1], [0.66, 1], [0.9, 0], [1, 0]], f);
      v.yaw = working ? want * swing : turnTo(v.yaw, 0, dt * 2);
      if (v.house) v.house.rotation.y = v.yaw;
      if (v.boom) v.boom.rotation.x = keys([[0, -0.15], [0.12, 0.28], [0.28, 0.18], [0.42, -0.35], [0.58, -0.25], [0.8, -0.3], [1, -0.15]], f);
      if (v.stick) v.stick.rotation.x = keys([[0, -0.45], [0.12, -0.6], [0.28, 0.25], [0.42, 0.35], [0.56, -0.2], [0.66, -0.25], [1, -0.45]], f);
      if (v.bucket) v.bucket.rotation.x = keys([[0, -0.6], [0.12, -0.7], [0.28, 1.1], [0.48, 1.2], [0.6, -1.0], [0.68, -1.0], [0.85, -0.5], [1, -0.6]], f);
      const near = working && this.near(v.root.position);
      if (near && v.last < 0.14 && f >= 0.14) this.dust(v.root.position.clone().add(V3(Math.sin(v.face) * 2.2, 0.3, Math.cos(v.face) * 2.2)), 3, 0x9c7a55, 0.8);
      if (near && v.last < 0.58 && f >= 0.58) {
        const a = v.face + v.yaw, at = v.root.position.clone().add(V3(Math.sin(a) * 2.6, 1.6, Math.cos(a) * 2.6));
        this.burst(at, layerAt(sim.shapes[u.site].d).id, 6, 1.2);
        this.dust(at, 2, 0x9c7a55, 0.6);
      }
      v.last = f;
    });
    this.syncBig(sim, dt, spots);
  }

  /** Where a machine is and which way it faces: its spot on a site's floor, or along its way there. */
  machineAt(v, u, sp, sim, dt, turn) {
    let x, z, face, working = false;
    if (sp) { [x, z, face] = sp; const st = sim.status(u.site); working = st === "dig" || st === "widen" || st === "blocked"; }
    else {
      const p = path(u.pts), a = along(p, p.len * clamp(u.t / u.dur, 0, 1));
      x = a.x; z = a.z; face = p.len > 0.01 && u.t < u.dur ? Math.atan2(a.dx, a.dz) : v.face;
    }
    v.face = turnTo(v.face, face, dt * turn);
    v.root.position.set(x, this.y(sim, x, z), z);
    v.root.rotation.y = v.face;
    return working;
  }

  /** The mining shovels (a backhoe, a face shovel, an electric face shovel) and the bucket wheels. */
  syncBig(sim, dt, spots) {
    const s = sim.s, B = C.big.models, NAMES = ["backhoe", "shovel", "eshovel"], PRE = ["bh", "fs", "es"];
    while (this.big.length < s.big.length) {
      const u = s.big[this.big.length], name = NAMES[u.m] || NAMES[0], pre = PRE[u.m] || PRE[0], m = this.clone(name);
      this.scene.add(m);
      this.big.push({ root: m, m: u.m, house: this.part(m, pre + "_house"), boom: this.part(m, pre + "_boom"), stick: this.part(m, pre + "_stick"),
        bucket: this.part(m, pre + "_bucket"), yaw: 0, last: 0, pop: 0, phase: Math.random(), face: 0 });
    }
    s.big.forEach((u, i) => {
      const v = this.big[i], sp = spots.get(u), M = B[u.m] || B[0];
      v.pop = Math.min(1, v.pop + dt * 1.5);
      v.root.scale.setScalar(M.scale * (0.6 + 0.4 * ease(v.pop)));
      const working = this.machineAt(v, u, sp, sim, dt, 1.5) && sim.status(u.site) !== "blocked";
      if (working) v.phase += dt / (M.cycle * sim.hard(u.site));
      const f = working ? v.phase % 1 : 0.9;
      const heap = u.site >= 0 ? sim.heap(u.site) : null;
      const want = heap ? wrap(Math.atan2(heap[0] - v.root.position.x, heap[1] - v.root.position.z) - v.face) : 0;
      let swing, dumpAt;
      if (u.m === 0) {
        // The backhoe digs like the excavator: down in front, curl, lift, swing, dump, swing back.
        swing = keys([[0, 0], [0.3, 0], [0.48, 1], [0.66, 1], [0.9, 0], [1, 0]], f);
        if (v.boom) v.boom.rotation.x = keys([[0, -0.15], [0.12, 0.25], [0.28, 0.16], [0.42, -0.3], [0.58, -0.22], [0.8, -0.28], [1, -0.15]], f);
        if (v.stick) v.stick.rotation.x = keys([[0, -0.45], [0.12, -0.6], [0.28, 0.25], [0.42, 0.35], [0.56, -0.2], [0.66, -0.25], [1, -0.45]], f);
        if (v.bucket) v.bucket.rotation.x = keys([[0, -0.6], [0.12, -0.7], [0.28, 1.1], [0.48, 1.2], [0.6, -1.0], [0.68, -1.0], [0.85, -0.5], [1, -0.6]], f);
        dumpAt = 0.58;
      } else {
        // A face shovel pushes its bucket up the face in front, swings, opens it, swings back and lowers.
        swing = keys([[0, 0], [0.36, 0], [0.5, 1], [0.64, 1], [0.86, 0], [1, 0]], f);
        if (v.boom) v.boom.rotation.x = keys([[0, 0.12], [0.34, -0.22], [0.5, -0.18], [0.64, -0.18], [0.86, 0.05], [1, 0.12]], f);
        if (v.stick) v.stick.rotation.x = keys([[0, 0.4], [0.34, -0.55], [0.5, -0.35], [0.64, -0.35], [0.86, 0.25], [1, 0.4]], f);
        if (v.bucket) v.bucket.rotation.x = keys([[0, 0.25], [0.3, -0.35], [0.5, -0.45], [0.56, 0.9], [0.66, 0.9], [0.8, 0.2], [1, 0.25]], f);
        dumpAt = 0.56;
      }
      v.yaw = working ? want * swing : turnTo(v.yaw, 0, dt * 2);
      if (v.house) v.house.rotation.y = v.yaw;
      const near = working && this.near(v.root.position), k = M.scale;
      if (near && v.last < 0.16 && f >= 0.16) this.dust(v.root.position.clone().add(V3(Math.sin(v.face) * 4.5 * k, 0.5, Math.cos(v.face) * 4.5 * k)), 5, 0x9c7a55, 1.4);
      if (near && v.last < dumpAt && f >= dumpAt) {
        const a = v.face + v.yaw, at = v.root.position.clone().add(V3(Math.sin(a) * 5 * k, 3.2 * k, Math.cos(a) * 5 * k));
        this.burst(at, layerAt(sim.shapes[u.site].d).id, 12, 2);
        this.dust(at, 4, 0x9c7a55, 1.2);
      }
      v.last = f;
    });
    // Bucket wheels: the house slews to and fro along the wall, the wheel turns, dirt flies off it.
    while (this.wheels.length < s.wheels.length) {
      const m = this.clone("bucketwheel");
      this.scene.add(m);
      this.wheels.push({ root: m, house: this.part(m, "bw_house"), boom: this.part(m, "bw_boom"), wheel: this.part(m, "bw_wheel"),
        yaw: 0, pop: 0, phase: Math.random() * 6, spin: 0, face: 0, dirtT: 0 });
    }
    s.wheels.forEach((u, i) => {
      const v = this.wheels[i], sp = spots.get(u);
      v.pop = Math.min(1, v.pop + dt);
      v.root.scale.setScalar(C.wheel.scale * (0.6 + 0.4 * ease(v.pop)));
      let working = this.machineAt(v, u, sp, sim, dt, 0.8);
      if (working) {
        const wb = sim.next(u.site).mode === "widen" ? sim.blocker(u.site) : sim.wideBlocker(u.site);
        working = !wb && sim.s.sites[u.site].heap.t < sim.heapCap() - 1e-6;
      }
      if (working) { v.phase += dt * 0.45; v.spin += dt * 1.1; }
      v.yaw = working ? Math.sin(v.phase) * 0.5 : turnTo(v.yaw, 0, dt * 0.6);
      if (v.house) v.house.rotation.y = v.yaw;
      if (v.boom) v.boom.rotation.x = working ? Math.sin(v.phase * 0.5) * 0.05 : 0;
      if (v.wheel) v.wheel.rotation.x = -v.spin;
      v.dirtT -= dt;
      if (working && v.dirtT <= 0 && this.near(v.root.position)) {
        v.dirtT = 0.35;
        const a = v.face + v.yaw, at = v.root.position.clone().add(V3(Math.sin(a) * 10.5, 4.6, Math.cos(a) * 10.5));
        this.burst(at, layerAt(sim.shapes[u.site].d).id, 4, 1.6);
        this.dust(at, 1, 0x9c7a55, 1.4);
      }
    });
  }

  // ---- Trucks ---------------------------------------------------------------------------------------------
  /** The truck models for the fleet's tier: a tipper, an articulated hauler (two halves) or a rigid hauler. */
  truckModel(kind) {
    const T = TRUCK[kind];
    const v = { kind, T };
    if (kind === "hauler") {
      v.front = this.clone("hauler_front"); v.rear = this.clone("hauler_rear");
      this.scene.add(v.front, v.rear);
      v.body = this.part(v.rear, "hauler_body"); v.dirt = this.part(v.rear, "hauler_dirt");
      v.wheels = [...this.parts(v.front, (n) => n.includes("_wheel") && !n.includes("hub")), ...this.parts(v.rear, (n) => n.includes("_wheel") && !n.includes("hub"))];
      v.front.rotation.order = v.rear.rotation.order = "YXZ";
    } else {
      v.front = this.clone(T.model);
      this.scene.add(v.front);
      v.body = this.part(v.front, T.model + "_body"); v.dirt = this.part(v.front, T.model + "_dirt");
      v.wheels = this.parts(v.front, (n) => n.includes("_wheel") && !n.includes("hub"));
      v.front.rotation.order = "YXZ";
    }
    if (v.dirt) v.dirt.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); v.dirtMat = o.material; } });
    return v;
  }

  /** A wheelbarrow is a worker with a sack; trucks are the fleet's model. */
  haulerModel(kind, tier) {
    if (kind === "barrow") {
      const m = this.miner({ paint: "#3fb24a", hat: "#ffd23a" });
      this.scene.add(m.root);
      return { kind, man: m, scale: tier.scale };
    }
    const v = this.truckModel(kind);
    v.scale = tier.scale;
    v.front.scale.setScalar(tier.scale);
    if (v.rear) v.rear.scale.setScalar(tier.scale);
    v.spin = 0; v.h = null; v.hr = null; v.tilt = 0; v.dust = 0;
    return v;
  }
  dropHauler(v) {
    if (!v) return;
    if (v.man) this.scene.remove(v.man.root);
    if (v.front) this.scene.remove(v.front);
    if (v.rear) this.scene.remove(v.rear);
  }

  syncHaulers(sim, dt) {
    const s = sim.s, tier = sim.tier(), kind = tier.model;
    for (let i = 0; i < this.haulers.length; i++) {
      const v = this.haulers[i];
      if (v && (v.kind !== kind || v.scale !== tier.scale)) { this.dropHauler(v); this.haulers[i] = null; }
    }
    s.haulers.forEach((h, i) => {
      let v = this.haulers[i];
      if (!v) v = this.haulers[i] = this.haulerModel(kind, tier);
      const p = path(h.pts), f = clamp(h.t / h.dur, 0, 1), a = along(p, p.len * f), x = a.x, z = a.z;
      const loaded = h.load.t > 0;
      const site = s.sites[h.site], layer = site ? layerAt(sim.shapes[h.site].d).id : sim.layer().id;
      if (v.man) {
        const moving = p.len > 0.01 && (h.s === "go" || h.s === "haul");
        this.setTool(v.man, "shovel");
        this.stand(v.man, sim, x, z, moving ? Math.atan2(a.dx, a.dz) : v.man.face, dt);
        this.pose(v.man, moving ? "walk" : "idle", dt, loaded || h.s === "load", C.hauler.tiers[0].speed / 3);
        if (v.man.tool) v.man.tool.visible = false;
        return;
      }
      const reverse = h.s === "back";
      const w = s.washers[h.w] || s.washers[0];
      let want = Math.atan2(a.dx, a.dz);
      if (reverse) want = Math.atan2(PLANT.turn[0] - PLANT.tip[0], PLANT.turn[1] - PLANT.tip[1]);
      if (p.len < 0.01) want = v.h ?? want;
      if (v.h === null) { v.h = want; v.hr = want; v.x = x; v.z = z; }
      const moved = Math.hypot(x - v.x, z - v.z);
      if (moved > 5) { v.h = want; v.hr = want; }
      v.h = turnTo(v.h, want, reverse ? dt * 2.2 : Math.min(1, moved * 0.9 + dt * 0.5));
      v.hr = turnTo(v.hr, v.h, Math.min(1, moved / 2.2));
      v.spin += (reverse ? -moved : moved) / (v.T.r * tier.scale);
      v.x = x; v.z = z;
      const Lw = 1.4 * tier.scale, hx = Math.sin(v.h), hz = Math.cos(v.h);
      const yF = this.y(sim, x + hx * Lw, z + hz * Lw), yR = this.y(sim, x - hx * Lw, z - hz * Lw), y = (yF + yR) / 2;
      const pitch = -Math.atan2(yF - yR, 2 * Lw);
      if (kind === "hauler") {
        v.front.position.set(x, y, z); v.front.rotation.set(pitch, v.h, 0);
        v.rear.position.set(x, y, z); v.rear.rotation.set(pitch, v.hr, 0);
      } else {
        const back = v.T.half * tier.scale;
        v.front.position.set(x - hx * back, y, z - hz * back); v.front.rotation.set(pitch, v.h, 0);
      }
      for (const wh of v.wheels) wh.rotation.x = v.spin;
      // The load, and tipping it.
      let fill = loaded ? h.load.t / sim.payload() : h.s === "load" ? f : 0, tilt = 0;
      if (h.s === "dump") { tilt = keys([[0, 0], [0.35, 1], [0.75, 1], [1, 0]], f); fill *= 1 - clamp((f - 0.2) / 0.45, 0, 1); }
      if (v.body) v.body.rotation.x = -tilt * 0.95;
      if (v.dirt) { v.dirt.visible = fill > 0.02; v.dirt.scale.set(1, Math.max(0.05, fill), 0.6 + 0.4 * fill); }
      if (v.dirtMat && v.dirtMat.userData.layer !== layer) { v.dirtMat.userData.layer = layer; v.dirtMat.color.copy(LAYER_COLOR[layer]).multiplyScalar(0.8); }
      // Dust off the road (less once the road is watered).
      v.dust -= dt;
      if (moved / Math.max(dt, 1e-3) > 2 && v.dust <= 0 && this.near(V3(x, y, z))) {
        v.dust = s.road >= 2 ? 0.6 : 0.22;
        this.dust(V3(x - hx * 2.4 * tier.scale, y + 0.3, z - hz * 2.4 * tier.scale), 1, 0xc8a77a, 0.5 + 0.2 * tier.scale);
      }
      if (h.s === "dump" && f > 0.3 && f < 0.6 && Math.random() < dt * 8) { const pp = local(w, PLANT.pile); this.dust(V3(pp[0], this.y(sim, pp[0], pp[1]) + 1, pp[1]), 1, 0xb08d65, 1.2); }
    });
    while (this.haulers.length > s.haulers.length) this.dropHauler(this.haulers.pop());
  }

  /** The drill rig: on a bench of the deepest site once there's blasting, up and down, the rod turning. */
  syncDrill(sim, dt) {
    if (!this.drill) return;
    const i = sim.deepest(), sh = sim.shapes[i];
    if (!sh) { this.drill.m.visible = false; return; }
    const a = sh.seed + Math.PI, r = Math.max(0.5, sh.rf - 0.8), x = sh.x + Math.cos(a) * r, z = sh.z + Math.sin(a) * r;
    this.drill.m.visible = true;
    this.drill.m.position.set(x, this.y(sim, x, z), z);
    this.drill.m.rotation.y = Math.atan2(-Math.cos(a), -Math.sin(a));
    const c = (this.t / 7) % 1;
    if (this.drill.head) this.drill.head.position.y = 3.6 - keys([[0, 0], [0.7, 2.2], [0.85, 2.2], [1, 0]], c);
    if (this.drill.rod) this.drill.rod.rotation.y += dt * (c < 0.7 ? 14 : 0);
    if (c < 0.7 && Math.random() < dt * 3 && this.near(this.drill.m.position)) this.dust(this.drill.m.position.clone().add(V3(0, 0.2, 0)), 1, 0xb8a58a, 0.5);
  }

  // ---- Events: dirt flying, blasts, cash, plants moving ---------------------------------------------------
  event(sim, e) {
    const s = sim.s;
    if (e.type === "dump") {
      const w = s.washers[e.w] || s.washers[0], p = local(w, e.hand ? (s.plant.rate ? PLANT.byHand : PLANT.byHand0) : PLANT.pile);
      this.burst(V3(p[0], this.y(sim, p[0], p[1]) + (e.hand ? 1.2 : 1.8), p[1]), sim.layer().id, e.hand ? 3 : 10, e.hand ? 1.5 : 2.5);
    } else if (e.type === "blast") {
      const sh = sim.shapes[e.site];
      if (!sh) return;
      const a = sh.seed + 2, r = Math.max(0.5, sh.rf - 0.6), x = sh.x + Math.cos(a) * r, z = sh.z + Math.sin(a) * r, c = V3(x, this.y(sim, x, z) + 0.3, z);
      this.burst(c, layerAt(sh.d).id, 20, 7);
      for (let i = 0; i < 8; i++) this.dust(c.clone().add(V3((Math.random() - 0.5) * 4, Math.random(), (Math.random() - 0.5) * 2)), 1, 0xb59a7a, 2.4);
      this.flash.position.copy(c).add(V3(0, 2, 0));
      this.flash.intensity = 5;
      if (this.near(c)) this.shake = 0.6;
    } else if (e.type === "cash") {
      const P = this.plants.find((p) => p && p.on > 0.3) || this.plants[0];
      if (!P) return;
      const out = P.out[Math.floor(Math.random() * P.out.length)] || V3(0, 1, 0);
      this.floating.push({ at: out.clone().add(P.g.position).add(V3(0, 1.4, 0)), t: 0, text: "+$" + fmt(e.amount), big: e.amount > s.cash * 0.1 });
      if (this.floating.length > 12) this.floating.shift();
    } else if (e.type === "move") {
      const w = s.washers[e.w], puff = (x, z) => this.dust(V3(x, this.y(sim, x, z) + 0.4, z), 1, 0xc8a77a, 1.6);
      if (e.from) for (let i = 0; i < 6; i++) puff(e.from[0] + (Math.random() - 0.5) * 5, e.from[1] + (Math.random() - 0.5) * 4);
      if (w) for (let i = 0; i < 6; i++) puff(w.x + (Math.random() - 0.5) * 5, w.z + (Math.random() - 0.5) * 4);
    } else if (e.type === "office") {
      const puff = (x, z) => this.dust(V3(x, this.y(sim, x, z) + 0.4, z), 1, 0xc8a77a, 1.8);
      for (const at of [e.from, s.office]) for (let i = 0; i < 8; i++) puff(at[0] + (Math.random() - 0.5) * 10, at[1] + (Math.random() - 0.5) * 6);
    } else if (e.type === "site") {
      const sh = sim.shapes[e.i];
      if (sh) for (let i = 0; i < 4; i++) this.dust(V3(sh.x + (Math.random() - 0.5) * 2, 0.3, sh.z + (Math.random() - 0.5) * 2), 1, 0xc8a77a, 1);
    }
  }

  near(p) { return p.distanceTo(this.camTarget) < (this.zoomK > 0.5 ? 70 : 34); }

  oreMat(layer) {
    this._ore = this._ore || {};
    if (!this._ore[layer]) {
      const src = this.models && this.models.ore && this.models.ore.getObjectByProperty("isMesh", true);
      const m = src ? src.material.clone() : new THREE.MeshLambertMaterial();
      m.color.copy(LAYER_COLOR[layer]).multiplyScalar(0.85);
      this._ore[layer] = m;
    }
    return this._ore[layer];
  }

  burst(at, layer, n, speed) {
    if (!this.models || !this.near(at)) return;
    const mat = this.oreMat(layer);
    for (let i = 0; i < n; i++) {
      let b = this.bits.find((x) => !x.live);
      if (!b) {
        if (this.bits.length > 90) return;
        const m = this.clone("ore");
        this.scene.add(m);
        b = { m, live: false, v: V3(0, 0, 0) };
        this.bits.push(b);
      }
      b.m.traverse((o) => { if (o.isMesh) o.material = mat; });
      b.live = true; b.y0 = at.y - 0.2;
      b.m.visible = true;
      b.m.position.copy(at);
      const a = Math.random() * Math.PI * 2, up = speed * (0.5 + Math.random() * 0.5);
      b.v.set(Math.cos(a) * speed * 0.35 * Math.random(), up, Math.sin(a) * speed * 0.35 * Math.random());
      b.m.scale.setScalar(0.7 + Math.random() * 0.6);
    }
  }

  syncBits(dt) {
    for (const b of this.bits) {
      if (!b.live) continue;
      b.v.y -= 14 * dt;
      b.m.position.addScaledVector(b.v, dt);
      b.m.rotation.x += dt * 6; b.m.rotation.z += dt * 4;
      if (b.m.position.y < b.y0 && b.v.y < 0) { b.live = false; b.m.visible = false; }
    }
  }

  /** Dust: soft sprites that rise, grow and fade. */
  dust(at, n, color, size) {
    for (let i = 0; i < n; i++) {
      let p = this.puffs.find((x) => !x.live);
      if (!p) {
        if (this.puffs.length > 120) return;
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.puffTex, transparent: true, depthWrite: false, fog: true }));
        this.scene.add(sp);
        p = { sp, live: false };
        this.puffs.push(p);
      }
      p.live = true; p.t = 0; p.life = 1.2 + Math.random() * 0.8; p.size = size * (0.7 + Math.random() * 0.6);
      p.sp.material.color.set(color);
      p.sp.position.copy(at).add(V3((Math.random() - 0.5) * 0.5, 0, (Math.random() - 0.5) * 0.5));
      p.vy = 0.4 + Math.random() * 0.5;
      p.sp.visible = true;
    }
  }

  syncPuffs(dt) {
    for (const p of this.puffs) {
      if (!p.live) continue;
      p.t += dt;
      const k = p.t / p.life;
      if (k >= 1) { p.live = false; p.sp.visible = false; continue; }
      p.sp.position.y += p.vy * dt;
      p.sp.scale.setScalar(p.size * (0.6 + k * 1.2));
      p.sp.material.opacity = 0.55 * (1 - k);
    }
  }

  // ---- Showing what's picked, and what would go where ----------------------------------------------------------
  /** Select a site (ring on its rim) or a plant (box round it), or nothing. */
  select(sim, sel) {
    if (!this.selRing) return;
    this.selRing.visible = false; this.selBox.visible = false;
    if (!sel) return;
    if (sel.kind === "site" && sim.shapes[sel.i]) {
      const sh = sim.shapes[sel.i], r = Math.max(1.4, sh.rf + 0.6);
      this.selRing.visible = true;
      this.selRing.position.set(sh.x, this.y(sim, sh.x, sh.z) + 0.12, sh.z);
      this.selRing.scale.setScalar(r);
      this.selRing.material.opacity = 0.6 + 0.3 * Math.sin(this.t * 5);
    } else if ((sel.kind === "washer" && sim.s.washers[sel.i]) || sel.kind === "office") {
      const at = sel.kind === "office" ? { x: sim.s.office[0], z: sim.s.office[1] } : sim.s.washers[sel.i];
      const r = sel.kind === "office" ? sim.officeRect() : sim.rect(sel.i), m = 0.6, y = this.y(sim, at.x, at.z) + 0.1;
      const p = this.selBox.geometry.attributes.position;
      p.setXYZ(0, r.x0 - m, y, r.z0 - m); p.setXYZ(1, r.x1 + m, y, r.z0 - m); p.setXYZ(2, r.x1 + m, y, r.z1 + m); p.setXYZ(3, r.x0 - m, y, r.z1 + m);
      p.needsUpdate = true;
      this.selBox.geometry.computeBoundingSphere();
      this.selBox.visible = true;
    }
  }

  /** The preview of a new site (a ring), or of a plant or the office at a new spot (its footprint), green when it
   *  fits. */
  preview(sim, g) {
    if (!this.ghost) return;
    this.ghost.visible = false; this.ghostRing.visible = false;
    if (!g) return;
    this.ghostMat.color.set(g.ok ? 0x5cff6a : 0xff5a3c);
    if (g.kind === "site") {
      this.ghostRing.visible = true;
      this.ghostRing.position.set(g.x, this.y(sim, g.x, g.z) + 0.1, g.z);
      this.ghostRing.scale.setScalar(1.3);
    } else {
      const r = g.kind === "office" ? officeRect([g.x, g.z]) : plantRect({ x: g.x, z: g.z }, sim.s.plant.rate, sim.s.plant.rec);
      // On the highest ground under it, so it shows over a slope too (on a level floor, that's the floor).
      const y = Math.max(...[[r.x0, r.z0], [r.x1, r.z0], [r.x0, r.z1], [r.x1, r.z1], [g.x, g.z]].map(([x, z]) => this.y(sim, x, z)));
      this.ghost.visible = true;
      this.ghost.position.set((r.x0 + r.x1) / 2, y + 0.09, (r.z0 + r.z1) / 2);
      this.ghost.scale.set(r.x1 - r.x0, r.z1 - r.z0, 1);
    }
  }

  // ---- Camera ---------------------------------------------------------------------------------------------
  resize(w, h) {
    this.w = w; this.h = h;
    this.gl.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.gl.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  /** How far back the camera sits to show `across` metres across the screen. */
  distFor(across) {
    const hfov = 2 * Math.atan(Math.tan(this.camera.fov * Math.PI / 360) * this.camera.aspect);
    return across / 2 / Math.tan(hfov / 2);
  }

  /** Drag the ground under a finger by (dx, dy) pixels. */
  pan(dx, dy) {
    const k = 2 * (this.dist || 30) * Math.tan(this.camera.fov * Math.PI / 360) / (this.h || 800);
    const b = this.fence || S.bounds;
    this.camTarget.x = clamp(this.camTarget.x - dx * k, b.x0, b.x1);
    this.camTarget.z = clamp(this.camTarget.z - dy * k / Math.sin(this.pitch || 1), b.z0 + 4, b.z1);
  }

  /** Look at (x, z). */
  lookAt(x, z) { this.goTo = V3(x, 0, z); }

  syncCamera(sim, dt) {
    this.fence = sim.fence;
    this.zoomK = lerp(this.zoomK, this.zoom, Math.min(1, dt * 3));
    const portrait = this.w < this.h;
    const close = this.distFor(portrait ? 22 : 38), far = this.distFor(portrait ? 72 : 110);
    const d = lerp(Math.max(18, Math.min(42, close)), Math.max(44, Math.min(140, far)), this.zoomK);
    if (this.goTo) {
      this.camTarget.lerp(this.goTo, Math.min(1, dt * 4));
      if (this.camTarget.distanceTo(this.goTo) < 0.1) this.goTo = null;
    }
    const pitch = this.pitch = lerp(0.98, 1.05, this.zoomK);
    this.dist = d;
    this.scene.fog.near = d * 1.1 + 30;
    this.scene.fog.far = d * 2.6 + 90;
    this.camera.position.set(this.camTarget.x, this.camTarget.y + Math.sin(pitch) * d, this.camTarget.z + Math.cos(pitch) * d);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      const k = this.shake * 0.5;
      this.camera.position.x += (Math.random() - 0.5) * k; this.camera.position.y += (Math.random() - 0.5) * k;
    }
    this.camera.lookAt(this.camTarget);
    const span = clamp(d * 0.85, 18, 75), sc = this.sun.shadow.camera;
    if (Math.abs(sc.right - span) > 0.5) { sc.left = -span; sc.right = span; sc.top = span; sc.bottom = -span; sc.far = 140; sc.updateProjectionMatrix(); }
    this.sun.position.set(this.camTarget.x - 10, 34, this.camTarget.z + 14);
    this.sun.target.position.copy(this.camTarget);
  }

  /** The point on the ground under a screen position (CSS pixels), or null. */
  groundAt(px, py) {
    if (!this.ground) return null;
    this.ray.setFromCamera({ x: (px / this.w) * 2 - 1, y: -(py / this.h) * 2 + 1 }, this.camera);
    const hit = this.ray.intersectObject(this.ground, false)[0];
    return hit ? [hit.point.x, hit.point.z] : null;
  }

  /** Screen position (CSS pixels) of a world point, or null when it's behind the camera. */
  project(p) {
    const v = p.clone().project(this.camera);
    if (v.z > 1) return null;
    return [(v.x + 1) / 2 * this.w, (1 - v.y) / 2 * this.h];
  }

  draw(dt) {
    this.gl.render(this.scene, this.camera);
    for (const f of this.floating) f.t += dt;
    this.floating = this.floating.filter((f) => f.t < 1.4);
  }
}

export function fmt(n) {
  n = Math.floor(n);
  if (n < 10000) return n.toLocaleString("en-US");
  const units = [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]];
  for (const [u, s] of units) if (n >= u) { const x = n / u; return (x < 100 ? x.toFixed(x < 10 ? 2 : 1) : Math.floor(x)) + s; }
  return String(n);
}
