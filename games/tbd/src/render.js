// TBD's renderer: the ground from cached chunk images, the things on it, the hero, then darkness with holes of light
// in it, then a coloured glow on top, then snow or dust in the air. Markers (scan, pings, arrows, the stick, the dev
// rings) are drawn on the screen afterwards, so they stay sharp.
import { CHUNK, crawlers, darkness, hash2, SKID, RING, DEEP } from "./world.js";
import { STYLES, paintGround, stonePath } from "./styles.js";
import { drawBuilding, drawLinks, drawGrid, drawDrones, drawAreas, ORE_COLOR } from "./drawBase.js";

const TAU = Math.PI * 2;

/** Colours of the map icons and markers, the same in every style. */
export const ICON = {
  pod: "#ffb35c", cell: "#7fb2ff", dock: "#7fe8ff", portal: "#b48cff", vent: "#ff8a3d", wreck: "#c3ccd6", probe: "#ff5a5a", ruin: "#5ff2d0", camp: "#ff4a6a",
  machine: "#ffbe3d", cave: "#9aa5b5", iron: "#d0784a", copper: "#4fd0b0", crystal: "#c08cff", scrap: "#a0a8b2",
};

export class Renderer {
  constructor(canvas, world) {
    this.cv = canvas; this.ctx = canvas.getContext("2d");
    this.world = world;
    this.cache = new Map();
    this.light = document.createElement("canvas");
    this.flakes = Array.from({ length: 80 }, (_, i) => ({ x: hash2(1, i, 0), y: hash2(2, i, 0), s: 0.5 + hash2(3, i, 0), z: 0.4 + hash2(4, i, 0) * 0.8 }));
    this.setStyle("frost");
  }
  setWorld(world) { this.world = world; this.cache.clear(); }
  /** Paint these chunks again (built over: the scenery under a building is gone). */
  repaint(keys) { for (const k of keys) this.cache.delete(k); }
  setStyle(id) { this.st = STYLES[id] || STYLES.frost; this.cache.clear(); }
  resize(w, h, dpr) {
    this.w = w; this.h = h; this.dpr = dpr;
    this.cv.width = Math.round(w * dpr); this.cv.height = Math.round(h * dpr);
  }

  chunkImage(cx, cy, budget) {
    const key = cx + "," + cy;
    let c = this.cache.get(key);
    if (c) { this.cache.delete(key); this.cache.set(key, c); return c; } // keep the most recent last
    if (budget.n <= 0) return null;
    budget.n--;
    c = document.createElement("canvas");
    c.width = c.height = CHUNK * this.st.ppw;
    paintGround(c, this.world.chunk(cx, cy), this.st);
    this.cache.set(key, c);
    if (this.cache.size > 120) this.cache.delete(this.cache.keys().next().value);
    return c;
  }

  /**
   * One frame. v: { cam: {x, y, zoom}, hero, t, scan: {x, y, r, a} | null, pings: [{x, y, kind, a}], stick, sleeping,
   * lights (dev: no darkness), rings (dev: show the rings), base: { buildings, links, powered }, mobs (Map of nest id
   * → { list: crawlers }), zaps: [{x1, y1, x2, y2, a}], work: {x, y, kind} (gathering), build (placing: see drawGrid),
   * low (battery nearly empty: the lamp flickers) }
   * Returns the number of chunk images still to paint (so the start screen can wait for a full picture).
   */
  frame(v) {
    const st = this.st, P = st.P;
    const { cam } = v;
    const ctx = this.ctx, W = this.cv.width, H = this.cv.height, px = cam.zoom * this.dpr;
    const ox = W / 2 - cam.x * px, oy = H / 2 - cam.y * px;
    const view = { x0: (0 - ox) / px, y0: (0 - oy) / px, x1: (W - ox) / px, y1: (H - oy) / px };

    // Ground.
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = st.bg; ctx.fillRect(0, 0, W, H);
    ctx.imageSmoothingEnabled = true;
    const budget = { n: v.budget || 3 };
    let missing = 0;
    const cx0 = Math.floor(view.x0 / CHUNK), cx1 = Math.floor(view.x1 / CHUNK), cy0 = Math.floor(view.y0 / CHUNK), cy1 = Math.floor(view.y1 / CHUNK);
    // Nearest chunks first, so the middle of the screen fills in before the edges.
    const order = [];
    for (let j = cy0; j <= cy1; j++) for (let i = cx0; i <= cx1; i++) order.push([i, j, Math.hypot((i + 0.5) * CHUNK - cam.x, (j + 0.5) * CHUNK - cam.y)]);
    order.sort((a, b) => a[2] - b[2]);
    for (const [i, j] of order) {
      const img = this.chunkImage(i, j, budget);
      if (!img) { missing++; continue; }
      // Whole pixels, and one extra, so no hairline gaps show between chunks.
      const x = Math.floor(ox + i * CHUNK * px), y = Math.floor(oy + j * CHUNK * px);
      const s = Math.ceil(CHUNK * px) + 1;
      ctx.drawImage(img, x, y, s, s);
    }

    // Things, crawlers and the hero, in world coordinates. Veins and the pod's skid reach far from their centre,
    // so look two chunks further out and keep what reaches into view.
    ctx.setTransform(px, 0, 0, px, ox, oy);
    const things = [], lights = [];
    for (let j = cy0 - 2; j <= cy1 + 2; j++) for (let i = cx0 - 2; i <= cx1 + 2; i++) {
      for (const t of this.world.thingsOf(i, j)) {
        const m = 140 + (t.reach || 0);
        if (t.x > view.x0 - m && t.x < view.x1 + m && t.y > view.y0 - m && t.y < view.y1 + m) things.push(t);
      }
    }
    // Flat things (veins, the skid) first, then the rest from back to front.
    things.sort((a, b) => (b.lines ? 1 : 0) - (a.lines ? 1 : 0) || a.y - b.y);
    const hero = v.hero;
    for (const t of things) if (t.kind === "pod") drawSkid(ctx, t, st);
    for (const t of things) drawThing(ctx, t, st, v.t, lights);
    // What you built: power links under the buildings.
    const base = v.base;
    if (base && base.buildings.length) {
      if (base.areas) drawAreas(ctx, base.areas, v.t, false);
      if (base.focus) drawAreas(ctx, base.focus, v.t, true);
      drawLinks(ctx, base.links, v.t);
      for (const b of base.buildings) {
        if (b.i * 64 > view.x1 + 80 || (b.i + 2) * 64 < view.x0 - 80 || b.j * 64 > view.y1 + 80 || (b.j + 2) * 64 < view.y0 - 80) continue;
        drawBuilding(ctx, b, st, v.t, base.sat.has(b) ? base.sat.get(b) : 1, lights, false);
      }
    }
    for (const t of things) if (t.kind === "camp") {
      const s = v.mobs && v.mobs.get(t.id);
      for (const c of s ? s.list : crawlers(t, v.t, hero.x, hero.y)) {
        if (c.dead) continue;
        drawCrawler(ctx, c, st, v.t);
        lights.push({ x: c.x + Math.cos(c.face) * 5, y: c.y + Math.sin(c.face) * 5, r: 16, c: "255,60,60", a: 0.9 });
      }
    }
    // Gathering: a beam from the hero to what it works on.
    if (v.work) {
      const w = v.work, col = w.kind === "iron" || w.kind === "copper" ? ORE_COLOR[w.kind] : "255,200,140";
      ctx.strokeStyle = `rgba(${col},.8)`; ctx.lineWidth = 1.6; ctx.setLineDash([3, 4]); ctx.lineDashOffset = -v.t * 40;
      ctx.beginPath(); ctx.moveTo(hero.x + Math.cos(hero.face) * 8, hero.y + Math.sin(hero.face) * 8); ctx.lineTo(w.x, w.y); ctx.stroke(); ctx.setLineDash([]);
      for (let k = 0; k < 4; k++) {
        const a = v.t * 9 + k * 1.6, r = 3 + 5 * ((v.t * 3 + k * 0.25) % 1);
        ctx.fillStyle = `rgba(${col},.85)`; ctx.beginPath(); ctx.arc(w.x + Math.cos(a) * r, w.y + Math.sin(a) * r, 1.1, 0, TAU); ctx.fill();
      }
      lights.push({ x: w.x, y: w.y, r: 50, c: col, a: 0.8 });
    }
    for (const z of v.zaps || []) lights.push({ x: z.x2, y: z.y2, r: 70 * z.a, c: "150,220,255", a: z.a });
    drawHero(ctx, hero, st, v.t, v.sleeping);
    // Drones fly above everything on the ground; missiles and their blasts too.
    if (v.drones && v.drones.length) drawDrones(ctx, v.drones.filter((d) => d.x > view.x0 - 40 && d.x < view.x1 + 40 && d.y > view.y0 - 40 && d.y < view.y1 + 40), v.t, lights);
    for (const m of v.missiles || []) {
      ctx.save(); ctx.translate(m.x, m.y); ctx.rotate(m.face);
      ctx.fillStyle = "rgba(255,180,90,.35)"; ctx.beginPath(); ctx.moveTo(-4, 0); ctx.lineTo(-22, -3); ctx.lineTo(-22, 3); ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#dfe6ef"; ctx.fillRect(-5, -1.8, 10, 3.6); ctx.fillStyle = "#ff6a4a"; ctx.fillRect(4, -1.8, 2.5, 3.6);
      ctx.restore();
      lights.push({ x: m.x, y: m.y, r: 50, c: "255,170,90", a: 0.9 });
    }
    for (const b of v.booms || []) {
      const r = b.r * (1.2 - b.a * 0.5);
      ctx.fillStyle = `rgba(255,${150 + 80 * b.a | 0},80,${0.55 * b.a})`; ctx.beginPath(); ctx.arc(b.x, b.y, r, 0, TAU); ctx.fill();
      lights.push({ x: b.x, y: b.y, r: b.r * 3, c: "255,160,80", a: b.a });
    }

    // Darkness, with holes where there is light.
    const deep = darkness(Math.hypot(hero.x, hero.y));
    if (!v.lights) {
      const dark = st.dark.near + (st.dark.far - st.dark.near) * deep;
      const lamp = (v.sleeping ? 70 : 175) * (1 - 0.35 * deep) * (v.low && Math.sin(v.t * 23) > 0.6 ? 0.75 : 1);
      lights.push({ x: hero.x, y: hero.y, r: lamp, c: "200,230,255", a: 0.9, hero: true });
      const LS = 0.5 / this.dpr; // light canvas pixels per screen pixel
      const lw = Math.ceil(W * LS), lh = Math.ceil(H * LS);
      if (this.light.width !== lw || this.light.height !== lh) { this.light.width = lw; this.light.height = lh; }
      const l = this.light.getContext("2d");
      l.setTransform(1, 0, 0, 1, 0, 0);
      l.globalCompositeOperation = "source-over";
      l.clearRect(0, 0, lw, lh);
      l.fillStyle = `rgba(${st.dark.color},${dark})`;
      l.fillRect(0, 0, lw, lh);
      l.globalCompositeOperation = "destination-out";
      l.setTransform(px * LS, 0, 0, px * LS, ox * LS, oy * LS);
      for (const L of lights) {
        const g = l.createRadialGradient(L.x, L.y, 0, L.x, L.y, L.r);
        g.addColorStop(0, `rgba(0,0,0,${L.a})`); g.addColorStop(L.wide ? 0.7 : 0.45, `rgba(0,0,0,${L.a * (L.wide ? 0.85 : 0.7)})`); g.addColorStop(1, "rgba(0,0,0,0)");
        l.fillStyle = g; l.beginPath(); l.arc(L.x, L.y, L.r, 0, TAU); l.fill();
      }
      if (!v.sleeping && !(v.low && Math.sin(v.t * 23) > 0.6)) {
        // The headlamp: a cone in the direction the hero faces.
        const len = 330 * (1 - 0.3 * deep), a = hero.face;
        const g = l.createRadialGradient(hero.x, hero.y, 10, hero.x, hero.y, len);
        g.addColorStop(0, "rgba(0,0,0,.85)"); g.addColorStop(0.6, "rgba(0,0,0,.5)"); g.addColorStop(1, "rgba(0,0,0,0)");
        l.fillStyle = g; l.beginPath(); l.moveTo(hero.x, hero.y); l.arc(hero.x, hero.y, len, a - 0.42, a + 0.42); l.closePath(); l.fill();
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(this.light, 0, 0, W, H);
    }

    // Coloured glow on top.
    ctx.setTransform(px, 0, 0, px, ox, oy);
    ctx.globalCompositeOperation = "lighter";
    for (const L of lights) {
      if (L.hero || L.wide) continue;
      const g = ctx.createRadialGradient(L.x, L.y, 0, L.x, L.y, L.r * 0.8);
      g.addColorStop(0, `rgba(${L.c},${st.glow * L.a * 0.5})`); g.addColorStop(1, `rgba(${L.c},0)`);
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(L.x, L.y, L.r * 0.8, 0, TAU); ctx.fill();
    }
    // Zaps: a jagged arc from the hero to the crawler it hits.
    for (const z of v.zaps || []) {
      ctx.strokeStyle = `rgba(170,230,255,${z.a})`; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(z.x1, z.y1);
      const n = 6;
      for (let k = 1; k < n; k++) {
        const f = k / n, j = (hash2(77, Math.floor(v.t * 30), k) - 0.5) * 14;
        const nx = -(z.y2 - z.y1), ny = z.x2 - z.x1, nl = Math.hypot(nx, ny) || 1;
        ctx.lineTo(z.x1 + (z.x2 - z.x1) * f + (nx / nl) * j, z.y1 + (z.y2 - z.y1) * f + (ny / nl) * j);
      }
      ctx.lineTo(z.x2, z.y2); ctx.stroke();
      ctx.lineWidth = 6; ctx.strokeStyle = `rgba(120,200,255,${z.a * 0.3})`; ctx.stroke();
    }
    ctx.globalCompositeOperation = "source-over";
    // Crawlers you hurt show how much they have left.
    for (const s of v.mobs ? v.mobs.values() : []) for (const c of s.list) {
      if (c.dead || c.hp >= c.max) continue;
      ctx.fillStyle = "rgba(0,0,0,.6)"; ctx.fillRect(c.x - 9, c.y - 15, 18, 3.4);
      ctx.fillStyle = "#ff5a6a"; ctx.fillRect(c.x - 8.5, c.y - 14.5, 17 * Math.max(0, c.hp / c.max), 2.4);
    }
    // Placing a building: the grid and the ghost, above the darkness so you can always see where it goes.
    if (v.build) drawGrid(ctx, v.build, st, v.t);

    // In the air, in screen space: snow drifting down (Frost), or dust blown sideways by the wind (Dead).
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (st.snow) {
      ctx.fillStyle = "rgba(235,242,250,.55)";
      for (let i = 0; i < st.snow; i++) {
        const f = this.flakes[i];
        const x = (((f.x * W + v.t * 18 * f.z * px * 6 - cam.x * px * f.z * 0.25) % W) + W) % W;
        const y = (((f.y * H + v.t * 30 * f.z * px * 3 - cam.y * px * f.z * 0.25) % H) + H) % H;
        const s = Math.max(1, f.s * px * 1.1);
        ctx.fillRect(Math.floor(x), Math.floor(y), s, s);
      }
    }
    if (st.dust) {
      // Specks of dust carried by the wind, slow, low and few: nothing falls here, things only blow past.
      ctx.fillStyle = "rgba(205,200,192,.32)";
      for (let i = 0; i < st.dust; i++) {
        const f = this.flakes[i];
        const x = (((f.x * W + v.t * 55 * f.z * px - cam.x * px * f.z * 0.3) % W) + W) % W;
        const y = (((f.y * H - v.t * 14 * f.z * px + Math.sin(v.t * 0.6 + i * 1.3) * 10 * px - cam.y * px * f.z * 0.3) % H) + H) % H;
        const s = Math.max(1, f.s * px * 0.9);
        ctx.fillRect(Math.floor(x), Math.floor(y), s * 1.6, s);
      }
    }

    // Markers on the screen: the dev rings, the scan ring, pings and arrows to things off screen.
    const c = this.ctx, k = cam.zoom * this.dpr, sx = (x) => (x - cam.x) * k + this.cv.width / 2, sy = (y) => (y - cam.y) * k + this.cv.height / 2;
    c.setTransform(1, 0, 0, 1, 0, 0);
    if (v.rings) drawRings(c, sx(0), sy(0), k, this.dpr);
    if (v.scan) {
      c.strokeStyle = `rgba(${P.scan},${0.8 * v.scan.a})`; c.lineWidth = 2 * this.dpr;
      c.beginPath(); c.arc(sx(v.scan.x), sy(v.scan.y), v.scan.r * k, 0, TAU); c.stroke();
      c.strokeStyle = `rgba(${P.scan},${0.25 * v.scan.a})`; c.lineWidth = 10 * this.dpr; c.stroke();
    }
    const pad = 34 * this.dpr, cw = this.cv.width, ch = this.cv.height;
    for (const p of v.pings || []) {
      const x = sx(p.x), y = sy(p.y);
      if (x > pad && x < cw - pad && y > pad + 50 * this.dpr && y < ch - pad - 80 * this.dpr) {
        const r = (16 + 5 * Math.sin(v.t * 6)) * this.dpr;
        c.globalAlpha = p.a; c.strokeStyle = ICON[p.kind]; c.lineWidth = 2 * this.dpr;
        c.beginPath(); c.moveTo(x, y - r); c.lineTo(x + r, y); c.lineTo(x, y + r); c.lineTo(x - r, y); c.closePath(); c.stroke();
        c.globalAlpha = 1;
      } else {
        // Arrow at the edge of the screen, pointing at it.
        const cx = cw / 2, cy = ch / 2, a = Math.atan2(y - cy, x - cx);
        const top = pad + 56 * this.dpr, bottom = ch - pad - 90 * this.dpr;
        const tx = Math.cos(a), ty = Math.sin(a);
        const s = Math.min(Math.abs((tx > 0 ? cw - pad - cx : cx - pad) / (tx || 1e-6)), Math.abs((ty > 0 ? bottom - cy : cy - top) / (ty || 1e-6)));
        const ax = cx + tx * s, ay = cy + ty * s;
        c.globalAlpha = p.a;
        c.save(); c.translate(ax, ay); c.rotate(a);
        c.fillStyle = "rgba(5,8,16,.65)"; c.beginPath(); c.arc(0, 0, 15 * this.dpr, 0, TAU); c.fill();
        c.fillStyle = ICON[p.kind]; c.beginPath(); c.moveTo(13 * this.dpr, 0); c.lineTo(3 * this.dpr, -7 * this.dpr); c.lineTo(3 * this.dpr, 7 * this.dpr); c.closePath(); c.fill();
        c.restore();
        drawIcon(c, p.kind, ax - Math.cos(a) * 3 * this.dpr, ay - Math.sin(a) * 3 * this.dpr, 6 * this.dpr);
        c.globalAlpha = 1;
      }
    }
    if (v.stick) {
      const s = v.stick, d = this.dpr;
      c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 2 * d;
      c.beginPath(); c.arc(s.x0 * d, s.y0 * d, 52 * d, 0, TAU); c.stroke();
      c.fillStyle = "rgba(255,255,255,.3)";
      c.beginPath(); c.arc((s.x0 + s.dx * 52) * d, (s.y0 + s.dy * 52) * d, 24 * d, 0, TAU); c.fill();
    }
    return missing;
  }
}

/** Dev: the rings around the pod (crash site, veins, the Deep Dark), dashed, on the screen or the map. */
export function drawRings(c, x, y, k, dpr) {
  c.save();
  c.setLineDash([8 * dpr, 6 * dpr]); c.lineWidth = 1.5 * dpr;
  c.font = `600 ${11 * dpr}px system-ui, sans-serif`; c.textAlign = "center";
  for (const [r, col, name] of [[RING.crash, "255,179,92", "crash site"], [RING.veins, "208,120,74", "veins"], [DEEP, "160,120,255", "Deep Dark"]]) {
    c.strokeStyle = `rgba(${col},.7)`; c.beginPath(); c.arc(x, y, r * k, 0, TAU); c.stroke();
    c.fillStyle = `rgba(${col},.9)`; c.fillText(name, x, y - r * k - 4 * dpr);
  }
  c.restore();
}

// ---- Things ------------------------------------------------------------------------------------------------------

/** Fill the current path, with a soft highlight from the top left when a box is given. */
function finish(ctx, st, fill, box) {
  ctx.fillStyle = fill; ctx.fill();
  if (box && box.r) {
    ctx.save(); ctx.clip();
    const g = ctx.createLinearGradient(box.x - box.r, box.y - box.r, box.x + box.r, box.y + box.r);
    g.addColorStop(0, "rgba(255,255,255,.28)"); g.addColorStop(0.5, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(0,0,0,.35)");
    ctx.fillStyle = g; ctx.fillRect(box.x - box.r, box.y - box.r, box.r * 2, box.r * 2);
    ctx.restore();
  }
}
function shadow(ctx, st, build, dx = 3, dy = 4) {
  ctx.save(); ctx.translate(dx, dy); build(); ctx.fillStyle = "rgba(0,0,0,.32)"; ctx.fill(); ctx.restore();
}
function poly(ctx, pts) { ctx.beginPath(); pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); }
function rot(x, y, a, px, py) { const c = Math.cos(a), s = Math.sin(a); return [x + px * c - py * s, y + px * s + py * c]; }
function rectPts(x, y, w, h, a) { return [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]].map(([px, py]) => rot(x, y, a, px, py)); }
function glowDot(ctx, st, x, y, r, color) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
const seed = (t) => Math.floor(t.v * 1e6) + (t.x | 0);

/** The pod came in sliding: a long gouge behind it, wide at the pod, narrowing to where it first hit the ground. */
function drawSkid(ctx, t, st) {
  const { x, y } = t, a = SKID.a, L = SKID.len;
  ctx.fillStyle = "rgba(0,0,0,.28)";
  poly(ctx, [rot(x, y, a, -12, -15), rot(x, y, a, -L * 0.5, -10), rot(x, y, a, -L, -3), rot(x, y, a, -L, 3), rot(x, y, a, -L * 0.5, 10), rot(x, y, a, -12, 15)]);
  ctx.fill();
  // Ploughed-up edges, lighter.
  ctx.strokeStyle = "rgba(255,255,255,.08)"; ctx.lineWidth = 3; ctx.lineCap = "round";
  for (const sd of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(...rot(x, y, a, -14, sd * 18));
    ctx.quadraticCurveTo(...rot(x, y, a, -L * 0.5, sd * 13), ...rot(x, y, a, -L + 10, sd * 4)); ctx.stroke();
  }
}

/** A vein: a seam of ore across the ground, a sunken dark band with the ore showing in it and lumps along it. */
function drawVein(ctx, t, st, time) {
  const P = st.P, col = t.kind === "iron" ? P.rust : P.copper, s = seed(t);
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  const stroke = (k, style, alpha) => {
    ctx.strokeStyle = style; ctx.globalAlpha = alpha;
    for (const L of t.lines) for (let i = 1; i < L.length; i++) {
      ctx.lineWidth = Math.max(0.6, ((L[i - 1][2] + L[i][2]) / 2) * k);
      ctx.beginPath(); ctx.moveTo(L[i - 1][0], L[i - 1][1]); ctx.lineTo(L[i][0], L[i][1]); ctx.stroke();
    }
    ctx.globalAlpha = 1;
  };
  stroke(2.4, "#000", 0.22);      // the seam, sunk into the ground
  stroke(1.25, P.rockDark, 0.9);  // broken rock along it
  stroke(0.75, col, 0.9);         // the ore
  stroke(0.25, "#fff", 0.16);     // a sheen along the middle
  // Lumps of ore and rock along the seam, on either side.
  let n = 0;
  for (const L of t.lines) for (let i = 1; i < L.length; i++, n++) {
    const [ax, ay, w] = L[i - 1], [bx, by] = L[i];
    const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1;
    for (let q = 0; q < 2; q++) {
      const h = hash2(29, s, n * 2 + q);
      if (h > 0.75) continue;
      const k = hash2(30, s, n * 2 + q), off = (hash2(31, s, n * 2 + q) - 0.5) * w * 1.6;
      const lx = ax + dx * k - (dy / len) * off, ly = ay + dy * k + (dx / len) * off, r = 1.5 + w * 0.35 * hash2(32, s, n * 2 + q);
      const p = () => stonePath(ctx, lx, ly, r, h, 5);
      shadow(ctx, st, p, 1, 1.5); p(); finish(ctx, st, q ? col : P.rock, { x: lx, y: ly, r });
    }
    // Now and then a glint, as if the lamp catches the metal.
    if (hash2(33, s, n) < 0.18 && Math.sin(time * 2.2 + n * 1.7 + s) > 0.85) {
      ctx.fillStyle = "rgba(255,240,220,.85)"; ctx.beginPath(); ctx.arc(ax + dx * 0.5, ay + dy * 0.5, 1.1, 0, TAU); ctx.fill();
    }
  }
}

function drawThing(ctx, t, st, time, lights) {
  const P = st.P, x = t.x, y = t.y, s = seed(t);
  if (t.lines) return drawVein(ctx, t, st, time);
  switch (t.kind) {
    case "pod": {
      // The capsule on its side, the hatch blown off beside it, a warm window.
      const body = () => { ctx.beginPath(); ctx.ellipse(x, y, 24, 15, 0.4, 0, TAU); };
      shadow(ctx, st, body); body(); finish(ctx, st, P.metal, { x, y, r: 24 });
      poly(ctx, rectPts(x + 8, y + 3, 10, 22, 0.4)); finish(ctx, st, P.metalDark, { x: x + 8, y: y + 3, r: 11 });
      poly(ctx, rectPts(x - 30, y + 22, 14, 9, -0.7)); finish(ctx, st, P.metalDark, { x: x - 30, y: y + 22, r: 9 });
      glowDot(ctx, st, x - 7, y - 4, 4.5, P.warm);
      lights.push({ x: x - 7, y: y - 4, r: 130, c: "255,170,90", a: 0.85 });
      break;
    }
    case "vent": {
      const ring = () => stonePath(ctx, x, y, 24, t.v, 9);
      shadow(ctx, st, ring, 2, 3); ring(); finish(ctx, st, P.rockDark, { x, y, r: 24 });
      const g = ctx.createRadialGradient(x, y, 0, x, y, 13); g.addColorStop(0, "#ffe2a0"); g.addColorStop(0.4, P.warm); g.addColorStop(1, "#3a1608");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 13, 0, TAU); ctx.fill();
      // Steam rising and fading.
      for (let i = 0; i < 4; i++) {
        const p = (time * 0.35 + i / 4) % 1;
        const sx = x + Math.sin(time + i * 2) * 6 * p, sy = y - p * 46, r = 5 + p * 11;
        ctx.fillStyle = `rgba(230,236,245,${0.28 * (1 - p)})`; ctx.beginPath(); ctx.arc(sx, sy, r, 0, TAU); ctx.fill();
      }
      lights.push({ x, y, r: 150 + 12 * Math.sin(time * 3 + s), c: "255,140,60", a: 0.9 });
      break;
    }
    case "wreck": {
      // A broken hull piece and scattered plates.
      const a = t.v * TAU;
      const hull = () => poly(ctx, [rot(x, y, a, -38, -12), rot(x, y, a, 30, -14), rot(x, y, a, 42, 0), rot(x, y, a, 28, 13), rot(x, y, a, -12, 15), rot(x, y, a, -30, 6)]);
      shadow(ctx, st, hull); hull(); finish(ctx, st, P.metal, { x, y, r: 40 });
      ctx.strokeStyle = P.metalDark; ctx.lineWidth = 1.2; ctx.beginPath();
      for (let i = -2; i <= 2; i++) { const [ax, ay] = rot(x, y, a, i * 12, -12); const [bx, by] = rot(x, y, a, i * 12 + 3, 12); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); }
      ctx.stroke();
      for (let i = 0; i < 5; i++) {
        const pa = hash2(8, s, i) * TAU, d = 44 + 30 * hash2(9, s, i);
        const p = rectPts(x + Math.cos(pa) * d, y + Math.sin(pa) * d, 8 + 8 * hash2(10, s, i), 5 + 5 * hash2(11, s, i), pa * 2);
        poly(ctx, p); finish(ctx, st, i % 2 ? P.metalDark : P.metal, { x: p[0][0], y: p[0][1], r: 8 });
      }
      if (Math.sin(time * 9 + s) > 0.93) lights.push({ x: x + 20, y: y - 6, r: 40, c: "160,210,255", a: 0.9 });
      break;
    }
    case "probe": {
      ctx.strokeStyle = "rgba(20,20,30,.4)"; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 55, y + 20); ctx.stroke();
      ctx.strokeStyle = P.metalDark; ctx.lineWidth = 1.6; ctx.beginPath();
      for (let i = 0; i < 3; i++) { const a = i * 2.1 + 0.3; ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * 15, y + Math.sin(a) * 15); }
      ctx.moveTo(x, y); ctx.lineTo(x + 6, y - 18); ctx.stroke();
      const ball = () => { ctx.beginPath(); ctx.arc(x, y, 8, 0, TAU); };
      shadow(ctx, st, ball, 2, 3); ball(); finish(ctx, st, P.metal, { x, y, r: 8 });
      const on = (time + t.v * 3) % 1.6 < 0.35;
      glowDot(ctx, st, x + 6, y - 18, 2.5, on ? P.red : P.metalDark);
      if (on) lights.push({ x: x + 6, y: y - 18, r: 60, c: "255,60,60", a: 0.9 });
      break;
    }
    case "ruin": {
      // A ring of Forerunner pillars, some broken, around a plate with glowing glyphs.
      const n = 8;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * TAU + t.v;
        const broken = hash2(12, s, i) < 0.35;
        const px2 = x + Math.cos(a) * 56, py2 = y + Math.sin(a) * 56, sz = broken ? 7 : 11;
        const p = () => poly(ctx, rectPts(px2, py2, sz, sz, a));
        shadow(ctx, st, p, 4, 6); p(); finish(ctx, st, broken ? P.rockDark : P.rock, { x: px2, y: py2, r: sz });
        if (broken) { stonePath(ctx, px2 + 9, py2 + 5, 3.5, hash2(13, s, i), 5); finish(ctx, st, P.rockDark, { x: px2, y: py2, r: 4 }); }
      }
      const plate = () => { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU + Math.PI / 8; i ? ctx.lineTo(x + Math.cos(a) * 20, y + Math.sin(a) * 20) : ctx.moveTo(x + Math.cos(a) * 20, y + Math.sin(a) * 20); } ctx.closePath(); };
      plate(); finish(ctx, st, P.rockDark, { x, y, r: 20 });
      const pulse = 0.55 + 0.45 * Math.sin(time * 1.4 + s);
      ctx.globalAlpha = 0.4 + 0.6 * pulse; ctx.strokeStyle = P.teal; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.arc(x, y, 9, 0, TAU); ctx.moveTo(x - 13, y); ctx.lineTo(x + 13, y); ctx.moveTo(x, y - 13); ctx.lineTo(x, y - 4); ctx.moveTo(x, y + 4); ctx.lineTo(x, y + 13); ctx.stroke();
      ctx.globalAlpha = 1;
      lights.push({ x, y, r: 120, c: "95,242,208", a: 0.55 + 0.35 * pulse });
      break;
    }
    case "camp": {
      // A nest of dark spikes with a hole in the middle; its crawlers are drawn separately.
      ctx.fillStyle = "rgba(30,10,25,.35)"; ctx.beginPath(); ctx.arc(x, y, 64, 0, TAU); ctx.fill();
      for (let i = 0; i < 11; i++) {
        const a = (i / 11) * TAU + t.v, r0 = 14, r1 = 26 + 10 * hash2(14, s, i);
        const p = () => poly(ctx, [[x + Math.cos(a - 0.22) * r0, y + Math.sin(a - 0.22) * r0], [x + Math.cos(a) * r1, y + Math.sin(a) * r1], [x + Math.cos(a + 0.22) * r0, y + Math.sin(a + 0.22) * r0]]);
        shadow(ctx, st, p, 2, 3); p(); finish(ctx, st, P.nest, { x, y, r: r1 });
      }
      ctx.beginPath(); ctx.arc(x, y, 14, 0, TAU); finish(ctx, st, "#0a0508");
      lights.push({ x, y, r: 50, c: "255,60,80", a: 0.5 });
      break;
    }
    case "machine": {
      const a = t.v * TAU;
      const torso = () => poly(ctx, rectPts(x, y, 34, 26, a));
      shadow(ctx, st, torso); torso(); finish(ctx, st, P.metalDark, { x, y, r: 20 });
      const [hx, hy] = rot(x, y, a, 22, 6);
      poly(ctx, rectPts(hx, hy, 14, 14, a + 0.5)); finish(ctx, st, P.metal, { x: hx, y: hy, r: 8 });
      const [ax, ay] = rot(x, y, a, -6, 20);
      poly(ctx, rectPts(ax, ay, 26, 7, a + 1.1)); finish(ctx, st, P.metal, { x: ax, y: ay, r: 13 });
      const on = Math.sin(time * 0.8 + s) > 0.7;
      const [ex, ey] = rot(hx, hy, a + 0.5, 4, 0);
      glowDot(ctx, st, ex, ey, 2.2, on ? P.amber : P.metalDark);
      if (on) lights.push({ x: ex, y: ey, r: 45, c: "255,190,60", a: 0.8 });
      break;
    }
    case "cave": {
      stonePath(ctx, x, y, 30, t.v, 10);
      const g = ctx.createRadialGradient(x, y + 4, 2, x, y, 32); g.addColorStop(0, "#000"); g.addColorStop(0.7, P.cave); g.addColorStop(1, P.rockDark);
      ctx.fillStyle = g; ctx.fill();
      for (let i = 0; i < 7; i++) {
        const a = (i / 7) * TAU + t.v * 2, d = 31 + 4 * hash2(15, s, i);
        stonePath(ctx, x + Math.cos(a) * d, y + Math.sin(a) * d * 0.85, 6 + 4 * hash2(16, s, i), hash2(17, s, i), 6);
        finish(ctx, st, P.rock, { x: x + Math.cos(a) * d, y: y + Math.sin(a) * d, r: 8 });
      }
      break;
    }
    case "cell": {
      // The solar cell that broke off the pod on landing: a cracked panel half in the ground, still glinting.
      const a = -0.6 + t.v;
      const p = () => poly(ctx, rectPts(x, y, 30, 18, a));
      shadow(ctx, st, p, 3, 4); p(); finish(ctx, st, "#1c2a44", { x, y, r: 16 });
      ctx.strokeStyle = "rgba(140,180,230,.4)"; ctx.lineWidth = 0.8; ctx.beginPath();
      for (let k = -1; k <= 1; k++) { const [ax, ay] = rot(x, y, a, k * 7.5, -9), [bx, by] = rot(x, y, a, k * 7.5, 9); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); }
      const [l1, l2] = [rot(x, y, a, -15, 0), rot(x, y, a, 15, 0)]; ctx.moveTo(...l1); ctx.lineTo(...l2); ctx.stroke();
      ctx.strokeStyle = "rgba(255,255,255,.5)"; ctx.lineWidth = 0.7; ctx.beginPath(); ctx.moveTo(...rot(x, y, a, -4, -9)); ctx.lineTo(...rot(x, y, a, 2, 1)); ctx.lineTo(...rot(x, y, a, -1, 9)); ctx.stroke();
      if (Math.sin(time * 1.7 + s) > 0.8) lights.push({ x, y, r: 45, c: "140,180,255", a: 0.8 });
      lights.push({ x, y, r: 34, c: "120,160,255", a: 0.45 });
      break;
    }
    case "scrap": {
      for (let i = 0; i < 5; i++) {
        const a = hash2(22, s, i) * TAU, d = 3 + 8 * hash2(23, s, i);
        const p = rectPts(x + Math.cos(a) * d, y + Math.sin(a) * d, 4 + 5 * hash2(24, s, i), 2 + 3 * hash2(25, s, i), a * 3);
        poly(ctx, p); finish(ctx, st, i % 2 ? P.metal : P.metalDark, { x: p[0][0], y: p[0][1], r: 4 });
      }
      break;
    }
    case "crystal": {
      for (let i = 0; i < 4; i++) {
        const a = -Math.PI / 2 + (i - 1.5) * 0.45 + (hash2(26, s, i) - 0.5) * 0.3, len = 12 + 9 * hash2(27, s, i), w = 3 + 2 * hash2(28, s, i);
        const bx = x + (i - 1.5) * 3, by = y + 4;
        const tip = [bx + Math.cos(a) * len, by + Math.sin(a) * len];
        const p = () => poly(ctx, [rot(bx, by, a, 0, -w), tip, rot(bx, by, a, 0, w), rot(bx, by, a, -3, 0)]);
        shadow(ctx, st, p, 3, 2); p(); finish(ctx, st, P.crystal, { x: bx, y: by - len / 2, r: len / 2 + 2 });
      }
      lights.push({ x, y: y - 6, r: 80 + 8 * Math.sin(time * 2 + s), c: "190,140,255", a: 0.75 });
      break;
    }
  }
}

function drawCrawler(ctx, c, st, time) {
  const P = st.P;
  ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(c.face);
  ctx.strokeStyle = P.nest; ctx.lineWidth = 1.4;
  ctx.beginPath();
  for (let i = -1; i <= 1; i++) for (const sd of [-1, 1]) {
    const w = Math.sin(time * 12 + c.i + i * 2) * 2;
    ctx.moveTo(i * 3, sd * 3); ctx.lineTo(i * 3 + w, sd * 9);
  }
  ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, 0, 7, 5, 0, 0, TAU); finish(ctx, st, c.hit && time - c.hit < 0.12 ? "#dff4ff" : P.nest, { x: 0, y: 0, r: 7 });
  ctx.fillStyle = P.red; ctx.fillRect(4, -2.5, 1.8, 1.8); ctx.fillRect(4, 0.8, 1.8, 1.8);
  ctx.restore();
}

function drawHero(ctx, hero, st, time, sleeping) {
  const P = st.P;
  ctx.save(); ctx.translate(hero.x, hero.y); ctx.rotate(hero.face);
  ctx.fillStyle = "rgba(0,0,0,.35)"; ctx.beginPath(); ctx.ellipse(3, 4, 14, 14, 0, 0, TAU); ctx.fill();
  // Treads, with stripes that move as it drives.
  for (const sd of [-1, 1]) {
    ctx.beginPath(); ctx.rect(-12, sd * 10 - 3.5, 24, 7); finish(ctx, st, P.heroDark);
    ctx.strokeStyle = "rgba(0,0,0,.45)"; ctx.lineWidth = 1; ctx.beginPath();
    const off = (hero.walk * 0.6) % 4;
    for (let x = -12 + 4 - off; x < 12; x += 4) { ctx.moveTo(x, sd * 10 - 3.5); ctx.lineTo(x, sd * 10 + 3.5); }
    ctx.stroke();
  }
  ctx.beginPath(); ctx.roundRect ? ctx.roundRect(-10, -8, 18, 16, 4) : ctx.rect(-10, -8, 18, 16); finish(ctx, st, P.hero, { x: 0, y: 0, r: 11 });
  ctx.beginPath(); ctx.arc(3, 0, 6, 0, TAU); finish(ctx, st, P.metal, { x: 3, y: 0, r: 6 });
  // Visor: lit when awake.
  ctx.strokeStyle = sleeping ? P.heroDark : P.visor; ctx.lineWidth = 2.2;
  ctx.beginPath(); ctx.arc(3, 0, 4.2, -0.9, 0.9); ctx.stroke();
  // Antenna and its tip, blinking slowly.
  ctx.strokeStyle = P.heroDark; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-6, -5); ctx.lineTo(-11, -9); ctx.stroke();
  if (!sleeping && (time % 2) < 0.2) glowDot(ctx, st, -11, -9, 1.6, P.visor);
  ctx.restore();
}

/** A small icon for a kind of thing: on the map and in arrows. Coloured the same in every style. */
export function drawIcon(c, kind, x, y, s) {
  c.save(); c.translate(x, y);
  c.fillStyle = ICON[kind]; c.strokeStyle = ICON[kind]; c.lineWidth = Math.max(1, s * 0.28);
  c.beginPath();
  switch (kind) {
    case "pod": c.ellipse(0, 0, s * 1.1, s * 0.7, 0.4, 0, TAU); c.fill(); break;
    case "cell": c.rect(-s, -s * 0.6, s * 2, s * 1.2); c.fill(); break;
    case "dock": c.arc(0, 0, s, 0, TAU); c.stroke(); c.beginPath(); c.arc(0, 0, s * 0.4, 0, TAU); c.fill(); break;
    case "portal": c.arc(0, 0, s * 0.85, 0, TAU); c.lineWidth = Math.max(1.5, s * 0.4); c.stroke(); c.beginPath(); c.arc(0, 0, s * 0.3, 0, TAU); c.fill(); break;
    case "vent": c.moveTo(0, -s); c.quadraticCurveTo(s * 0.9, 0, 0, s); c.quadraticCurveTo(-s * 0.9, 0, 0, -s); c.fill(); break;
    case "wreck": c.moveTo(-s, -s * 0.3); c.lineTo(s * 0.5, -s * 0.6); c.lineTo(s, s * 0.2); c.lineTo(-s * 0.3, s * 0.6); c.closePath(); c.fill(); break;
    case "probe": c.arc(0, 0, s * 0.5, 0, TAU); c.fill(); c.beginPath(); c.arc(0, 0, s, 0, TAU); c.stroke(); break;
    case "ruin": c.moveTo(0, -s); c.lineTo(s, s * 0.8); c.lineTo(-s, s * 0.8); c.closePath(); c.stroke(); c.beginPath(); c.arc(0, s * 0.2, s * 0.3, 0, TAU); c.fill(); break;
    case "camp": c.arc(0, 0, s * 0.8, 0, TAU); c.stroke(); c.beginPath(); c.moveTo(-s * 0.5, -s * 0.5); c.lineTo(s * 0.5, s * 0.5); c.moveTo(s * 0.5, -s * 0.5); c.lineTo(-s * 0.5, s * 0.5); c.stroke(); break;
    case "machine": c.rect(-s * 0.8, -s * 0.8, s * 1.6, s * 1.6); c.stroke(); c.beginPath(); c.arc(s * 0.2, -s * 0.15, s * 0.28, 0, TAU); c.fill(); break;
    case "cave": c.arc(0, s * 0.2, s, Math.PI, 0); c.closePath(); c.fill(); break;
    case "crystal": c.moveTo(0, -s); c.lineTo(s * 0.55, 0); c.lineTo(0, s); c.lineTo(-s * 0.55, 0); c.closePath(); c.fill(); break;
    default: c.moveTo(0, -s); for (let i = 1; i < 6; i++) c.lineTo(Math.sin((i / 6) * TAU) * s, -Math.cos((i / 6) * TAU) * s); c.closePath(); c.fill(); // veins, scrap: a hexagon
  }
  c.restore();
}
