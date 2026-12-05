// Driftlight's screen, on one 2D canvas, in three views:
//   system  a star with its bodies on their orbits, lit from the star; your buildings as small lights circling
//           the body they stand on; bodies you'll find later as a faint question mark (the horizon)
//   map     the systems you know, the routes between them, the fog beyond and, at the edge, the Rift
//   exp     an expedition from the side: the scout flying right past debris, anomalies, derelicts, rocks, drones
// Everything is drawn in code for now (planets from a seed, cached per size), ready to be replaced by Blender
// renders later. The game (game.js) tells it what to show and about events; it never changes the rules' state.
import { CONFIG } from "./config.js";
import { rng, hash32 } from "./rng.js";

const TAU = Math.PI * 2;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const ease = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);

/** Each resource's colour, also used by the HUD (style.css has the same values). */
export const COLORS = { ore: "#e0915c", ice: "#8fd8ff", alloy: "#c9d3e6", fuel: "#ffae4a", data: "#bb94ff", power: "#ffe066" };
/** The colour of the light a building shows round its body. */
const BUILD_COLORS = { mine: "#e0915c", drill: "#8fd8ff", solar: "#ffe066", refinery: "#c9d3e6", lab: "#bb94ff", cracker: "#ffae4a", skimmer: "#ffd08a" };

function mix(a, b, t) {
  const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const r = Math.round(((pa >> 16) & 255) * (1 - t) + ((pb >> 16) & 255) * t);
  const g = Math.round(((pa >> 8) & 255) * (1 - t) + ((pb >> 8) & 255) * t);
  const bl = Math.round((pa & 255) * (1 - t) + (pb & 255) * t);
  return `rgb(${r},${g},${bl})`;
}

/** A body's surface, unlit, drawn once per size: craters on rock, streaks on ice, bands on gas, lines on ruins. */
const sprites = new Map();
export function planetSprite(body, r) {
  const key = body.id + "|" + Math.round(r * 2);
  if (sprites.has(key)) return sprites.get(key);
  const size = Math.ceil(r * 2) + 2, c = document.createElement("canvas");
  c.width = c.height = size;
  const g = c.getContext("2d"), rnd = rng(hash32(body.id)), cx = size / 2, cy = size / 2;
  g.save();
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
  g.fillStyle = body.color; g.fillRect(0, 0, size, size);
  if (body.kind === "gas") {
    const bands = 7 + rnd.int(4);
    for (let i = 0; i < bands; i++) {
      const y = cy - r + (i + rnd.float() * 0.5) * ((2 * r) / bands), h = ((2 * r) / bands) * (0.4 + rnd.float() * 0.7);
      g.fillStyle = mix(body.color, rnd.chance(0.5) ? "#ffffff" : "#5a3a20", 0.12 + rnd.float() * 0.25);
      g.beginPath();
      for (let x = 0; x <= size; x += 3) g.lineTo(x, y + Math.sin(x * 0.15 + i) * r * 0.03);
      for (let x = size; x >= 0; x -= 3) g.lineTo(x, y + h + Math.sin(x * 0.12 + i * 2) * r * 0.03);
      g.fill();
    }
    g.fillStyle = mix(body.color, "#8a3a20", 0.35);
    g.beginPath(); g.ellipse(cx + r * 0.3, cy + r * 0.25, r * 0.18, r * 0.1, 0, 0, TAU); g.fill();
  } else if (body.kind === "icy") {
    for (let i = 0; i < 10; i++) {
      g.strokeStyle = mix(body.color, rnd.chance(0.6) ? "#5f9fc8" : "#ffffff", 0.35 + rnd.float() * 0.3);
      g.lineWidth = Math.max(0.6, r * 0.04);
      g.beginPath();
      let x = rnd.float() * size, y = rnd.float() * size;
      g.moveTo(x, y);
      for (let k = 0; k < 4; k++) { x += (rnd.float() - 0.5) * r; y += (rnd.float() - 0.5) * r * 0.6; g.lineTo(x, y); }
      g.stroke();
    }
    g.fillStyle = "rgba(255,255,255,.5)";
    g.beginPath(); g.ellipse(cx, cy - r * 0.85, r * 0.7, r * 0.25, 0, 0, TAU); g.fill();
  } else if (body.kind === "ruin") {
    g.fillStyle = mix(body.color, "#1a1530", 0.6); g.fillRect(0, 0, size, size);
    g.strokeStyle = body.color; g.lineWidth = Math.max(0.7, r * 0.05);
    for (let i = 0; i < 6; i++) {
      g.beginPath();
      let x = cx + (rnd.float() - 0.5) * r * 1.4, y = cy + (rnd.float() - 0.5) * r * 1.4;
      g.moveTo(x, y);
      for (let k = 0; k < 3; k++) { if (rnd.chance(0.5)) x += (rnd.float() - 0.5) * r; else y += (rnd.float() - 0.5) * r; g.lineTo(x, y); }
      g.stroke();
    }
  } else {
    for (let i = 0; i < 14; i++) {
      g.fillStyle = mix(body.color, rnd.chance(0.5) ? "#ffffff" : "#2a1a10", 0.08 + rnd.float() * 0.18);
      g.beginPath(); g.arc(rnd.float() * size, rnd.float() * size, r * (0.15 + rnd.float() * 0.4), 0, TAU); g.fill();
    }
    for (let i = 0; i < 9; i++) {
      const x = rnd.float() * size, y = rnd.float() * size, cr = r * (0.05 + rnd.float() * 0.13);
      g.fillStyle = mix(body.color, "#20140c", 0.35);
      g.beginPath(); g.arc(x, y, cr, 0, TAU); g.fill();
      g.strokeStyle = mix(body.color, "#ffffff", 0.3); g.lineWidth = Math.max(0.5, cr * 0.25);
      g.beginPath(); g.arc(x - cr * 0.15, y - cr * 0.15, cr, Math.PI * 0.9, Math.PI * 1.9); g.stroke();
    }
  }
  g.restore();
  sprites.set(key, c);
  return c;
}

/** A starfield, painted once per size from a seed. */
function starfield(w, h, seed, dense = 1) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d"), rnd = rng(seed);
  const grad = g.createRadialGradient(w * 0.7, h * 0.3, 0, w * 0.7, h * 0.3, Math.max(w, h));
  grad.addColorStop(0, "#151a3a"); grad.addColorStop(0.6, "#0a0d22"); grad.addColorStop(1, "#05060f");
  g.fillStyle = grad; g.fillRect(0, 0, w, h);
  // A faint nebula or two.
  for (let i = 0; i < 3; i++) {
    const x = rnd.float() * w, y = rnd.float() * h, rr = Math.max(w, h) * (0.25 + rnd.float() * 0.3);
    const n = g.createRadialGradient(x, y, 0, x, y, rr);
    const col = rnd.pick(["90,60,160", "40,90,160", "160,60,110"]);
    n.addColorStop(0, `rgba(${col},.16)`); n.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = n; g.fillRect(0, 0, w, h);
  }
  const count = Math.round((w * h) / 1400 * dense);
  for (let i = 0; i < count; i++) {
    const x = rnd.float() * w, y = rnd.float() * h, s = rnd.float();
    g.fillStyle = s > 0.97 ? "#fff4d6" : s > 0.94 ? "#cfe0ff" : `rgba(255,255,255,${0.25 + rnd.float() * 0.5})`;
    const rad = s > 0.97 ? 1.4 : s > 0.85 ? 1 : 0.6;
    g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fill();
  }
  return c;
}

export class Renderer {
  constructor(cv) {
    this.cv = cv;
    this.ctx = cv.getContext("2d");
    this.top = 0; this.bottom = 0;
    this.view = "system";
    this.sys = CONFIG.home;
    this.sel = null;       // system view: the selected site; map view: the selected system
    this.fx = [];          // floating texts and bursts
    this.flash = 0;        // expedition: last hit (time)
    this.braceT = -9;
    this.bg = null;
    this.places = [];      // hit areas from the last frame: { id, x, y, r }
    this.resize();
  }
  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.dpr = dpr;
    this.W = window.innerWidth; this.H = window.innerHeight;
    this.cv.width = Math.round(this.W * dpr); this.cv.height = Math.round(this.H * dpr);
    this.bg = starfield(this.cv.width, this.cv.height, 77, 1 / (dpr * dpr) * 1.4);
    this.far = starfield(Math.round(this.W * 2), Math.round(this.H), 91, 0.5);
  }
  /** The part of the screen the canvas can use (between the HUD and the panel). */
  get area() {
    const y0 = this.top, y1 = this.H - this.bottom;
    return { x0: 0, y0, x1: this.W, y1, w: this.W, h: Math.max(80, y1 - y0), cx: this.W / 2, cy: (y0 + y1) / 2 };
  }

  draw(t, world, exp) {
    const g = this.ctx;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.drawImage(this.bg, 0, 0);
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    this.places = [];
    if (this.view === "exp" && exp) this.drawExp(g, t, exp);
    else if (this.view === "map") this.drawMap(g, t, world);
    else if (this.view === "system") this.drawSystem(g, t, world);
    this.drawFx(g, t);
  }

  // ---- The system ------------------------------------------------------------------------------------------------
  layoutSystem(world, t) {
    const S = CONFIG.systems[this.sys], a = this.area;
    // Orbits are ellipses (seen at a slant) that use the whole width and most of the height.
    const RX = a.w * 0.46, RY = Math.max(40, (a.h - 30) * 0.42), R = Math.min(RX, RY * 1.4);
    const pos = {};
    const place = (b) => {
      if (pos[b.id]) return pos[b.id];
      const phase = (hash32(b.id) % 1000) / 1000 * TAU;
      const ang = phase + (t / b.period) * TAU;
      const size = b.size ? Math.max(4, (b.size / 24) * R * 0.2) : 0;
      let cx = a.cx, cy = a.cy - 6, rx, ry;
      if (b.of) { const p = place(S.bodies.find((x) => x.id === b.of)); cx = p.x; cy = p.y; rx = ry = p.r + 10; }
      else { const k = 0.2 + 0.8 * b.orbit; rx = k * RX; ry = k * RY; }
      return (pos[b.id] = { x: cx + Math.cos(ang) * rx, y: cy + Math.sin(ang) * ry, r: size, cx, cy, rx, ry, ang });
    };
    for (const b of S.bodies) place(b);
    return { S, R, pos, a };
  }
  drawSystem(g, t, world) {
    const { S, R, pos, a } = this.layoutSystem(world, t);
    const visible = new Set(world.bodies(this.sys).map((b) => b.id));
    const hidden = new Set(world.hiddenBodies(this.sys).map((b) => b.id));
    // Orbits.
    g.lineWidth = 1;
    for (const b of S.bodies) {
      const p = pos[b.id];
      if (!visible.has(b.id) && !hidden.has(b.id)) continue;
      g.strokeStyle = visible.has(b.id) ? "rgba(160,190,255,.16)" : "rgba(160,190,255,.07)";
      g.setLineDash(visible.has(b.id) ? [] : [3, 6]);
      g.beginPath(); g.ellipse(p.cx, p.cy, p.rx, p.ry, 0, 0, TAU); g.stroke();
    }
    g.setLineDash([]);
    // The star.
    const sr = Math.max(7, (S.star.size / 26) * R * 0.07), scx = a.cx, scy = a.cy - 6;
    const glow = g.createRadialGradient(scx, scy, 0, scx, scy, sr * 4);
    glow.addColorStop(0, S.star.color); glow.addColorStop(0.25, S.star.color + "88"); glow.addColorStop(1, S.star.color + "00");
    g.fillStyle = glow; g.beginPath(); g.arc(scx, scy, sr * 4, 0, TAU); g.fill();
    g.fillStyle = "#fffbe8"; g.beginPath(); g.arc(scx, scy, sr * (0.95 + Math.sin(t * 1.3) * 0.03), 0, TAU); g.fill();
    // Bodies, back to front.
    const order = S.bodies.filter((b) => visible.has(b.id) || hidden.has(b.id)).sort((x, y) => pos[x.id].y - pos[y.id].y);
    for (const b of order) {
      const p = pos[b.id], site = this.sys + "/" + b.id;
      if (hidden.has(b.id)) {
        g.fillStyle = "rgba(180,200,255,.28)";
        g.font = `700 ${Math.round(12 + p.r * 0.6)}px "Bricolage Grotesque", system-ui, sans-serif`;
        g.textAlign = "center"; g.textBaseline = "middle";
        g.fillText("?", p.x, p.y);
        continue;
      }
      if (b.kind === "belt") this.drawBelt(g, t, b, p, world, site);
      else this.drawBody(g, t, b, p, a);
      // Buildings: lights circling the body.
      const here = world.sites[site] || {};
      const keys = Object.keys(here);
      const lr = b.kind === "belt" ? 0 : p.r + 5;
      keys.forEach((k, i) => {
        const s = here[k], ang = t * 0.8 + (i / keys.length) * TAU;
        let x, y;
        if (b.kind === "belt") { const an = p.ang + 0.25 * (i - (keys.length - 1) / 2); x = p.cx + Math.cos(an) * p.rx; y = p.cy + Math.sin(an) * p.ry; }
        else { x = p.x + Math.cos(ang) * lr; y = p.y + Math.sin(ang) * lr * 0.5; }
        g.fillStyle = s.on ? BUILD_COLORS[k] || "#fff" : "#555b70";
        g.beginPath(); g.arc(x, y, 1.8 + Math.min(2.2, s.lvl / 12), 0, TAU); g.fill();
      });
      if (site === this.sel) {
        g.strokeStyle = "rgba(255,255,255,.75)"; g.lineWidth = 1.5; g.setLineDash([4, 4]); g.lineDashOffset = -t * 12;
        g.beginPath(); g.arc(p.x, p.y, Math.max(p.r, 10) + 9, 0, TAU); g.stroke();
        g.setLineDash([]); g.lineDashOffset = 0;
      }
      this.places.push({ id: site, x: p.x, y: p.y, r: Math.max(p.r + 12, 24) });
    }
    // Names.
    g.font = '600 11.5px "Instrument Sans", system-ui, sans-serif'; g.textAlign = "center"; g.textBaseline = "top";
    for (const b of order) {
      if (!visible.has(b.id)) continue;
      const p = pos[b.id], name = this.names?.[b.id] || b.id;
      g.fillStyle = this.sys + "/" + b.id === this.sel ? "#fff" : "rgba(220,230,255,.6)";
      g.fillText(name, p.x, p.y + Math.max(p.r, 6) + 7);
    }
  }
  drawBody(g, t, b, p, a) {
    const r = p.r;
    if (b.ring) { g.strokeStyle = "rgba(230,210,170,.45)"; g.lineWidth = r * 0.22; g.beginPath(); g.ellipse(p.x, p.y, r * 1.9, r * 0.55, -0.3, Math.PI, TAU); g.stroke(); }
    g.drawImage(planetSprite(b, r), p.x - r - 1, p.y - r - 1);
    // Light from the star: the far side in shadow.
    const dx = a.cx - p.x, dy = a.cy - p.y, d = Math.hypot(dx, dy) || 1;
    const lx = p.x + (dx / d) * r * 0.55, ly = p.y + (dy / d) * r * 0.55;
    const sh = this.ctx.createRadialGradient(lx, ly, r * 0.1, lx, ly, r * 1.9);
    sh.addColorStop(0, "rgba(255,250,230,.12)"); sh.addColorStop(0.45, "rgba(5,6,20,0)"); sh.addColorStop(1, "rgba(5,6,20,.9)");
    g.fillStyle = sh; g.beginPath(); g.arc(p.x, p.y, r + 0.5, 0, TAU); g.fill();
    if (b.kind === "ruin") {
      g.fillStyle = `rgba(201,184,255,${0.25 + 0.2 * Math.sin(t * 2.2)})`;
      g.beginPath(); g.arc(p.x, p.y, r * 1.35, 0, TAU); g.fill();
    }
    if (b.ring) { g.strokeStyle = "rgba(230,210,170,.55)"; g.lineWidth = r * 0.22; g.beginPath(); g.ellipse(p.x, p.y, r * 1.9, r * 0.55, -0.3, 0, Math.PI); g.stroke(); }
  }
  drawBelt(g, t, b, p) {
    const rnd = rng(hash32(b.id, 7));
    for (let i = 0; i < 90; i++) {
      const an = rnd.float() * TAU + (t / b.period) * TAU, off = 1 + (rnd.float() - 0.5) * 0.12;
      const x = p.cx + Math.cos(an) * p.rx * off, y = p.cy + Math.sin(an) * p.ry * off;
      g.fillStyle = rnd.chance(0.5) ? "rgba(190,170,150,.75)" : "rgba(140,125,110,.7)";
      g.beginPath(); g.arc(x, y, 0.8 + rnd.float() * 1.6, 0, TAU); g.fill();
    }
    p.r = 8; // a tap target where its buildings are
  }
  /** Page point of a body in the system view (tests). */
  bodyPoint(site) { const pl = this.places.find((q) => q.id === site); return pl ? [pl.x, pl.y] : null; }

  // ---- The map ---------------------------------------------------------------------------------------------------
  mapPoint(m) {
    const a = this.area, pad = 34;
    return [pad + m[0] * (a.w - 2 * pad), a.y0 + pad + m[1] * (a.h - 2 * pad)];
  }
  drawMap(g, t, world) {
    const known = (id) => world.claimed.has(id) || world.charted.has(id) || world.routeSeen(id);
    // Lanes: from a held system to each route's end.
    for (const id in CONFIG.routes) {
      if (!world.routeSeen(id)) continue;
      const R = CONFIG.routes[id];
      for (const from of [R.from, R.also]) {
        if (!from || !world.claimed.has(from)) continue;
        const [x0, y0] = this.mapPoint(CONFIG.systems[from].map), [x1, y1] = this.mapPoint(CONFIG.systems[id].map);
        const charted = world.charted.has(id), open = world.routeOpen(id);
        g.strokeStyle = charted ? "rgba(140,200,255,.55)" : open ? "rgba(140,200,255,.35)" : "rgba(140,200,255,.14)";
        g.lineWidth = charted ? 2 : 1.5;
        g.setLineDash(charted ? [] : [5, 6]);
        g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
        g.setLineDash([]);
        if (charted && world.done.has("drones")) {
          // Survey drones flying the route: automation you can see.
          for (let k = 0; k < 2; k++) {
            const f = ((t / 9 + k / 2 + id.length * 0.13) % 1), back = Math.floor(t / 9 + k / 2 + id.length * 0.13) % 2;
            const q = back ? 1 - f : f;
            g.fillStyle = "#9fe3ff"; g.beginPath(); g.arc(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 2, 0, TAU); g.fill();
          }
        }
      }
    }
    // Beyond: faint stars, and the Rift.
    for (const b of CONFIG.beyond) {
      const [x, y] = this.mapPoint(b.map);
      if (b.rift) this.drawRift(g, t, x, y, world.has("archive"));
      else { g.fillStyle = "rgba(200,210,255,.22)"; g.beginPath(); g.arc(x, y, 2.2, 0, TAU); g.fill(); }
      this.places.push({ id: b.id, x, y, r: b.rift ? 34 : 18 });
    }
    // Systems.
    g.textAlign = "center"; g.textBaseline = "top";
    for (const id in CONFIG.systems) {
      const S = CONFIG.systems[id], [x, y] = this.mapPoint(S.map);
      const seen = known(id), mine = world.claimed.has(id), charted = world.charted.has(id);
      const r = 4 + S.star.size / 6;
      if (!seen) { g.fillStyle = "rgba(200,210,255,.2)"; g.beginPath(); g.arc(x, y, 2.4, 0, TAU); g.fill(); continue; }
      const glow = g.createRadialGradient(x, y, 0, x, y, r * 3.2);
      glow.addColorStop(0, S.star.color + (mine || charted ? "cc" : "55")); glow.addColorStop(1, S.star.color + "00");
      g.fillStyle = glow; g.beginPath(); g.arc(x, y, r * 3.2, 0, TAU); g.fill();
      g.fillStyle = mine || charted ? "#fffbe8" : "rgba(255,255,255,.5)";
      g.beginPath(); g.arc(x, y, r * 0.6, 0, TAU); g.fill();
      if (mine) { g.strokeStyle = "rgba(140,220,170,.9)"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 7, 0, TAU); g.stroke(); }
      if (id === this.sel) {
        g.strokeStyle = "rgba(255,255,255,.8)"; g.lineWidth = 1.5; g.setLineDash([4, 4]); g.lineDashOffset = -t * 12;
        g.beginPath(); g.arc(x, y, r + 13, 0, TAU); g.stroke(); g.setLineDash([]); g.lineDashOffset = 0;
      }
      g.font = '700 13px "Bricolage Grotesque", system-ui, sans-serif';
      g.fillStyle = mine ? "#e9fff1" : charted ? "#fff" : "rgba(220,230,255,.6)";
      g.fillText(mine || charted ? this.names?.[id] || id : "???", x, y + r + 12);
      this.places.push({ id, x, y, r: 30 });
    }
  }
  drawRift(g, t, x, y, awake) {
    // A black hole: a dark heart, a tilted ring of glowing gas, and (once the archive spoke) the signal.
    const R = 20;
    const halo = g.createRadialGradient(x, y, R * 0.6, x, y, R * 3);
    halo.addColorStop(0, "rgba(255,150,80,.25)"); halo.addColorStop(1, "rgba(255,150,80,0)");
    g.fillStyle = halo; g.beginPath(); g.arc(x, y, R * 3, 0, TAU); g.fill();
    g.save(); g.translate(x, y); g.rotate(-0.35);
    for (let i = 0; i < 3; i++) {
      g.strokeStyle = `rgba(255,${170 - i * 30},${90 - i * 20},${0.55 - i * 0.14})`;
      g.lineWidth = 3 - i * 0.6;
      g.beginPath(); g.ellipse(0, 0, R * (1.7 + i * 0.25), R * (0.45 + i * 0.08), (t * 0.2 + i) % TAU * 0, 0, TAU); g.stroke();
    }
    g.restore();
    g.fillStyle = "#000"; g.beginPath(); g.arc(x, y, R * 0.75, 0, TAU); g.fill();
    g.strokeStyle = "rgba(255,200,140,.8)"; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, R * 0.78, 0, TAU); g.stroke();
    if (awake) for (let k = 0; k < 3; k++) {
      const f = (t / 3 + k / 3) % 1;
      g.strokeStyle = `rgba(187,148,255,${0.5 * (1 - f)})`; g.lineWidth = 1.5;
      g.beginPath(); g.arc(x, y, R + f * 70, 0, TAU); g.stroke();
    }
  }
  /** Page point of a system on the map (tests). */
  systemPoint(id) { const pl = this.places.find((q) => q.id === id); return pl ? [pl.x, pl.y] : null; }

  // ---- An expedition ---------------------------------------------------------------------------------------------
  drawExp(g, t, e) {
    const a = this.area, u = Math.max(26, a.w / 13), sx = a.w * 0.26, ly = a.cy + 6;
    // Far stars drift by slowly (parallax).
    const fw = this.far.width, off = (e.x * u * 0.25) % fw;
    g.save(); g.globalAlpha = 0.9;
    g.drawImage(this.far, -off, a.y0 - (this.far.height - a.h) / 2); g.drawImage(this.far, fw - off, a.y0 - (this.far.height - a.h) / 2);
    g.restore();
    // The destination: a star that grows as the ship gets close.
    const S = CONFIG.systems[e.route], dx = sx + (e.length - e.x) * u;
    const near = clamp(1 - (e.length - e.x) / 30, 0.15, 1), dr = 10 + near * 40;
    const sg = g.createRadialGradient(Math.min(dx, a.w + 30), ly, 0, Math.min(dx, a.w + 30), ly, dr * 3);
    sg.addColorStop(0, S.star.color); sg.addColorStop(0.25, S.star.color + "88"); sg.addColorStop(1, S.star.color + "00");
    g.fillStyle = sg; g.beginPath(); g.arc(Math.min(dx, a.w + 30), ly, dr * 3, 0, TAU); g.fill();

    // Encounters.
    e.enc.forEach((n, i) => {
      const x = sx + (n.x - e.x) * u;
      if (x < -120 || x > a.w + 140) return;
      const rnd = rng(hash32(e.seed, i));
      if (n.type === "rocks") {
        for (let k = 0; k < 16; k++) {
          const rx = x + rnd.float() * n.span * u, ry = ly + (rnd.float() - 0.5) * a.h * 0.5, rr = 4 + rnd.float() * 9, rot = t * (rnd.float() - 0.5) * 2;
          this.rock(g, rx, ry, rr, rot, rnd);
        }
      } else if (n.type === "debris") {
        if (n.done) return;
        for (let k = 0; k < 5; k++) {
          const rx = x + (rnd.float() - 0.5) * 22, ry = ly + (rnd.float() - 0.5) * 26;
          g.save(); g.translate(rx, ry); g.rotate(t * (rnd.float() - 0.5) * 3);
          g.fillStyle = rnd.chance(0.5) ? "#9aa3b5" : "#c98b5e"; g.fillRect(-4, -2, 8, 4); g.restore();
        }
      } else if (n.type === "anomaly") {
        if (n.done && !n.scanned) return;
        const pulse = 0.6 + 0.4 * Math.sin(t * 4);
        if (!n.done) {
          g.fillStyle = "rgba(187,148,255,.08)";
          g.fillRect(x - n.window * u, a.y0 + 26, n.window * 2 * u, a.h - 34);
        }
        for (let k = 0; k < 3; k++) {
          g.strokeStyle = `rgba(187,148,255,${(n.done ? 0.25 : 0.7) * pulse})`; g.lineWidth = 2;
          g.beginPath(); g.arc(x, ly - 50, 6 + k * 6, t * (2 + k) , t * (2 + k) + 4.2); g.stroke();
        }
      } else if (n.type === "derelict") {
        g.save(); g.translate(x, ly - 4); g.fillStyle = n.done ? "#3a3f52" : "#555c74";
        g.beginPath(); g.moveTo(-34, -10); g.lineTo(18, -16); g.lineTo(34, -4); g.lineTo(30, 12); g.lineTo(-20, 16); g.lineTo(-38, 6); g.closePath(); g.fill();
        g.fillStyle = "#2b2f40"; g.fillRect(-18, -6, 26, 6);
        if (!n.done) { g.fillStyle = `rgba(120,255,200,${0.5 + 0.5 * Math.sin(t * 5)})`; g.beginPath(); g.arc(22, -6, 2.5, 0, TAU); g.fill(); }
        g.restore();
      } else if (n.type === "drone") {
        if (n.done) return;
        g.save(); g.translate(x, ly); const bob = Math.sin(t * 3 + i) * 3; g.translate(0, bob);
        g.fillStyle = "#c9384a"; g.beginPath(); g.moveTo(-14, 0); g.lineTo(8, -12); g.lineTo(14, 0); g.lineTo(8, 12); g.closePath(); g.fill();
        g.fillStyle = "#ffd1d6"; g.beginPath(); g.arc(0, 0, 3, 0, TAU); g.fill();
        const hp = clamp(n.hp / n.maxHp, 0, 1);
        g.fillStyle = "rgba(0,0,0,.5)"; g.fillRect(-14, -22, 28, 4); g.fillStyle = "#ff6b7d"; g.fillRect(-14, -22, 28 * hp, 4);
        g.restore();
        if (e.phase === "fight" && e.cur === i) {
          // Laser from the ship, fire back from the drone.
          g.strokeStyle = `rgba(140,240,255,${0.5 + 0.5 * Math.sin(t * 40)})`; g.lineWidth = 2;
          g.beginPath(); g.moveTo(sx + 22, ly); g.lineTo(x - 10, ly + Math.sin(t * 3 + i) * 3); g.stroke();
          const f = (t * 2.2) % 1;
          g.fillStyle = "#ff8a9a"; g.beginPath(); g.arc(x - 12 - (x - sx - 30) * f, ly + 4, 2.5, 0, TAU); g.fill();
        }
      } else if (n.type === "log") {
        if (n.done) return;
        g.fillStyle = `rgba(255,224,102,${0.4 + 0.6 * Math.abs(Math.sin(t * 2))})`;
        g.beginPath(); g.arc(x, ly + 40, 4, 0, TAU); g.fill();
        g.strokeStyle = "rgba(255,224,102,.4)"; g.beginPath(); g.arc(x, ly + 40, 10 + (t * 20) % 16, 0, TAU); g.stroke();
      }
    });

    // The scout.
    const hit = t - this.flash, shake = hit < 0.25 ? (Math.random() - 0.5) * 5 : 0;
    g.save(); g.translate(sx + shake, ly + Math.sin(t * 2) * 2);
    if (e.phase === "fly") {
      const fl = 10 + Math.random() * 6;
      const fg = g.createLinearGradient(-18 - fl, 0, -14, 0);
      fg.addColorStop(0, "rgba(255,170,80,0)"); fg.addColorStop(1, "rgba(255,220,150,.95)");
      g.fillStyle = fg; g.beginPath(); g.moveTo(-14, -4); g.lineTo(-18 - fl, 0); g.lineTo(-14, 4); g.fill();
    }
    g.fillStyle = "#dfe6f2";
    g.beginPath(); g.moveTo(22, 0); g.lineTo(4, -8); g.lineTo(-14, -7); g.lineTo(-14, 7); g.lineTo(4, 8); g.closePath(); g.fill();
    g.fillStyle = "#8fb3d9"; g.beginPath(); g.moveTo(-4, -7); g.lineTo(-12, -16); g.lineTo(-16, -16); g.lineTo(-12, -6); g.fill();
    g.beginPath(); g.moveTo(-4, 7); g.lineTo(-12, 16); g.lineTo(-16, 16); g.lineTo(-12, 6); g.fill();
    g.fillStyle = "#2b4f7a"; g.beginPath(); g.ellipse(8, 0, 5, 3, 0, 0, TAU); g.fill();
    // Shield: a bubble that shows on a hit, a bright ring while braced.
    const braced = e.braceLeft > 0;
    if (braced || hit < 0.4) {
      g.strokeStyle = braced ? "rgba(140,240,255,.9)" : `rgba(140,200,255,${0.6 * (1 - hit / 0.4)})`;
      g.lineWidth = braced ? 3 : 2;
      g.beginPath(); g.ellipse(2, 0, 30, 22, 0, 0, TAU); g.stroke();
      if (braced) { g.fillStyle = "rgba(140,240,255,.1)"; g.fill(); }
    }
    g.restore();

    // The route along the top: where things are, where the ship is.
    const bx0 = 18, bx1 = a.w - 18, by = a.y0 + 14;
    g.strokeStyle = "rgba(255,255,255,.2)"; g.lineWidth = 3; g.lineCap = "round";
    g.beginPath(); g.moveTo(bx0, by); g.lineTo(bx1, by); g.stroke();
    g.strokeStyle = "rgba(140,220,255,.8)";
    g.beginPath(); g.moveTo(bx0, by); g.lineTo(bx0 + (bx1 - bx0) * (e.x / e.length), by); g.stroke();
    g.lineCap = "butt";
    for (const n of e.enc) {
      const x = bx0 + (bx1 - bx0) * (n.x / e.length);
      g.fillStyle = n.done ? "rgba(255,255,255,.25)" : { rocks: "#c9a27a", drone: "#ff6b7d", anomaly: "#bb94ff", derelict: "#7fe0c0", debris: "#c9d3e6", log: "#ffe066" }[n.type];
      g.beginPath(); g.arc(x, by, 3, 0, TAU); g.fill();
    }
    g.fillStyle = "#fff"; g.beginPath(); g.arc(bx0 + (bx1 - bx0) * (e.x / e.length), by, 5, 0, TAU); g.fill();
    g.fillStyle = S.star.color; g.beginPath(); g.arc(bx1, by, 5, 0, TAU); g.fill();
    this.expGeom = { sx, ly, u };
  }
  rock(g, x, y, r, rot, rnd) {
    g.save(); g.translate(x, y); g.rotate(rot);
    g.fillStyle = rnd.chance(0.5) ? "#7d6a5a" : "#5f544b";
    g.beginPath();
    const n = 7;
    for (let k = 0; k < n; k++) { const an = (k / n) * TAU, rr = r * (0.75 + rnd.float() * 0.35); g.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); }
    g.closePath(); g.fill();
    g.fillStyle = "rgba(255,255,255,.12)"; g.beginPath(); g.arc(-r * 0.25, -r * 0.25, r * 0.35, 0, TAU); g.fill();
    g.restore();
  }

  // ---- Effects ---------------------------------------------------------------------------------------------------
  /** A floating text at a page point: "+14" in a resource's colour. */
  float(x, y, text, color, t) { this.fx.push({ kind: "text", x, y, text, color, t0: t }); }
  burst(x, y, color, t) { this.fx.push({ kind: "burst", x, y, color, t0: t }); }
  drawFx(g, t) {
    this.fx = this.fx.filter((f) => t - f.t0 < 1.4);
    for (const f of this.fx) {
      const k = (t - f.t0) / 1.4;
      if (f.kind === "text") {
        g.globalAlpha = 1 - k * k;
        g.font = '800 15px "Bricolage Grotesque", system-ui, sans-serif'; g.textAlign = "center"; g.textBaseline = "middle";
        g.lineWidth = 3; g.strokeStyle = "rgba(5,6,20,.8)"; g.strokeText(f.text, f.x, f.y - ease(k) * 34);
        g.fillStyle = f.color; g.fillText(f.text, f.x, f.y - ease(k) * 34);
        g.globalAlpha = 1;
      } else {
        g.strokeStyle = f.color; g.globalAlpha = 1 - k; g.lineWidth = 2;
        g.beginPath(); g.arc(f.x, f.y, 6 + ease(k) * 40, 0, TAU); g.stroke();
        g.globalAlpha = 1;
      }
    }
  }
  /** What was tapped: a site (system view) or a system (map view), or null. */
  hit(x, y) {
    let best = null, bd = Infinity;
    for (const p of this.places) {
      const d = Math.hypot(p.x - x, p.y - y);
      if (d <= p.r && d < bd) { bd = d; best = p.id; }
    }
    return best;
  }
}
