// Effects: particles (smoke and dust in one draw, sparks, fire and flashes in another, additive), the rounds
// in flight, skid marks (a ring buffer of flat quads), mines, oil slicks and the pickups. Everything is
// pooled; nothing is created while racing.
import { THREE, part, merge, box, cyl } from "./geo.js";
import { CONFIG } from "../config.js";

const VERT = `
attribute float size; attribute float alpha; attribute vec3 pcolor;
varying vec3 vColor; varying float vAlpha;
uniform float uScale;
void main() {
  vColor = pcolor; vAlpha = alpha;
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = size * uScale / -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const FRAG = `
varying vec3 vColor; varying float vAlpha;
void main() {
  float r = length(gl_PointCoord - 0.5);
  if (r > 0.5) discard;
  gl_FragColor = vec4(vColor, vAlpha * smoothstep(0.5, 0.12, r));
  #include <colorspace_fragment>
}`;

class Particles {
  constructor(max, additive, uniforms) {
    this.max = max; this.n = 0;
    this.p = new Float32Array(max * 3); this.v = new Float32Array(max * 3);
    this.life = new Float32Array(max); this.age = new Float32Array(max);
    this.s0 = new Float32Array(max); this.s1 = new Float32Array(max); this.a0 = new Float32Array(max);
    this.c = new Float32Array(max * 3); this.drag = new Float32Array(max); this.grav = new Float32Array(max);
    const g = new THREE.BufferGeometry();
    this.pos = new THREE.BufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.col = new THREE.BufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.size = new THREE.BufferAttribute(new Float32Array(max), 1).setUsage(THREE.DynamicDrawUsage);
    this.alpha = new THREE.BufferAttribute(new Float32Array(max), 1).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute("position", this.pos); g.setAttribute("pcolor", this.col); g.setAttribute("size", this.size); g.setAttribute("alpha", this.alpha);
    g.setDrawRange(0, 0);
    this.mat = new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, uniforms, transparent: true, depthWrite: false,
      blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    });
    this.points = new THREE.Points(g, this.mat);
    this.points.frustumCulled = false;
    this.geo = g;
  }

  spawn(x, y, z, vx, vy, vz, life, s0, s1, color, alpha, drag = 1, grav = 0) {
    let i = this.n;
    if (i >= this.max) { // full: replace the oldest-looking one
      i = 0; let best = -1;
      for (let k = 0; k < this.max; k += 7) { const f = this.age[k] / this.life[k]; if (f > best) { best = f; i = k; } }
    } else this.n++;
    this.p[i * 3] = x; this.p[i * 3 + 1] = y; this.p[i * 3 + 2] = z;
    this.v[i * 3] = vx; this.v[i * 3 + 1] = vy; this.v[i * 3 + 2] = vz;
    this.life[i] = life; this.age[i] = 0; this.s0[i] = s0; this.s1[i] = s1; this.a0[i] = alpha;
    this.c[i * 3] = color.r; this.c[i * 3 + 1] = color.g; this.c[i * 3 + 2] = color.b;
    this.drag[i] = drag; this.grav[i] = grav;
  }

  update(dt) {
    const P = this.pos.array, C = this.col.array, S = this.size.array, A = this.alpha.array;
    for (let i = 0; i < this.n; i++) {
      this.age[i] += dt;
      if (this.age[i] >= this.life[i]) { this.swap(i, --this.n); i--; continue; }
      const k = Math.max(0, 1 - this.drag[i] * dt);
      this.v[i * 3] *= k; this.v[i * 3 + 1] = this.v[i * 3 + 1] * k - this.grav[i] * dt; this.v[i * 3 + 2] *= k;
      this.p[i * 3] += this.v[i * 3] * dt; this.p[i * 3 + 1] += this.v[i * 3 + 1] * dt; this.p[i * 3 + 2] += this.v[i * 3 + 2] * dt;
      if (this.p[i * 3 + 1] < 0.05) { this.p[i * 3 + 1] = 0.05; this.v[i * 3 + 1] *= -0.3; }
    }
    for (let i = 0; i < this.n; i++) {
      const f = this.age[i] / this.life[i];
      P[i * 3] = this.p[i * 3]; P[i * 3 + 1] = this.p[i * 3 + 1]; P[i * 3 + 2] = this.p[i * 3 + 2];
      C[i * 3] = this.c[i * 3]; C[i * 3 + 1] = this.c[i * 3 + 1]; C[i * 3 + 2] = this.c[i * 3 + 2];
      S[i] = this.s0[i] + (this.s1[i] - this.s0[i]) * f;
      A[i] = this.a0[i] * (1 - f);
    }
    this.geo.setDrawRange(0, this.n);
    this.pos.needsUpdate = this.col.needsUpdate = this.size.needsUpdate = this.alpha.needsUpdate = true;
  }

  swap(a, b) {
    for (const arr of [this.p, this.v, this.c]) for (let k = 0; k < 3; k++) arr[a * 3 + k] = arr[b * 3 + k];
    for (const arr of [this.life, this.age, this.s0, this.s1, this.a0, this.drag, this.grav]) arr[a] = arr[b];
  }

  clear() { this.n = 0; this.geo.setDrawRange(0, 0); }
}

const col = (hex) => new THREE.Color(hex);
const SMOKE = col("#5b5652"), DUST = col("#a89a86"), SPARK = col("#ffc86a"), FIRE = col("#ff7a24"), FLASH = col("#fff0b0"), BLUE = col("#7ad8ff"), BLACK = col("#2a2725");
const PICK_COL = { cash: col("#7dff8a"), repair: col("#ff5b5b"), ammo: col("#ffd35b"), turbo: col("#6bd6ff") };
const SKIDS = 1400;

export class Fx {
  constructor(scene) {
    this.scene = scene;
    this.uniforms = { uScale: { value: 400 } };
    this.soft = new Particles(900, false, this.uniforms);
    this.glow = new Particles(900, true, this.uniforms);
    this.rounds = new Particles(300, true, this.uniforms);
    scene.add(this.soft.points, this.glow.points, this.rounds.points);
    this.reduce = false;

    // Skid marks: flat dark quads, reused in a ring.
    const sg = new THREE.PlaneGeometry(0.3, 0.6); sg.rotateX(-Math.PI / 2);
    this.skids = new THREE.InstancedMesh(sg, new THREE.MeshBasicMaterial({ color: 0x0c0c0c, transparent: true, opacity: 0.38, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), SKIDS);
    this.skids.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.skids.frustumCulled = false;
    this.skidN = 0; this.skidNext = 0; this.lastSkid = new Map();
    this.hideAll(this.skids, SKIDS);
    scene.add(this.skids);

    // Mines (a dark disc and a blinking light) and oil slicks.
    this.mines = new THREE.InstancedMesh(merge([part(cyl(0.55, 0.65, 0.22, 10), "#2b2d30", { y: 0.11 }), part(cyl(0.2, 0.2, 0.08, 8), "#555a60", { y: 0.26 })]),
      new THREE.MeshLambertMaterial({ vertexColors: true }), 64);
    this.mineLights = new THREE.InstancedMesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: 0xff3030 }), 64);
    const og = new THREE.CircleGeometry(1, 20); og.rotateX(-Math.PI / 2);
    this.oils = new THREE.InstancedMesh(og, new THREE.MeshBasicMaterial({ color: 0x07070b, transparent: true, opacity: 0.82, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 }), 48);
    for (const m of [this.mines, this.mineLights, this.oils]) { m.count = 0; m.frustumCulled = false; scene.add(m); }

    this.pickGroup = new THREE.Group();
    scene.add(this.pickGroup);
    this.pickViews = [];
    this.tmp = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.v3 = new THREE.Vector3(); this.s3 = new THREE.Vector3(); this.up = new THREE.Vector3(0, 1, 0);
  }

  hideAll(mesh, n) {
    const m = new THREE.Matrix4().makeScale(0, 0, 0);
    for (let i = 0; i < n; i++) mesh.setMatrixAt(i, m);
    mesh.instanceMatrix.needsUpdate = true;
  }

  /** A new race: clear everything and make the pickups. */
  reset(race) {
    this.soft.clear(); this.glow.clear(); this.rounds.clear();
    this.hideAll(this.skids, SKIDS); this.skidNext = 0; this.lastSkid.clear();
    for (const v of this.pickViews) { v.mesh.geometry.dispose(); v.mesh.material.dispose(); v.ring.geometry.dispose(); v.ring.material.dispose(); }
    this.pickGroup.clear();
    this.pickViews = race ? race.pickups.map((p) => {
      const mesh = new THREE.Mesh(pickupGeometry(p.kind), new THREE.MeshLambertMaterial({ vertexColors: true, emissive: PICK_COL[p.kind], emissiveIntensity: 0.25 }));
      const ring = new THREE.Mesh(new THREE.RingGeometry(1.1, 1.5, 24), new THREE.MeshBasicMaterial({ color: PICK_COL[p.kind], transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending }));
      ring.rotation.x = -Math.PI / 2; ring.position.set(p.x, 0.04, p.y);
      mesh.position.set(p.x, 1, p.y);
      this.pickGroup.add(mesh, ring);
      return { p, mesh, ring };
    }) : [];
  }

  setScale(px) { this.uniforms.uScale.value = px; }

  // ---- Emitters (called by the car views and by race events) ----
  smoke(x, y, z, vx, vy, size, alpha) {
    this.soft.spawn(x, y, z, vx * 0.2 + (Math.random() - 0.5), 1.6 + Math.random(), vy * 0.2 + (Math.random() - 0.5), 1.6 + Math.random() * 0.8, size, size * 3.2, alpha > 0.15 ? SMOKE : BLACK, alpha > 0.15 ? alpha : 0.55, 0.6, -0.4);
  }
  dust(x, z, vx, vz) { this.soft.spawn(x, 0.4, z, vx * 0.15, 0.6, vz * 0.15, 0.9, 0.8, 2.6, DUST, 0.3, 1.2); }
  fire(x, y, z, size) { this.glow.spawn(x + (Math.random() - 0.5) * 0.8, y, z + (Math.random() - 0.5) * 0.8, 0, 2.5 + Math.random() * 2, 0, 0.4 + Math.random() * 0.3, size, size * 0.3, FIRE, 0.9, 1); }
  flame(x, y, z, dx, dz) { this.glow.spawn(x, y, z, dx * 14, 0.3, dz * 14, 0.14, 0.9, 0.25, Math.random() < 0.5 ? BLUE : FIRE, 0.9, 2); }
  muzzle(x, y, z) { this.glow.spawn(x, y, z, 0, 0, 0, 0.05, 1.1, 0.4, FLASH, 1, 0); }
  sparks(x, z, n, speed = 10, color = SPARK) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, s = speed * (0.4 + Math.random());
      this.glow.spawn(x, 0.6, z, Math.cos(a) * s, 2 + Math.random() * 5, Math.sin(a) * s, 0.25 + Math.random() * 0.25, 0.35, 0.1, color, 1, 2, 14);
    }
  }
  explosion(x, z, big) {
    const k = big ? 1.6 : 1;
    this.glow.spawn(x, 1.2, z, 0, 0, 0, 0.18, 9 * k, 14 * k, FLASH, 1, 0);
    for (let i = 0; i < 18 * k; i++) {
      const a = Math.random() * Math.PI * 2, s = (3 + Math.random() * 7) * k;
      this.glow.spawn(x, 1, z, Math.cos(a) * s, 3 + Math.random() * 6, Math.sin(a) * s, 0.5 + Math.random() * 0.4, 2.2 * k, 0.6, FIRE, 0.95, 2.5, 3);
    }
    for (let i = 0; i < 12 * k; i++) {
      const a = Math.random() * Math.PI * 2, s = (1 + Math.random() * 4) * k;
      this.soft.spawn(x, 1.2, z, Math.cos(a) * s, 2 + Math.random() * 3, Math.sin(a) * s, 1.6 + Math.random(), 2 * k, 6 * k, BLACK, 0.6, 1, -0.5);
    }
    this.sparks(x, z, 16 * k, 16);
  }
  pickup(x, z, kind) {
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2;
      this.glow.spawn(x, 1, z, Math.cos(a) * 5, 3, Math.sin(a) * 5, 0.45, 0.7, 0.2, PICK_COL[kind] || SPARK, 1, 3);
    }
  }
  skid(key, x, z, h) {
    const last = this.lastSkid.get(key);
    if (last && Math.hypot(x - last[0], z - last[1]) < 0.5) return;
    this.lastSkid.set(key, [x, z]);
    this.q.setFromAxisAngle(this.up, -h + Math.PI / 2);
    this.tmp.compose(this.v3.set(x, 0.012, z), this.q, this.s3.set(1, 1, 1));
    this.skids.setMatrixAt(this.skidNext, this.tmp);
    this.skidNext = (this.skidNext + 1) % SKIDS;
    this.skids.instanceMatrix.needsUpdate = true;
  }
  /** Things that happened in the race this frame. */
  events(list, cars) {
    for (const e of list) {
      switch (e.type) {
        case "hit": this.sparks(e.x, e.y, 4, 8); break;
        case "spark": this.sparks(e.x, e.y, 3, 6, DUST); break;
        case "wall": if (e.power > 7) this.sparks(e.x, e.y, Math.min(14, e.power / 1.5 | 0), 9); break;
        case "ram": this.sparks(e.x, e.y, Math.min(18, e.power | 0), 10); break;
        case "boom": this.explosion(e.x, e.y, false); break;
        case "wreck": this.explosion(e.x, e.y, true); break;
        case "pick": this.pickup(e.x, e.y, e.kind); break;
        case "drop": this.soft.spawn(e.x, 0.4, e.y, 0, 0.5, 0, 0.6, 0.8, 2, DUST, 0.35, 2); break;
        case "oil": this.soft.spawn(e.x, 0.3, e.y, 0, 1, 0, 0.5, 1, 2.5, BLACK, 0.5, 2); break;
        case "turbo": { const c = cars.find((o) => o.id === e.car); if (c) this.glow.spawn(c.x, 0.8, c.y, 0, 0, 0, 0.2, 5, 8, BLUE, 0.7, 0); break; }
      }
    }
  }

  /** Every frame: move particles, place the rounds, mines, oil and pickups. */
  update(dt, race, time) {
    if (race) {
      const R = this.rounds;
      R.n = 0;
      for (const b of race.arms.bullets) {
        if (R.n + 2 > R.max) break;
        const sp = Math.hypot(b.vx, b.vy) || 1;
        R.spawn(b.x, 1.05, b.y, 0, 0, 0, 1, 0.55, 0.55, SPARK, 1, 0);
        R.spawn(b.x - b.vx / sp * 0.9, 1.05, b.y - b.vy / sp * 0.9, 0, 0, 0, 1, 0.35, 0.35, FIRE, 0.7, 0);
      }
      R.update(0);
      const M = race.arms.mines;
      this.mines.count = this.mineLights.count = Math.min(64, M.length);
      for (let i = 0; i < this.mines.count; i++) {
        const m = M[i];
        this.tmp.makeTranslation(m.x, 0, m.y);
        this.mines.setMatrixAt(i, this.tmp);
        const on = m.t > CONFIG.mine.arm && Math.sin(time * 9 + i) > 0;
        this.tmp.makeTranslation(m.x, on ? 0.32 : -5, m.y);
        this.mineLights.setMatrixAt(i, this.tmp);
      }
      this.mines.instanceMatrix.needsUpdate = this.mineLights.instanceMatrix.needsUpdate = true;
      const O = race.arms.oils;
      this.oils.count = Math.min(48, O.length);
      for (let i = 0; i < this.oils.count; i++) {
        const o = O[i], grow = Math.min(1, o.t / 0.3), fade = Math.min(1, (CONFIG.oil.life - o.t) / 3), r = o.r * grow * fade;
        this.tmp.compose(this.v3.set(o.x, 0.015, o.y), this.q.identity(), this.s3.set(r, 1, r));
        this.oils.setMatrixAt(i, this.tmp);
      }
      this.oils.instanceMatrix.needsUpdate = true;
      for (const v of this.pickViews) {
        const on = v.p.t <= 0;
        v.mesh.visible = v.ring.visible = on;
        if (on) { v.mesh.rotation.y = time * 2; v.mesh.position.y = 1 + Math.sin(time * 3 + v.p.x) * 0.2; }
      }
    }
    this.soft.update(dt);
    this.glow.update(dt);
  }
}

function pickupGeometry(kind) {
  const P = (g, c, t) => part(g, c, t);
  switch (kind) {
    case "cash": return merge([P(cyl(0.8, 0.8, 0.22, 16), "#e8c440", { rz: Math.PI / 2 }), P(box(0.24, 0.9, 0.3), "#8a6a10", { x: 0.01 })]);
    case "repair": return merge([P(box(1.2, 1.2, 1.2), "#f4f4f4"), P(box(1.24, 0.3, 0.9), "#d02a2a"), P(box(1.24, 0.9, 0.3), "#d02a2a")]);
    case "ammo": return merge([P(box(1.3, 0.8, 0.9), "#5c6b3a"), P(box(1.34, 0.16, 0.94), "#d8b23f")]);
    default: return merge([P(box(0.5, 0.5, 1.2), "#3fb6e8", { x: -0.3 }), P(cyl(0, 0.6, 0.9, 4), "#3fb6e8", { x: 0.4, rz: -Math.PI / 2 })]);
  }
}
