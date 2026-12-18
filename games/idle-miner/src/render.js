// Idle Miner: the 3D scene (three.js r128, the global THREE, with GLTFLoader for the Blender models).
// It reads the simulation every frame and draws it: the plots with their pits (built in code, coloured by the
// layers dug through), the models from blender/idle-miner/models.py (miners, ladder, lift, excavators, bin,
// dynamite, office, trees), ore flying from the diggers, blasts, and labels in HTML on top.
import { CONFIG } from "./config.js";
import { plotOrigin, shownDepth, layerAt } from "./sim.js";

const C = CONFIG, P = C.plot;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => t * t * (3 - 2 * t);
const LAYER_COLOR = Object.fromEntries(C.layers.map((l) => [l.id, new THREE.Color(l.color)]));

/** Where the ladder and the lift's rails run: from the rim (top) to the floor's edge (bottom), in plot space. */
function slope(x, vd, lift) {
  return { top: V3(x, lift ? 0.05 : 0.15, P.opening.z0 + 0.05), bottom: V3(x, -vd, P.floor.z0 + (lift ? 0.45 : 0.3)) };
}

export class View {
  constructor(canvas, labels) {
    this.canvas = canvas;
    this.labels = labels;
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.gl.outputEncoding = THREE.sRGBEncoding;
    this.gl.shadowMap.enabled = true;
    this.gl.shadowMap.type = THREE.PCFSoftShadowMap;
    this.gl.setClearColor(0x8fd3ff);
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog(0x8fd3ff, 38, 70);
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.5, 120);
    this.camTarget = V3(0, 0, 0);
    this.shake = 0;
    this.t = 0;
    this.models = null;
    this.plots = [];                   // per plot: its group, pit mesh, things
    this.floating = [];                // "+$12" texts
    this.bits = [];                    // flying ore lumps
    this.lights();
    this.ground();
  }

  lights() {
    this.scene.add(new THREE.HemisphereLight(0xeaf6ff, 0x6c7a4a, 0.75));
    const sun = new THREE.DirectionalLight(0xfff1dc, 0.95);
    sun.position.set(-8, 18, 10);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    const s = sun.shadow.camera;
    s.left = -14; s.right = 14; s.top = 14; s.bottom = -14; s.near = 1; s.far = 50;
    sun.shadow.bias = -0.0008;
    this.sun = sun;
    this.scene.add(sun, sun.target);
    this.flash = new THREE.PointLight(0xffb060, 0, 18, 2);
    this.scene.add(this.flash);
  }

  /** The grass around the site, a checkerboard like a well-kept lawn. */
  ground() {
    const c = document.createElement("canvas");
    c.width = c.height = 64;
    const g = c.getContext("2d");
    g.fillStyle = "#79c043"; g.fillRect(0, 0, 64, 64);
    g.fillStyle = "#70b63c"; g.fillRect(0, 0, 32, 32); g.fillRect(32, 32, 32, 32);
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.magFilter = THREE.NearestFilter;
    tex.encoding = THREE.sRGBEncoding;
    this.grassTex = tex;
    this.grassMat = new THREE.MeshLambertMaterial({ map: tex });
    const d = document.createElement("canvas");
    d.width = d.height = 128;
    const h = d.getContext("2d");
    h.fillStyle = "#d9b07a"; h.fillRect(0, 0, 128, 128);
    let seed = 3;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 900; i++) {
      h.fillStyle = rnd() < 0.5 ? "rgba(140,96,52,.18)" : "rgba(255,240,210,.16)";
      const r = 1 + rnd() * 2.5;
      h.fillRect(rnd() * 128, rnd() * 128, r, r);
    }
    const dt = new THREE.CanvasTexture(d);
    dt.wrapS = dt.wrapT = THREE.RepeatWrapping;
    dt.encoding = THREE.sRGBEncoding;
    this.dirtMat = new THREE.MeshLambertMaterial({ map: dt });
    this.groundGroup = new THREE.Group();
    this.scene.add(this.groundGroup);
  }

  /** A flat rectangle on the ground (world x0..x1, z0..z1) with a texture repeating every `rep` metres. */
  rect(x0, x1, z0, z1, mat, rep = 2, y = 0) {
    if (x1 - x0 < 1e-3 || z1 - z0 < 1e-3) return null;
    const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0);
    geo.rotateX(-Math.PI / 2);
    const uv = geo.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (x0 + uv.getX(i) * (x1 - x0)) / rep, (z0 + (1 - uv.getY(i)) * (z1 - z0)) / rep);
    const m = new THREE.Mesh(geo, mat);
    m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
    m.receiveShadow = true;
    return m;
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
        if (mat) { mat.metalness = Math.min(mat.metalness, 0.3); if (mat.emissive && mat.name !== "lamp") mat.emissive.set(0); }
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

  /** Many copies of a model in one draw call per mesh (trees, fences). */
  instances(name, matrices, scale = 1) {
    const src = this.models && this.models[name];
    const g = new THREE.Group();
    if (!src || !matrices.length) return g;
    src.updateMatrixWorld(true);
    src.traverse((m) => {
      if (!m.isMesh) return;
      const im = new THREE.InstancedMesh(m.geometry, m.material, matrices.length);
      const local = m.matrixWorld.clone();
      const sm = new THREE.Matrix4().makeScale(scale, scale, scale);
      matrices.forEach((mx, i) => im.setMatrixAt(i, mx.clone().multiply(sm).multiply(local)));
      im.castShadow = true; im.receiveShadow = true;
      g.add(im);
    });
    return g;
  }

  // ---- The site -------------------------------------------------------------------------------------------
  /** Build (or rebuild, after a plot was bought) everything that doesn't move. */
  build(sim) {
    const s = sim.s;
    this.groundGroup.clear();
    for (const p of this.plots) this.scene.remove(p.group);
    this.plots = [];
    const owned = s.plots.filter((p) => p.owned).length;
    const half = P.size / 2, north = -(owned - 1) * P.size - half - (owned < s.plots.length ? P.size : 0);
    // Grass all round the plots.
    const G = this.groundGroup, gm = this.grassMat;
    [this.rect(-70, -half, north - 60, 40, gm), this.rect(half, 70, north - 60, 40, gm), this.rect(-half, half, half, 40, gm), this.rect(-half, half, north - 60, north, gm)]
      .forEach((m) => m && G.add(m));
    // Trees, bushes and rocks, the same every time.
    let seed = 11;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const kinds = { tree_round: [], tree_pine: [], bush: [], rock: [] };
    const m4 = (x, z, r, sc) => new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), r), V3(sc, sc, sc));
    for (let i = 0; i < 150; i++) {
      const side = rnd() < 0.5 ? -1 : 1, x = side * (half + 1.5 + rnd() * 26), z = 24 - rnd() * (24 - north + 30);
      const k = rnd(), kind = k < 0.42 ? "tree_round" : k < 0.75 ? "tree_pine" : k < 0.9 ? "bush" : "rock";
      kinds[kind].push(m4(x, z, rnd() * 6.28, 0.8 + rnd() * 0.6));
    }
    for (let i = 0; i < 26; i++) {
      const x = (rnd() * 2 - 1) * (half + 8), z = half + 2 + rnd() * 18;
      kinds[rnd() < 0.5 ? "tree_round" : rnd() < 0.6 ? "bush" : "rock"].push(m4(x, z, rnd() * 6.28, 0.7 + rnd() * 0.5));
    }
    for (const k in kinds) G.add(this.instances(k, kinds[k]));
    // A fence along the sides of the land you own.
    const fence = [];
    for (let z = half - 1; z > -(owned - 1) * P.size - half; z -= 2)
      for (const x of [-half, half]) fence.push(new THREE.Matrix4().compose(V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.PI / 2), V3(1, 1, 1)));
    for (let x = -half + 1; x < half; x += 2) fence.push(new THREE.Matrix4().makeTranslation(x, 0, half));
    G.add(this.instances("fence_seg", fence));
    s.plots.forEach((p, k) => { if (p.owned || k === owned) this.plots[k] = this.buildPlot(sim, p, k); });
  }

  buildPlot(sim, p, k) {
    const o = plotOrigin(k), group = new THREE.Group(), half = P.size / 2, op = P.opening;
    group.position.set(o[0], 0, o[1]);
    this.scene.add(group);
    const v = { group, k, built: p.owned, depthShown: -1, layer: "", things: {}, workers: [], exc: [], heapBits: [] };
    if (!p.owned) {
      // Land for sale: grass and a sign.
      group.add(this.rect(-half, half, -half, half, this.grassMat));
      const sign = this.clone("sign");
      sign.position.set(0, 0, half - 3);
      group.add(sign);
      v.sign = V3(o[0], 1.3, o[1] + half - 3);
      return v;
    }
    // The work yard: sand, with a hole where the pit is.
    const d = this.dirtMat;
    [this.rect(-half, half, -half, op.z0, d, 6), this.rect(-half, half, op.z1, half, d, 6), this.rect(-half, op.x0, op.z0, op.z1, d, 6), this.rect(op.x1, half, op.z0, op.z1, d, 6)]
      .forEach((m) => m && group.add(m));
    v.pit = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    v.pit.receiveShadow = true;
    group.add(v.pit);
    const at = (name, spot, rot = 0) => { const m = this.clone(name); m.position.set(spot[0], 0, spot[1]); m.rotation.y = rot; group.add(m); return m; };
    v.things.bin = at("bin", P.bin);
    v.things.office = at("office", P.office, 0.25);
    v.ladder = new THREE.Group();
    group.add(v.ladder);
    v.heap = new THREE.Group();
    group.add(v.heap);
    return v;
  }

  /** The pit as stepped terraces from the rim down to the floor, each band coloured by the layer dug there. */
  buildPit(v, depth) {
    const vd = shownDepth(depth), steps = 4, op = P.opening, f = P.floor;
    const pos = [], col = [], c = new THREE.Color();
    const quad = (a, b, cc, d, color) => {
      for (const p of [a, b, cc, a, cc, d]) { pos.push(p.x, p.y, p.z); col.push(color.r, color.g, color.b); }
    };
    const ring = (r, y) => [V3(r.x0, y, r.z0), V3(r.x1, y, r.z0), V3(r.x1, y, r.z1), V3(r.x0, y, r.z1)];
    const mix = (t) => ({ x0: lerp(op.x0, f.x0, t), x1: lerp(op.x1, f.x1, t), z0: lerp(op.z0, f.z0, t), z1: lerp(op.z1, f.z1, t) });
    for (let i = 0; i < steps; i++) {
      const y0 = -vd * i / steps, y1 = -vd * (i + 1) / steps;
      const rTop = mix(i / steps), rWall = mix((i + 0.55) / steps), rNext = mix((i + 1) / steps);
      const layer = layerAt(depth * (i + 0.5) / steps);
      c.copy(LAYER_COLOR[layer.id]).multiplyScalar(0.92 - 0.34 * i / steps);
      const shade = c.clone().multiplyScalar(0.8);
      const A = ring(rTop, y0), B = ring(rWall, y1), Cc = ring(rNext, y1);
      for (let s = 0; s < 4; s++) {
        const n = (s + 1) % 4, side = s === 0 ? c.clone().multiplyScalar(1.05) : s === 2 ? shade : c.clone().multiplyScalar(0.9);
        quad(A[s], A[n], B[n], B[s], side);                           // the wall
        quad(B[s], B[n], Cc[n], Cc[s], c.clone().multiplyScalar(1.25)); // the ledge below it
      }
    }
    c.copy(LAYER_COLOR[layerAt(depth).id]).multiplyScalar(0.7);
    const F = ring(f, -vd);
    quad(F[0], F[1], F[2], F[3], c);
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    v.pit.geometry.dispose();
    v.pit.geometry = g;
    v.depthShown = depth;
    v.vd = vd;
    // The ladder down the north wall, a metre at a time.
    v.ladder.clear();
    const L = slope(P.ladderTop[0], vd, false), dir = L.top.clone().sub(L.bottom), len = dir.length(), n = Math.ceil(len);
    const q = new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), dir.clone().normalize());
    for (let i = 0; i < n; i++) {
      const seg = this.clone("ladder_seg");
      seg.position.copy(L.bottom).addScaledVector(dir, i / n);
      seg.quaternion.copy(q);
      seg.scale.set(1, len / n, 1);
      v.ladder.add(seg);
    }
    if (v.rails) this.buildRails(v);
  }

  buildRails(v) {
    if (!v.rails) { v.rails = new THREE.Group(); v.group.add(v.rails); }
    v.rails.clear();
    const L = slope(P.liftTop[0], v.vd, true), dir = L.top.clone().sub(L.bottom), len = dir.length(), n = Math.ceil(len);
    const q = new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), dir.clone().normalize());
    for (let i = 0; i < n; i++) {
      const seg = this.clone("lift_rail");
      seg.position.copy(L.bottom).addScaledVector(dir, i / n);
      seg.quaternion.copy(q);
      seg.scale.set(1, len / n, 1);
      v.rails.add(seg);
    }
  }

  // ---- Every frame ----------------------------------------------------------------------------------------
  sync(sim, dt) {
    this.t += dt;
    this.dt = dt;
    const s = sim.s;
    const owned = s.plots.filter((p) => p.owned).length;
    if (this.plots.length !== Math.min(s.plots.length, owned + 1) || this.plots.some((v, k) => v && v.built !== s.plots[k].owned)) this.build(sim);
    for (const e of sim.events) this.event(sim, e);
    s.plots.forEach((p, k) => { const v = this.plots[k]; if (v && p.owned) this.syncPlot(sim, p, v, dt); });
    this.syncPlayer(sim, dt);
    this.syncBits(dt);
    this.syncCamera(sim, dt);
    this.flash.intensity = Math.max(0, this.flash.intensity - dt * 9);
  }

  syncPlot(sim, p, v, dt) {
    const layer = layerAt(p.depth).id;
    if (Math.abs(p.depth - v.depthShown) > 0.04 || layer !== v.layer) { v.layer = layer; this.buildPit(v, p.depth); }
    const vd = v.vd;
    // Workers.
    while (v.workers.length < p.workers.length) {
      const m = this.miner({ paint: "#f28a1e", hat: "#ffd23a" });
      v.group.add(m.root);
      v.workers.push(m);
    }
    p.workers.forEach((w, i) => this.syncWorker(sim, p, w, v.workers[i], vd));
    // The lift: tower, rails, cage and rope.
    if (p.lift && !v.cage) {
      v.tower = this.clone("headframe");
      v.tower.position.set(P.liftTop[0], 0, P.opening.z0 - 1.15);
      v.wheel = this.part(v.tower, "headframe_wheel");
      v.cage = this.clone("lift_cage");
      v.rope = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1, 5), new THREE.MeshLambertMaterial({ color: 0x2a2a2a }));
      v.cageOre = this.orePile(10, 0.45);
      v.cage.add(v.cageOre);
      v.cageOre.position.y = 0.1;
      v.group.add(v.tower, v.cage, v.rope);
      this.buildRails(v);
    }
    if (p.lift) {
      const L = slope(P.liftTop[0], vd, true), f = ease(sim.liftPos(p));
      v.cage.position.lerpVectors(L.bottom, L.top, f);
      v.cage.position.y += 0.05;
      v.cageOre.visible = p.lift.load && p.lift.load.n > 0;
      if (v.cageOre.visible) this.tintPile(v.cageOre, layer);
      const ride = p.lift.s === "up" || p.lift.s === "down";
      if (v.wheel && ride) v.wheel.rotation.x += dt * (p.lift.s === "up" ? 4 : -4) * sim.liftSpeed(p) / 4;
      // The rope from the top of the tower's wheel down to the cage's hook.
      const a = V3(P.liftTop[0], 4.85, P.opening.z0 - 1.15 + 0.45), b = v.cage.position.clone().add(V3(0, 1.6, 0));
      v.rope.position.copy(a).add(b).multiplyScalar(0.5);
      v.rope.scale.y = a.distanceTo(b);
      v.rope.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize());
      // The heap at the lift's foot.
      const full = Math.min(1, p.heap.n / Math.max(1, sim.heapCap(p)));
      if (!v.heapPile) { v.heapPile = this.orePile(26, 1.0); v.heap.add(v.heapPile); }
      v.heap.position.set(P.liftFoot[0] - 0.9, -vd, P.liftFoot[1] + 0.25);
      v.heapPile.children.forEach((b, i) => { b.visible = i < Math.ceil(full * 26); });
      this.tintPile(v.heapPile, layer);
    }
    // Excavators.
    while (v.exc.length < p.exc.length) {
      const m = this.clone("excavator");
      const spots = [[-1.6, -0.3, 0.5], [1.0, 0.3, -0.6], [-0.3, 1.7, 0.1]], sp = spots[v.exc.length % 3];
      m.position.set(sp[0], 0, sp[1]);
      m.rotation.y = sp[2];
      m.scale.setScalar(0.85);
      v.group.add(m);
      v.exc.push({ root: m, house: this.part(m, "exc_house"), boom: this.part(m, "exc_boom"), stick: this.part(m, "exc_stick"), bucket: this.part(m, "exc_bucket") });
    }
    p.exc.forEach((e, i) => this.syncExcavator(sim, p, e, v.exc[i], vd));
    // Dynamite.
    if (p.dyn && !v.tnt) {
      v.tnt = this.clone("tnt");
      v.tnt.position.set(P.blast[0], 0, P.blast[1]);
      v.tnt.rotation.y = -0.5;
      v.tntHandle = this.part(v.tnt, "tnt_handle");
      v.group.add(v.tnt);
    }
    if (v.tntHandle) v.tntHandle.position.y = 0.36 - 0.25 * Math.max(0, 1 - (this.t - (v.blastAt || -9)) * 1.5);
  }

  /** A little heap of ore lumps (in a group), up to n of them. */
  orePile(n, r) {
    const g = new THREE.Group();
    for (let i = 0; i < n; i++) {
      const b = this.clone("ore");
      const a = i * 2.4, d = r * Math.sqrt((i + 0.5) / n);
      b.position.set(Math.cos(a) * d, (1 - d / r) * r * 0.55, Math.sin(a) * d);
      b.rotation.set(i, i * 1.7, 0);
      b.scale.setScalar(r > 0.6 ? 1.6 : 1.1);
      g.add(b);
    }
    g.userData.layer = "";
    return g;
  }

  tintPile(g, layer) {
    if (g.userData.layer === layer) return;
    g.userData.layer = layer;
    const mat = this.oreMat(layer);
    g.traverse((m) => { if (m.isMesh) m.material = mat; });
  }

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

  // ---- Miners ---------------------------------------------------------------------------------------------
  miner(tint) {
    const root = this.clone("miner", tint);
    const m = { root, legL: this.part(root, "miner_legL"), legR: this.part(root, "miner_legR"), armL: this.part(root, "miner_armL"), armR: this.part(root, "miner_armR"),
      body: this.part(root, "miner_body"), sack: this.part(root, "miner_sack"), hand: this.part(root, "miner_handR"), tool: null, toolName: "", phase: Math.random() * 6, last: null };
    return m;
  }

  setTool(m, name) {
    if (m.toolName === name || !m.hand) return;
    if (m.tool) m.hand.remove(m.tool);
    m.tool = this.clone("tool_" + name);
    m.hand.add(m.tool);
    m.toolName = name;
  }

  /** Pose a miner: "walk", "dig", "climb", "ride" or "idle"; dt advances its own clock. */
  pose(m, kind, dt, carrying) {
    m.phase += dt * (kind === "walk" ? 9 : kind === "dig" ? 5.5 : kind === "climb" ? 7 : 2);
    const s = Math.sin(m.phase);
    const set = (o, x) => { if (o) o.rotation.x = x; };
    if (m.sack) m.sack.visible = !!carrying;
    if (m.tool) { m.tool.visible = kind !== "climb"; m.tool.rotation.x = kind === "dig" ? 0 : -1.25; }
    if (m.body) m.body.rotation.x = 0;
    if (kind === "walk") {
      set(m.legL, s * 0.7); set(m.legR, -s * 0.7); set(m.armL, -s * 0.6); set(m.armR, -0.35 + s * 0.25);
      if (m.body) m.body.position.y = Math.abs(Math.cos(m.phase)) * 0.05;
    } else if (kind === "dig") {
      // Raise the tool over the head, then bring it down hard.
      const t = (m.phase % (Math.PI * 2)) / (Math.PI * 2), swing = t < 0.6 ? ease(t / 0.6) : 1 - ease((t - 0.6) / 0.4);
      set(m.armR, lerp(-0.55, -2.7, swing)); set(m.armL, lerp(-0.5, -2.2, swing));
      set(m.legL, 0.15); set(m.legR, -0.15);
      if (m.body) m.body.rotation.x = lerp(0.25, -0.1, swing);
      if (m.body) m.body.position.y = 0;
    } else if (kind === "climb") {
      set(m.armL, -2.6 + s * 0.35); set(m.armR, -2.6 - s * 0.35); set(m.legL, -0.5 - s * 0.4); set(m.legR, -0.5 + s * 0.4);
      if (m.body) m.body.position.y = 0;
    } else {
      set(m.legL, 0); set(m.legR, 0); set(m.armL, 0.05 * s); set(m.armR, -0.3 + 0.05 * s);
      if (m.body) m.body.position.y = 0;
    }
  }

  /** Put a miner where its leg says: on the surface, on the floor, or climbing the ladder. */
  placeLeg(m, a, vd, where) {
    const f = a.dur > 0 ? Math.min(1, a.t / a.dur) : 1;
    const x = lerp(a.fx, a.tx, f), z = lerp(a.fz, a.tz, f);
    if (where === "climb") {
      const L = slope(P.ladderTop[0], vd, false), up = a.s === "up";
      m.root.position.lerpVectors(up ? L.bottom : L.top, up ? L.top : L.bottom, f);
      m.root.position.z += 0.25;
      m.root.rotation.y = Math.PI;
      return;
    }
    m.root.position.set(x, where === "pit" ? -vd : 0, z);
    const dx = a.tx - a.fx, dz = a.tz - a.fz;
    if (dx * dx + dz * dz > 1e-4) m.root.rotation.y = Math.atan2(dx, dz);
  }

  syncWorker(sim, p, w, m, vd) {
    const s = w.s, toolName = ["shovel", "pick", "jackhammer", "drill"][p.tools] || "shovel";
    this.setTool(m, toolName);
    const where = s === "down" || s === "up" ? "climb" : s === "toLadder" || s === "toBin" ? "top" : "pit";
    this.placeLeg(m, w, vd, where);
    const waiting = s === "toLift" && w.tx === w.fx && w.tz === w.fz;
    const kind = where === "climb" ? "climb" : s === "dig" ? "dig" : waiting ? "idle" : "walk";
    if (s === "dig") m.root.rotation.y = 0;
    this.pose(m, kind, this.dt, w.bag.n > 0 && s !== "dig");
  }

  syncExcavator(sim, p, e, v, vd) {
    v.root.position.y = -vd;
    const f = e.wait ? 0.98 : e.t / sim.excCycle(p);
    // dig 0–0.4, swing to the heap 0.4–0.55, tip 0.55–0.7, swing back 0.7–1
    let yaw = 0, boom = -0.15, stick = 0.2, bucket = -0.3;
    if (f < 0.4) { const t = f / 0.4; boom = lerp(-0.15, 0.32, Math.sin(t * Math.PI)); stick = lerp(0.2, -0.5, t); bucket = lerp(-0.3, 1.1, t); }
    else if (f < 0.55) { yaw = ease((f - 0.4) / 0.15) * 2.2; boom = -0.25; stick = -0.5; bucket = 1.1; }
    else if (f < 0.7) { yaw = 2.2; boom = -0.25; stick = lerp(-0.5, 0.1, (f - 0.55) / 0.15); bucket = lerp(1.1, -0.9, (f - 0.55) / 0.15); }
    else { yaw = 2.2 * (1 - ease((f - 0.7) / 0.3)); bucket = lerp(-0.9, -0.3, (f - 0.7) / 0.3); }
    if (v.house) v.house.rotation.y = yaw;
    if (v.boom) v.boom.rotation.x = -boom - 0.35;
    if (v.stick) v.stick.rotation.x = stick;
    if (v.bucket) v.bucket.rotation.x = bucket;
  }

  syncPlayer(sim, dt) {
    const pl = sim.s.player;
    if (!this.me) {
      this.me = this.miner({ paint: "#2f86e8", hat: "#ffd23a" });
      this.scene.add(this.me.root);
      this.me.root.scale.setScalar(1.08);
    }
    const m = this.me, k = pl.leg ? pl.leg.plot : sim.plotAt(pl.z), v = this.plots[k], vd = v && v.vd ? v.vd : 1.3, o = plotOrigin(k);
    this.setTool(m, C.player.upgrades.tool.name[pl.tool]);
    let kind = "idle";
    if (pl.leg) {
      const L = pl.leg, f = Math.min(1, L.t / L.dur);
      const ladder = L.kind === "down" || L.kind === "up";
      const S = slope(ladder ? P.ladderTop[0] : P.liftTop[0], vd, !ladder), down = L.kind === "down" || L.kind === "ride";
      m.root.position.lerpVectors(down ? S.top : S.bottom, down ? S.bottom : S.top, ladder ? f : ease(f));
      m.root.position.x += o[0]; m.root.position.z += o[1] + (ladder ? 0.25 : 0);
      m.root.rotation.y = ladder ? Math.PI : 0;
      kind = ladder ? "climb" : "idle";
    } else {
      const moving = pl.still < 0.05;
      m.root.position.set(pl.x, pl.where === "pit" ? -vd : 0, pl.z);
      if (moving) {
        const want = pl.face, cur = m.root.rotation.y;
        const d = Math.atan2(Math.sin(want - cur), Math.cos(want - cur));
        m.root.rotation.y = cur + d * Math.min(1, dt * 14);
        kind = "walk";
      } else if (pl.where === "pit" && pl.bag.n < sim.playerBag()) kind = "dig";
    }
    this.pose(m, kind, dt, pl.bag.n > 0 && kind !== "dig");
  }

  // ---- Events: ore flying, blasts, cash ---------------------------------------------------------------------
  event(sim, e) {
    const v = this.plots[e.plot];
    if (e.type === "dig") {
      const pl = sim.s.player, o = plotOrigin(e.plot);
      const at = e.who === "player" ? V3(pl.x, -(v ? v.vd : 1.3), pl.z) : V3(o[0] + e.x, -(v ? v.vd : 1.3), o[1] + e.z);
      if (e.who === "player") { const f = this.me.root.rotation.y; at.x += Math.sin(f) * 0.7; at.z += Math.cos(f) * 0.7; }
      this.burst(at, layerAt(sim.plot(e.plot).depth).id, e.who === "player" ? 3 : 2, 2.2);
    } else if (e.type === "bucket" && v && v.exc[e.i]) {
      const r = v.exc[e.i].root;
      this.burst(V3(r.position.x + v.group.position.x, r.position.y + 0.3, r.position.z + v.group.position.z), layerAt(sim.plot(e.plot).depth).id, 3, 2);
    } else if (e.type === "blast" && v) {
      const c = V3(v.group.position.x, -v.vd + 0.3, v.group.position.z + 0.2);
      this.burst(c, layerAt(sim.plot(e.plot).depth).id, 22, 8);
      this.flash.position.copy(c).add(V3(0, 1.5, 0));
      this.flash.intensity = 4;
      v.blastAt = this.t;
      if (this.near(c)) this.shake = 0.5;
    } else if (e.type === "cash" && v) {
      const pl = sim.s.player, o = plotOrigin(e.plot);
      const at = e.at === "player" ? V3(pl.x, 2.2, pl.z) : e.at === "lift" ? V3(o[0] + P.liftTop[0], 2.6, o[1] + P.opening.z0 - 0.3) : V3(o[0] + P.bin[0], 1.8, o[1] + P.bin[1]);
      this.floating.push({ at, t: 0, text: "+$" + fmt(e.amount), big: e.at === "player" });
    }
  }

  near(p) { return p.distanceTo(this.camTarget) < 25; }

  burst(at, layer, n, speed) {
    if (!this.models || !this.near(at)) return;
    const mat = this.oreMat(layer);
    for (let i = 0; i < n; i++) {
      let b = this.bits.find((x) => !x.live);
      if (!b) {
        if (this.bits.length > 70) return;
        const m = this.clone("ore");
        this.scene.add(m);
        b = { m, live: false, v: V3(0, 0, 0) };
        this.bits.push(b);
      }
      b.m.traverse((o) => { if (o.isMesh) o.material = mat; });
      b.live = true; b.t = 0; b.y0 = at.y;
      b.m.visible = true;
      b.m.position.copy(at);
      const a = Math.random() * Math.PI * 2, up = speed * (0.6 + Math.random() * 0.5);
      b.v.set(Math.cos(a) * speed * 0.35 * Math.random(), up, Math.sin(a) * speed * 0.35 * Math.random());
      b.m.scale.setScalar(0.7 + Math.random() * 0.6);
    }
  }

  syncBits(dt) {
    for (const b of this.bits) {
      if (!b.live) continue;
      b.t += dt;
      b.v.y -= 14 * dt;
      b.m.position.addScaledVector(b.v, dt);
      b.m.rotation.x += dt * 6; b.m.rotation.z += dt * 4;
      if (b.m.position.y < b.y0 && b.v.y < 0) { b.live = false; b.m.visible = false; }
    }
  }

  // ---- Camera and labels ------------------------------------------------------------------------------------
  resize(w, h) {
    this.w = w; this.h = h;
    this.gl.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.gl.setSize(w, h, false);
    this.camera.aspect = w / h;
    // Show about 15 m across in portrait, more on a wide screen.
    const across = w < h ? 12.5 : 22, hfov = 2 * Math.atan(Math.tan(this.camera.fov * Math.PI / 360) * this.camera.aspect);
    this.dist = Math.max(14, Math.min(30, across / 2 / Math.tan(hfov / 2)));
    this.camera.updateProjectionMatrix();
  }

  syncCamera(sim, dt) {
    const pl = sim.s.player, me = this.me ? this.me.root.position : V3(pl.x, 0, pl.z);
    const want = V3(me.x * 0.6, Math.min(0, me.y) * 0.6, me.z - 1.5);
    if (!this.pinned) this.camTarget.lerp(want, Math.min(1, dt * 4));
    const pitch = 0.98, d = this.dist || 20;
    this.camera.position.set(this.camTarget.x, this.camTarget.y + Math.sin(pitch) * d, this.camTarget.z + Math.cos(pitch) * d);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      const k = this.shake * 0.5;
      this.camera.position.x += (Math.random() - 0.5) * k; this.camera.position.y += (Math.random() - 0.5) * k;
    }
    this.camera.lookAt(this.camTarget);
    this.sun.position.set(this.camTarget.x - 8, 18, this.camTarget.z + 10);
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
    // Floating "+$" texts, drawn by the caller from this list.
    for (const f of this.floating) f.t += dt;
    this.floating = this.floating.filter((f) => f.t < 1.3);
  }
}

export function fmt(n) {
  n = Math.floor(n);
  if (n < 10000) return n.toLocaleString("en-US");
  const units = [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]];
  for (const [u, s] of units) if (n >= u) { const x = n / u; return (x < 100 ? x.toFixed(x < 10 ? 2 : 1) : Math.floor(x)) + s; }
  return String(n);
}
