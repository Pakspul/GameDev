// Lasso's picture: a meadow at dusk. The board of dots, the fireflies in the gaps between them, the line
// under your finger (and the loop it closes, with what it would catch lit up), and the effects: dots
// popping, new ones falling in, fireflies drifting, caught ones flying to their counter. Everything is
// drawn in code; dots and fireflies are drawn once per size into small sprites and reused. Frames run only
// while something moves, and at most about 24 a second while fireflies glow on an idle board (game.js).
import { CONFIG } from "./config.js";
import { COLS, ROWS, N, GCOLS, gapRow, gapCol, loopStart, enclosed } from "./core.js";

// 1 coral, 2 sun, 3 leaf, 4 sky, 5 plum
export const PALETTE = [null, "#ff6b6b", "#ffc23a", "#5fd068", "#4fb0ff", "#b77dff"];
const FLY = "#f2ff8c";

const ease = (p) => 1 - Math.pow(1 - Math.min(1, Math.max(0, p)), 3);
const clamp01 = (p) => Math.min(1, Math.max(0, p));
function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  if (f >= 0) { r += (255 - r) * f; g += (255 - g) * f; b += (255 - b) * f; }
  else { r *= 1 + f; g *= 1 + f; b *= 1 + f; }
  return `rgb(${r | 0},${g | 0},${b | 0})`;
}
function rrect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

/** A glossy dot of radius rad centred on (x, y). */
export function drawDot(ctx, x, y, rad, hex) {
  ctx.beginPath(); ctx.arc(x, y + rad * 0.1, rad, 0, Math.PI * 2);
  ctx.fillStyle = shade(hex, -0.45); ctx.fill();
  ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2);
  const g = ctx.createRadialGradient(x - rad * 0.35, y - rad * 0.4, rad * 0.1, x, y, rad);
  g.addColorStop(0, shade(hex, 0.45)); g.addColorStop(0.55, hex); g.addColorStop(1, shade(hex, -0.2));
  ctx.fillStyle = g; ctx.fill();
  ctx.beginPath(); ctx.ellipse(x - rad * 0.32, y - rad * 0.42, rad * 0.3, rad * 0.17, -0.5, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(255,255,255,.6)"; ctx.fill();
}

/** A firefly of size s centred on (x, y), its tail glowing with strength glow (0..1). */
export function drawFly(ctx, x, y, s, glow = 1) {
  const halo = ctx.createRadialGradient(x, y + s * 0.12, 0, x, y + s * 0.12, s * 0.95);
  halo.addColorStop(0, `rgba(242,255,140,${0.55 * glow})`); halo.addColorStop(0.45, `rgba(220,255,90,${0.18 * glow})`); halo.addColorStop(1, "rgba(220,255,90,0)");
  ctx.fillStyle = halo; ctx.beginPath(); ctx.arc(x, y + s * 0.12, s * 0.95, 0, Math.PI * 2); ctx.fill();
  // wings
  ctx.fillStyle = "rgba(225,240,255,.55)";
  ctx.beginPath(); ctx.ellipse(x - s * 0.17, y - s * 0.12, s * 0.2, s * 0.11, -0.6, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(x + s * 0.17, y - s * 0.12, s * 0.2, s * 0.11, 0.6, 0, Math.PI * 2); ctx.fill();
  // body and glowing tail
  ctx.fillStyle = "#3a2f22";
  ctx.beginPath(); ctx.ellipse(x, y - s * 0.08, s * 0.09, s * 0.14, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = FLY;
  ctx.beginPath(); ctx.ellipse(x, y + s * 0.15, s * 0.11, s * 0.15, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,.85)";
  ctx.beginPath(); ctx.arc(x - s * 0.03, y + s * 0.1, s * 0.035, 0, Math.PI * 2); ctx.fill();
}

export class Renderer {
  constructor(canvas) {
    this.cv = canvas; this.ctx = canvas.getContext("2d");
    this.game = null;
    this.top = 0; this.bottom = 0;
    this.path = [];               // the line under the finger
    this.finger = null;           // [x, y] while drawing
    this.fx = [];
    this.anim = new Map();        // dot index → { dy (rows above), t0, dur } while falling
    this.flyPos = new Map();      // gap → { from gap, t0 } while drifting
    this.sprites = new Map();
    this.flyTarget = () => null;  // page point a caught firefly flies to (set by game.js)
    this.onFlyArrive = () => {};
    this.font = '"Sniglet", system-ui, sans-serif';
    this.resize();
  }
  setGame(g) { this.game = g; this.fx = []; this.anim.clear(); this.flyPos.clear(); this.path = []; this.finger = null; }

  resize() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = window.innerWidth, H = window.innerHeight;
    this.W = W; this.H = H; this.dpr = dpr;
    this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr);
    const avail = Math.max(200, H - this.top - this.bottom);
    this.cell = Math.floor(Math.min((W - 20) / COLS, (avail - 16) / ROWS, 78));
    this.bw = this.cell * COLS; this.bh = this.cell * ROWS;
    this.bx = Math.round((W - this.bw) / 2);
    this.by = Math.round(this.top + Math.max(4, (avail - this.bh) * 0.45));
    this.rad = this.cell * 0.27;
    this.sprites.clear();
  }

  // ---- Geometry ---------------------------------------------------------------------------------------------
  cellCenter(i) { return [this.bx + ((i % COLS) + 0.5) * this.cell, this.by + (((i / COLS) | 0) + 0.5) * this.cell]; }
  gapCenter(g) { return [this.bx + (gapCol(g) + 1) * this.cell, this.by + (gapRow(g) + 1) * this.cell]; }
  /** The dot under (x, y): within `reach` of a cell's size from its centre, or -1. */
  hit(x, y, reach = 0.42) {
    const c = Math.floor((x - this.bx) / this.cell), r = Math.floor((y - this.by) / this.cell);
    if (r < 0 || c < 0 || r >= ROWS || c >= COLS) return -1;
    const i = r * COLS + c, [cx, cy] = this.cellCenter(i);
    return Math.hypot(x - cx, y - cy) <= this.cell * reach ? i : -1;
  }

  // ---- Events from the game ---------------------------------------------------------------------------------
  onEvents(events, t) {
    const A = CONFIG.anim;
    let fallAt = t;
    for (const e of events) {
      if (e.type === "clear") {
        const n = e.path.length;
        const dur = A.clear + A.stagger * Math.min(n, 12);
        this.fx.push({ kind: "clear", t0: t, cells: e.cells, n, dur: dur + 0.1, loop: e.loop, colour: e.colour });
        if (e.loop) this.fx.push({ kind: "lasso", t0: t, dur: 0.75, loop: e.loop, colour: e.colour });
        e.caught.forEach((g, k) => {
          this.fx.push({ kind: "catch", gap: g, from: this.gapCenter(g), t0: t + 0.15 + k * 0.08, dur: A.flyCatch });
        });
        fallAt = t + A.clear * 0.7 + A.stagger * Math.min(n, 12);
      } else if (e.type === "fall") {
        for (const m of e.moves) this.startFall(m.to, (m.to - m.from) / COLS, fallAt);
        for (const s of e.spawn) this.startFall(s.i, s.drop, fallAt + 0.04);
      } else if (e.type === "drift") {
        for (const h of e.hops) this.flyPos.set(h.to, { from: h.from, t0: fallAt + 0.25, dur: CONFIG.anim.drift * (h.lit ? 1.3 : 1) });
      } else if (e.type === "shuffle") {
        this.fx.push({ kind: "shuffle", t0: fallAt + 0.4, dur: 0.5 });
      } else if (e.type === "lost") {
        this.fx.push({ kind: "grey", t0: t + 0.3, dur: 0.9, keep: true });
      }
    }
  }
  startFall(i, rows, t0) {
    this.anim.set(i, { dy: rows, t0, dur: CONFIG.anim.fall * Math.sqrt(rows) * 2.2 });
  }
  /** Are dots still falling into place? (No new line can start until they land.) */
  falling(t) { for (const [, a] of this.anim) if (t < a.t0 + a.dur) return true; return false; }
  shake(now) { this.fx.push({ kind: "shake", t0: now, dur: 0.3 }); }
  busy(t) {
    if (this.finger) return true;
    for (const f of this.fx) if (!f.keep && (t < f.t0 + f.dur || (f.kind === "catch" && !f.done))) return true;
    for (const [, a] of this.anim) if (t < a.t0 + a.dur) return true;
    for (const [, d] of this.flyPos) if (t < d.t0 + d.dur) return true;
    return false;
  }

  // ---- Drawing ----------------------------------------------------------------------------------------------
  sprite(key, size, paint) {
    const k = key + "@" + size.toFixed(2);
    let sp = this.sprites.get(k);
    if (!sp) {
      const d = this.dpr, half = Math.ceil(size);
      sp = document.createElement("canvas");
      sp.width = sp.height = Math.ceil(half * 2 * d);
      const c = sp.getContext("2d");
      c.scale(d, d);
      paint(c, half);
      sp.half = half;
      this.sprites.set(k, sp);
    }
    return sp;
  }
  dot(x, y, colour, scale = 1, alpha = 1) {
    if (scale <= 0.01) return;
    const sp = this.sprite("d" + colour, this.rad * 1.25, (c, h) => drawDot(c, h, h, this.rad, PALETTE[colour]));
    const w = sp.half * 2 * scale;
    this.ctx.globalAlpha = alpha;
    this.ctx.drawImage(sp, x - w / 2, y - w / 2, w, w);
    this.ctx.globalAlpha = 1;
  }
  fly(x, y, scale = 1, glow = 1) {
    // The glow changes all the time, so the sprite holds four strengths and the nearest is used.
    const step = Math.round(clamp01(glow) * 3);
    const s = this.cell * 0.62;
    const sp = this.sprite("f" + step, s, (c, h) => drawFly(c, h, h, s, 0.4 + step * 0.2));
    const w = sp.half * 2 * scale;
    this.ctx.drawImage(sp, x - w / 2, y - w / 2, w, w);
  }

  draw(t) {
    const ctx = this.ctx, g = this.game;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.clearRect(0, 0, this.W, this.H);
    if (!g) return;
    this.fx = this.fx.filter((f) => f.keep || t < f.t0 + f.dur || (f.kind === "catch" && !f.done));
    let ox = 0;
    for (const f of this.fx) if (f.kind === "shake") { const p = (t - f.t0) / f.dur; if (p >= 0 && p < 1) ox = Math.sin(p * 26) * (1 - p) * this.cell * 0.1; }
    ctx.save(); ctx.translate(ox, 0);
    this.drawBoard(t);
    ctx.restore();
    this.drawFx(t);
  }

  /** What the line under the finger would do: its colour, whether it is a loop, and what that catches. */
  preview() {
    const g = this.game, p = this.path;
    if (p.length < 2) return null;
    const k = loopStart(p);
    if (k < 0) return { colour: g.cells[p[0]], loop: null };
    const loop = p.slice(k, -1), inside = enclosed(loop);
    return { colour: g.cells[p[0]], loop, inside: new Set(inside.cells), gaps: new Set(inside.gaps) };
  }

  drawBoard(t) {
    const ctx = this.ctx, g = this.game, s = this.cell;
    // the meadow's patch: a soft rounded panel
    ctx.save();
    ctx.shadowColor = "rgba(0,0,10,.45)"; ctx.shadowBlur = 26; ctx.shadowOffsetY = 8;
    rrect(ctx, this.bx - s * 0.08, this.by - s * 0.08, this.bw + s * 0.16, this.bh + s * 0.16, s * 0.42);
    const bg = ctx.createLinearGradient(0, this.by, 0, this.by + this.bh);
    bg.addColorStop(0, "#1c2b52"); bg.addColorStop(1, "#14203f");
    ctx.fillStyle = bg; ctx.fill();
    ctx.restore();
    rrect(ctx, this.bx - s * 0.08 + 1, this.by - s * 0.08 + 1, this.bw + s * 0.16 - 2, this.bh + s * 0.16 - 2, s * 0.42);
    ctx.strokeStyle = "rgba(180,200,255,.14)"; ctx.lineWidth = 1.5; ctx.stroke();

    const pv = this.preview();
    const pulse = 0.5 + 0.5 * Math.sin(t * 7);
    // a closed loop: its inside, lit up
    if (pv && pv.loop) {
      ctx.beginPath();
      pv.loop.forEach((i, k) => { const [x, y] = this.cellCenter(i); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
      ctx.closePath();
      ctx.fillStyle = PALETTE[pv.colour]; ctx.globalAlpha = 0.18 + 0.1 * pulse; ctx.fill(); ctx.globalAlpha = 1;
    }
    // the line
    if (this.path.length) {
      ctx.lineCap = "round"; ctx.lineJoin = "round";
      ctx.strokeStyle = PALETTE[g.cells[this.path[0]]] || "#fff"; ctx.lineWidth = s * 0.15;
      ctx.beginPath();
      this.path.forEach((i, k) => { const [x, y] = this.cellCenter(i); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
      if (this.finger && !(pv && pv.loop)) ctx.lineTo(this.finger[0], this.finger[1]);
      ctx.stroke();
    }
    // dots
    const inPath = new Set(this.path);
    for (let i = 0; i < N; i++) {
      const v = g.cells[i];
      if (!v) continue;
      let [x, y] = this.cellCenter(i);
      const a = this.anim.get(i);
      let sc = 1;
      if (a) {
        const p = (t - a.t0) / a.dur;
        if (p >= 1) this.anim.delete(i);
        else {
          const q = clamp01(p);
          y -= a.dy * s * (1 - q * q);
          if (p < 0 && y < this.by - s * 0.3) continue; // still above the board
        }
      }
      if (pv && (inPath.has(i) || (pv.loop && (v === pv.colour || pv.inside.has(i))))) {
        sc = inPath.has(i) ? 1.12 : 0.92 + 0.12 * pulse;
        if (pv.loop && pv.inside.has(i)) {
          ctx.beginPath(); ctx.arc(x, y, this.rad * 1.3, 0, Math.PI * 2);
          ctx.strokeStyle = `rgba(255,255,255,${0.4 + 0.4 * pulse})`; ctx.lineWidth = 2.5; ctx.stroke();
        }
      }
      this.dot(x, y, v, sc);
    }
    // fireflies
    for (let gp = 0; gp < g.flies.length; gp++) {
      if (!g.flies[gp]) continue;
      let [x, y] = this.gapCenter(gp);
      const d = this.flyPos.get(gp);
      if (d) {
        const p = (t - d.t0) / d.dur;
        if (p >= 1) this.flyPos.delete(gp);
        else {
          const [fx, fy] = this.gapCenter(d.from), e = ease(clamp01(p));
          x = fx + (x - fx) * e; y = fy + (y - fy) * e - Math.sin(Math.PI * clamp01(p)) * s * 0.35;
        }
      }
      const ph = gp * 1.7;
      y += Math.sin(t * 2.2 + ph) * s * 0.04;
      const caught = pv && pv.loop && pv.gaps.has(gp);
      if (caught) {
        ctx.beginPath(); ctx.arc(x, y, s * 0.33, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(242,255,140,${0.5 + 0.5 * pulse})`; ctx.lineWidth = 3; ctx.stroke();
      }
      this.fly(x, y, caught ? 1.15 : 1, 0.55 + 0.45 * Math.sin(t * 3 + ph));
    }
    for (const f of this.fx) if (f.kind === "grey") {
      ctx.fillStyle = `rgba(8,12,30,${0.55 * clamp01((t - f.t0) / f.dur)})`;
      rrect(ctx, this.bx - s * 0.08, this.by - s * 0.08, this.bw + s * 0.16, this.bh + s * 0.16, s * 0.42); ctx.fill();
    }
  }

  drawFx(t) {
    const ctx = this.ctx, s = this.cell, A = CONFIG.anim;
    for (const f of this.fx) {
      const p = (t - f.t0) / f.dur;
      if (f.kind === "clear") {
        f.cells.forEach((cl, k) => {
          const q = (t - f.t0 - Math.min(k, f.n + 6) * A.stagger) / A.clear;
          if (q >= 1) return;
          const [x, y] = this.cellCenter(cl.i);
          if (q < 0) { this.dot(x, y, cl.c, 1); return; }
          this.dot(x, y, cl.c, 1 + 0.35 * Math.sin(q * Math.PI) - ease(q) * 1.1, 1 - q * 0.5);
          ctx.beginPath(); ctx.arc(x, y, this.rad * (1 + 1.4 * ease(q)), 0, Math.PI * 2);
          ctx.strokeStyle = PALETTE[cl.c]; ctx.globalAlpha = 1 - q; ctx.lineWidth = s * 0.06 * (1 - q); ctx.stroke(); ctx.globalAlpha = 1;
        });
      } else if (f.kind === "lasso") {
        if (p < 0 || p >= 1) continue;
        ctx.save();
        ctx.beginPath();
        f.loop.forEach((i, k) => { const [x, y] = this.cellCenter(i); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
        ctx.closePath();
        ctx.lineJoin = "round";
        ctx.strokeStyle = PALETTE[f.colour]; ctx.lineWidth = s * (0.15 + 0.5 * ease(p)); ctx.globalAlpha = 1 - p; ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.globalAlpha = 0.35 * (1 - p); ctx.fill();
        ctx.restore();
      } else if (f.kind === "catch") {
        if (p < 0) { const [x, y] = f.from; this.fly(x, y, 1.15, 1); continue; }
        const to = this.flyTarget() || [this.W / 2, 40];
        if (p >= 1) { if (!f.done) { f.done = true; this.onFlyArrive(); } continue; }
        const e = ease(p), [x0, y0] = f.from;
        const mx = (x0 + to[0]) / 2 + (x0 < to[0] ? -1 : 1) * s, my = Math.min(y0, to[1]) - s * 1.2;
        const x = (1 - e) * (1 - e) * x0 + 2 * (1 - e) * e * mx + e * e * to[0];
        const y = (1 - e) * (1 - e) * y0 + 2 * (1 - e) * e * my + e * e * to[1];
        this.fly(x, y, 1.2 - 0.5 * e, 1);
      } else if (f.kind === "shuffle") {
        if (p < 0 || p >= 1) continue;
        ctx.fillStyle = `rgba(255,255,255,${0.25 * Math.sin(p * Math.PI)})`;
        rrect(ctx, this.bx - s * 0.08, this.by - s * 0.08, this.bw + s * 0.16, this.bh + s * 0.16, s * 0.42); ctx.fill();
      }
    }
  }
}
