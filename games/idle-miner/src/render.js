// Idle Miner: the 3D scene (three.js r128, the global THREE, with GLTFLoader for the Blender models).
// It reads the simulation every frame and draws it: the ground as one height map (grass, the yard, the pit with
// its benches and ramp, the roads), the models from blender/idle-miner/models.py (miners, excavators, trucks,
// the wash plant, buildings, trees), dirt flying and dust, and the camera. Labels are HTML, drawn by game.js.
import { CONFIG } from "./config.js";
import { layerAt } from "./sim.js";
import {
  pitShape, height, rimDist, onRamp, minerSpot, excavatorSpot, muckAt, loadSpot, roadPoints, truckPaths, path, along, dist,
} from "./site.js";

const C = CONFIG, S = C.site;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const ease = (t) => t * t * (3 - 2 * t);
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const turnTo = (a, b, k) => a + wrap(b - a) * clamp(k, 0, 1);
const LAYER_COLOR = Object.fromEntries(C.layers.map((l) => [l.id, new THREE.Color(l.color)]));
const TOOL = C.tools.name;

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
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.5, 200);
    this.camTarget = V3(3, 0, 0);
    this.zoom = 0;                     // 0: close to you, 1: the whole site
    this.zoomK = 0;
    this.shake = 0;
    this.t = 0;
    this.models = null;
    this.floating = [];                // "+$12" texts, drawn as labels by game.js
    this.bits = [];                    // flying lumps of dirt
    this.puffs = [];                   // dust
    this.workers = [];
    this.exc = [];
    this.trucks = [];
    this.key = {};                     // what the scene was last built for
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
  /** The height map: fine around the pit, coarser further out. Built once; heights and colours change. */
  buildGround() {
    const axis = (a, b, f0, f1, fine, coarse) => {
      const out = [];
      for (let x = a; x < f0; x += coarse) out.push(x);
      for (let x = f0; x < f1; x += fine) out.push(x);
      for (let x = f1; x <= b + 1e-6; x += coarse) out.push(x);
      return out;
    };
    const b = S.bounds;
    this.gx = axis(b.x0 - 6, b.x1 + 6, -17, 17, 0.3, 0.7);
    this.gz = axis(b.z0 - 6, b.z1 + 6, -17, 17, 0.3, 0.7);
    const nx = this.gx.length, nz = this.gz.length;
    const pos = new Float32Array(nx * nz * 3), col = new Float32Array(nx * nz * 3), uv = new Float32Array(nx * nz * 2);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i;
      pos[k * 3] = this.gx[i]; pos[k * 3 + 2] = this.gz[j];
      uv[k * 2] = this.gx[i] / 4; uv[k * 2 + 1] = this.gz[j] / 4;
    }
    const idx = [];
    for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) {
      const a = j * nx + i, b2 = a + 1, c = a + nx, d = c + 1;
      idx.push(a, c, b2, b2, c, d);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    geo.setIndex(idx);
    this.ground = new THREE.Mesh(geo, this.groundMat);
    this.ground.receiveShadow = true;
    this.scene.add(this.ground);
    // Grass to the horizon, with a hole where the height map is (so it doesn't cover the pit).
    const g0 = [this.gx[0] + 0.5, this.gz[0] + 0.5], g1 = [this.gx[nx - 1] - 0.5, this.gz[nz - 1] - 0.5];
    const ring = new THREE.Shape([[-200, -200], [200, -200], [200, 200], [-200, 200]].map(([x, y]) => new THREE.Vector2(x, y)));
    ring.holes.push(new THREE.Path([[g0[0], -g0[1]], [g0[0], -g1[1]], [g1[0], -g1[1]], [g1[0], -g0[1]]].map(([x, y]) => new THREE.Vector2(x, y))));
    const far = new THREE.Mesh(new THREE.ShapeGeometry(ring), new THREE.MeshLambertMaterial({ color: 0x6fb43f }));
    far.rotation.x = -Math.PI / 2;
    far.position.y = -0.03;
    far.receiveShadow = true;
    this.scene.add(far);
  }

  /** Heights and colours for the pit as it is now: grass, the yard round the pit and the plant, the roads, the
   *  pit's walls in the colours of the layers dug through. */
  paintGround(sim) {
    const sh = sim.shape, s = sim.s, depth = sim.depth;
    const geo = this.ground.geometry, pos = geo.attributes.position.array, col = geo.attributes.color.array;
    const nx = this.gx.length, nz = this.gz.length;
    const trucks = s.trucks.length > 0, roadW = trucks ? 1.7 + 0.15 * s.road : 0.55;
    // The roads: the haul road and the pad's loop (or, before trucks, a footpath to the plant).
    const lines = [];
    const road = roadPoints(sh);
    lines.push(road);
    if (trucks) { const P = truckPaths(sh); lines.push(P.up.pts.slice(-3), P.out.pts, [S.turn, S.tip]); }
    else lines.push([S.roadJoin, [S.roadJoin[0] + 3, S.roadJoin[1] - 2.2], S.tipByHand]);
    const segs = [];
    for (const l of lines) for (let i = 1; i < l.length; i++) segs.push([l[i - 1], l[i]]);
    const segDist = (x, z) => {
      let best = Infinity;
      for (const [a, b] of segs) {
        const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz || 1;
        const t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / l2, 0, 1);
        best = Math.min(best, Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t));
      }
      return best;
    };
    const lvl = s.plant.rate;
    const pad = { x0: 14.5 - lvl * 0.3, x1: 25 + lvl * 2.2, z0: -24 - Math.min(lvl, 5) * 0.9, z1: -16.5 };
    const grass = new THREE.Color(0x74b843), grass2 = new THREE.Color(0x67a83a), yard = new THREE.Color(0xc9a46e), roadC = new THREE.Color(s.road >= 3 ? 0x6f6c68 : 0x9d8a70);
    const foot = new THREE.Color(0xb39368), c = new THREE.Color();
    const hash = (x, z) => { const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return v - Math.floor(v); };
    const yardR = trucks ? 2.6 + Math.min(3, sh.D) : 1.0;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i, x = this.gx[i], z = this.gz[j];
      const h = height(sh, x, z);
      pos[k * 3 + 1] = h;
      const e = rimDist(sh, x, z), r = onRamp(sh, x, z);
      if (h < -0.03 || e > 0) {
        // The pit: the layer of the depth this bit of wall was dug at.
        const frac = sh.D > 0 ? clamp(-h / sh.D, 0, 1) : 0;
        c.copy(LAYER_COLOR[layerAt(depth * frac).id]).multiplyScalar(0.95 - 0.25 * frac);
        if (r.d < C.site.ramp.w / 2 && sh.D > 0.2) c.lerp(roadC, 0.55);
      } else {
        const rd = segDist(x, z);
        const inPad = x > pad.x0 && x < pad.x1 && z > pad.z0 && z < pad.z1 && (trucks || lvl > 0);
        if (rd < roadW / 2) c.copy(trucks ? roadC : foot);
        else if (e > -yardR || inPad || rd < roadW / 2 + (trucks ? 1.4 : 0.2) || (trucks && Math.hypot(x - S.office[0], z - S.office[1] - 1) < 5)) c.copy(yard);
        else c.copy(hash(Math.floor(x / 2), Math.floor(z / 2)) < 0.5 ? grass : grass2);
      }
      const n = 0.94 + hash(x, z) * 0.1;
      col[k * 3] = c.r * n; col[k * 3 + 1] = c.g * n; col[k * 3 + 2] = c.b * n;
    }
    geo.attributes.position.needsUpdate = true;
    geo.attributes.color.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
    this.shownD = sh.D;
    // Concrete barriers along the open side of the ramp, once trucks use it.
    if (this.barriers) this.scene.remove(this.barriers);
    this.barriers = null;
    if (trucks && sh.D > 1.2) {
      const dx = sh.B[0] - sh.A[0], dz = sh.B[1] - sh.A[1], l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l;
      const nxv = -uz, nzv = ux;   // the side toward the middle of the pit
      const side = (nxv * (0 - sh.A[0]) + nzv * (0 - sh.A[1])) > 0 ? 1 : -1, off = (C.site.ramp.w / 2 + 0.25) * side;
      const ms = [];
      for (let d = 2.2; d < l - 1.5; d += 1.45) {
        const x = sh.A[0] + ux * d + nxv * off, z = sh.A[1] + uz * d + nzv * off, y = height(sh, x - nxv * off * 0.4, z - nzv * off * 0.4);
        const q = new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.atan2(ux, uz) + Math.PI / 2);
        ms.push(new THREE.Matrix4().compose(V3(x, y, z), q, V3(0.6, 0.6, 0.6)));
      }
      this.barriers = this.instances("barrier", ms);
      this.scene.add(this.barriers);
    }
  }

  // ---- The site: everything that doesn't move, built when something new was bought -------------------------
  build(sim) {
    const s = sim.s;
    if (!this.ground) {
      this.buildGround();
      this.buildScenery();
    }
    const key = [s.plant.rate, s.plant.rec, s.trucks.length > 0, s.trucks.length >= 3, s.road, s.blast > 0, s.fleet].join();
    if (key !== this.key.site) { this.key.site = key; this.buildSite(sim); this.paintGround(sim); }
  }

  buildScenery() {
    const b = S.bounds, G = new THREE.Group();
    this.scene.add(G);
    let seed = 11;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const kinds = { tree_round: [], tree_pine: [], bush: [], rock: [] };
    const m4 = (x, z, r, sc) => new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), r), V3(sc, sc, sc));
    for (let i = 0; i < 420; i++) {
      const x = lerp(b.x0 - 40, b.x1 + 40, rnd()), z = lerp(b.z0 - 40, b.z1 + 30, rnd());
      if (x > b.x0 - 1.5 && x < b.x1 + 1.5 && z > b.z0 - 1.5 && z < b.z1 + 1.5) continue;
      const k = rnd(), kind = k < 0.42 ? "tree_round" : k < 0.8 ? "tree_pine" : k < 0.92 ? "bush" : "rock";
      kinds[kind].push(m4(x, z, rnd() * 6.28, 0.9 + rnd() * 0.7));
    }
    // A few inside the fence, where nothing will be built.
    for (const [x, z] of [[-20, 16], [-18, 18], [-21, -6], [-20, -24], [34, 15], [37, 12], [-8, 18], [12, 17], [38, -2]]) kinds[rnd() < 0.6 ? "tree_round" : "bush"].push(m4(x, z, rnd() * 6, 0.9 + rnd() * 0.4));
    for (const k in kinds) G.add(this.instances(k, kinds[k]));
    const fence = [];
    for (let z = b.z0 + 1; z < b.z1; z += 2) for (const x of [b.x0, b.x1]) fence.push(new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.PI / 2), V3(1, 1, 1)));
    for (let x = b.x0 + 1; x < b.x1; x += 2) for (const z of [b.z0, b.z1]) fence.push(new THREE.Matrix4().makeTranslation(x, 0, z));
    G.add(this.instances("fence_seg", fence));
    // The office and a toilet: you start with those.
    this.place("office", S.office[0], S.office[1], 0);
    this.place("portaloo", S.office[0] + 3.2, S.office[1] + 0.4, -0.3);
    this.place("cone", S.office[0] - 2.6, S.office[1] + 2.2, 0);
    this.place("cone", S.office[0] - 3.4, S.office[1] + 2.4, 0);
    // The stakes round the patch you start digging.
    this.stakes = new THREE.Group();
    const sh = pitShape(0);
    for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1], [0, -1], [0, 1], [-1, 0], [1, 0]]) this.place("stake", x * sh.fx, z * sh.fz, x + z, this.stakes);
    this.scene.add(this.stakes);
    // The piles: on the pit floor, and the stockpile at the plant.
    this.muck = this.pile(1.6);
    this.stock = this.pile(2.6);
    this.scene.add(this.muck, this.stock);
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

  /** The wash plant (it grows in place), the stockpile's pad, the machines' yard. */
  buildSite(sim) {
    const s = sim.s, lvl = s.plant.rate, rec = s.plant.rec;
    if (this.site) this.scene.remove(this.site);
    const g = this.site = new THREE.Group();
    this.scene.add(g);
    this.plant = { drums: [], decks: [], belts: [], sprays: [], out: [] };
    const H = S.hopper, line = (k) => H[1] - k * 4.4, E = -Math.PI / 2;
    if (lvl === 0) {
      const sb = this.place("sluice_box", S.tipByHand[0], S.tipByHand[1] - 0.9, 0, g);
      this.plant.out.push(V3(sb.position.x, 0.8, sb.position.z - 2.9));
    } else {
      this.place("hopper", H[0], H[1], E, g);
      const lines = lvl >= 7 ? 4 : lvl >= 5 ? 3 : lvl >= 4 ? 2 : 1, big = lvl >= 6 ? 1.2 : 1;
      for (let k = 0; k < lines; k++) {
        const z = line(k);
        // A conveyor from the hopper's feeder up to the trommel.
        if (k > 0) this.conveyor(g, V3(H[0] + 1.3, 1.2, H[1] - 0.5), V3(H[0] + 2.6, 1.6, z), false);
        this.conveyor(g, V3(H[0] + (k ? 2.6 : 1.3), k ? 1.6 : 1.2, z), V3(H[0] + 4.4, 2.75 * big, z));
        const tr = this.place("trommel", H[0] + 4.6, z, E, g);
        tr.scale.setScalar(big);
        this.plant.drums.push(this.part(tr, "trommel_drum"));
        this.plant.sprays.push(V3(H[0] + 4.6 + 1.8 * big, 3.1 * big, z));
        let x = H[0] + 4.6 + 3.6 * big;
        if (lvl >= 3) {
          const sc = this.place("screen", x + 0.1, z, E, g);
          sc.scale.setScalar(big);
          this.plant.decks.push(this.part(sc, "screen_deck"));
          x += 2.5 * big;
        }
        const runs = lvl >= 2 ? 2 : 1;
        for (let r = 0; r < runs; r++) {
          const rz = z + (runs > 1 ? (r - 0.5) * 1.1 : 0);
          this.place("sluice_run", x + 0.1, rz, E, g).scale.setScalar(big);
          this.plant.out.push(V3(x + 4.2 * big, 0.6, rz));
        }
      }
      this.place("pump", H[0] + 3.4, H[1] + 2.0, 0.2, g);
      if (lvl >= 2) {
        this.place("water_tank", H[0] + 7.2, H[1] + 3.4, 0, g);
        // The loader takes from the stockpile and fills the hopper.
        this.loader = { m: this.place("loader", S.pile[0] + 2, S.pile[1], 0, g), t: 0 };
        this.loader.arm = this.part(this.loader.m, "loader_arm");
        this.loader.bucket = this.part(this.loader.m, "loader_bucket");
        this.loader.dirt = this.part(this.loader.m, "loader_dirt");
        this.loader.wheels = this.parts(this.loader.m, (n) => n.includes("_wheel") && !n.includes("hub"));
      } else this.loader = null;
      // The tailings pond the sluices run into.
      const pw = 4 + lvl * 1.2, px = H[0] + 4.6 + 3.6 * big + (lvl >= 3 ? 2.5 : 0) + 4.4 + pw / 2;
      const pond = new THREE.Mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshLambertMaterial({ color: 0x7a9c9a }));
      pond.rotation.x = -Math.PI / 2;
      pond.scale.set(pw / 2, Math.max(3, lines * 2.6), 1);
      pond.position.set(Math.min(px, S.bounds.x1 - pw / 2 - 0.5), 0.03, H[1] - (lines - 1) * 2.2);
      g.add(pond);
    }
    if (rec >= 2) this.place("gold_room", H[0] + 1.0, H[1] + 4.6, 0, g);
    if (rec >= 4) this.place("gold_room", H[0] + 4.4, H[1] + 4.6, 0, g);
    if (s.trucks.length) {
      this.place("fuel_tank", S.fuel[0], S.fuel[1], 0.1, g);
      this.place("light_tower", S.roadJoin[0] - 1.5, S.roadJoin[1] + 2.4, 2.4, g);
    }
    if (s.trucks.length >= 3) this.place("workshop", S.workshop[0], S.workshop[1], 0, g);
    if (lvl >= 4) {
      this.place("light_tower", 30, -14, 3.0, g);
      this.place("light_tower", -14, 12, 0.7, g);
    }
    // The drill rig sits on the east bench once there's blasting.
    this.drill = null;
    if (s.blast > 0) {
      const m = this.place("drill_rig", 0, 0, 0, g);
      this.drill = { m, head: this.part(m, "drill_head"), rod: this.part(m, "drill_rod") };
    }
  }

  /** A conveyor from a to b (belt height), on posts. */
  conveyor(g, a, b, posts = true) {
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
    this.plant.belts.push({ a, b });
  }

  // ---- Every frame ----------------------------------------------------------------------------------------
  sync(sim, dt) {
    this.t += dt;
    this.dt = dt;
    const s = sim.s, sh = sim.shape;
    this.build(sim);
    if (Math.abs(sh.D - this.shownD) > 0.012 || s.trucks.length > 0 !== this.key.trucks) { this.key.trucks = s.trucks.length > 0; this.paintGround(sim); }
    this.stakes.visible = sh.D < 0.35;
    for (const e of sim.events) this.event(sim, e);
    this.syncPiles(sim);
    this.syncWorkers(sim, dt);
    this.syncExcavators(sim, dt);
    this.syncTrucks(sim, dt);
    this.syncPlant(sim, dt);
    this.syncPlayer(sim, dt);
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

  syncPiles(sim) {
    const s = sim.s, sh = sim.shape, layer = sim.layer().id;
    const mk = s.trucks.length ? s.muck.t / Math.max(1e-6, sim.muckCap()) : 0;
    this.muck.visible = mk > 0.01;
    const m = muckAt();
    this.muck.position.set(m[0], -sh.D, m[1]);
    this.muck.scale.setScalar(0.35 + 0.75 * Math.sqrt(mk));
    this.tint(this.muck, layer);
    const st = s.feed.t / Math.max(1e-6, sim.feedCap());
    this.stock.visible = s.plant.rate > 0 && st > 0.01;
    this.stock.position.set(S.pile[0], 0, S.pile[1]);
    this.stock.scale.setScalar(0.3 + 0.8 * Math.sqrt(st));
    this.tint(this.stock, layer);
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
    m.root.position.set(x, height(sim.shape, x, z), z);
    m.face = turnTo(m.face, face, dt * k);
    m.root.rotation.y = m.face;
  }

  syncWorkers(sim, dt) {
    const s = sim.s, sh = sim.shape, tool = TOOL[s.tools];
    while (this.workers.length < s.workers.length) {
      const hats = ["#ffd23a", "#ffffff", "#ffd23a", "#ff8a3a", "#ffd23a", "#9fd3ff"];
      const m = this.miner({ paint: "#f28a1e", hat: hats[this.workers.length % hats.length] });
      this.scene.add(m.root);
      this.workers.push(m);
    }
    s.workers.forEach((w, i) => {
      const m = this.workers[i];
      this.setTool(m, tool);
      const p = path(w.pts), f = clamp(w.t / w.dur, 0, 1), a = along(p, p.len * f);
      const moving = p.len > 0.01 && (w.s === "toSpot" || w.s === "toPlant" || w.s === "toMuck");
      const carrying = w.bag.t > 0 && w.s !== "dig";
      let face = m.face;
      if (moving) face = Math.atan2(a.dx, a.dz);
      else if (w.s === "dig") face = minerSpot(sh, w.i)[2];
      this.stand(m, sim, a.x, a.z, face, dt);
      this.pose(m, moving ? "walk" : w.s === "dig" ? "dig" : "idle", dt, carrying, C.worker.walk / 3);
    });
  }

  syncPlayer(sim, dt) {
    const pl = sim.s.player;
    if (!this.me) {
      this.me = this.miner({ paint: "#2f86e8", hat: "#ffffff" });
      this.scene.add(this.me.root);
      this.me.root.scale.setScalar(1.08);
    }
    const m = this.me;
    this.setTool(m, C.player.upgrades.tool.name[pl.tool]);
    const moving = pl.still < 0.05;
    this.stand(m, sim, pl.x, pl.z, moving ? pl.face : m.face, dt, 14);
    const dig = !moving && pl.still >= 0.15 && sim.canDig() && pl.bag.n < sim.playerBag();
    this.pose(m, moving ? "walk" : dig ? "dig" : "idle", dt, pl.bag.n > 0 && !dig, sim.playerSpeed() / 3.6);
  }

  // ---- Excavators -----------------------------------------------------------------------------------------
  syncExcavators(sim, dt) {
    const s = sim.s, sh = sim.shape, tier = sim.excTier();
    while (this.exc.length < s.exc.length) {
      const m = this.clone("excavator");
      this.scene.add(m);
      this.exc.push({ root: m, house: this.part(m, "exc_house"), boom: this.part(m, "exc_boom"), stick: this.part(m, "exc_stick"), bucket: this.part(m, "exc_bucket"), yaw: 0, last: 0, pop: 0 });
    }
    const loading = s.trucks.find((t) => t.s === "load" || t.s === "loadWait");
    const target = loading ? loadSpot(sh) : muckAt();
    s.exc.forEach((e, i) => {
      const v = this.exc[i], sp = excavatorSpot(sh, i);
      v.pop = Math.min(1, v.pop + dt * 2);
      v.root.position.set(sp[0], -sh.D, sp[1]);
      v.root.rotation.y = sp[2];
      v.root.scale.setScalar(tier.scale * (0.6 + 0.4 * ease(v.pop)));
      const f = e.wait ? 0.42 : clamp(e.t / sim.excCycle(), 0, 1);
      // The swing toward the truck (or the pile), relative to where the tracks point.
      const want = wrap(Math.atan2(target[0] - sp[0], target[1] - sp[1]) - sp[2]);
      const swing = keys([[0, 0], [0.3, 0], [0.48, 1], [0.66, 1], [0.9, 0], [1, 0]], f);
      v.yaw = want * swing;
      if (v.house) v.house.rotation.y = v.yaw;
      // Boom down and out, curl the bucket full, lift, swing, open over the truck, swing back.
      if (v.boom) v.boom.rotation.x = keys([[0, -0.15], [0.12, 0.28], [0.28, 0.18], [0.42, -0.35], [0.58, -0.25], [0.8, -0.3], [1, -0.15]], f);
      if (v.stick) v.stick.rotation.x = keys([[0, -0.45], [0.12, -0.6], [0.28, 0.25], [0.42, 0.35], [0.56, -0.2], [0.66, -0.25], [1, -0.45]], f);
      if (v.bucket) v.bucket.rotation.x = keys([[0, -0.6], [0.12, -0.7], [0.28, 1.1], [0.48, 1.2], [0.6, -1.0], [0.68, -1.0], [0.85, -0.5], [1, -0.6]], f);
      // Dust where the bucket bites, dirt falling where it opens.
      const near = this.near(v.root.position);
      if (near && v.last < 0.14 && f >= 0.14) this.dust(v.root.position.clone().add(V3(Math.sin(sp[2]) * 2.2, 0.3, Math.cos(sp[2]) * 2.2)), 3, 0x9c7a55, 0.8);
      if (near && v.last < 0.58 && f >= 0.58) {
        const at = V3(lerp(sp[0], target[0], 0.75), -sh.D + 1.6, lerp(sp[1], target[1], 0.75));
        this.burst(at, sim.layer().id, 6, 1.2);
        this.dust(at, 2, 0x9c7a55, 0.6);
      }
      v.last = f;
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

  syncTrucks(sim, dt) {
    const s = sim.s, sh = sim.shape, tier = sim.tier(), kind = tier.model, layer = sim.layer().id;
    // A new model for the whole fleet: swap them.
    for (let i = 0; i < this.trucks.length; i++) {
      const v = this.trucks[i];
      if (v.kind !== kind || v.scale !== tier.scale) { this.scene.remove(v.front); if (v.rear) this.scene.remove(v.rear); this.trucks[i] = null; }
    }
    // Trucks waiting in line for the loading spot or the tip: each a truck's length behind the one before.
    const line = { queueLoad: 0, queueTip: 0 };
    s.trucks.forEach((tr, i) => {
      let v = this.trucks[i];
      if (!v) {
        v = this.trucks[i] = this.truckModel(kind);
        v.scale = tier.scale;
        v.front.scale.setScalar(tier.scale);
        if (v.rear) v.rear.scale.setScalar(tier.scale);
        v.spin = 0; v.h = null; v.hr = null; v.tilt = 0; v.dust = 0;
      }
      const p = path(tr.pts), f = clamp(tr.t / tr.dur, 0, 1);
      let sAt = p.len * f;
      if (tr.s in line) { sAt = Math.max(0, p.len - 6.5 * tier.scale * line[tr.s]++); }
      const a = along(p, sAt), x = a.x, z = a.z;
      const reverse = tr.s === "back";
      // Heading: along the road ahead; backing up, it turns to face away from the tip.
      let want = Math.atan2(a.dx, a.dz);
      if (reverse) want = Math.atan2(S.turn[0] - S.tip[0], S.turn[1] - S.tip[1]);
      if (p.len < 0.01) want = v.h ?? want;
      if (v.h === null) { v.h = want; v.hr = want; v.x = x; v.z = z; }
      const moved = Math.hypot(x - v.x, z - v.z);
      if (moved > 5) { v.h = want; v.hr = want; }
      v.h = turnTo(v.h, want, reverse ? dt * 2.2 : Math.min(1, moved * 0.9 + dt * 0.5));
      v.hr = turnTo(v.hr, v.h, Math.min(1, moved / 2.2));
      v.spin += (reverse ? -moved : moved) / (v.T.r * tier.scale);
      v.x = x; v.z = z;
      // On the ground, pitched with the slope under the axles.
      const L = 1.4 * tier.scale, hx = Math.sin(v.h), hz = Math.cos(v.h);
      const yF = height(sh, x + hx * L, z + hz * L), yR = height(sh, x - hx * L, z - hz * L), y = (yF + yR) / 2;
      const pitch = -Math.atan2(yF - yR, 2 * L);
      if (kind === "hauler") {
        v.front.position.set(x, y, z); v.front.rotation.set(pitch, v.h, 0);
        v.rear.position.set(x, y, z); v.rear.rotation.set(pitch, v.hr, 0);
      } else {
        const back = v.T.half * tier.scale;
        v.front.position.set(x - hx * back, y, z - hz * back); v.front.rotation.set(pitch, v.h, 0);
      }
      for (const w of v.wheels) w.rotation.x = v.spin;
      // The load, and tipping it.
      const carrying = ["up", "queueTip", "back", "waitRoom", "dump"].includes(tr.s);
      let fill = carrying ? tr.load.t / sim.payload() : tr.s === "load" ? f * Math.min(1, s.muck.t + 1) : 0;
      let tilt = 0;
      if (tr.s === "dump") { tilt = keys([[0, 0], [0.35, 1], [0.75, 1], [1, 0]], f); fill *= 1 - clamp((f - 0.2) / 0.45, 0, 1); }
      v.tilt = tilt;
      if (v.body) v.body.rotation.x = -tilt * 0.95;
      if (v.dirt) { v.dirt.visible = fill > 0.02; v.dirt.scale.set(1, Math.max(0.05, fill), 0.6 + 0.4 * fill); }
      if (v.dirtMat && v.dirtMat.userData.layer !== layer) { v.dirtMat.userData.layer = layer; v.dirtMat.color.copy(LAYER_COLOR[layer]).multiplyScalar(0.8); }
      // Dust off the road (less once the road is watered).
      v.dust -= dt;
      if (moved / Math.max(dt, 1e-3) > 2 && v.dust <= 0 && this.near(V3(x, y, z))) {
        v.dust = s.road >= 2 ? 0.6 : 0.22;
        this.dust(V3(x - hx * 2.4 * tier.scale, y + 0.3, z - hz * 2.4 * tier.scale), 1, 0xc8a77a, 0.5 + 0.2 * tier.scale);
      }
      if (tr.s === "dump" && f > 0.3 && f < 0.6 && Math.random() < dt * 8) this.dust(V3(S.pile[0], 1, S.pile[1]), 1, 0xb08d65, 1.2);
    });
  }

  // ---- The plant ------------------------------------------------------------------------------------------
  syncPlant(sim, dt) {
    const s = sim.s, on = s.feed.t > 1e-6, P = this.plant;
    if (!P) return;
    this.plantOn = lerp(this.plantOn || 0, on ? 1 : 0, Math.min(1, dt * 2));
    for (const d of P.drums) if (d) d.rotation.z += dt * 2.2 * this.plantOn;
    for (const d of P.decks) if (d) d.position.y = 1.7 + Math.sin(this.t * 40) * 0.025 * this.plantOn;
    if (this.waterMat) this.waterMat.emissiveIntensity = 0.6 + 0.4 * Math.sin(this.t * 6) * this.plantOn;
    if (this.plantOn > 0.5 && Math.random() < dt * 6 * P.sprays.length) {
      const sp = P.sprays[Math.floor(Math.random() * P.sprays.length)];
      this.dust(sp.clone().add(V3((Math.random() - 0.5) * 2.6, 0, (Math.random() - 0.5) * 0.6)), 1, 0xeaf6ff, 0.45);
    }
    // Lumps riding the belts.
    if (!this.beltBits) { this.beltBits = []; }
    if (P.belts.length && this.models && this.beltBits.length < P.belts.length * 4) {
      for (const b of P.belts) for (let k = 0; k < 4; k++) { const m = this.clone("ore"); m.scale.setScalar(1.3); this.scene.add(m); this.beltBits.push({ m, b, k }); }
    }
    if (this.beltBits) for (const bb of this.beltBits) {
      if (!P.belts.includes(bb.b)) { this.scene.remove(bb.m); bb.dead = true; continue; }
      bb.m.visible = this.plantOn > 0.3;
      const u = ((this.t * 0.35 + bb.k / 4) % 1);
      bb.m.position.lerpVectors(bb.b.a, bb.b.b, u).add(V3(0, 0.05, 0));
    }
    if (this.beltBits) this.beltBits = this.beltBits.filter((b) => !b.dead);
    // The loader shuttles between the stockpile and the hopper while there's something to wash.
    const L = this.loader;
    if (L && L.m) {
      if (on || L.t % 1 > 0.02) L.t += dt / 9;
      const t = L.t % 1, A = [S.pile[0] + 2.6, S.pile[1] - 0.2], M = [S.pile[0] + 3.6, S.pile[1] + 1.4], B = [S.hopper[0] - 3.0, S.hopper[1] + 0.3];
      const pt = (q, r, u) => [lerp(q[0], r[0], ease(u)), lerp(q[1], r[1], ease(u))];
      let at, face, arm = -0.2, bucket = 0;
      if (t < 0.15) { at = A; face = Math.atan2(S.pile[0] - A[0], S.pile[1] - A[1]); arm = 0.25; bucket = keys([[0, 0.3], [1, -0.4]], t / 0.15); }
      else if (t < 0.35) { at = pt(A, M, (t - 0.15) / 0.2); face = Math.atan2(S.pile[0] - A[0], S.pile[1] - A[1]); arm = 0; bucket = -0.5; }
      else if (t < 0.55) { at = pt(M, B, (t - 0.35) / 0.2); face = Math.atan2(B[0] - M[0], B[1] - M[1]); arm = -0.3; bucket = -0.5; }
      else if (t < 0.72) { at = B; face = Math.atan2(S.hopper[0] - B[0], S.hopper[1] - B[1]); arm = keys([[0, -0.3], [0.4, -1.0], [1, -1.0]], (t - 0.55) / 0.17); bucket = keys([[0, -0.5], [0.5, -0.5], [0.8, 1.0], [1, 1.0]], (t - 0.55) / 0.17); }
      else if (t < 0.86) { at = pt(B, M, (t - 0.72) / 0.14); face = Math.atan2(S.hopper[0] - B[0], S.hopper[1] - B[1]); arm = -0.4; bucket = 0.3; }
      else { at = pt(M, A, (t - 0.86) / 0.14); face = Math.atan2(A[0] - M[0], A[1] - M[1]); arm = 0.1; bucket = 0.3; }
      const before = L.m.position.clone();
      L.m.position.set(at[0], 0, at[1]);
      L.face = turnTo(L.face ?? face, face, dt * 4);
      L.m.rotation.y = L.face;
      if (L.arm) L.arm.rotation.x = arm;
      if (L.bucket) L.bucket.rotation.x = bucket;
      if (L.dirt) L.dirt.visible = t > 0.12 && t < 0.66;
      const mv = before.distanceTo(L.m.position);
      for (const w of L.wheels) w.rotation.x += mv / 0.55;
    }
    // The drill: up and down on the east bench, the rod turning.
    if (this.drill) {
      const sh = sim.shape, x = sh.fx + 2.7, z = -0.5, y = height(sh, x, z);
      this.drill.m.position.set(Math.min(x, sh.ox - 1), Math.max(-sh.D, y), z);
      this.drill.m.rotation.y = -Math.PI / 2;
      const c = (this.t / 7) % 1;
      if (this.drill.head) this.drill.head.position.y = 3.6 - keys([[0, 0], [0.7, 2.2], [0.85, 2.2], [1, 0]], c);
      if (this.drill.rod) this.drill.rod.rotation.y += dt * (c < 0.7 ? 14 : 0);
      if (c < 0.7 && Math.random() < dt * 3 && this.near(this.drill.m.position)) this.dust(this.drill.m.position.clone().add(V3(-1.2, 0.2, 0.45)), 1, 0xb8a58a, 0.5);
    }
  }

  // ---- Events: dirt flying, blasts, cash --------------------------------------------------------------------
  event(sim, e) {
    const s = sim.s, layer = sim.layer().id, sh = sim.shape;
    if (e.type === "dig") {
      if (e.who === "player") {
        const pl = s.player, f = this.me ? this.me.face : 0;
        this.burst(V3(pl.x + Math.sin(f) * 0.7, height(sh, pl.x, pl.z) + 0.1, pl.z + Math.cos(f) * 0.7), layer, 3, 2.2);
      } else this.burst(V3(e.x, -sh.D + 0.1, e.z), layer, 2, 2);
    } else if (e.type === "tip") {
      const at = e.where === "plant" ? V3(S.tipByHand[0], 1.2, S.tipByHand[1] - 0.8) : V3(muckAt()[0], -sh.D + 0.6, muckAt()[1]);
      this.burst(at, layer, 3, 1.5);
    } else if (e.type === "dump") {
      this.burst(V3(S.pile[0], 1.8, S.pile[1]), layer, 10, 2.5);
    } else if (e.type === "blast") {
      // A row of charges on the south-east bench.
      const x = sh.fx * 0.4, z = sh.fz + 1.2, c = V3(x, height(sh, x, z) + 0.3, z);
      this.burst(c, layer, 20, 7);
      for (let i = 0; i < 8; i++) this.dust(c.clone().add(V3((Math.random() - 0.5) * 4, Math.random(), (Math.random() - 0.5) * 2)), 1, 0xb59a7a, 2.4);
      this.flash.position.copy(c).add(V3(0, 2, 0));
      this.flash.intensity = 5;
      if (this.near(c)) this.shake = 0.6;
    } else if (e.type === "cash" && this.plant) {
      const out = this.plant.out[Math.floor(Math.random() * this.plant.out.length)] || V3(S.hopper[0], 1, S.hopper[1]);
      this.floating.push({ at: out.clone().add(V3(0, 1.4, 0)), t: 0, text: "+$" + fmt(e.amount), big: e.amount > s.cash * 0.1 });
      if (this.floating.length > 12) this.floating.shift();
    }
  }

  near(p) { return p.distanceTo(this.camTarget) < (this.zoomK > 0.5 ? 45 : 26); }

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

  syncCamera(sim, dt) {
    const pl = sim.s.player, me = this.me ? this.me.root.position : V3(pl.x, 0, pl.z);
    this.zoomK = lerp(this.zoomK, this.zoom, Math.min(1, dt * 3));
    const portrait = this.w < this.h;
    const close = this.distFor(portrait ? 13 : 34), far = this.distFor(portrait ? 40 : 66);
    const d = lerp(Math.max(17, Math.min(32, close)), Math.max(34, Math.min(90, far)), this.zoomK);
    // Close: follow you. Far: frame the pit and the plant, drifting a little toward you.
    const want = V3(lerp(me.x * 0.85, lerp(portrait ? 10 : 8, me.x, 0.25), this.zoomK), lerp(Math.min(0, me.y) * 0.6, -1, this.zoomK), lerp(me.z - 1.2, lerp(-6, me.z, 0.2) , this.zoomK));
    if (!this.pinned) this.camTarget.lerp(want, Math.min(1, dt * 4));
    const pitch = lerp(0.98, 1.02, this.zoomK);
    this.dist = d;
    this.scene.fog.near = d * 1.1 + 10;
    this.scene.fog.far = d * 2.4 + 50;
    this.camera.position.set(this.camTarget.x, this.camTarget.y + Math.sin(pitch) * d, this.camTarget.z + Math.cos(pitch) * d);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      const k = this.shake * 0.5;
      this.camera.position.x += (Math.random() - 0.5) * k; this.camera.position.y += (Math.random() - 0.5) * k;
    }
    this.camera.lookAt(this.camTarget);
    const span = lerp(16, 42, this.zoomK), sc = this.sun.shadow.camera;
    if (Math.abs(sc.right - span) > 0.5) { sc.left = -span; sc.right = span; sc.top = span; sc.bottom = -span; sc.far = 90; sc.updateProjectionMatrix(); }
    this.sun.position.set(this.camTarget.x - 10, 28, this.camTarget.z + 14);
    this.sun.target.position.copy(this.camTarget);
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
