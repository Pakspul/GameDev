// The meshes of a track, built from its data when it loads: the ground, the road (a ribbon along the centre
// line), kerbs on the inside of bends, walls along both edges, the start line, and props around it.
// About ten draw calls for the lot. dispose() frees it all when another track loads.
import { THREE, canvasTexture } from "./geo.js";
import { THEMES } from "./themes.js";
import { PROPS } from "./props.js";
import { rng } from "../rng.js";

const WALL_H = 0.9, WALL_T = 0.6;

export class TrackView {
  constructor(scene, track) {
    this.scene = scene; this.track = track;
    this.theme = THEMES[track.theme] || THEMES.scrapyard;
    this.group = new THREE.Group();
    this.disposables = [];
    this.bounds();
    this.buildGround();
    this.buildRoad();
    this.buildKerbs();
    this.buildWalls();
    this.buildStart();
    this.buildProps();
    scene.add(this.group);
  }

  keep(...things) { this.disposables.push(...things); return things[0]; }

  bounds() {
    const t = this.track;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (let i = 0; i < t.n; i++) { x0 = Math.min(x0, t.X[i]); x1 = Math.max(x1, t.X[i]); y0 = Math.min(y0, t.Y[i]); y1 = Math.max(y1, t.Y[i]); }
    this.box = { x0, y0, x1, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0 };
  }

  buildGround() {
    const th = this.theme, b = this.box, size = Math.max(b.w, b.h) + 520;
    const g = this.keep(new THREE.PlaneGeometry(size, size, 48, 48));
    g.rotateX(-Math.PI / 2);
    const a = new THREE.Color(th.ground[0]), c2 = new THREE.Color(th.ground[1]), col = [], p = g.attributes.position, tmp = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i);
      const n = Math.sin(x * 0.045 + Math.cos(z * 0.031) * 2) * 0.5 + Math.sin(z * 0.052 - x * 0.013) * 0.5;
      tmp.copy(a).lerp(c2, n * 0.5 + 0.5);
      col.push(tmp.r, tmp.g, tmp.b);
    }
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    const m = new THREE.Mesh(g, this.keep(new THREE.MeshLambertMaterial({ vertexColors: true })));
    m.position.set(b.cx, -0.03, b.cy);
    this.group.add(m);
  }

  roadTexture() {
    const th = this.theme;
    return canvasTexture(128, 256, (ctx, w, h) => {
      ctx.fillStyle = th.road; ctx.fillRect(0, 0, w, h);
      const r = rng(7);
      for (let i = 0; i < 900; i++) {
        ctx.fillStyle = r() < 0.5 ? th.roadSpeck : "rgba(0,0,0,0.18)";
        ctx.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);
      }
      // A darker band where the wheels go, and the white edge lines.
      ctx.fillStyle = "rgba(0,0,0,0.07)"; ctx.fillRect(w * 0.25, 0, w * 0.5, h);
      ctx.fillStyle = th.line; ctx.fillRect(w * 0.025, 0, w * 0.025, h); ctx.fillRect(w * 0.95, 0, w * 0.025, h);
      if (this.track.theme === "ice") { ctx.strokeStyle = "rgba(255,255,255,0.35)"; for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.moveTo(r() * w, r() * h); ctx.lineTo(r() * w, r() * h); ctx.stroke(); } }
    }, true);
  }

  buildRoad() {
    const t = this.track, n = t.n, pos = [], uv = [], idx = [];
    for (let i = 0; i <= n; i++) {
      const k = i % n, W = t.W[k];
      pos.push(t.X[k] - t.NX[k] * W, 0, t.Y[k] - t.NY[k] * W, t.X[k] + t.NX[k] * W, 0, t.Y[k] + t.NY[k] * W);
      const v = i * t.step / 12;
      uv.push(0, v, 1, v);
    }
    for (let i = 0; i < n; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = this.keep(new THREE.BufferGeometry());
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    const tex = this.keep(this.roadTexture());
    this.group.add(new THREE.Mesh(g, this.keep(new THREE.MeshLambertMaterial({ map: tex }))));
  }

  /** Red and white (or the theme's) kerbs on the inside of every real bend. */
  buildKerbs() {
    const t = this.track, th = this.theme, pos = [], col = [], cA = new THREE.Color(th.kerb[0]), cB = new THREE.Color(th.kerb[1]);
    for (let i = 0; i < t.n; i++) {
      const j = t.idx(i + 1), k = t.K[i];
      if (Math.abs(k) < 1 / 70) continue;
      const side = Math.sign(k), c = Math.floor(i / 2) % 2 ? cA : cB;
      const q = (m, lat) => [t.X[m] + t.NX[m] * lat * side, 0.02, t.Y[m] + t.NY[m] * lat * side];
      const a = q(i, t.W[i] - 1.3), b = q(i, t.W[i]), cc = q(j, t.W[j] - 1.3), d = q(j, t.W[j]);
      // Facing up whichever side the kerb is on.
      const tri = side > 0 ? [a, b, cc, b, d, cc] : [a, cc, b, b, cc, d];
      for (const p of tri) { pos.push(...p); col.push(c.r, c.g, c.b); }
    }
    if (!pos.length) return;
    const g = this.keep(new THREE.BufferGeometry());
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    this.group.add(new THREE.Mesh(g, this.keep(new THREE.MeshLambertMaterial({ vertexColors: true }))));
  }

  /** A low wall along each edge, in stripes of the theme's two colours, with a lighter top. */
  buildWalls() {
    const t = this.track, th = this.theme, pos = [], col = [];
    const cA = new THREE.Color(th.wall[0]), cB = new THREE.Color(th.wall[1]), top = new THREE.Color(th.wallTop);
    const quad = (p0, p1, p2, p3, c) => { for (const p of [p0, p1, p2, p1, p3, p2]) { pos.push(...p); col.push(c.r, c.g, c.b); } };
    for (const side of [-1, 1]) {
      for (let i = 0; i < t.n; i++) {
        const j = t.idx(i + 1);
        const at = (m, lat, y) => [t.X[m] + t.NX[m] * lat * side, y, t.Y[m] + t.NY[m] * lat * side];
        const inI = t.W[i] + 0.05, inJ = t.W[j] + 0.05, outI = inI + WALL_T, outJ = inJ + WALL_T;
        const c = Math.floor(i / 3) % 2 ? cA : cB;
        const a0 = at(i, inI, 0), a1 = at(i, inI, WALL_H), b0 = at(j, inJ, 0), b1 = at(j, inJ, WALL_H);
        const o0 = at(i, outI, 0), o1 = at(i, outI, WALL_H), p0 = at(j, outJ, 0), p1 = at(j, outJ, WALL_H);
        if (side > 0) { quad(a0, b0, a1, b1, c); quad(a1, b1, o1, p1, top); quad(o0, o1, p0, p1, c); }
        else { quad(a0, a1, b0, b1, c); quad(a1, o1, b1, p1, top); quad(o0, p0, o1, p1, c); }
      }
    }
    const g = this.keep(new THREE.BufferGeometry());
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    this.group.add(new THREE.Mesh(g, this.keep(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }))));
  }

  buildStart() {
    const t = this.track, W = t.W[0] * 2;
    const tex = this.keep(canvasTexture(128, 16, (ctx, w, h) => {
      for (let x = 0; x < 16; x++) for (let y = 0; y < 2; y++) { ctx.fillStyle = (x + y) % 2 ? "#111" : "#f4f4f4"; ctx.fillRect(x * 8, y * 8, 8, 8); }
    }));
    const m = new THREE.Mesh(this.keep(new THREE.PlaneGeometry(W, 2)), this.keep(new THREE.MeshLambertMaterial({ map: tex })));
    m.rotation.x = -Math.PI / 2;
    m.rotation.z = -Math.atan2(t.TY[0], t.TX[0]) + Math.PI / 2;
    m.position.set(t.X[0], 0.025, t.Y[0]);
    this.group.add(m);
    // The grid boxes.
    const mark = this.keep(new THREE.MeshBasicMaterial({ color: this.theme.line, transparent: true, opacity: 0.7 }));
    const bar = this.keep(new THREE.PlaneGeometry(2.6, 0.25));
    for (const p of t.grid) {
      const b = new THREE.Mesh(bar, mark);
      b.rotation.x = -Math.PI / 2; b.rotation.z = -p.heading + Math.PI / 2;
      b.position.set(p.x + Math.cos(p.heading) * 2.6, 0.025, p.y + Math.sin(p.heading) * 2.6);
      this.group.add(b);
    }
  }

  /** Props beside the road (near) and further out (far), never on it. */
  buildProps() {
    const t = this.track, th = this.theme, rand = rng((t.def.seed || 1) * 7919), loc = {};
    const spots = {};
    const add = (kind, x, y, rot, s) => (spots[kind] ||= []).push({ x, y, rot, s });
    const clear = (x, y, r) => { t.locate(x, y, -1, loc); return Math.abs(loc.lat) - loc.half > r + 1.6; };
    const near = Object.entries(th.props), far = Object.entries(th.far || {});
    for (const [kind, count] of near) {
      const def = PROPS[kind];
      for (let k = 0, tries = 0; k < count && tries < count * 12; tries++) {
        const i = rand.int(t.n), side = rand() < 0.5 ? -1 : 1, d = 1.8 + def.r + rand() ** 2 * 26;
        const x = t.X[i] + t.NX[i] * side * (t.W[i] + d), y = t.Y[i] + t.NY[i] * side * (t.W[i] + d);
        if (!clear(x, y, def.r)) continue;
        add(kind, x, y, rand() * Math.PI * 2, def.scale[0] + rand() * (def.scale[1] - def.scale[0])); k++;
      }
    }
    for (const [kind, count] of far) {
      const def = PROPS[kind], b = this.box;
      for (let k = 0, tries = 0; k < count && tries < count * 12; tries++) {
        const x = b.x0 - 120 + rand() * (b.w + 240), y = b.y0 - 100 + rand() * (b.h + 200);
        if (!clear(x, y, def.r + 6)) continue;
        add(kind, x, y, rand() * Math.PI * 2, def.scale[0] + rand() * (def.scale[1] - def.scale[0])); k++;
      }
    }
    const lit = this.keep(new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
    const glowMat = this.keep(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending }));
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
    for (const [kind, list] of Object.entries(spots)) {
      const def = PROPS[kind];
      const geo = kind === "building" ? this.keep(this.buildingGeometry()) : this.keep(def.geo());
      const mat = kind === "building" ? this.keep(this.buildingMaterial()) : lit;
      const mesh = new THREE.InstancedMesh(geo, mat, list.length);
      const glow = def.glow ? new THREE.InstancedMesh(this.keep(def.glow()), glowMat, list.length) : null;
      list.forEach((s, k) => {
        q.setFromAxisAngle(up, s.rot);
        const sc = kind === "building" ? new THREE.Vector3(10 + rand() * 14, 14 + rand() * 34, 10 + rand() * 14) : new THREE.Vector3(s.s, s.s, s.s);
        m4.compose(new THREE.Vector3(s.x, 0, s.y), q, sc);
        mesh.setMatrixAt(k, m4);
        if (glow) glow.setMatrixAt(k, m4);
        c.set(def.tint[rand.int(def.tint.length)]);
        mesh.setColorAt(k, c);
      });
      this.group.add(mesh);
      if (glow) this.group.add(glow);
    }
  }

  buildingGeometry() {
    const g = new THREE.BoxGeometry(1, 1, 1);
    g.translate(0, 0.5, 0);
    // Windows on the sides only: squash the roof's UVs into a dark corner of the texture.
    const uv = g.attributes.uv;
    for (let f = 0; f < 6; f++) if (f === 2 || f === 3) for (let v = 0; v < 4; v++) uv.setXY(f * 4 + v, 0.01, 0.01);
    return g;
  }

  buildingMaterial() {
    const r = rng(99);
    const draw = (lit) => (ctx, w, h) => {
      ctx.fillStyle = lit ? "#000" : "#2a2f3a"; ctx.fillRect(0, 0, w, h);
      for (let y = 0; y < 16; y++) for (let x = 0; x < 6; x++) {
        const on = r() < 0.35;
        ctx.fillStyle = lit ? (on ? ["#ffd98a", "#9fe8ff", "#ff9ad5"][r.int(3)] : "#000") : (on ? "#c9b98a" : "#1a1e26");
        ctx.fillRect(4 + x * 10, 4 + y * 15, 6, 9);
      }
    };
    const map = this.keep(canvasTexture(64, 256, draw(false)));
    const glow = this.keep(canvasTexture(64, 256, draw(true)));
    return new THREE.MeshLambertMaterial({ map, emissive: 0xffffff, emissiveMap: glow, emissiveIntensity: 0.9 });
  }

  dispose() {
    this.scene.remove(this.group);
    for (const d of this.disposables) if (d && d.dispose) d.dispose();
  }
}
