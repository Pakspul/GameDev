// Block Party's picture: the board, the tray of pieces, a piece under the finger with its shadow on the
// board and the lines it would clear, and the effects (blocks popping in, lines bursting, gems flying to
// their counter, score popups, a bomb). Everything is drawn in code; blocks and gems are drawn once per
// size into small sprites and reused. Frames run only while something moves (see game.js).
import { CONFIG } from "./config.js";
import { SHAPES } from "./shapes.js";

const N = CONFIG.size;
export const PALETTE = [null, "#ff5a6e", "#ff9f43", "#ffd23f", "#36d97f", "#29c4ef", "#5b7cff", "#c06bff"];
// Gems: an outline with n corners (and a stretch), its dark and light colours. 1 ruby, 2 sapphire, 3 emerald, 4 topaz.
export const GEMS = [null,
  { dark: "#9e0d2b", mid: "#e8254b", light: "#ff8aa0", n: 6, rot: Math.PI / 6, sx: 1, sy: 1 },
  { dark: "#0d3c9e", mid: "#2f6ff0", light: "#8fb6ff", n: 10, rot: 0, sx: 1, sy: 1 },
  { dark: "#06703c", mid: "#17b862", light: "#7ef0b0", n: 8, rot: Math.PI / 8, sx: 0.86, sy: 1.08 },
  { dark: "#a35a00", mid: "#f5a623", light: "#ffe08a", n: 3, rot: -Math.PI / 2, sx: 1.08, sy: 1.08 },
];
const SETTING = "#e9e6ff"; // the block a gem sits in: pale, so every gem stands out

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

/** A jelly block of size s with its top-left at (x, y). */
export function drawBlock(ctx, x, y, s, hex) {
  const r = s * 0.16;
  rrect(ctx, x, y, s, s, r);
  ctx.fillStyle = shade(hex, -0.38); ctx.fill();
  rrect(ctx, x, y, s, s * 0.9, r);
  ctx.fillStyle = shade(hex, -0.12); ctx.fill();
  const i = s * 0.09;
  rrect(ctx, x + i, y + i * 0.8, s - 2 * i, s * 0.9 - 1.8 * i, r * 0.75);
  const g = ctx.createLinearGradient(0, y, 0, y + s);
  g.addColorStop(0, shade(hex, 0.28)); g.addColorStop(1, hex);
  ctx.fillStyle = g; ctx.fill();
  // gloss
  rrect(ctx, x + s * 0.18, y + s * 0.14, s * 0.4, s * 0.12, s * 0.06);
  ctx.fillStyle = "rgba(255,255,255,.55)"; ctx.fill();
  ctx.beginPath(); ctx.arc(x + s * 0.72, y + s * 0.2, s * 0.05, 0, Math.PI * 2); ctx.fill();
}

/** A cut gem of size s centred on (cx, cy). */
export function drawGem(ctx, cx, cy, s, type) {
  const G = GEMS[type];
  if (!G) return;
  const R = s * 0.5;
  const pts = (k) => {
    const out = [];
    for (let j = 0; j < G.n; j++) {
      const a = G.rot + (j / G.n) * Math.PI * 2;
      out.push([cx + Math.cos(a) * R * k * G.sx, cy + Math.sin(a) * R * k * G.sy + (type === 4 ? R * 0.12 : 0)]);
    }
    return out;
  };
  const P = pts(1), Q = pts(0.52).map(([x, y]) => [x, y - R * 0.06]);
  ctx.save();
  ctx.shadowColor = "rgba(0,0,0,.35)"; ctx.shadowBlur = s * 0.12; ctx.shadowOffsetY = s * 0.05;
  ctx.beginPath(); P.forEach(([x, y], j) => (j ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath();
  ctx.fillStyle = G.dark; ctx.fill();
  ctx.restore();
  // facets: light from the top left
  for (let j = 0; j < G.n; j++) {
    const a = P[j], b = P[(j + 1) % G.n], c = Q[(j + 1) % G.n], d = Q[j];
    const mx = (a[0] + b[0]) / 2 - cx, my = (a[1] + b[1]) / 2 - cy;
    const lit = (-mx - my) / (R * 1.5);
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); ctx.closePath();
    ctx.fillStyle = lit > 0.2 ? G.light : lit > -0.3 ? G.mid : G.dark;
    ctx.fill();
  }
  ctx.beginPath(); Q.forEach(([x, y], j) => (j ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath();
  const g = ctx.createLinearGradient(cx - R, cy - R, cx + R, cy + R);
  g.addColorStop(0, G.light); g.addColorStop(1, G.mid);
  ctx.fillStyle = g; ctx.fill();
  ctx.lineWidth = Math.max(0.6, s * 0.025); ctx.strokeStyle = "rgba(255,255,255,.45)"; ctx.lineJoin = "round";
  ctx.beginPath(); P.forEach(([x, y], j) => (j ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); ctx.stroke();
  // sparkle
  ctx.fillStyle = "rgba(255,255,255,.9)";
  const sx = cx - R * 0.25, sy = cy - R * 0.3, k = R * 0.22;
  ctx.beginPath(); ctx.moveTo(sx, sy - k); ctx.quadraticCurveTo(sx, sy, sx + k * 0.6, sy); ctx.quadraticCurveTo(sx, sy, sx, sy + k);
  ctx.quadraticCurveTo(sx, sy, sx - k * 0.6, sy); ctx.quadraticCurveTo(sx, sy, sx, sy - k); ctx.fill();
}

export class Renderer {
  constructor(canvas) {
    this.cv = canvas; this.ctx = canvas.getContext("2d");
    this.game = null;
    this.top = 0; this.bottom = 0;
    this.drag = null;            // { t, x, y } while a piece is under the finger
    this.bombArmed = false;
    this.fx = [];
    this.popAt = new Map();      // cell → time it was placed (for the pop)
    this.sprites = new Map();
    this.gemTarget = () => null; // page point a collected gem flies to (set by game.js)
    this.onGemArrive = () => {};
    this.font = '"Nunito", system-ui, sans-serif';
    this.resize();
  }
  setGame(g) { this.game = g; this.fx = []; this.popAt.clear(); this.drag = null; }

  resize() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = window.innerWidth, H = window.innerHeight;
    this.W = W; this.H = H; this.dpr = dpr;
    this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr);
    const avail = Math.max(200, H - this.top - this.bottom);
    // Board, then the tray under it, centred in the space between the HUD and the tools.
    const bs = Math.floor(Math.min(W - 20, 560, avail / 1.42));
    const pad = Math.round(bs * 0.022);
    this.cell = (bs - 2 * pad) / N;
    this.bs = bs; this.pad = pad;
    const trayMin = Math.round(bs * 0.34);
    const extra = Math.max(0, avail - bs - trayMin - 10);
    this.bx = Math.round((W - bs) / 2);
    this.by = Math.round(this.top + 4 + extra * 0.28);
    const ty = this.by + bs + 10;
    this.tray = { x: this.bx, y: ty, w: bs, h: Math.max(trayMin, Math.min(bs * 0.55, this.top + avail - ty - 6)) };
    this.tcell = Math.min(this.cell * 0.6, (bs / 3) * 0.18, this.tray.h / 5.4);
    this.sprites.clear();
  }

  // ---- Geometry ---------------------------------------------------------------------------------------------
  cellXY(r, c) { return [this.bx + this.pad + c * this.cell, this.by + this.pad + r * this.cell]; }
  cellCenter(r, c) { const [x, y] = this.cellXY(r, c); return [x + this.cell / 2, y + this.cell / 2]; }
  slotRect(k) { const w = this.tray.w / CONFIG.tray; return { x: this.tray.x + k * w, y: this.tray.y, w, h: this.tray.h }; }
  trayPoint(k) { const s = this.slotRect(k); return [s.x + s.w / 2, s.y + s.h / 2]; }
  /** How far above the finger a dragged piece floats, so the finger doesn't hide it. */
  lift(p) { return this.cell * 0.9 + (SHAPES[p.s].h * this.cell) / 2; }
  /** Top-left cell a dragged piece would land on, for a finger at (x, y). */
  dropCell(p, x, y) {
    const sh = SHAPES[p.s];
    const px = x - (sh.wd * this.cell) / 2, py = y - this.lift(p) - (sh.h * this.cell) / 2;
    return [Math.round((py - this.by - this.pad) / this.cell), Math.round((px - this.bx - this.pad) / this.cell)];
  }
  /** The finger point that drops piece p with its top-left on (r, c) (for tests and the keyboard). */
  fingerFor(p, r, c) {
    const sh = SHAPES[p.s];
    const [x, y] = this.cellXY(r, c);
    return [x + (sh.wd * this.cell) / 2, y + (sh.h * this.cell) / 2 + this.lift(p)];
  }
  hit(x, y) {
    const T = this.tray;
    if (y >= T.y - 6 && y <= T.y + T.h + 12 && x >= T.x - 10 && x <= T.x + T.w + 10)
      return { tray: Math.max(0, Math.min(CONFIG.tray - 1, Math.floor(((x - T.x) / T.w) * CONFIG.tray))) };
    const c = Math.floor((x - this.bx - this.pad) / this.cell), r = Math.floor((y - this.by - this.pad) / this.cell);
    if (r >= 0 && c >= 0 && r < N && c < N) return { cell: [r, c] };
    return {};
  }

  // ---- Events from the game ---------------------------------------------------------------------------------
  onEvents(events, t) {
    const A = CONFIG.anim;
    let clearAt = t;
    for (const e of events) {
      if (e.type === "place") {
        for (const i of e.cells) this.popAt.set(i, t);
      } else if (e.type === "clear" || e.type === "bomb") {
        const t0 = e.type === "clear" ? t + A.place * 0.6 : t + 0.05;
        clearAt = t0;
        this.fx.push({ kind: "clear", t0, cells: e.cells, dur: A.clear + A.stagger * e.cells.length });
        e.cells.forEach((cl, k) => {
          if (!cl.g) return;
          const r = Math.floor(cl.i / N), c = cl.i % N;
          this.fx.push({ kind: "gem", type: cl.g, from: this.cellCenter(r, c), t0: t0 + k * A.stagger + 0.08, dur: A.gemFly + (k % 4) * 0.04 });
        });
        if (e.type === "bomb") this.fx.push({ kind: "boom", at: this.cellCenter(e.r, e.c), t0: t, dur: 0.5 });
        if (e.type === "clear") {
          const [y, x] = e.at, [px, py] = [this.bx + this.pad + x * this.cell, this.by + this.pad + y * this.cell];
          this.popup("+" + e.points, px, py, t0, this.cell * 0.62, "#fff");
          if (e.combo > 1) this.popup(this.labels.combo(e.combo), px, py - this.cell * 0.7, t0 + 0.08, this.cell * 0.5, "#ffd23f");
          if (e.lines >= 2) this.fx.push({ kind: "praise", text: this.labels.praise(e.lines), t0: t0 + 0.05, dur: 1.2, lines: e.lines });
        }
      } else if (e.type === "perfect") {
        this.fx.push({ kind: "praise", text: this.labels.perfect, t0: clearAt + 0.25, dur: 1.6, lines: 4 });
      } else if (e.type === "deal") {
        this.fx.push({ kind: "deal", slots: e.slots, t0: clearAt + (e.swap ? 0 : 0.1), dur: A.deal + 0.12 });
      } else if (e.type === "undo") {
        this.fx = []; this.popAt.clear();
      } else if (e.type === "lost") {
        this.fx.push({ kind: "grey", t0: t, dur: 0.9, keep: true });
      }
    }
  }
  labels = { combo: (n) => "Combo ×" + n, praise: (n) => (n >= 3 ? "Amazing!" : "Great!"), perfect: "Perfect!" };
  popup(text, x, y, t0, size, colour) { this.fx.push({ kind: "popup", text, x, y, t0, dur: CONFIG.anim.popup, size, colour }); }
  /** A dropped piece that didn't fit flies back to its slot. */
  flyBack(t, x, y, now) { this.fx.push({ kind: "back", t, x, y, t0: now, dur: CONFIG.anim.back }); }
  shake(now) { this.fx.push({ kind: "shake", t0: now, dur: 0.3 }); }
  busy(t) {
    if (this.drag || this.bombArmed) return true;
    for (const f of this.fx) if (!f.keep && t < f.t0 + f.dur) return true;
    for (const [, t0] of this.popAt) if (t < t0 + CONFIG.anim.place) return true;
    return false;
  }

  // ---- Drawing ----------------------------------------------------------------------------------------------
  sprite(key, s, paint) {
    const k = key + "@" + s.toFixed(2);
    let sp = this.sprites.get(k);
    if (!sp) {
      const d = this.dpr, m = Math.ceil(s * 0.2);
      sp = document.createElement("canvas");
      sp.width = Math.ceil((s + 2 * m) * d); sp.height = sp.width;
      const c = sp.getContext("2d");
      c.scale(d, d);
      paint(c, m, s);
      sp.m = m;
      this.sprites.set(k, sp);
    }
    return sp;
  }
  block(x, y, s, colour, gem, scale = 1, alpha = 1) {
    const sp = this.sprite("b" + colour + "g" + gem, s, (c, m, s) => {
      drawBlock(c, m, m, s, gem ? SETTING : PALETTE[colour]);
      if (gem) drawGem(c, m + s / 2, m + s * 0.46, s * 0.7, gem);
    });
    const ctx = this.ctx, d = this.dpr, w = sp.width / d;
    ctx.globalAlpha = alpha;
    if (scale === 1) ctx.drawImage(sp, x - sp.m, y - sp.m, w, w);
    else { const ww = w * scale; ctx.drawImage(sp, x + s / 2 - ww / 2, y + s / 2 - ww / 2, ww, ww); }
    ctx.globalAlpha = 1;
  }

  draw(t) {
    const ctx = this.ctx, g = this.game;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.clearRect(0, 0, this.W, this.H);
    if (!g) return;
    this.fx = this.fx.filter((f) => f.keep || t < f.t0 + f.dur || (f.kind === "gem" && !f.done));
    let ox = 0;
    for (const f of this.fx) if (f.kind === "shake") { const p = (t - f.t0) / f.dur; if (p >= 0 && p < 1) ox = Math.sin(p * 26) * (1 - p) * this.cell * 0.12; }
    ctx.save(); ctx.translate(ox, 0);
    this.drawBoard(t);
    ctx.restore();
    this.drawTray(t);
    this.drawFx(t);
    if (this.drag) this.drawDragged(t);
  }

  drawBoard(t) {
    const ctx = this.ctx, g = this.game, s = this.cell;
    // the tray of the board
    ctx.save();
    ctx.shadowColor = "rgba(5,2,25,.55)"; ctx.shadowBlur = 24; ctx.shadowOffsetY = 8;
    rrect(ctx, this.bx, this.by, this.bs, this.bs, this.bs * 0.04);
    ctx.fillStyle = "#1a1442"; ctx.fill();
    ctx.restore();
    rrect(ctx, this.bx + 1.5, this.by + 1.5, this.bs - 3, this.bs - 3, this.bs * 0.04);
    ctx.strokeStyle = "rgba(170,150,255,.22)"; ctx.lineWidth = 2; ctx.stroke();

    // where a dragged piece would land, and the lines it would clear
    let ghost = null, lines = null;
    const d = this.drag;
    if (d && g.tray[d.t]) {
      const p = g.tray[d.t], [r, c] = this.dropCell(p, d.x, d.y);
      if (g.canPlace(d.t, r, c)) {
        ghost = new Set(SHAPES[p.s].cells.map(([y, x]) => (r + y) * N + c + x));
        lines = new Set();
        const L = g.linesIf(d.t, r, c);
        for (const rr of L.rows) for (let k = 0; k < N; k++) lines.add(rr * N + k);
        for (const cc of L.cols) for (let k = 0; k < N; k++) lines.add(k * N + cc);
        ghost.colour = p.c;
      }
    }
    const inset = s * 0.05;
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
      const i = r * N + c, [x, y] = this.cellXY(r, c);
      rrect(ctx, x + inset, y + inset, s - 2 * inset, s - 2 * inset, s * 0.14);
      ctx.fillStyle = (r + c) % 2 ? "#251d57" : "#221a51"; ctx.fill();
      const v = g.cells[i];
      if (v) {
        const t0 = this.popAt.get(i);
        let sc = 1;
        if (t0 != null) { const p = (t - t0) / CONFIG.anim.place; if (p < 1) sc = p < 0 ? 0.6 : 0.82 + 0.18 * ease(p) + Math.sin(p * Math.PI) * 0.1; else this.popAt.delete(i); }
        if (lines && lines.has(i)) { this.block(x, y, s, ghost.colour, g.gems[i], sc); this.glow(x, y, s, t); }
        else this.block(x, y, s, v, g.gems[i], sc);
      } else if (ghost && ghost.has(i)) {
        if (lines.has(i)) { this.block(x, y, s, ghost.colour, 0, 1, 0.9); this.glow(x, y, s, t); }
        else this.block(x, y, s, ghost.colour, 0, 1, 0.42);
      }
    }
    if (this.bombArmed) {
      ctx.fillStyle = `rgba(255,80,60,${0.1 + 0.06 * Math.sin(t * 6)})`;
      rrect(ctx, this.bx, this.by, this.bs, this.bs, this.bs * 0.04); ctx.fill();
    }
    for (const f of this.fx) if (f.kind === "grey") {
      ctx.fillStyle = `rgba(20,14,50,${0.55 * clamp01((t - f.t0) / f.dur)})`;
      rrect(ctx, this.bx, this.by, this.bs, this.bs, this.bs * 0.04); ctx.fill();
    }
  }
  glow(x, y, s, t) {
    const ctx = this.ctx;
    rrect(ctx, x + 1, y + 1, s - 2, s - 2, s * 0.16);
    ctx.fillStyle = `rgba(255,255,255,${0.18 + 0.1 * Math.sin(t * 9)})`; ctx.fill();
  }

  drawPiece(p, cx, cy, s, alpha = 1, scale = 1) {
    const sh = SHAPES[p.s];
    const x0 = cx - (sh.wd * s) / 2, y0 = cy - (sh.h * s) / 2;
    sh.cells.forEach(([y, x], k) => {
      let gem = 0;
      for (const [gk, type] of p.g) if (gk === k) gem = type;
      this.block(x0 + x * s, y0 + y * s, s, p.c, gem, scale, alpha);
    });
  }
  drawTray(t) {
    const g = this.game, s = this.tcell;
    const deal = this.fx.find((f) => f.kind === "deal");
    for (let k = 0; k < CONFIG.tray; k++) {
      const p = g.tray[k];
      if (!p || (this.drag && this.drag.t === k)) continue;
      if (this.fx.some((f) => f.kind === "back" && f.t === k && t < f.t0 + f.dur)) continue;
      let [cx, cy] = this.trayPoint(k);
      let alpha = g.status === "lost" ? 0.35 : g.fitsAnywhere(p) ? 1 : 0.35;
      if (deal && deal.slots.includes(k)) {
        const p2 = (t - deal.t0 - deal.slots.indexOf(k) * 0.06) / CONFIG.anim.deal;
        if (p2 < 1) { cx += (1 - ease(p2)) * this.W * 0.7; alpha *= clamp01(p2 * 3); }
      }
      this.drawPiece(p, cx, cy, s, alpha);
    }
  }
  drawDragged(t) {
    const g = this.game, d = this.drag, p = g.tray[d.t];
    if (!p) return;
    const sh = SHAPES[p.s];
    // grows from tray size to board size as it leaves the tray
    const k = clamp01((t - (d.t0 || 0)) / 0.12);
    const s = this.tcell + (this.cell * 0.96 - this.tcell) * ease(k);
    const cy = d.y - this.lift(p) * ease(k);
    this.ctx.save();
    this.ctx.shadowColor = "rgba(0,0,0,.35)"; this.ctx.shadowBlur = 16; this.ctx.shadowOffsetY = 10;
    this.drawPiece(p, d.x, cy, s);
    this.ctx.restore();
    void sh;
  }

  drawFx(t) {
    const ctx = this.ctx, s = this.cell;
    for (const f of this.fx) {
      const p = (t - f.t0) / f.dur;
      if (f.kind === "clear") {
        f.cells.forEach((cl, k) => {
          const r = Math.floor(cl.i / N), c = cl.i % N, [x, y] = this.cellXY(r, c);
          const q = (t - f.t0 - k * CONFIG.anim.stagger) / CONFIG.anim.clear;
          if (q < 0) { this.block(x, y, s, cl.c, cl.g); return; }
          if (q >= 1) return;
          const sc = 1 - ease(q) * 0.9;
          this.block(x, y, s, cl.c, q < 0.35 ? cl.g : 0, sc + (q < 0.15 ? q : 0), 1 - q * 0.6);
          ctx.fillStyle = `rgba(255,255,255,${0.75 * (1 - q * 2)})`;
          if (q < 0.5) { rrect(ctx, x + s * 0.06, y + s * 0.06, s * 0.88, s * 0.88, s * 0.16); ctx.fill(); }
          // sparks
          const col = PALETTE[cl.c] || "#fff";
          for (let j = 0; j < 5; j++) {
            const a = ((cl.i * 37 + j * 71) % 360) * Math.PI / 180, dist = s * (0.3 + 1.1 * ease(q)) * (0.7 + ((j * 13 + cl.i) % 5) * 0.12);
            const px = x + s / 2 + Math.cos(a) * dist, py = y + s / 2 + Math.sin(a) * dist + q * q * s * 0.8;
            ctx.globalAlpha = 1 - q; ctx.fillStyle = j % 2 ? "#fff" : col;
            ctx.fillRect(px - s * 0.06, py - s * 0.06, s * 0.12, s * 0.12);
          }
          ctx.globalAlpha = 1;
        });
      } else if (f.kind === "gem") {
        if (p < 0) { continue; }
        const to = this.gemTarget(f.type) || [this.W / 2, 40];
        if (p >= 1) { if (!f.done) { f.done = true; this.onGemArrive(f.type); } continue; }
        const e = ease(p), [x0, y0] = f.from;
        const mx = (x0 + to[0]) / 2 + (x0 < to[0] ? -1 : 1) * s, my = Math.min(y0, to[1]) - s * 1.5;
        const x = (1 - e) * (1 - e) * x0 + 2 * (1 - e) * e * mx + e * e * to[0];
        const y = (1 - e) * (1 - e) * y0 + 2 * (1 - e) * e * my + e * e * to[1];
        drawGem(ctx, x, y, s * (0.75 - 0.25 * e) * (1 + Math.sin(p * Math.PI) * 0.4), f.type);
      } else if (f.kind === "popup") {
        if (p < 0 || p >= 1) continue;
        ctx.save();
        ctx.globalAlpha = p < 0.7 ? 1 : 1 - (p - 0.7) / 0.3;
        ctx.font = `900 ${f.size * (p < 0.12 ? 0.6 + p * 3.3 : 1)}px ${this.font}`;
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        const y = f.y - ease(p) * s * 0.9, x = Math.min(this.bx + this.bs - f.size * 2, Math.max(this.bx + f.size * 2, f.x));
        ctx.lineWidth = f.size * 0.18; ctx.strokeStyle = "rgba(30,14,70,.85)"; ctx.lineJoin = "round";
        ctx.strokeText(f.text, x, y); ctx.fillStyle = f.colour; ctx.fillText(f.text, x, y);
        ctx.restore();
      } else if (f.kind === "praise") {
        if (p < 0 || p >= 1) continue;
        ctx.save();
        const size = this.bs * (f.lines >= 3 ? 0.13 : 0.11);
        const pop = p < 0.15 ? 0.5 + ease(p / 0.15) * 0.6 : p < 0.25 ? 1.1 - (p - 0.15) : 1;
        ctx.globalAlpha = p < 0.75 ? 1 : 1 - (p - 0.75) / 0.25;
        ctx.translate(this.bx + this.bs / 2, this.by + this.bs * 0.42 - p * s * 0.5);
        ctx.rotate(-0.06); ctx.scale(pop, pop);
        ctx.font = `900 ${size}px ${this.font}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.lineWidth = size * 0.2; ctx.strokeStyle = "#2a0f5c"; ctx.lineJoin = "round"; ctx.strokeText(f.text, 0, 0);
        const g = ctx.createLinearGradient(0, -size / 2, 0, size / 2);
        g.addColorStop(0, "#fff6b0"); g.addColorStop(1, "#ffb627");
        ctx.fillStyle = g; ctx.fillText(f.text, 0, 0);
        ctx.restore();
      } else if (f.kind === "back") {
        if (p >= 1) continue;
        const p2 = this.game.tray[f.t];
        if (!p2) continue;
        const [tx, ty] = this.trayPoint(f.t), e = ease(p);
        this.drawPiece(p2, f.x + (tx - f.x) * e, f.y + (ty - f.y) * e, this.cell * 0.96 + (this.tcell - this.cell * 0.96) * e);
      } else if (f.kind === "boom") {
        if (p < 0 || p >= 1) continue;
        const [x, y] = f.at;
        ctx.beginPath(); ctx.arc(x, y, s * (0.4 + 1.6 * ease(p)), 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(255,200,80,${1 - p})`; ctx.lineWidth = s * 0.25 * (1 - p); ctx.stroke();
        ctx.fillStyle = `rgba(255,240,200,${0.6 * (1 - p * 2)})`;
        if (p < 0.5) { ctx.beginPath(); ctx.arc(x, y, s * 1.4 * ease(p * 2), 0, Math.PI * 2); ctx.fill(); }
      }
    }
  }
}
