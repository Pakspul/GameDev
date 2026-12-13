// Draws both boards on one 2D canvas: Chips' columns of round chips, Honeycomb's stacks of hexagons.
//
// The game changes its state at once; the renderer keeps its own copy (`this.d`) and replays the game's
// events onto it one after another, with flights, pops and sparkles. So the game never waits for an
// animation, and what you see always catches up with what is true. Frames run only while something moves.
import { CONFIG } from "./config.js";
import { MERGE, WILD } from "./core.js";

const SQ3 = Math.sqrt(3);
const TILT = 0.74;              // Honeycomb: how flat the board is drawn (1 = straight from above)

// ---- Colours: one per number, and a ring pattern on top for numbers past the palette ---------------------
const PALETTE = [
  ["#ffd23f", "#d9a400"], // 1 sunflower
  ["#ff8c42", "#d0611c"], // 2 orange
  ["#ef476f", "#b8244a"], // 3 rose
  ["#c86bfa", "#9238c6"], // 4 violet
  ["#3a86ff", "#1d5ccc"], // 5 blue
  ["#06d6a0", "#03a07a"], // 6 mint
  ["#8ac926", "#5e9410"], // 7 green
  ["#ff5d8f", "#cc2f60"], // 8 pink
  ["#4cc9f0", "#1f97bd"], // 9 sky
  ["#f9844a", "#c75a22"], // 10 tangerine
  ["#7b61ff", "#5235d6"], // 11 indigo
  ["#2ec4b6", "#18928a"], // 12 teal
  ["#e63946", "#a8202b"], // 13 red
  ["#ffbe0b", "#c98f00"], // 14 gold
];
export function colourOf(v) {
  if (v === WILD) return { fill: "#fdf8ee", side: "#9a86c8", ink: "#6a3fb5", lap: 0 };
  const [fill, side] = PALETTE[(v - 1) % PALETTE.length] || ["#999", "#666"];
  const lap = Math.floor((v - 1) / PALETTE.length); // 0 for 1–14, 1 for 15–28...
  const light = v === 1 || v === 14 || v === 7 || v === 6 || v === 9;
  return { fill, side, ink: light ? "#2a1f12" : "#ffffff", lap };
}

const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const lerp = (a, b, t) => a + (b - a) * t;

export class Renderer {
  constructor(canvas) {
    this.cv = canvas;
    this.ctx = canvas.getContext("2d");
    this.top = 0; this.bottom = 0;   // page pixels taken by the HUD above and the tools below
    this.d = null;                    // what is drawn: { stacks, open, tray }
    this.queue = [];                  // events waiting or playing: { ev, start, dur, begun }
    this.flights = [];                // pieces in the air: { v, n, from: [x,y], to: () => [x,y], start, dur }
    this.fx = [];                     // sparkles and floating points
    this.pops = new Map();            // stack index → time its top piece popped in (merge)
    this.shake = null;                // { i, t } a refused tap
    this.shine = new Map();           // stack index → time it opened
    this.sel = -1; this.selTray = -1; this.drag = null; this.clearArmed = false; this.hint = null;
    this.holdPoint = [0, 0];          // where the hold button is, for pieces flying in and out
    this.game = null;
  }

  // ---- Size and coordinates --------------------------------------------------------------------------------
  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = window.innerWidth, h = window.innerHeight;
    this.cv.width = Math.round(w * dpr); this.cv.height = Math.round(h * dpr);
    this.dpr = dpr; this.w = w; this.h = h;
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (this.game) this.layout();
  }
  layout() {
    const g = this.game, w = this.w;
    const top = this.top + 8, bottom = this.h - this.bottom - 8;
    const H = Math.max(200, bottom - top);
    if (g.variant === "chips") {
      const C = CONFIG.chips, gap = Math.max(8, Math.min(16, w * 0.03));
      const bw = Math.min(w - 24, 460);
      let sw = (bw - 28 - gap * (C.cols - 1)) / C.cols;
      let sh = (H - 28 - gap * (C.rows - 1)) / C.rows;
      sh = Math.min(sh, sw * 2.3);
      sw = Math.min(sw, sh / 1.5);
      const gw = sw * C.cols + gap * (C.cols - 1), gh = sh * C.rows + gap * (C.rows - 1);
      const x0 = (w - gw) / 2, y0 = top + (H - gh) / 2;
      this.slots = [];
      for (let r = 0; r < C.rows; r++) for (let c = 0; c < C.cols; c++) this.slots.push({ x: x0 + c * (sw + gap), y: y0 + r * (sh + gap), w: sw, h: sh });
      const cr = sw * 0.4, ry = cr * 0.36;
      this.chip = { r: cr, ry, th: (sh - ry * 2 - 16) / (C.cap + 0.6) };
      this.frame = { x: x0 - 14, y: y0 - 14, w: gw + 28, h: gh + 28 };
    } else {
      const R = g.radius, across = 2 * R + 1;
      const trayH = Math.min(120, H * 0.2);
      const boardH = H - trayH - 10;
      // Rows take 1.5 sizes each, tilted; the stacks stick up above the top row.
      const size = Math.min((w - 20) / (across * SQ3), boardH / ((3 * R + 2) * TILT + 2.6));
      this.hex = { size, th: size * 0.17 };
      const cy = top + size * 2.2 + (boardH - size * ((3 * R + 2) * TILT + 2.2)) / 2 + size * (1.5 * R) * TILT;
      this.centres = g.cells.map(({ q, r }) => [w / 2 + size * SQ3 * (q + r / 2), cy + size * 1.5 * r * TILT]);
      const ty = top + H - trayH / 2;
      const tw = Math.min(w - 32, 360) / 3;
      this.traySlots = Array.from({ length: CONFIG.hive.tray }, (_, k) => ({ x: w / 2 + (k - 1) * tw, y: ty + trayH * 0.18, w: tw, h: trayH }));
    }
  }
  /** Page point → what is under it: { stack } or { tray } or {}. */
  hit(px, py) {
    const g = this.game;
    if (!g) return {};
    if (g.variant === "chips") {
      const i = this.slots.findIndex((s) => px >= s.x - 6 && px <= s.x + s.w + 6 && py >= s.y - 6 && py <= s.y + s.h + 6);
      return i >= 0 ? { stack: i } : {};
    }
    const { size } = this.hex;
    for (let k = 0; k < this.traySlots.length; k++) {
      const s = this.traySlots[k];
      if (Math.abs(px - s.x) < s.w / 2 && Math.abs(py - s.y) < s.h / 2) return { tray: k };
    }
    let best = -1, bd = Infinity;
    this.centres.forEach(([x, y], i) => {
      // A stack is tapped on its top as well as on its cell, so measure to the middle of the two.
      const h = this.stackHeight(i);
      const d = Math.hypot(px - x, (py - (y - h / 2)) / TILT);
      if (d < bd) { bd = d; best = i; }
    });
    return bd < size * 1.05 ? { stack: best } : {};
  }
  /** Where stack i's top is, in page pixels (for the tests' taps and the shell's toasts). */
  stackTop(i) {
    if (this.game.variant === "chips") { const s = this.slots[i]; return [s.x + s.w / 2, s.y + s.h - this.chip.ry - 8 - this.chip.th * Math.max(1, this.d.stacks[i].length)]; }
    const [x, y] = this.centres[i];
    return [x, y - this.stackHeight(i)];
  }
  trayPoint(k) { const s = this.traySlots[k]; return [s.x, s.y]; }
  stackHeight(i) { const n = this.d ? this.d.stacks[i].length : 0; return this.layerH(n) * n; }
  layerH(n) { return Math.min(this.hex.th, (this.hex.size * 2.4) / Math.max(1, n)); }

  // ---- State and events ------------------------------------------------------------------------------------
  setGame(g) { this.game = g; this.layout(); this.sync(); }
  sync() {
    this.d = this.copy();
    this.after = this.copy();
    this.queue.length = 0; this.flights.length = 0; this.pops.clear();
  }
  copy() {
    const g = this.game;
    return { stacks: g.stacks.map((s) => s.slice()), open: g.open.slice(), ice: g.ice.slice(), tray: g.tray ? g.tray.map((s) => (s ? s.slice() : null)) : null };
  }
  onEvents(events, t) {
    // A new move while the last one is still playing: jump to where the last one ends, so fast play never
    // lags behind. `after` is the game as it was once the previous events had all happened.
    if (this.queue.length || this.flights.length) {
      this.d = this.after;
      this.queue.length = 0; this.flights.length = 0;
    }
    this.after = this.copy();
    let at = t;
    const A = CONFIG.anim;
    for (const ev of events) {
      if (ev.type === "undo") { this.sync(); at = t; continue; }
      let dur = 0;
      // (+1 ms: the pieces must have landed before the next event begins)
      if (ev.type === "move" || ev.type === "park" || ev.type === "unpark") dur = A.move + A.stagger * (ev.n - 1) + 0.001;
      else if (ev.type === "wild") dur = 0.12;
      else if (ev.type === "thaw") dur = 0.3;
      else if (ev.type === "order") dur = 0.3;
      else if (ev.type === "stash") dur = 0.12;
      else if (ev.type === "merge") dur = A.merge;
      else if (ev.type === "deal") dur = ev.put ? A.deal + 0.06 * ev.put.length : A.deal;
      else if (ev.type === "place") dur = A.move + 0.001;
      else if (ev.type === "clear") dur = 0.3;
      else if (ev.type === "unlock") dur = 0.25;
      else continue;
      this.queue.push({ ev, start: at, dur, begun: false });
      at += dur;
    }
  }
  busy(t) { return this.queue.length > 0 || this.flights.length > 0 || this.fx.length > 0 || (this.shake && t - this.shake.t < 0.4) || [...this.pops.values(), ...this.shine.values()].some((p) => t - p < 0.6); }

  step(t) {
    // Land whatever has arrived first, in the order it was sent (a deal's chips must stack in their own
    // order), so the next event starts from the stacks as they now are.
    const land = () => {
      const landed = this.flights.filter((f) => t >= f.start + f.dur);
      if (!landed.length) return;
      this.flights = this.flights.filter((f) => t < f.start + f.dur);
      for (const f of landed) f.land();
    };
    land();
    while (this.queue.length && this.queue[0].start <= t) {
      const q = this.queue.shift();
      this.begin(q.ev, q.start, q.dur, t);
      land();
    }
    for (let k = this.fx.length - 1; k >= 0; k--) if (t - this.fx[k].t0 > this.fx[k].life) this.fx.splice(k, 1);
    // Safety net: once everything has played, the picture must match the game. If it doesn't, show the game.
    if (!this.queue.length && !this.flights.length && this.game && !this.matches()) { this.resyncs = (this.resyncs || 0) + 1; this.sync(); }
  }
  matches() {
    const g = this.game, d = this.d;
    if (g.stacks.length !== d.stacks.length) return false;
    for (let i = 0; i < g.stacks.length; i++) {
      if (g.open[i] !== d.open[i] || g.stacks[i].length !== d.stacks[i].length) return false;
      for (let k = 0; k < g.stacks[i].length; k++) if (g.stacks[i][k] !== d.stacks[i][k]) return false;
    }
    if (g.ice.length !== d.ice.length) return false;
    if (g.tray) for (let k = 0; k < g.tray.length; k++) if (!!g.tray[k] !== !!(d.tray && d.tray[k])) return false;
    return true;
  }
  begin(ev, start, dur, t) {
    const d = this.d, A = CONFIG.anim;
    if (ev.type === "move") {
      const src = d.stacks[ev.from], dst = d.stacks[ev.to];
      const from = [];
      for (let k = 0; k < ev.n; k++) from.push(this.piecePos(ev.from, Math.max(0, src.length - 1 - k)));
      src.length = Math.max(0, src.length - ev.n);
      const base = dst.length;
      for (let k = 0; k < ev.n; k++) {
        const kk = k;
        this.flights.push({
          v: ev.v, start: start + A.stagger * k, dur: A.move, from: from[k], to: () => this.piecePos(ev.to, base + kk), arc: 1,
          land: () => { dst.push(ev.v); },
        });
      }
    } else if (ev.type === "merge") {
      const s = d.stacks[ev.i];
      const p = this.piecePos(ev.i, Math.max(0, s.length - 1));
      s.length = Math.max(0, s.length - MERGE);
      s.push(ev.to);
      this.pops.set(ev.i, start);
      this.burst(p[0], p[1], colourOf(ev.v).fill, 16, start);
      this.fx.push({ kind: "pts", x: p[0], y: p[1] - 10, text: "+" + ev.pts, t0: start, life: 1.1, chain: ev.chain });
    } else if (ev.type === "park") {
      const src = d.stacks[ev.from];
      for (let k = 0; k < ev.n; k++) {
        const from = this.piecePos(ev.from, Math.max(0, src.length - 1 - k));
        this.flights.push({ v: ev.v, start: start + A.stagger * k, dur: A.move, from, to: () => this.holdPoint, arc: 1, land: () => {} });
      }
      src.length = Math.max(0, src.length - ev.n);
    } else if (ev.type === "unpark") {
      const dst = d.stacks[ev.to], base = dst.length;
      for (let k = 0; k < ev.n; k++) {
        this.flights.push({ v: ev.v, start: start + A.stagger * k, dur: A.move, from: this.holdPoint, to: () => this.piecePos(ev.to, base + k), arc: 1, land: () => { dst.push(ev.v); } });
      }
    } else if (ev.type === "wild") {
      for (let k = ev.from; k < ev.from + ev.n; k++) if (k < d.stacks[ev.i].length) d.stacks[ev.i][k] = ev.v;
      this.pops.set(ev.i, start);
    } else if (ev.type === "thaw") {
      d.ice = d.ice.filter((i) => i !== ev.i);
      const [x, y] = this.centreOf(ev.i);
      this.burst(x, y, "#cfeeff", 22, start, true);
      this.shine.set(ev.i, start);
    } else if (ev.type === "stash") {
      d.tray[ev.t] = ev.stack && ev.stack.slice();
    } else if (ev.type === "deal" && ev.put) {
      ev.put.forEach((p, j) => {
        const dst = d.stacks[p.i], base = dst.length;
        p.chips.forEach((v, k) => {
          this.flights.push({
            v, start: start + j * 0.06 + k * 0.025, dur: A.deal, from: [this.w / 2, this.h + 30], to: () => this.piecePos(p.i, base + k), arc: 0.4,
            land: () => { dst.push(v); },
          });
        });
      });
    } else if (ev.type === "deal") {
      d.tray = ev.tray.map((s) => s.slice());
      this.trayIn = start;
    } else if (ev.type === "place") {
      const drop = this.dropFrom && this.dropFrom.t === ev.t ? this.dropFrom : null;
      this.dropFrom = null;
      const from = drop ? [drop.x, drop.y] : ev.t < 0 ? this.holdPoint : this.trayPoint(ev.t);
      if (ev.t >= 0) d.tray[ev.t] = null;
      this.flights.push({
        stack: ev.stack, start, dur: A.move, from, to: () => this.centres[ev.i], arc: 0.3,
        land: () => { d.stacks[ev.i] = ev.stack.slice(); },
      });
    } else if (ev.type === "clear" || ev.type === "order") {
      const s = d.stacks[ev.i];
      const p = this.piecePos(ev.i, Math.max(0, s.length - 1));
      s.length = Math.max(0, s.length - ev.n);
      this.burst(p[0], p[1], colourOf(ev.v).fill, 22, start, true);
    } else if (ev.type === "unlock") {
      d.open[ev.i] = true;
      this.shine.set(ev.i, start);
    }
  }
  /** The middle of stack i, on screen. */
  centreOf(i) {
    if (this.game.variant === "chips") { const s = this.slots[i]; return [s.x + s.w / 2, s.y + s.h / 2]; }
    return this.centres[i];
  }
  burst(x, y, colour, n, t0, big = false) {
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2 + Math.random() * 0.4, sp = (big ? 140 : 90) + Math.random() * 90;
      this.fx.push({ kind: "spark", x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 60, colour, t0, life: 0.55 + Math.random() * 0.25, r: 2 + Math.random() * 2.5 });
    }
  }
  /** Where piece number k (0 = bottom) of stack i sits. */
  piecePos(i, k) {
    if (this.game.variant === "chips") {
      const s = this.slots[i], c = this.chip;
      return [s.x + s.w / 2, s.y + s.h - c.ry - 8 - c.th * (k + 1)];
    }
    const [x, y] = this.centres[i];
    const n = Math.max(k + 1, this.d.stacks[i].length);
    return [x, y - this.layerH(n) * (k + 1)];
  }

  // ---- Drawing ---------------------------------------------------------------------------------------------
  draw(t, ui = {}) {
    const ctx = this.ctx, g = this.game;
    this.step(t);
    ctx.clearRect(0, 0, this.w, this.h);
    if (!g || !this.d) return;
    this.ui = ui;
    if (g.variant === "chips") this.drawChips(t); else this.drawHive(t);
    this.drawFlights(t);
    this.drawFx(t);
  }

  // Chips ---------------------------------------------------------------------------------------------------
  drawChips(t) {
    const ctx = this.ctx, d = this.d, c = this.chip;
    const F = this.frame;
    // The tray the columns stand in.
    ctx.save();
    ctx.shadowColor = "rgba(0,0,0,.35)"; ctx.shadowBlur = 24; ctx.shadowOffsetY = 8;
    roundRect(ctx, F.x, F.y, F.w, F.h, 26); ctx.fillStyle = "#f7ecd6"; ctx.fill();
    ctx.restore();
    roundRect(ctx, F.x, F.y, F.w, F.h, 26); ctx.lineWidth = 3; ctx.strokeStyle = "#e2cfa8"; ctx.stroke();
    this.slots.forEach((s, i) => {
      let dx = 0;
      if (this.shake && this.shake.i === i) { const a = t - this.shake.t; if (a < 0.35) dx = Math.sin(a * 60) * 6 * (1 - a / 0.35); }
      const open = d.open[i];
      ctx.save();
      ctx.translate(dx, 0);
      if (!open) { this.drawLocked(s, i, t); ctx.restore(); return; }
      const sel = this.sel === i, armed = this.ui.clear;
      // The column: a soft groove with ten notches.
      roundRect(ctx, s.x, s.y, s.w, s.h, 16);
      const grad = ctx.createLinearGradient(s.x, s.y, s.x + s.w, s.y);
      grad.addColorStop(0, "#eadbbb"); grad.addColorStop(0.5, "#f3e6ca"); grad.addColorStop(1, "#e6d5b2");
      ctx.fillStyle = grad; ctx.fill();
      ctx.strokeStyle = sel ? "#ffb627" : armed ? "#ff6b6b" : "rgba(160,128,80,.35)"; ctx.lineWidth = sel || armed ? 3 : 1.5; ctx.stroke();
      const cx = s.x + s.w / 2, base = s.y + s.h - c.ry - 8;
      ctx.fillStyle = "rgba(150,115,60,.14)";
      ellipse(ctx, cx, base, c.r * 1.04, c.ry * 1.04); ctx.fill();
      const shine = this.shine.get(i);
      if (shine != null && t - shine < 0.6) { roundRect(ctx, s.x, s.y, s.w, s.h, 16); ctx.fillStyle = `rgba(255,214,90,${0.6 * (1 - (t - shine) / 0.6)})`; ctx.fill(); }
      // The chips, bottom up. The selected top run lifts.
      const st = d.stacks[i];
      let run = 0;
      if (sel) { const v = st[st.length - 1]; while (run < st.length && st[st.length - 1 - run] === v) run++; }
      const pop = this.pops.get(i);
      for (let k = 0; k < st.length; k++) {
        const lifted = sel && k >= st.length - run;
        let y = base - c.th * (k + 1) - (lifted ? c.th * 2.2 : 0);
        let scale = 1;
        if (k === st.length - 1 && pop != null && t - pop < 0.45) scale = 0.4 + 0.6 * easeBack((t - pop) / 0.45);
        this.drawChip(cx, y, st[k], k === st.length - 1 || (lifted && k === st.length - 1), scale);
      }
      if (st.length) {
        // How many of the top number, out of ten, as a little tag over a column that's getting there.
        const v = st[st.length - 1];
        let n = 0; while (n < st.length && st[st.length - 1 - n] === v) n++;
        if (n >= 5 || sel) {
          const y = base - c.th * (st.length + 1) - c.ry * 2.2 - (sel ? c.th * 2.2 : 0) - 6;
          tag(ctx, cx, Math.max(s.y + 9, y), `${n}/${MERGE}`, sel ? "#ffb627" : "rgba(60,40,20,.75)", sel ? "#3a2500" : "#fff");
        }
      }
      if (this.hint && (this.hint[0] === i || this.hint[1] === i)) {
        roundRect(ctx, s.x - 3, s.y - 3, s.w + 6, s.h + 6, 18); ctx.strokeStyle = "#0e9fd8"; ctx.lineWidth = pulse(t); ctx.stroke();
      }
      if (d.ice.includes(i)) {
        roundRect(ctx, s.x, s.y, s.w, s.h, 16);
        ctx.fillStyle = "rgba(150,212,255,.5)"; ctx.fill();
        ctx.strokeStyle = "#5fb8ea"; ctx.lineWidth = 2.5; ctx.stroke();
        snowflake(ctx, s.x + s.w / 2, s.y + Math.min(24, s.h * 0.22), Math.min(13, s.w * 0.2));
      }
      ctx.restore();
    });
  }
  drawLocked(s, i, t) {
    const ctx = this.ctx;
    roundRect(ctx, s.x, s.y, s.w, s.h, 16);
    ctx.fillStyle = "rgba(120,100,70,.18)"; ctx.fill();
    ctx.setLineDash([6, 6]); ctx.strokeStyle = "rgba(120,95,60,.4)"; ctx.lineWidth = 2; ctx.stroke(); ctx.setLineDash([]);
    const at = this.unlockAt(i);
    this.drawLock(s.x + s.w / 2, s.y + s.h / 2 - 12, Math.min(s.w, 60) * 0.32);
    if (at) {
      const r = Math.min(s.w * 0.22, 16);
      this.drawToken(s.x + s.w / 2, s.y + s.h / 2 + r + 8, r, at);
    }
  }
  unlockAt(i) { const u = this.game.unlockList().find(([, j]) => j === i); return u ? u[0] : 0; }
  drawLock(x, y, r) {
    const ctx = this.ctx;
    ctx.save();
    ctx.strokeStyle = "rgba(110,85,50,.55)"; ctx.fillStyle = "rgba(110,85,50,.55)"; ctx.lineWidth = r * 0.28;
    ctx.beginPath(); ctx.arc(x, y - r * 0.35, r * 0.55, Math.PI, 0); ctx.stroke();
    roundRect(ctx, x - r * 0.85, y - r * 0.35, r * 1.7, r * 1.25, r * 0.25); ctx.fill();
    ctx.restore();
  }
  /** A flat round token with a number: the targets, and what opens a locked column. */
  drawToken(x, y, r, v) {
    const ctx = this.ctx, col = colourOf(v);
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fillStyle = col.fill; ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = col.side; ctx.stroke();
    numberText(ctx, x, y + 0.5, v, r * 1.05, col.ink);
  }
  drawChip(x, y, v, face, scale = 1) {
    const ctx = this.ctx, c = this.chip, col = colourOf(v);
    const r = c.r * scale, ry = c.ry * scale, th = c.th;
    // Side band.
    ctx.beginPath();
    ctx.ellipse(x, y + th, r, ry, 0, 0, Math.PI);
    ctx.lineTo(x - r, y);
    ctx.ellipse(x, y, r, ry, 0, Math.PI, 0, true);
    ctx.closePath();
    ctx.fillStyle = col.side; ctx.fill();
    // Edge notches, like a real chip, and a dark seam under it so a pile reads as separate chips.
    ctx.save(); ctx.clip();
    ctx.fillStyle = "rgba(255,255,255,.35)";
    for (let k = -2; k <= 2; k++) ctx.fillRect(x + k * r * 0.4 - r * 0.06, y, r * 0.12, th + ry);
    ctx.beginPath(); ctx.ellipse(x, y + th, r, ry, 0, 0, Math.PI);
    ctx.strokeStyle = "rgba(0,0,0,.28)"; ctx.lineWidth = Math.max(1, th * 0.18); ctx.stroke();
    ctx.restore();
    // Top face.
    ellipse(ctx, x, y, r, ry); ctx.fillStyle = col.fill; ctx.fill();
    ctx.lineWidth = 1; ctx.strokeStyle = "rgba(0,0,0,.12)"; ctx.stroke();
    if (face) {
      ellipse(ctx, x, y, r * 0.66, ry * 0.66); ctx.strokeStyle = "rgba(255,255,255,.55)"; ctx.lineWidth = 1.5; ctx.stroke();
      if (col.lap) { ellipse(ctx, x, y, r * 0.82, ry * 0.82); ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke(); }
      ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / r * 1.5);
      numberText(ctx, 0, 0, v, r * 0.95, col.ink);
      ctx.restore();
    }
  }

  // Honeycomb -----------------------------------------------------------------------------------------------
  drawHive(t) {
    const ctx = this.ctx, d = this.d, { size } = this.hex, g = this.game;
    // Cells, back to front.
    const order = this.centres.map((_, i) => i).sort((a, b) => this.centres[a][1] - this.centres[b][1]);
    for (const i of order) {
      const [x, y] = this.centres[i];
      hexPath(ctx, x, y, size * 0.96, TILT);
      if (!d.open[i]) {
        ctx.fillStyle = "rgba(20,40,40,.35)"; ctx.fill();
        ctx.setLineDash([5, 5]); ctx.strokeStyle = "rgba(255,255,255,.22)"; ctx.lineWidth = 1.5; ctx.stroke(); ctx.setLineDash([]);
        const at = this.unlockAt(i);
        if (at) this.drawToken(x, y, size * 0.34, at);
        continue;
      }
      const sel = this.selTray !== -1 && !d.stacks[i].length;
      ctx.fillStyle = sel ? "rgba(255,214,120,.22)" : "rgba(255,248,230,.13)"; ctx.fill();
      ctx.strokeStyle = this.drag && this.drag.over === i ? "#ffb627" : "rgba(255,255,255,.18)"; ctx.lineWidth = this.drag && this.drag.over === i ? 3 : 1.2; ctx.stroke();
      const shine = this.shine.get(i);
      if (shine != null && t - shine < 0.6) { hexPath(ctx, x, y, size * 0.96, TILT); ctx.fillStyle = `rgba(255,214,90,${0.7 * (1 - (t - shine) / 0.6)})`; ctx.fill(); }
    }
    for (const i of order) {
      const st = d.stacks[i];
      if (!st.length) continue;
      let dx = 0;
      if (this.shake && this.shake.i === i) { const a = t - this.shake.t; if (a < 0.35) dx = Math.sin(a * 60) * 5 * (1 - a / 0.35); }
      const [x, y] = this.centres[i];
      this.drawHexStack(x + dx, y, st, t, this.pops.get(i), this.ui.clear);
      if (d.ice.includes(i)) {
        const h = this.stackHeight(i);
        hexPath(ctx, x, y - h, size * 0.96, TILT);
        ctx.fillStyle = "rgba(170,222,255,.55)"; ctx.fill();
        ctx.strokeStyle = "#d8f1ff"; ctx.lineWidth = 2.5; ctx.stroke();
        snowflake(ctx, x, y - h - size * 0.42, size * 0.26);
      }
    }
    if (this.hint && this.hint.i != null) {
      const [x, y] = this.centres[this.hint.i];
      hexPath(ctx, x, y, size * 1.02, TILT); ctx.strokeStyle = "#4cd6ff"; ctx.lineWidth = pulse(t); ctx.stroke();
      const s = this.traySlots[this.hint.t];
      if (s) { hexPath(ctx, s.x, s.y, size * 1.12, TILT); ctx.stroke(); }
    }
    // The tray: three stacks to place.
    if (d.tray) {
      const tin = this.trayIn != null ? ease((t - this.trayIn) / 0.35) : 1;
      this.traySlots.forEach((s, k) => {
        const st = d.tray[k];
        ctx.save();
        hexPath(ctx, s.x, s.y, size * 0.96, TILT);
        ctx.fillStyle = "rgba(0,0,0,.16)"; ctx.fill();
        ctx.restore();
        if (!st || (this.drag && this.selTray === k)) return;
        const lift = this.selTray === k ? size * 0.35 : 0;
        const yy = s.y - lift + (1 - tin) * 60;
        if (this.selTray === k) { hexPath(ctx, s.x, s.y, size * 1.08, TILT); ctx.strokeStyle = "#ffb627"; ctx.lineWidth = 3; ctx.stroke(); }
        this.drawHexStack(s.x, yy, st, t, null, false);
      });
      if (this.drag && this.selTray >= 0 && d.tray[this.selTray]) this.drawHexStack(this.drag.x, this.drag.y - size * 0.9, d.tray[this.selTray], t, null, false, 0.9);
    }
    void g;
  }
  drawHexStack(x, y, st, t, pop, armed, alpha = 1) {
    const ctx = this.ctx, { size } = this.hex, lh = this.layerH(st.length);
    ctx.save();
    ctx.globalAlpha = alpha;
    for (let k = 0; k < st.length; k++) {
      const col = colourOf(st[k]);
      const yy = y - lh * (k + 1);
      let s = size * 0.9;
      if (k === st.length - 1 && pop != null && t - pop < 0.45) s *= 0.5 + 0.5 * easeBack((t - pop) / 0.45);
      // The side of this layer, then its top.
      hexPath(ctx, x, yy + lh, s, TILT); ctx.fillStyle = col.side; ctx.fill();
      hexPath(ctx, x, yy, s, TILT); ctx.fillStyle = col.fill; ctx.fill();
      ctx.strokeStyle = "rgba(0,0,0,.15)"; ctx.lineWidth = 1; ctx.stroke();
      if (k === st.length - 1) {
        if (col.lap) { hexPath(ctx, x, yy, s * 0.78, TILT); ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke(); }
        if (armed) { hexPath(ctx, x, yy, s, TILT); ctx.strokeStyle = "#ff6b6b"; ctx.lineWidth = 2.5; ctx.stroke(); }
        ctx.save(); ctx.translate(x, yy); ctx.scale(1, TILT * 1.15);
        numberText(ctx, 0, 0, st[k], s * 0.62, col.ink);
        ctx.restore();
        // How many of the top number, when it's getting close to ten.
        let n = 0; while (n < st.length && st[st.length - 1 - n] === st[k]) n++;
        if (n >= 6) tag(ctx, x + s * 0.72, yy - s * 0.42, String(n), "rgba(40,25,10,.78)", "#fff", 10);
      }
    }
    ctx.restore();
  }

  // Shared --------------------------------------------------------------------------------------------------
  drawFlights(t) {
    for (const f of this.flights) {
      if (t < f.start) continue;
      const a = easeInOut((t - f.start) / f.dur);
      const to = f.to();
      const x = lerp(f.from[0], to[0], a), y = lerp(f.from[1], to[1], a) - Math.sin(a * Math.PI) * 60 * f.arc;
      if (f.stack) this.drawHexStack(x, y, f.stack, t, null, false);
      else if (this.game.variant === "chips") this.drawChip(x, y, f.v, true);
      else this.drawHexStack(x, y + this.hex.th, [f.v], t, null, false);
    }
  }
  drawFx(t) {
    const ctx = this.ctx;
    for (const p of this.fx) {
      const a = t - p.t0;
      if (a < 0) continue;
      const k = a / p.life;
      if (p.kind === "spark") {
        ctx.globalAlpha = 1 - k;
        ctx.fillStyle = p.colour;
        ctx.beginPath(); ctx.arc(p.x + p.vx * a, p.y + p.vy * a + 260 * a * a, p.r * (1 - k * 0.5), 0, Math.PI * 2); ctx.fill();
      } else if (p.kind === "pts") {
        ctx.globalAlpha = 1 - Math.max(0, k - 0.6) / 0.4;
        ctx.font = `800 ${p.chain > 1 ? 20 : 16}px Rubik, system-ui, sans-serif`;
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.lineWidth = 4; ctx.strokeStyle = "rgba(40,25,10,.8)";
        const y = p.y - 46 * ease(k);
        const text = p.chain > 1 ? `${p.text} ×${p.chain}` : p.text;
        ctx.strokeText(text, p.x, y);
        ctx.fillStyle = "#ffd23f"; ctx.fillText(text, p.x, y);
      }
      ctx.globalAlpha = 1;
    }
  }
}

/** The width of a hint's outline: it breathes, and never goes away. */
const pulse = (t) => 4 + 2 * Math.sin(t * 7);
function easeBack(x) { x = Math.min(1, Math.max(0, x)); const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}
function ellipse(ctx, x, y, rx, ry) { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); }
/** A pointy-topped hexagon, squashed vertically by `tilt`. */
function hexPath(ctx, x, y, s, tilt) {
  ctx.beginPath();
  for (let k = 0; k < 6; k++) {
    const a = Math.PI / 6 + (k * Math.PI) / 3;
    const px = x + s * Math.cos(a), py = y + s * Math.sin(a) * tilt;
    if (k) ctx.lineTo(px, py); else ctx.moveTo(px, py);
  }
  ctx.closePath();
}
function snowflake(ctx, x, y, r) {
  ctx.save();
  ctx.translate(x, y);
  ctx.strokeStyle = "#fff"; ctx.lineWidth = Math.max(1.5, r * 0.18); ctx.lineCap = "round";
  ctx.shadowColor = "rgba(20,80,120,.7)"; ctx.shadowBlur = 4;
  for (let k = 0; k < 6; k++) {
    ctx.rotate(Math.PI / 3);
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(0, -r);
    ctx.moveTo(0, -r * 0.55); ctx.lineTo(r * 0.28, -r * 0.82);
    ctx.moveTo(0, -r * 0.55); ctx.lineTo(-r * 0.28, -r * 0.82);
    ctx.stroke();
  }
  ctx.restore();
}
function numberText(ctx, x, y, v, size, ink) {
  const s = v === WILD ? "★" : String(v);
  const fs = Math.round(size * (s.length > 1 ? 0.82 : 1));
  ctx.font = `800 ${fs}px Rubik, system-ui, sans-serif`;
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  if (ink === "#ffffff") { ctx.lineWidth = Math.max(2, fs * 0.16); ctx.strokeStyle = "rgba(0,0,0,.28)"; ctx.strokeText(s, x, y + 1); }
  ctx.fillStyle = ink; ctx.fillText(s, x, y + 1);
}
function tag(ctx, x, y, text, bg, ink, fs = 11) {
  ctx.font = `700 ${fs}px Rubik, system-ui, sans-serif`;
  const w = ctx.measureText(text).width + 10;
  roundRect(ctx, x - w / 2, y - fs * 0.8, w, fs * 1.6, fs * 0.8); ctx.fillStyle = bg; ctx.fill();
  ctx.fillStyle = ink; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(text, x, y + 0.5);
}
