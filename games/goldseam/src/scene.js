// The bench: draws the pot on its wheel, the ghost of what is missing, the shards in the tray and the one in your
// hand, and lets the gold run. It knows nothing about stars or saving: game.js tells it what happened.
//
// Everything is one three.js canvas over two pictures (the room and the cloth, in style.css). Two scenes are drawn
// into it: the tray, in screen pixels, and the pot, in its own units, in front of a camera that never turns. The
// pot turns instead: `tilt` (towards you) holds `spin` (round its axis) holds the pot. Drawn only when something
// moves: see busy().
import * as THREE from "../../../shared/vendor/three-r186/three.module.js";
import { Game, GOLD, FOOT } from "./core.js";
import { shardGeometry, footGeometry, ghostGeometry, seamGeometry, outline } from "./mesh.js";
import { paintSheet, CLAYS } from "./paint.js";
import { hash32, rng } from "./rng.js";

const TAU = Math.PI * 2, V3 = THREE.Vector3, Q4 = THREE.Quaternion, M4 = THREE.Matrix4;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = (t) => 1 - (1 - t) ** 3;
const GOLD_COLOR = 0xffd68a;
const FOV = 26;
// Light that only adds: the canvas is see-through, so its alpha must stay as it is (three's own additive blending
// raises it, and faint sparks would then darken the room behind them).
const GLOW = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
const wrapA = (a) => ((((a + Math.PI) % TAU) + TAU) % TAU) - Math.PI;

function canvasTexture(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const softDot = (inner, outer) => canvasTexture(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, inner); g.addColorStop(0.35, inner.replace(/[\d.]+\)$/, (m) => parseFloat(m) * 0.45 + ")")); g.addColorStop(1, outer); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });

/** The gold on its own, as it lies in the tray: a small lump with dents. */
function lumpGeometry() {
  const g = new THREE.IcosahedronGeometry(0.17, 4), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + 0.13 * Math.sin(x * 19 + 1) * Math.sin(y * 17) + 0.09 * Math.sin(z * 23 + y * 11); p.setXYZ(i, x * k * 1.15, y * k, z * k * 0.62); }
  g.computeVertexNormals();
  return g;
}

export class Bench {
  constructor(canvas) {
    this.canvas = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "low-power" });
    r.setClearColor(0, 0);
    r.autoClear = false;
    r.toneMapping = THREE.NeutralToneMapping;
    r.toneMappingExposure = 1.0;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;
    this.maxRatio = Math.min(2, devicePixelRatio || 1); this.ratio = this.maxRatio; this.slow = 0; this.fast = 0;
    this.scene = new THREE.Scene(); this.trayScene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(FOV, 1, 0.1, 60);
    this.trayCam = new THREE.OrthographicCamera(0, 1, 1, 0, -1000, 1000);
    // light: the day from the high window behind you (left), the lamp to the right; the room does the rest
    const sun = this.sun = new THREE.DirectionalLight(0xfff4e6, 1.9);
    sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.018; sun.shadow.radius = 3;
    const lamp = new THREE.DirectionalLight(0xffb871, 0.75); lamp.position.set(5, 1.5, 2.5);
    const rim = new THREE.DirectionalLight(0x9db4ff, 0.7); rim.position.set(-2.5, 3, -4);
    this.scene.add(sun, sun.target, lamp, rim);
    const ts = new THREE.DirectionalLight(0xfff2e2, 2.2); ts.position.set(-0.7, 0.9, 1.2); this.trayScene.add(ts);
    const tl = new THREE.DirectionalLight(0xffb871, 0.5); tl.position.set(1, -0.2, 0.8); this.trayScene.add(tl);

    this.tilt = new THREE.Group(); this.spin = new THREE.Group(); this.tilt.add(this.spin); this.scene.add(this.tilt);
    this.yaw = 0; this.pitch = 0.2; this.yawV = 0; this.pitchTo = null; this.yawTo = null; this.zoom = 1; this.zoomTo = 1; this.idleSpin = 0;
    this.goldMat = new THREE.MeshStandardMaterial({ color: GOLD_COLOR, metalness: 1, roughness: 0.3, envMapIntensity: 2.3, emissive: 0x6a4a0c, emissiveIntensity: 0.55 });
    this.noise = canvasTexture(256, 256, (c) => { const R = rng(5), im = c.createImageData(256, 256); for (let i = 0; i < 65536; i++) { const v = 205 + R.int(50) - (R.chance(0.03) ? 60 : 0); im.data.set([v, v, v, 255], i * 4); } c.putImageData(im, 0, 0); });
    this.noise.wrapS = this.noise.wrapT = THREE.RepeatWrapping;
    this.blob = softDot("rgba(6,8,22,0.8)", "rgba(6,8,22,0)");
    this.glow = softDot("rgba(255,205,110,1)", "rgba(255,170,60,0)");
    this.lump = lumpGeometry();
    this.makeWheel(); this.makeDust(); this.makeGhostMats();
    this.items = new Map(); this.held = null; this.pot = null; this.scroll = 0; this.scrollV = 0; this.scrollMax = 0;
    this.view = { x: 0, y: 0, w: 100, h: 100 }; this.tray = null;
    this.hot = []; this.anims = []; this.dirty = 3; this.last = 0; this.reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.ray = new THREE.Raycaster();
  }

  // ---- Fixed things -------------------------------------------------------------------------------------------
  /** The room's light (art/light.webp, from Blender) and the wheel's wood. The bench also works without them. */
  async load() {
    const img = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
    const [light, wheel] = await Promise.allSettled([img("art/light.webp"), img("art/wheel.webp")]);
    if (light.status === "fulfilled") {
      const i = light.value, c = document.createElement("canvas"); c.width = i.width; c.height = i.height;
      const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(i, 0, 0);
      const d = x.getImageData(0, 0, c.width, c.height).data, n = c.width * c.height, half = new Uint16Array(n * 4);
      for (let k = 0; k < n; k++) { // rows bottom up; undo the squeeze of workshop.py: v = sqrt(x / (1 + x))
        const s = ((c.height - 1 - Math.floor(k / c.width)) * c.width + (k % c.width)) * 4;
        for (let a = 0; a < 3; a++) { const v = Math.min(0.985, d[s + a] / 255), y = v * v; half[k * 4 + a] = THREE.DataUtils.toHalfFloat(y / (1 - y)); }
        half[k * 4 + 3] = THREE.DataUtils.toHalfFloat(1);
      }
      const t = new THREE.DataTexture(half, c.width, c.height, THREE.RGBAFormat, THREE.HalfFloatType);
      t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.LinearSRGBColorSpace; t.needsUpdate = true;
      const p = new THREE.PMREMGenerator(this.r), env = p.fromEquirectangular(t).texture;
      t.dispose(); p.dispose();
      // Blender's panorama has the view away from the camera in its middle; three.js looks for it at -z too, a quarter turn on.
      for (const s of [this.scene, this.trayScene]) { s.environment = env; s.environmentIntensity = 1.7; s.environmentRotation.set(0, -Math.PI / 2, 0); }
    } else for (const s of [this.scene, this.trayScene]) s.add(new THREE.HemisphereLight(0xdde6ff, 0x6a4a34, 1.6));
    if (wheel.status === "fulfilled") { const t = new THREE.Texture(wheel.value); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; this.wheel.material[1].map = t; this.wheel.material[1].color.set(0xffffff); this.wheel.material[1].needsUpdate = true; }
    this.kick();
  }
  makeWheel() {
    const side = new THREE.MeshStandardMaterial({ color: 0x7a4e28, roughness: 0.5 }), top = new THREE.MeshStandardMaterial({ color: 0x9a6a3a, roughness: 0.5 });
    this.wheel = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.97, 0.1, 72), [side, top, side]);
    this.wheel.position.y = -0.052; this.wheel.receiveShadow = true;
    const s = this.under = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.blob, transparent: true, depthWrite: false, opacity: 0.85 }));
    s.renderOrder = -5; this.scene.add(s);
  }
  makeGhostMats() {
    this.ghostMat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { color: { value: new THREE.Color(0xffe9c4) }, strength: { value: 1 } },
      vertexShader: "varying vec3 vN; varying vec3 vV; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.0); vN = normalMatrix * normal; vV = -p.xyz; gl_Position = projectionMatrix * p; }",
      fragmentShader: "uniform vec3 color; uniform float strength; varying vec3 vN; varying vec3 vV; void main(){ float f = 1.0 - abs(dot(normalize(vN), normalize(vV))); gl_FragColor = vec4(color, strength * (0.045 + 0.4 * pow(f, 2.6))); }",
    });
    this.lineMat = new THREE.LineBasicMaterial({ color: 0xffe2a8, transparent: true, opacity: 0.6, depthWrite: false });
    this.hintMat = new THREE.MeshBasicMaterial({ color: 0xffb840, ...GLOW });
  }
  makeDust() {
    const n = this.dustN = 220, g = new THREE.BufferGeometry();
    this.dustP = new Float32Array(n * 3).fill(99); this.dustC = new Float32Array(n * 3); this.dustV = new Float32Array(n * 3); this.dustL = new Float32Array(n); this.dustI = 0; this.dustOn = 0;
    g.setAttribute("position", new THREE.BufferAttribute(this.dustP, 3)); g.setAttribute("color", new THREE.BufferAttribute(this.dustC, 3));
    this.dust = new THREE.Points(g, new THREE.PointsMaterial({ map: this.glow, size: 0.075, vertexColors: true, ...GLOW }));
    this.dust.frustumCulled = false; this.scene.add(this.dust);
  }
  sprinkle(p, n, speed) { // p in world space
    if (this.reduced) n = Math.ceil(n / 4);
    for (let k = 0; k < n; k++) {
      const i = this.dustI = (this.dustI + 1) % this.dustN, a = Math.random() * TAU, z = Math.random() * 2 - 1, s = speed * (0.3 + Math.random());
      this.dustP.set([p.x, p.y, p.z], i * 3); this.dustV.set([Math.cos(a) * s * 0.7, 0.25 + z * s * 0.6, Math.sin(a) * s * 0.7], i * 3); this.dustL[i] = 0.7 + Math.random() * 0.9;
    }
    this.dustOn = 1;
  }

  // ---- A pot --------------------------------------------------------------------------------------------------
  /** Meshes for a game's pot. `all`: everything in place, with its gold (a finished pot). */
  build(game, all, size = 2048) {
    const { V, F, spec } = game, group = new THREE.Group(), trash = [];
    const sheet = (paint, pal, seed) => { const c = document.createElement("canvas"); c.width = size; c.height = (size * 3) / 4; paintSheet(c, V, paint, pal, seed); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; trash.push(t); return t; };
    const matte = { aegean: 0.5, home: 0.24 }[spec.parcel] ?? 0.2;
    const glaze = (map) => { const m = new THREE.MeshStandardMaterial({ map, roughness: spec.paint === "garden" ? 0.7 : matte, vertexColors: true, envMapIntensity: 0.9 }); trash.push(m); return m; };
    const own = glaze(sheet(spec.paint, spec.pal, spec.seed)), borrowed = game.kind.includes("borrowed") ? glaze(sheet(spec.donor, 0, spec.seed + 1)) : null;
    const clay = new THREE.MeshStandardMaterial({ color: CLAYS[spec.clay], roughness: 0.95, map: this.noise, vertexColors: true, envMapIntensity: 0.7 }); trash.push(clay);
    const lost = this.goldMat.clone(); lost.roughness = 0.34; trash.push(lost);
    const mesh = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; trash.push(g); return o; };
    const foot = mesh(footGeometry(V, F), [own, clay]);
    group.add(foot);
    const shards = F.cells.map((c, i) => { const k = game.kind[i]; return mesh(shardGeometry(V, F, i), k === "lost" ? [lost, lost] : [k === "borrowed" ? borrowed : own, clay]); });
    const pot = { game, V, F, group, foot, shards, trash, seams: new Map(), dispose() { trash.forEach((t) => t.dispose()); pot.seams.forEach((s) => s.geometry.dispose()); } };
    if (all) { shards.forEach((s) => group.add(s)); F.edges.forEach((e, k) => this.addSeam(pot, k)); }
    return pot;
  }
  addSeam(pot, k, mat = this.goldMat) {
    const s = new THREE.Mesh(seamGeometry(pot.V, pot.F, k, false), mat);
    s.castShadow = false; s.receiveShadow = false;
    pot.group.add(s); pot.seams.set(k, s);
    return s;
  }
  clearPot() {
    if (!this.pot) return;
    this.spin.remove(this.pot.group); this.pot.dispose(); this.pot = null;
    for (const it of this.items.values()) { it.node.parent?.remove(it.node); it.shadow?.removeFromParent(); }
    this.items.clear(); this.held = null; this.anims = [];
    this.hot.forEach((h) => { h.mat.dispose(); h.spark?.removeFromParent(); }); this.hot = [];
    this.ghost?.removeFromParent(); this.ghost?.geometry.dispose(); this.ghost = null;
    this.guides?.forEach((g) => { g.removeFromParent(); g.geometry.dispose(); }); this.guides = null;
    this.unhint();
  }
  /** Put a game on the bench. `finished`: only look at it, whole. */
  setGame(game, finished = false) {
    this.clearPot();
    const p = this.pot = this.build(game, finished), { V, F } = p;
    this.game = game; this.finished = finished;
    this.spin.add(p.group);
    p.group.position.y = -V.height / 2;
    this.wheel.removeFromParent();
    const w = V.dish ? V.radius * 0.72 : Math.max(0.74, V.rAt(0) * 1.55);
    this.wheel.scale.set(w, 1, w); p.group.add(this.wheel);
    this.under.scale.set(w * 3.3, w * 1.15, 1);
    this.pitch = this.pitchHome = V.dish ? 1.02 : 0.24; this.yaw = this.yawHome = 0; this.yawV = 0; this.yawTo = this.pitchTo = null; this.zoom = this.zoomTo = 1;
    if (!finished) {
      const gg = ghostGeometry(V);
      this.ghost = new THREE.Mesh(gg, this.ghostMat); this.ghost.renderOrder = 4; p.group.add(this.ghost);
      for (let i = 0; i < game.count; i++) if (game.placed[i]) p.group.add(p.shards[i]);
      F.edges.forEach((e, k) => { if (game.placed[e.a] && (e.b === FOOT || game.placed[e.b])) this.addSeam(p, k); });
      if (game.spec.guide) this.guides = F.cells.map((c, i) => { const l = new THREE.LineSegments(outline(V, F, i, 0), this.lineMat); l.renderOrder = 5; l.visible = !game.placed[i]; p.group.add(l); return l; });
      for (const id of game.tray) this.addItem(id);
      this.scroll = 0; this.layTray(true);
    }
    this.frameCamera(); this.kick(4);
  }
  addItem(id) {
    const gold = id >= GOLD, node = gold ? new THREE.Mesh(this.lump, this.goldMat) : new THREE.Group();
    const it = { id, gold, node, size: gold ? 0.2 : this.pot.F.cells[id].size, slot: new V3(), px: 60, pos: new V3(), quat: new Q4(), scale: 1, where: "tray" };
    if (!gold) { // the shard hangs in its node by the middle of its painted side, facing you
      const h = this.pot.F.cells[id].home, m = new M4().makeBasis(new V3(...h.x), new V3(...h.y), new V3(...h.z)).setPosition(...h.p);
      it.home = m; it.inv = m.clone().invert();
      const s = this.pot.shards[id]; s.matrixAutoUpdate = false; s.matrix.copy(it.inv); node.add(s);
    } else node.castShadow = true;
    it.shadow = new THREE.Mesh(this.under.geometry, new THREE.MeshBasicMaterial({ map: this.blob, transparent: true, depthWrite: false, opacity: 0.75 }));
    it.shadow.renderOrder = -1;
    this.trayScene.add(it.shadow, node); this.items.set(id, it);
    return it;
  }

  // ---- Where things are on the screen ---------------------------------------------------------------------------
  /** view: the part of the screen for the pot; tray: the cloth, or null. Both { x, y, w, h } in CSS pixels. */
  layout(view, tray) {
    this.view = view; this.tray = tray;
    this.W = innerWidth; this.H = innerHeight;
    this.r.setPixelRatio(this.ratio); this.r.setSize(this.W, this.H, false);
    Object.assign(this.trayCam, { left: 0, right: this.W, top: 0, bottom: -this.H }); this.trayCam.updateProjectionMatrix();
    if (this.pot && !this.finished) this.layTray(true);
    this.frameCamera(); this.kick(4);
  }
  frameCamera() {
    if (!this.pot || !this.W) return;
    const { V } = this.pot, v = this.view, half = Math.tan((FOV / 2) * Math.PI / 180);
    const up = Math.max(V.height / 2 + 0.3 * V.radius, V.radius * (V.dish ? 0.98 : 0.92)) * 1.08, side = V.radius * 1.12;
    this.dist = Math.max((up * this.H) / (half * v.h), (side * this.H) / (half * v.w)) / this.zoom + V.radius * 0.4;
    const c = this.cam;
    c.aspect = this.W / this.H; c.position.set(0, 0, this.dist); c.rotation.set(0, 0, 0);
    c.setViewOffset(this.W, this.H, this.W / 2 - (v.x + v.w / 2), this.H / 2 - (v.y + v.h / 2), this.W, this.H);
    c.updateProjectionMatrix(); c.updateMatrixWorld();
    const s = this.sun.shadow.camera, R = Math.max(V.height / 2 + 0.25, V.radius) * 1.5;
    this.sun.position.set(-3.2, 4.6, 5.2); s.left = s.bottom = -R; s.right = s.top = R; s.near = 1; s.far = 14; s.updateProjectionMatrix();
    this.holdZ = V.radius + 0.35;
    this.pxPerUnit = this.H / (2 * half * (this.dist - V.radius * 0.55)); // as big in the hand as on the pot
  }
  /** Slots in the tray: as big as fits all of them at once; only when that gets too small does it scroll. */
  layTray(now) {
    const t = this.tray, ids = this.game.tray.filter((i) => this.items.has(i)), n = ids.length;
    if (!t || !n) { this.scrollMax = 0; return; }
    const pad = 8, w = t.w - pad * 2, h = t.h - pad * 2;
    let slot = 0, rows = 1;
    for (let r = 1; r <= 4; r++) { const s = Math.min(h / r, w / Math.ceil(n / r), 150); if (s > slot) { slot = s; rows = r; } }
    const cramped = slot < 54;
    if (cramped) { rows = Math.max(1, Math.floor(h / 72)); slot = h / rows; }
    const cols = Math.ceil(n / rows);
    // Scrolling: columns so wide that the last one in view is cut in half, so you can see there is more.
    const wide = cramped && cols * slot > w ? w / (Math.max(1, Math.floor(w / slot - 0.5)) + 0.5) : Math.max(slot, Math.min(slot * 1.35, w / cols)), total = cols * wide;
    this.scrollMax = Math.max(0, total - w); this.scroll = clamp(this.scroll, 0, this.scrollMax);
    const big = Math.max(...this.pot.F.cells.map((c) => c.size)), S = (slot * 0.56) / (big * 0.9);
    ids.forEach((id, k) => {
      const it = this.items.get(id), col = Math.floor(k / rows), row = k % rows, inCol = Math.min(rows, n - col * rows);
      it.slot.set(t.x + pad + Math.max(0, (w - total) / 2) + (col + 0.5) * wide, -(t.y + pad + (h - inCol * slot) / 2 + (row + 0.5) * slot), 0);
      it.px = it.gold ? Math.max(S, 100) : Math.max(S, (slot * 0.27) / it.size); it.slotSize = slot;
      if (now && it.where === "tray") { it.pos.copy(it.slot); it.scale = it.px; it.quat.copy(this.trayQuat(it)); }
    });
    this.kick();
  }
  trayQuat(it) { return new Q4().setFromEuler(new THREE.Euler(-0.3, 0.16, 0)).multiply(new Q4().setFromAxisAngle(new V3(0, 0, 1), -(it.gold ? 0 : it.angle ?? this.game.turn[it.id]) * Math.PI / 2)); }

  // ---- Picking up, holding, letting go ----------------------------------------------------------------------------
  inTray(x, y) { const t = this.tray; return !!t && y >= t.y && y <= t.y + t.h && x >= t.x && x <= t.x + t.w; }
  /** The tray item under a finger, or null. */
  itemAt(x, y) {
    let best = null, bd = Infinity;
    for (const it of this.items.values()) {
      if (it.where !== "tray") continue;
      const d = Math.hypot(it.slot.x - this.scroll - x, -it.slot.y - y);
      if (d < it.slotSize * 0.66 && d < bd) { bd = d; best = it; }
    }
    return best ? best.id : null;
  }
  slide(dx) { this.scroll = clamp(this.scroll - dx, 0, this.scrollMax); this.scrollV = -dx * 60; this.kick(); }
  /** Where a tray position is in front of the camera, and how big a thing drawn `px` big is there. */
  toWorld(x, y, px, z = this.holdZ) {
    const d = this.dist - z, half = Math.tan((FOV / 2) * Math.PI / 180), k = (2 * half * d) / this.H, v = this.view;
    return { pos: new V3((x - (v.x + v.w / 2)) * k, -(y - (v.y + v.h / 2)) * k, z), scale: px * k };
  }
  pick(id, x, y, lift) {
    const it = this.items.get(id);
    if (!it) return;
    this.unhint();
    const w = this.toWorld(it.pos.x - this.scroll, -it.pos.y, it.scale);
    it.shadow.visible = false;
    this.scene.add(it.node); it.where = "held"; it.pos.copy(w.pos); it.scale = w.scale;
    this.held = { it, x, y, lift, u: null, q: null };
    this.kick();
  }
  move(x, y) { if (this.held) { this.held.x = x; this.held.y = y; this.kick(); } }
  /** What the hand is over: { u, q } or null, and the pose that goes with it. */
  aim() {
    const h = this.held, it = h.it, x = h.x, y = h.y - h.lift, V = this.pot.V;
    const out = { pos: null, quat: new Q4(), scale: 1, hit: null };
    if (!this.inTray(h.x, h.y)) {
      this.scene.updateMatrixWorld();
      this.ray.setFromCamera(new THREE.Vector2((x / this.W) * 2 - 1, 1 - (y / this.H) * 2), this.cam);
      // the first wall that faces you: through the mouth of a bowl you'd be pointing at the inside of its far side
      const n = new V3(), hit = this.ray.intersectObject(this.ghost, false).find((h) => n.copy(h.face.normal).transformDirection(this.ghost.matrixWorld).dot(this.ray.ray.direction) < 0);
      if (hit) {
        const u = hit.uv.x, q = clamp(hit.uv.y, V.q0 * 0.6, V.Q * 0.97);
        out.hit = { u, q };
        const f = V.frame(u, q), m = new M4().makeBasis(new V3(...f.x), new V3(...f.y), new V3(...f.z)).setPosition(...f.p.map((c, i) => c + f.z[i] * (it.gold ? 0.14 : 0.1)));
        if (!it.gold) m.multiply(new M4().makeRotationZ(-it.angle * Math.PI / 2));
        m.premultiply(this.pot.group.matrixWorld);
        const s = new V3(); out.pos = new V3(); m.decompose(out.pos, out.quat, s);
        return out;
      }
    }
    const w = this.toWorld(x, y, this.pxPerUnit);
    out.pos = w.pos; out.quat = this.trayQuat(it); out.scale = this.inTray(h.x, h.y) ? 0.8 : 1;
    return out;
  }
  /** Let go. Gives { u, q } if the hand was over the pot. The shard stays where it is until set() or giveBack(). */
  release() {
    if (!this.held) return null;
    const a = this.aim(), it = this.held.it;
    this.held = null; it.where = "loose";
    return { id: it.id, hit: a.hit };
  }
  giveBack(id, shake) {
    const it = this.items.get(id);
    if (!it) return;
    it.where = "back"; it.t = 0; it.from = { pos: it.pos.clone(), quat: it.quat.clone(), scale: it.scale }; it.shake = shake ? 0.32 : 0;
    this.kick();
  }
  turned(id) { const it = this.items.get(id); if (it) { it.angle ??= this.game.turn[id] - 1; this.kick(); } }
  /** A shard (or a lump of gold, which becomes the missing shard `at`) goes in, then the gold runs. */
  set(id, at, seams, onGold) {
    const it = this.items.get(id), p = this.pot, s = p.shards[at];
    this.items.delete(id); it.shadow.removeFromParent();
    if (this.guides) this.guides[at].visible = false;
    if (it.gold) {
      it.node.removeFromParent(); s.matrixAutoUpdate = true; p.group.add(s);
      const m = s.material[0]; m.emissive.set(0xffb52e);
      this.anims.push({ t: 0, d: 1.5, f: (k) => { m.emissiveIntensity = 0.14 + 1.8 * (1 - k) ** 2; } });
      for (let i = 0; i < 4; i++) this.sprinkle(this.worldOf(p.F.cells[at].home.p), 12, 0.7);
      this.pour(seams, 0.05, onGold);
    } else {
      p.group.attach(it.node); // same place, now turning with the pot
      const from = { pos: it.node.position.clone(), quat: it.node.quaternion.clone(), s: it.node.scale.x }, to = { pos: new V3(), quat: new Q4() };
      it.home.decompose(to.pos, to.quat, new V3());
      this.anims.push({ t: 0, d: 0.2, f: (k) => {
        const e = k * k * (3 - 2 * k); it.node.position.lerpVectors(from.pos, to.pos, e); it.node.quaternion.slerpQuaternions(from.quat, to.quat, e); it.node.scale.setScalar(from.s + (1 - from.s) * e);
        if (k >= 1) { it.node.removeFromParent(); s.matrix.identity(); p.group.add(s); }
      } });
      this.pour(seams, 0.17, onGold);
    }
    this.layTray(); this.kick();
  }
  worldOf(p) { this.scene.updateMatrixWorld(); return new V3(...p).applyMatrix4(this.pot.group.matrixWorld); }
  pour(seams, delay, onGold) {
    seams.forEach((k, i) => {
      const mat = this.goldMat.clone(); mat.emissive.set(0xffb52e); mat.emissiveIntensity = 1.7;
      const m = this.addSeam(this.pot, k, mat), rows = m.geometry.index.count / 24;
      m.geometry.setDrawRange(0, 0);
      const spark = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glow, ...GLOW })); spark.scale.setScalar(0.26); spark.visible = false; this.pot.group.add(spark);
      this.hot.push({ m, mat, rows, spark, t: -delay - i * 0.09, d: clamp(this.pot.F.edges[k].len * 0.75, 0.3, 0.95), started: false, onGold });
    });
  }
  /** The last seam is in: the gold flares once, the pot turns round. */
  celebrate() {
    const m = this.goldMat, cold = { c: m.emissive.clone(), i: m.emissiveIntensity };
    m.emissive.set(0xffb52e);
    this.anims.push({ t: 0, d: 2.4, f: (k) => { m.emissiveIntensity = 0.12 + 1.3 * Math.sin(Math.min(1, k * 1.4) * Math.PI) ** 2 * (1 - k); if (k >= 1) { m.emissive.copy(cold.c); m.emissiveIntensity = cold.i; } } });
    const e = this.pot.F.edges;
    for (let i = 0; i < e.length; i++) { const p = e[i].pts[Math.floor(e[i].pts.length / 2)]; this.sprinkle(this.worldOf(this.pot.V.point(...p)), 5, 0.6); }
    const y0 = this.yaw, to = y0 + TAU * (this.reduced ? 0 : 1) - wrapA(y0 - this.yawHome), p0 = this.pitch;
    this.yawV = 0; this.ghost && (this.ghost.visible = false);
    this.anims.push({ t: 0, d: 2.6, f: (k) => { const e2 = k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; this.yaw = y0 + (to - y0) * e2; this.pitch = p0 + (this.pitchHome - p0) * e2; } });
    this.finished = true;
    this.kick();
  }
  /** Show where a tray item goes: the pot turns to the gap, the shard's shape and the item glow. */
  hint(id, at) {
    this.unhint();
    const { V, F } = this.pot, c = F.cells[at];
    const l = new THREE.Mesh(this.pot.shards[at].geometry, this.hintMat); l.renderOrder = 9; this.pot.group.add(l); // the shard itself, made of light
    const g = new THREE.Mesh(this.under.geometry, new THREE.MeshBasicMaterial({ map: this.glow, ...GLOW })); g.renderOrder = -2; this.trayScene.add(g);
    const it = this.items.get(id);
    if (it) { const x = it.slot.x - this.tray.x, w = this.tray.w; if (x - this.scroll < 40 || x - this.scroll > w - 40) this.scroll = clamp(x - w / 2, 0, this.scrollMax); }
    this.hinted = { l, g, id, t: 0 };
    if (!V.dish) { this.yawTo = this.yaw + wrapA(-c.c[0] - this.yaw); this.yawV = 0; this.pitchTo = 0.24; }
    this.kick();
  }
  unhint() { if (this.hinted) { this.hinted.l.removeFromParent(); this.hinted.g.removeFromParent(); this.hinted = null; this.kick(); } }

  // ---- Turning the pot --------------------------------------------------------------------------------------------
  orbit(dx, dy, dt) {
    const k = 2.6 / Math.min(this.view.w, 520);
    this.yawTo = this.pitchTo = null; this.idleSpin = 0;
    this.yaw += dx * k; this.pitch = clamp(this.pitch + dy * k * 0.8, this.pot.V.dish ? 0.25 : -0.22, 1.35);
    this.yawV = dt > 0 ? clamp((dx * k) / dt, -9, 9) : 0;
    this.kick();
  }
  stop() { this.yawV = 0; this.scrollV = 0; }

  // ---- Frames -------------------------------------------------------------------------------------------------------
  kick(n = 2) { this.dirty = Math.max(this.dirty, n); this.onKick?.(); }
  busy() { return this.dirty > 0 || !!this.held || this.hot.length > 0 || this.anims.length > 0 || this.dustOn > 0 || !!this.hinted || Math.abs(this.yawV) > 0.02 || Math.abs(this.scrollV) > 4 || this.yawTo !== null || this.idleSpin > 0; }
  /** Nothing in flight that a test (or the end of a level) should wait for. */
  get settled() { return !this.held && !this.hot.length && !this.anims.length && ![...this.items.values()].some((i) => i.where !== "tray"); }

  update(dt) {
    if (this.dirty > 0) this.dirty--;
    if (!this.pot) return;
    // the pot
    if (this.held && !this.inTray(this.held.x, this.held.y)) { // hold a shard near the side of the screen: the pot turns
      const m = Math.min(46, this.W * 0.11), x = this.held.x, e = x < m ? (m - x) / m : x > this.W - m ? -(x - this.W + m) / m : 0;
      if (e) { this.yaw += e * 2.1 * dt; this.yawTo = null; }
      this.yawV = 0;
    }
    if (this.yawTo !== null) { const d = this.yawTo - this.yaw; this.yaw += d * (1 - Math.exp(-dt * 6)); if (Math.abs(d) < 0.004) this.yawTo = null; else this.dirty = 2; }
    if (this.pitchTo !== null) { const d = this.pitchTo - this.pitch; this.pitch += d * (1 - Math.exp(-dt * 6)); if (Math.abs(d) < 0.004) this.pitchTo = null; else this.dirty = 2; }
    if (!this.turning) { this.yaw += this.yawV * dt; this.yawV *= Math.exp(-dt * 3.2); if (Math.abs(this.yawV) < 0.02) this.yawV = 0; }
    if (this.idleSpin > 0) { this.yaw += dt * 0.42 * Math.min(1, this.idleSpin); this.idleSpin = Math.max(0, this.idleSpin - dt); }
    this.anims = this.anims.filter((a) => { a.t += dt; a.f(Math.min(1, a.t / a.d)); return a.t < a.d; });
    this.tilt.rotation.x = this.pitch; this.spin.rotation.y = this.yaw;
    const V = this.pot.V; this.under.position.set(0, -V.height / 2 * Math.cos(this.pitch) - 0.16 - 0.3 * Math.sin(Math.max(0, this.pitch)) * this.wheel.scale.x, -0.4);
    // the tray
    if (Math.abs(this.scrollV) > 4 && !this.sliding) { this.scroll = clamp(this.scroll + this.scrollV * dt, 0, this.scrollMax); this.scrollV *= Math.exp(-dt * 4); } else if (!this.sliding) this.scrollV = 0;
    const k = 1 - Math.exp(-dt * 13);
    for (const it of this.items.values()) {
      const turn = it.gold ? 0 : this.game.turn[it.id];
      if (it.angle === undefined) it.angle = turn;
      let da = (((turn - it.angle) % 4) + 4) % 4; if (da > 2.5) da -= 4;
      if (Math.abs(da) > 0.003) { it.angle += da * (1 - Math.exp(-dt * 16)); this.dirty = 2; } else it.angle = turn;
      if (it.where === "tray") {
        if (it.pos.distanceToSquared(it.slot) > 0.2 || Math.abs(it.scale - it.px) > 0.2) { it.pos.lerp(it.slot, k); it.scale += (it.px - it.scale) * k; this.dirty = 2; }
        it.node.position.set(it.pos.x - this.scroll, it.pos.y, 0); it.node.quaternion.copy(this.trayQuat(it)); it.node.scale.setScalar(it.scale); it.quat.copy(it.node.quaternion);
        const s = it.size * it.scale * 2.5; it.shadow.visible = true; it.shadow.scale.set(s, s, 1); it.shadow.position.set(it.pos.x - this.scroll + 5, it.pos.y - 8, -300);
        const near = it.pos.x - this.scroll > -90 && it.pos.x - this.scroll < this.W + 90; it.node.visible = near; it.shadow.visible = near;
      } else if (it.where === "held" && this.held) {
        this.tilt.updateMatrixWorld(true);
        const a = this.aim(), h = 1 - Math.exp(-dt * 20); it.pos.lerp(a.pos, h); it.quat.slerp(a.quat, h); it.scale += (a.scale - it.scale) * h;
        this.apply(it);
      } else if (it.where === "back") {
        it.t += dt; this.dirty = 2;
        if (it.t < it.shake) { it.pos.copy(it.from.pos); it.pos.x += Math.sin(it.t * 46) * 0.035 * (1 - it.t / it.shake); }
        else {
          const e = ease(Math.min(1, (it.t - it.shake) / 0.28)), w = this.toWorld(it.slot.x - this.scroll, -it.slot.y, it.px);
          it.pos.lerpVectors(it.from.pos, w.pos, e); it.quat.slerpQuaternions(it.from.quat, this.trayQuat(it), e); it.scale = it.from.scale + (w.scale - it.from.scale) * e;
          if (e >= 1) { it.where = "tray"; it.pos.copy(it.slot); it.scale = it.px; this.trayScene.add(it.node); it.shadow.visible = true; continue; }
        }
        this.apply(it);
      }
    }
    // the gold
    this.hot = this.hot.filter((h) => {
      h.t += dt;
      if (h.t < 0) return true;
      if (!h.started) { h.started = true; h.onGold?.(); }
      const f = Math.min(1, h.t / h.d), row = Math.floor(f * h.rows); h.m.geometry.setDrawRange(0, row * 24);
      if (f < 1 && row > 0) {
        const g = h.m.geometry, i = g.index.getX(Math.max(0, row * 24 - 3)); h.spark.visible = true; h.spark.position.fromBufferAttribute(g.attributes.position, i);
        if (Math.random() < 0.35) this.sprinkle(h.spark.getWorldPosition(new V3()), 1, 0.35);
      } else h.spark.visible = false;
      const cool = clamp((h.t - h.d) / 1.1, 0, 1); h.mat.emissiveIntensity = 0.12 + 1.6 * (1 - cool) ** 2.2;
      if (cool < 1) return true;
      h.m.material = this.goldMat; h.mat.dispose(); h.m.geometry.setDrawRange(0, Infinity); h.spark.removeFromParent(); h.spark.material.dispose();
      return false;
    });
    if (this.dustOn > 0) {
      let on = 0;
      for (let i = 0; i < this.dustN; i++) {
        if (this.dustL[i] <= 0) continue;
        this.dustL[i] -= dt; const j = i * 3, l = Math.max(0, this.dustL[i]);
        if (l > 0) on++;
        this.dustV[j + 1] -= 0.55 * dt; for (let a = 0; a < 3; a++) { this.dustV[j + a] *= 1 - 1.2 * dt; this.dustP[j + a] += this.dustV[j + a] * dt; }
        const c = l > 0 ? Math.min(1, l * 1.4) * (0.6 + 0.4 * Math.sin(l * 40 + i)) : 0; this.dustC[j] = c; this.dustC[j + 1] = c * 0.78; this.dustC[j + 2] = c * 0.4;
      }
      this.dustOn = on; this.dust.geometry.attributes.position.needsUpdate = this.dust.geometry.attributes.color.needsUpdate = true;
      if (!on) this.dirty = 2;
    }
    if (this.hinted) {
      const h = this.hinted; h.t += dt; const p = 0.55 + 0.45 * Math.sin(h.t * 5); this.hintMat.opacity = 0.12 + 0.5 * p;
      const it = this.items.get(h.id); if (it) { const s = it.slotSize * (1.5 + p * 0.25); h.g.scale.set(s, s, 1); h.g.position.set(it.pos.x - this.scroll, it.pos.y, -310); h.g.material.opacity = 0.35 + p * 0.45; }
      if (h.t > 6) this.unhint();
    }
  }
  apply(it) { it.node.position.copy(it.pos); it.node.quaternion.copy(it.quat); it.node.scale.setScalar(it.scale); it.node.visible = true; }

  draw(ts) {
    const dt = clamp((ts - this.last) / 1000, 0.001, 0.05), real = ts - this.last;
    this.last = ts;
    this.update(dt);
    this.adapt(real);
    this.render();
  }
  render() {
    const r = this.r;
    r.setRenderTarget(null); r.clear();
    if (this.tray && this.items.size && !this.finished) { // the shards on the cloth, cut off at its edges
      const t = this.tray; r.setScissorTest(true); r.setScissor(t.x, this.H - t.y - t.h, t.w, t.h); r.render(this.trayScene, this.trayCam); r.setScissorTest(false); r.clearDepth();
    }
    if (this.pot) r.render(this.scene, this.cam);
  }
  /** Too slow for this phone? Draw fewer pixels. */
  adapt(ms) {
    if (ms > 300 || document.hidden) { this.slow = 0; if (ms < 3000 && this.bad !== undefined && ++this.bad > 4 && this.ratio > 0.8) this.shrink(); else this.bad ??= 0; return; }
    this.bad = 0; this.slow = ms > 42 ? this.slow + 1 : Math.max(0, this.slow - 0.5);
    if (this.slow > 14 && this.ratio > 0.8) this.shrink();
  }
  shrink() { this.slow = 0; this.bad = 0; this.ratio = Math.max(0.75, this.ratio * 0.75); this.r.setPixelRatio(this.ratio); this.r.setSize(this.W, this.H, false); }

  /** A picture of a finished pot (for the shelf): a canvas of size x size pixels. */
  picture(spec, size) {
    const game = new Game(spec), pot = this.build(game, true, 1024), { V } = pot;
    const hold = [this.tilt.rotation.x, this.spin.rotation.y, this.wheel.parent];
    const old = this.pot; if (old) this.spin.remove(old.group);
    this.wheel.removeFromParent(); this.under.visible = false; const dv = this.dust.visible; this.dust.visible = false;
    pot.group.position.y = -V.height / 2; this.spin.add(pot.group); this.tilt.rotation.x = V.dish ? 1.12 : 0.2; this.spin.rotation.y = 0;
    const up = V.dish ? V.radius : V.height / 2 + 0.14 * V.radius, R = Math.max(up, V.radius) * 1.06, cam = new THREE.PerspectiveCamera(FOV, 1, 0.1, 60); cam.position.z = R / Math.tan((FOV / 2) * Math.PI / 180) + V.radius * 0.5;
    const s = this.sun.shadow.camera, Rs = Math.max(V.height / 2 + 0.25, V.radius) * 1.5; this.sun.position.set(-3.2, 4.6, 5.2); s.left = s.bottom = -Rs; s.right = s.top = Rs; s.near = 1; s.far = 14; s.updateProjectionMatrix();
    const r = this.r, pr = r.getPixelRatio(), px = size / pr, out = document.createElement("canvas"); out.width = out.height = size;
    const full = new THREE.Vector4(); r.getViewport(full);
    const grown = this.canvas.width < size || this.canvas.height < size;
    if (grown) r.setSize(Math.max(this.W || 0, px), Math.max(this.H || 0, px), false);
    r.setViewport(0, 0, px, px); r.setScissor(0, 0, px, px); r.setScissorTest(true); r.clear(); r.render(this.scene, cam);
    out.getContext("2d").drawImage(this.canvas, 0, this.canvas.height - size, size, size, 0, 0, size, size);
    r.setScissorTest(false); r.setViewport(full);
    this.spin.remove(pot.group); pot.dispose(); this.under.visible = true; this.dust.visible = dv;
    if (old) this.spin.add(old.group); hold[2]?.add(this.wheel); this.tilt.rotation.x = hold[0]; this.spin.rotation.y = hold[1];
    if (grown && this.W) r.setSize(this.W, this.H, false);
    this.frameCamera(); this.kick(3);
    return out;
  }
}
