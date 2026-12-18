// Skyloop's screen, on one 2D canvas: the scenery of the airfield (painted once per size), the loop the planes
// fly, the apron with its 12 stands, the planes (src/sprites.js), and what moves: coins popping off each lap,
// merges, crates, contrails, balloons drifting across, chains and lucky merges. The game (game.js) tells it about events from the rules and asks it where things
// are (hit testing, points for the tests). It never changes the rules' state.
import { CONFIG } from "./config.js";
import { sprite, engines } from "./sprites.js";
import { PLANES, tint } from "./planes.js";
import { rng, hash32 } from "./rng.js";
import { short } from "./core.js";

const TAU = Math.PI * 2;
/** A balloon's colours by what's inside: envelope and stripes. */
const BALLOON = { coins: { a: "#e63946", b: "#ffd23f" }, turbo: { a: "#ff8a00", b: "#fff1c2" }, crate: { a: "#2a9d8f", b: "#f1faee" } };
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const back = (x) => { x = Math.min(1, Math.max(0, x)); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

/** Each airfield's scenery: ground, patches (fields, sand, rock), dots (trees, rocks, houses), the apron. */
export const THEMES = {
  meadow: { ground: "#7fb069", patches: ["#93c47d", "#6aa057", "#c9d97a", "#a8cf7c", "#d8c48a"], dots: ["#3f7d3a", "#4b8c41", "#356b31"], apron: "#c7cbd1", line: "#ffffff", sky: "#bfe3f2" },
  coast: { ground: "#e8d6a8", patches: ["#dcc690", "#f1e2b8", "#b9d58a", "#cfe0a0"], dots: ["#5f9a4d", "#7aa35c", "#c2a66b"], water: "#3fa7d6", apron: "#c9ccd0", line: "#ffffff", sky: "#c6ecf7" },
  canyon: { ground: "#c8794a", patches: ["#b5653c", "#d98f5c", "#a8552f", "#e3a46e", "#9c4a2a"], dots: ["#7a3a1f", "#8f4a26", "#5e8a4a"], apron: "#c9bfb5", line: "#fff4e6", sky: "#f7d9b5" },
  tundra: { ground: "#eef3f7", patches: ["#dfe9f1", "#f8fbfd", "#cbdbe8", "#b9cfe0"], dots: ["#4c6b5c", "#5b7d6c", "#8fa7b8"], apron: "#b8c2cc", line: "#ffd54a", sky: "#e3f2fb" },
  islands: { ground: "#2f9fd0", patches: ["#e9d7a2", "#7cc06a", "#5aa957", "#f1e3b3"], dots: ["#2f7d3a", "#3e8f45", "#e9d7a2"], island: true, apron: "#cfd3d8", line: "#ffffff", sky: "#bfeaf7" },
  city: { ground: "#9aa3ab", patches: ["#7e8892", "#b3bbc3", "#6d7781", "#c4cad0", "#8a9a7a"], dots: ["#5a6a4a", "#4c5d40", "#d9dde1"], city: true, apron: "#d5d8dc", line: "#ffd54a", sky: "#d6e4ef" },
  orbit: { ground: "#0d1330", patches: ["#141c44", "#1b2456", "#0a0f26"], dots: ["#ffffff", "#ffe9a8", "#a8d8ff"], space: true, apron: "#3a4260", line: "#7fe7ff", sky: "#0d1330" },
};

export class Renderer {
  constructor(cv) {
    this.cv = cv;
    this.ctx = cv.getContext("2d");
    this.top = 0; this.bottom = 0;
    this.sky = null;
    this.fx = [];          // short animations: pops, bursts, drops
    this.padFx = new Map(); // pad → { kind, t0 } for planes arriving on a stand
    this.flyFx = new Map(); // pad → { kind, t0 } for takeoff
    this.drag = null;      // { pad, x, y, over }
    this.hover = -1;
    this.theme = "meadow";
    this.bg = null;
    this.words = {};       // texts drawn on the canvas (game.js fills them in the player's language)
    this.resize();
  }
  setSky(sky) { this.sky = sky; const th = CONFIG.airfields[sky.field].id; if (th !== this.theme) { this.theme = th; this.bg = null; } }

  // ---- Layout -------------------------------------------------------------------------------------------------
  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = window.innerWidth, H = window.innerHeight;
    this.dpr = dpr; this.W = W; this.H = H;
    this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr);
    const { cols, rows } = CONFIG;
    const ax = 0, ay = this.top, aw = W, ah = Math.max(200, H - this.top - this.bottom);
    // A stand's size: three across plus room for the loop on both sides; four down likewise.
    const P = Math.min(132, aw / (cols + 2.2), ah / (rows + 2.4));
    const F = P * 0.66; // a flying plane
    this.P = P; this.F = F;
    const inset = F * 0.62;
    this.loop = { x: ax + inset, y: ay + inset, w: aw - inset * 2, h: ah - inset * 2 };
    this.loop.r = Math.min(this.loop.w, this.loop.h) * 0.42;
    const bw = cols * P, bh = rows * P;
    this.board = { x: Math.round((W - bw) / 2), y: Math.round(ay + (ah - bh) / 2), w: bw, h: bh };
    this.buildPath();
    this.bg = null;
  }
  /** The loop as points spaced evenly along it, clockwise from the middle of the left side (the race gate, where laps pay). */
  buildPath() {
    const { x, y, w, h, r } = this.loop, raw = [];
    const seg = (x0, y0, x1, y1) => { for (let i = 0; i < 40; i++) raw.push([x0 + ((x1 - x0) * i) / 40, y0 + ((y1 - y0) * i) / 40]); };
    const arc = (cx, cy, a0) => { for (let i = 0; i < 40; i++) { const a = a0 + (i / 40) * (Math.PI / 2); raw.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
    seg(x, y + h / 2, x, y + r);
    arc(x + r, y + r, Math.PI);
    seg(x + r, y, x + w - r, y);
    arc(x + w - r, y + r, -Math.PI / 2);
    seg(x + w, y + r, x + w, y + h - r);
    arc(x + w - r, y + h - r, 0);
    seg(x + w - r, y + h, x + r, y + h);
    arc(x + r, y + h - r, Math.PI / 2);
    seg(x, y + h - r, x, y + h / 2);
    const len = [0];
    for (let i = 1; i < raw.length; i++) len.push(len[i - 1] + Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1]));
    this.path = { raw, len, total: len[len.length - 1] + Math.hypot(raw[0][0] - raw.at(-1)[0], raw[0][1] - raw.at(-1)[1]) };
  }
  /** Where on the screen a plane at `phase` (0..1) of the loop is, and which way it points. */
  at(phase) {
    const { raw, len, total } = this.path;
    const d = (((phase % 1) + 1) % 1) * total;
    let lo = 0, hi = len.length - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (len[m] <= d) lo = m; else hi = m - 1; }
    const a = raw[lo], b = raw[(lo + 1) % raw.length], segLen = (lo + 1 < len.length ? len[lo + 1] : total) - len[lo];
    const f = segLen > 0 ? (d - len[lo]) / segLen : 0;
    return { x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f, ang: Math.atan2(b[1] - a[1], b[0] - a[0]) };
  }
  padRect(i) {
    const c = i % CONFIG.cols, r = Math.floor(i / CONFIG.cols), P = this.P;
    return { x: this.board.x + c * P, y: this.board.y + r * P, cx: this.board.x + c * P + P / 2, cy: this.board.y + r * P + P / 2, s: P };
  }
  /** Which stand is under a point (−1: none). */
  hit(x, y) {
    const b = this.board;
    if (x < b.x || y < b.y || x >= b.x + b.w || y >= b.y + b.h) return -1;
    return Math.floor((y - b.y) / this.P) * CONFIG.cols + Math.floor((x - b.x) / this.P);
  }
  padPoint(i) { const r = this.padRect(i); return [r.cx, r.cy]; }

  // ---- Events from the rules ----------------------------------------------------------------------------------
  onEvents(events, t) {
    for (const e of events) {
      if (e.type === "lap") {
        const ph = this.sky.fly.get(e.pad);
        const p = ph != null ? this.at(ph) : this.at(0);
        this.fx.push({ kind: "coin", x: p.x, y: p.y - this.F * 0.3, t0: t, text: "+" + short(e.coins) });
      } else if (e.type === "merge") {
        this.padFx.set(e.pad, { kind: "merge", t0: t });
        const r = this.padRect(e.pad);
        this.fx.push({ kind: "burst", x: r.cx, y: r.cy, t0: t, c: tint(e.tier), n: 14, seed: t * 1000 });
        if (e.lucky) {
          this.fx.push({ kind: "burst", x: r.cx, y: r.cy, t0: t + 0.08, c: "#ffd23f", n: 22, seed: t * 31 });
          this.fx.push({ kind: "coin", x: r.cx, y: r.cy - r.s * 0.2, t0: t, text: this.words.lucky || "Lucky!", color: "#9dff8a", size: 0.2 });
        }
      } else if (e.type === "chain") {
        const r = this.padRect(e.pad);
        this.fx.push({ kind: "coin", x: r.cx, y: r.cy - r.s * 0.32, t0: t, text: "×" + e.n + "  +" + short(e.coins), color: "#ff9f43", size: 0.15 + Math.min(4, e.n - 2) * 0.012 });
      } else if (e.type === "pop") {
        const p = this.balloonAt(e.at, t);
        this.fx.push({ kind: "burst", x: p.x, y: p.y, t0: t, c: BALLOON[e.kind].a, n: 20, seed: t * 555 });
        if (e.coins) this.fx.push({ kind: "coin", x: p.x, y: p.y, t0: t, text: "+" + short(e.coins), size: 0.22 });
        if (e.pad >= 0) this.padFx.set(e.pad, { kind: "crate", t0: t });
      } else if (e.type === "order") {
        if (e.pad >= 0) this.padFx.set(e.pad, { kind: "crate", t0: t });
      } else if (e.type === "buy") this.padFx.set(e.pad, { kind: "drop", t0: t });
      else if (e.type === "crate") this.padFx.set(e.pad, { kind: "crate", t0: t });
      else if (e.type === "open") {
        this.padFx.set(e.pad, { kind: "merge", t0: t });
        const r = this.padRect(e.pad);
        this.fx.push({ kind: "burst", x: r.cx, y: r.cy, t0: t, c: "#ffd166", n: 18, seed: t * 999 });
      } else if (e.type === "sell") {
        const r = this.padRect(e.pad);
        this.fx.push({ kind: "coin", x: r.cx, y: r.cy, t0: t, text: "+" + short(e.coins) });
        this.fx.push({ kind: "burst", x: r.cx, y: r.cy, t0: t, c: "#9aa3ad", n: 10, seed: t * 77 });
      } else if (e.type === "takeoff") this.flyFx.set(e.pad, { kind: "up", t0: t });
      else if (e.type === "swap" || e.type === "move") { /* the drag already showed it */ }
    }
  }
  busy() { return true; } // planes always fly: the frame loop runs while the page is visible

  // ---- Scenery (painted once per size and airfield) -------------------------------------------------------------
  paintBg() {
    const W = this.W, H = this.H, dpr = this.dpr, th = THEMES[this.theme];
    const c = document.createElement("canvas");
    c.width = this.cv.width; c.height = this.cv.height;
    const g = c.getContext("2d");
    g.scale(dpr, dpr);
    const R = rng(hash32("skyloop", this.theme, Math.round(W), Math.round(H)));
    g.fillStyle = th.ground; g.fillRect(0, 0, W, H);
    if (th.space) {
      for (let i = 0; i < 220; i++) { g.globalAlpha = 0.3 + R.float() * 0.7; g.fillStyle = R.pick(th.dots); const s = R.float() < 0.9 ? 1.2 : 2.2; g.fillRect(R.float() * W, R.float() * H, s, s); }
      g.globalAlpha = 1;
      const pg = g.createRadialGradient(W * 0.85, H * 0.95, 10, W * 0.85, H * 0.95, W * 0.7);
      pg.addColorStop(0, "#3b6fd1"); pg.addColorStop(0.55, "#1d3f8f"); pg.addColorStop(1, "rgba(13,19,48,0)");
      g.fillStyle = pg; g.beginPath(); g.arc(W * 0.85, H * 1.05, W * 0.62, 0, TAU); g.fill();
    } else if (th.island) {
      for (let i = 0; i < 30; i++) { g.strokeStyle = "rgba(255,255,255,.18)"; g.lineWidth = 1.4; const x = R.float() * W, y = R.float() * H; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 9, y - 4, x + 18, y); g.stroke(); }
      for (let i = 0; i < 9; i++) {
        const x = R.float() * W, y = R.float() * H, r = 20 + R.float() * 50;
        g.fillStyle = "#62bfe3"; blob(g, R, x, y, r * 1.35); g.fillStyle = "#e9d7a2"; blob(g, R, x, y, r * 1.08); g.fillStyle = R.pick(["#7cc06a", "#5aa957"]); blob(g, R, x, y, r * 0.85);
      }
    } else {
      for (let i = 0; i < 46; i++) {
        g.save(); g.translate(R.float() * W, R.float() * H); g.rotate((R.float() - 0.5) * 0.5);
        g.fillStyle = R.pick(th.patches);
        const w = 40 + R.float() * 110, h = 30 + R.float() * 90;
        if (th.city) { g.fillRect(-w / 2, -h / 2, w * 0.45, h * 0.45); g.fillRect(0, -h / 2, w * 0.45, h * 0.45); g.fillRect(-w / 2, 0, w * 0.45, h * 0.45); }
        else { g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 8); g.fill();
          if (R.float() < 0.5) { g.strokeStyle = "rgba(0,0,0,.06)"; g.lineWidth = 1; for (let k = -w / 2 + 5; k < w / 2; k += 6) { g.beginPath(); g.moveTo(k, -h / 2 + 3); g.lineTo(k, h / 2 - 3); g.stroke(); } } }
        g.restore();
      }
      if (th.water) {
        const wg = g.createLinearGradient(0, 0, W * 0.32, 0);
        wg.addColorStop(0, "#2a8fc4"); wg.addColorStop(1, th.water);
        g.fillStyle = wg; g.beginPath(); g.moveTo(0, 0); g.lineTo(W * 0.18, 0);
        for (let y = 0; y <= H; y += 30) g.lineTo(W * 0.16 + Math.sin(y * 0.03) * 14, y);
        g.lineTo(0, H); g.fill();
        g.strokeStyle = "rgba(255,255,255,.35)"; g.lineWidth = 2;
        g.beginPath(); for (let y = 0; y <= H; y += 30) g.lineTo(W * 0.16 + Math.sin(y * 0.03) * 14 + 3, y); g.stroke();
      }
      // A road or a river across.
      g.strokeStyle = th.city ? "#5b636b" : th.space ? "transparent" : "rgba(120,100,70,.35)"; g.lineWidth = th.city ? 10 : 5;
      g.beginPath(); g.moveTo(-10, H * (0.2 + R.float() * 0.6)); g.bezierCurveTo(W * 0.3, R.float() * H, W * 0.7, R.float() * H, W + 10, H * (0.2 + R.float() * 0.6)); g.stroke();
      for (let i = 0; i < 140; i++) {
        const x = R.float() * W, y = R.float() * H, r = (th.city ? 3 : 2.5) + R.float() * 4;
        g.fillStyle = "rgba(0,0,0,.16)"; g.beginPath(); g.arc(x + r * 0.5, y + r * 0.6, r, 0, TAU); g.fill();
        g.fillStyle = R.pick(th.dots);
        if (th.city && R.float() < 0.6) { g.fillRect(x - r, y - r, r * 2, r * 2); }
        else { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }
      }
    }
    // The flight path: a dashed line, the race gate in the middle of the left side.
    g.save();
    g.strokeStyle = th.space ? "rgba(127,231,255,.35)" : "rgba(255,255,255,.55)"; g.lineWidth = 2.5; g.setLineDash([10, 9]);
    const L = this.loop;
    g.beginPath(); g.roundRect(L.x, L.y, L.w, L.h, L.r); g.stroke();
    g.restore();
    const gx = L.x, gy = L.y + L.h / 2;
    for (const s of [-1, 1]) {
      const px = gx + s * this.F * 0.5;
      g.fillStyle = "rgba(0,0,0,.25)"; g.beginPath(); g.arc(px + 3, gy + 4, 6, 0, TAU); g.fill();
      g.fillStyle = "#ff6b35"; g.beginPath(); g.arc(px, gy, 6, 0, TAU); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(px, gy, 2.6, 0, TAU); g.fill();
    }
    // The apron: concrete with expansion joints, a painted circle and a number for every stand.
    const b = this.board, pad = this.P * 0.12;
    g.fillStyle = "rgba(0,0,0,.22)"; g.beginPath(); g.roundRect(b.x - pad + 4, b.y - pad + 6, b.w + pad * 2, b.h + pad * 2, 18); g.fill();
    const ag = g.createLinearGradient(b.x, b.y, b.x + b.w, b.y + b.h);
    ag.addColorStop(0, shadeHex(th.apron, 0.12)); ag.addColorStop(1, shadeHex(th.apron, -0.08));
    g.fillStyle = ag; g.beginPath(); g.roundRect(b.x - pad, b.y - pad, b.w + pad * 2, b.h + pad * 2, 18); g.fill();
    g.strokeStyle = "rgba(0,0,0,.08)"; g.lineWidth = 1;
    for (let k = 1; k < CONFIG.cols; k++) { g.beginPath(); g.moveTo(b.x + k * this.P, b.y - pad); g.lineTo(b.x + k * this.P, b.y + b.h + pad); g.stroke(); }
    for (let k = 1; k < CONFIG.rows; k++) { g.beginPath(); g.moveTo(b.x - pad, b.y + k * this.P); g.lineTo(b.x + b.w + pad, b.y + k * this.P); g.stroke(); }
    g.font = `700 ${Math.round(this.P * 0.11)}px ${getComputedStyle(document.body).fontFamily}`;
    g.textAlign = "center"; g.textBaseline = "middle";
    for (let i = 0; i < CONFIG.cols * CONFIG.rows; i++) {
      const r = this.padRect(i);
      g.strokeStyle = th.line; g.globalAlpha = 0.8; g.lineWidth = 2.2;
      g.beginPath(); g.arc(r.cx, r.cy, r.s * 0.38, 0, TAU); g.stroke();
      g.globalAlpha = 0.5; g.lineWidth = 1.4; g.setLineDash([4, 5]);
      g.beginPath(); g.moveTo(r.cx, r.cy - r.s * 0.46); g.lineTo(r.cx, r.cy - r.s * 0.38); g.stroke();
      g.setLineDash([]); g.globalAlpha = 0.55; g.fillStyle = th.line;
      g.fillText(String(i + 1), r.x + r.s * 0.14, r.y + r.s * 0.13);
      g.globalAlpha = 1;
    }
    this.bg = c;
  }

  // ---- Every frame --------------------------------------------------------------------------------------------
  draw(t) {
    const ctx = this.ctx, sky = this.sky, dpr = this.dpr;
    if (!sky) return;
    if (!this.bg) this.paintBg();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(this.bg, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const pxs = (s) => s * dpr;

    // Stands: crates, parked planes, ghosts of the planes in the air.
    for (let i = 0; i < sky.pads.length; i++) {
      const v = sky.pads[i], r = this.padRect(i);
      if (!v) continue;
      const fx = this.padFx.get(i);
      let sc = 1, alpha = 1, dy = 0;
      if (fx) {
        const k = t - fx.t0;
        if (fx.kind === "merge") sc = 1 + 0.35 * Math.sin(Math.min(1, k / 0.35) * Math.PI) * (1 - k / 0.6);
        else if (fx.kind === "drop") { const q = ease(k / 0.35); sc = 1.5 - 0.5 * q; alpha = q; }
        else if (fx.kind === "crate") { const q = back(k / 0.5); dy = -(1 - q) * r.s * 1.2; alpha = Math.min(1, k * 4); }
        if (k > 0.7) this.padFx.delete(i);
      }
      if (this.drag && this.drag.pad === i) { alpha *= 0.3; }
      if (v < 0) { this.drawCrate(ctx, r, t, dy, alpha); continue; }
      const flying = sky.fly.has(i) && !(this.drag && this.drag.pad === i);
      const S = r.s * 0.9 * sc;
      ctx.globalAlpha = alpha;
      if (flying) {
        // In the air: only a faint outline stays on the stand.
        const G = S * 0.62;
        ctx.globalAlpha = alpha * 0.16;
        ctx.drawImage(sprite(v, pxs(G), "locked"), r.cx - G / 2, r.cy - G / 2, G, G);
        ctx.globalAlpha = alpha;
        this.drawAirborne(ctx, r, t);
      } else {
        ctx.globalAlpha = alpha * 0.28;
        ctx.drawImage(sprite(v, pxs(S), "shadow"), r.cx - S / 2 + r.s * 0.04, r.cy - S / 2 + r.s * 0.06, S, S);
        ctx.globalAlpha = alpha;
        ctx.drawImage(sprite(v, pxs(S), "parked"), r.cx - S / 2, r.cy - S / 2 + dy, S, S);
      }
      this.drawBadge(ctx, r, v, alpha);
      ctx.globalAlpha = 1;
    }
    // Where a dragged plane can go.
    if (this.drag) {
      for (let i = 0; i < sky.pads.length; i++) {
        if (i === this.drag.pad) continue;
        const k = sky.dropKind(this.drag.pad, i);
        if (k !== "merge" && !(k && i === this.drag.over)) continue;
        const r = this.padRect(i);
        ctx.strokeStyle = k === "merge" ? "#7CFF6B" : "rgba(255,255,255,.9)";
        ctx.lineWidth = i === this.drag.over ? 4 : 2.5;
        ctx.globalAlpha = k === "merge" ? 0.6 + 0.4 * Math.sin(t * 8) : 0.8;
        ctx.beginPath(); ctx.arc(r.cx, r.cy, r.s * 0.42, 0, TAU); ctx.stroke();
        ctx.globalAlpha = 1;
      }
    }

    // Planes in the air: contrail, shadow on the ground, the plane, its engines.
    const turbo = sky.turboLeft > 0;
    for (const [pad, ph] of sky.fly) {
      const tier = sky.pads[pad];
      if (!(tier > 0)) continue;
      const fx = this.flyFx.get(pad);
      let sc = 1, alpha = 1;
      if (fx) { const k = (t - fx.t0) / CONFIG.anim.takeoff; sc = 0.5 + 0.5 * ease(k); alpha = Math.min(1, k * 1.5); if (k >= 1) this.flyFx.delete(pad); }
      const F = this.F * sc, p = this.at(ph);
      // Contrail: the loop behind the plane.
      const tl = turbo ? 0.09 : 0.045;
      ctx.lineCap = "round";
      for (let k = 0; k < 10; k++) {
        const a = this.at(ph - (tl * k) / 10), b2 = this.at(ph - (tl * (k + 1)) / 10);
        ctx.strokeStyle = turbo ? `rgba(255,214,102,${0.5 * (1 - k / 10) * alpha})` : `rgba(255,255,255,${0.45 * (1 - k / 10) * alpha})`;
        ctx.lineWidth = F * 0.12 * (1 - k / 12);
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b2.x, b2.y); ctx.stroke();
      }
      ctx.save();
      ctx.translate(p.x + F * 0.32, p.y + F * 0.42);
      ctx.rotate(p.ang + Math.PI / 2);
      ctx.globalAlpha = 0.2 * alpha;
      ctx.drawImage(sprite(tier, pxs(F * 0.9), "shadow"), -F * 0.45, -F * 0.45, F * 0.9, F * 0.9);
      ctx.restore();
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.ang + Math.PI / 2);
      ctx.globalAlpha = alpha;
      ctx.drawImage(sprite(tier, pxs(F), "fly"), -F / 2, -F / 2, F, F);
      this.drawEngines(ctx, tier, F, t, turbo);
      ctx.restore();
    }
    ctx.globalAlpha = 1;

    // A balloon drifting across, above the planes.
    if (sky.balloon) this.drawBalloon(ctx, sky.balloon, t);

    // The plane being dragged, lifted under the finger.
    if (this.drag && sky.pads[this.drag.pad] > 0) {
      const S = this.P * 1.05, v = sky.pads[this.drag.pad];
      ctx.globalAlpha = 0.3;
      ctx.drawImage(sprite(v, pxs(S), "shadow"), this.drag.x - S / 2 + 10, this.drag.y - S / 2 + 16, S, S);
      ctx.globalAlpha = 1;
      ctx.drawImage(sprite(v, pxs(S), "parked"), this.drag.x - S / 2, this.drag.y - S / 2, S, S);
    }

    // Pops and bursts.
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    this.fx = this.fx.filter((f) => t - f.t0 < CONFIG.anim.pop);
    for (const f of this.fx) {
      const k = (t - f.t0) / CONFIG.anim.pop;
      if (f.kind === "coin") {
        if (k < 0) continue;
        ctx.globalAlpha = 1 - k * k;
        ctx.font = `800 ${Math.round(this.P * (f.size || 0.17))}px ${getComputedStyle(document.body).fontFamily}`;
        const y = f.y - ease(k) * this.P * 0.45;
        ctx.lineWidth = 4; ctx.strokeStyle = "rgba(60,35,0,.75)"; ctx.strokeText(f.text, f.x, y);
        ctx.fillStyle = f.color || "#ffd23f"; ctx.fillText(f.text, f.x, y);
      } else if (f.kind === "burst") {
        if (k < 0) continue;
        const R = rng(f.seed >>> 0);
        for (let n = 0; n < f.n; n++) {
          const a = (n / f.n) * TAU + R.float() * 0.4, d = ease(k) * this.P * (0.4 + R.float() * 0.35);
          ctx.globalAlpha = 1 - k;
          ctx.fillStyle = n % 3 ? f.c : "#ffffff";
          ctx.beginPath(); ctx.arc(f.x + Math.cos(a) * d, f.y + Math.sin(a) * d, (1 - k) * this.P * 0.05 + 1, 0, TAU); ctx.fill();
        }
        ctx.globalAlpha = (1 - k) * 0.7; ctx.strokeStyle = "#fff"; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(f.x, f.y, ease(k) * this.P * 0.55, 0, TAU); ctx.stroke();
      }
      ctx.globalAlpha = 1;
    }
  }
  /** Where a balloon is on the screen: it drifts from one side to the other over its life, bobbing. */
  balloonAt(b, t) {
    const k = b.t / CONFIG.balloon.life, W = this.W;
    const x = b.dir > 0 ? -0.1 * W + k * 1.2 * W : 1.1 * W - k * 1.2 * W;
    const top = this.top + this.F * 0.9, h = Math.max(60, this.H - this.bottom - this.F * 0.9 - top);
    return { x, y: top + h * b.y + Math.sin(t * 1.6 + b.y * 9) * this.P * 0.06, r: this.P * 0.3 };
  }
  /** Is the point on the balloon (generously: it moves)? */
  hitBalloon(x, y, t) {
    const b = this.sky && this.sky.balloon;
    if (!b) return false;
    const p = this.balloonAt(b, t);
    return Math.hypot(x - p.x, y - (p.y + p.r * 0.35)) < p.r * 1.6 + 8;
  }
  /** A hot-air balloon: striped envelope with what's inside painted on it, ropes, a basket, its shadow below. */
  drawBalloon(ctx, b, t) {
    const p = this.balloonAt(b, t), r = p.r, col = BALLOON[b.kind] || BALLOON.coins;
    const left = CONFIG.balloon.life - b.t;
    let alpha = Math.min(1, b.t * 3);
    if (left < 2.5) alpha *= 0.55 + 0.45 * Math.cos(t * 14); // about to drift off: it blinks
    ctx.save();
    ctx.globalAlpha = 0.18 * alpha;
    ctx.fillStyle = "#000";
    ctx.beginPath(); ctx.ellipse(p.x + r * 1.1, p.y + r * 2.6, r * 0.8, r * 0.28, 0, 0, TAU); ctx.fill();
    ctx.globalAlpha = alpha;
    ctx.translate(p.x, p.y);
    ctx.rotate(Math.sin(t * 1.3 + b.y * 7) * 0.06);
    // ropes and basket
    ctx.strokeStyle = "rgba(60,40,20,.8)"; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.moveTo(-r * 0.55, r * 0.75); ctx.lineTo(-r * 0.22, r * 1.25); ctx.moveTo(r * 0.55, r * 0.75); ctx.lineTo(r * 0.22, r * 1.25); ctx.stroke();
    ctx.fillStyle = "#9a6a3a"; ctx.beginPath(); ctx.roundRect(-r * 0.26, r * 1.22, r * 0.52, r * 0.36, 3); ctx.fill();
    ctx.strokeStyle = "#5e3d1d"; ctx.lineWidth = 1.5; ctx.stroke();
    // envelope: a teardrop with stripes
    const env = () => { ctx.beginPath(); ctx.moveTo(0, r * 0.95); ctx.bezierCurveTo(-r * 0.5, r * 0.6, -r * 1.05, r * 0.15, -r * 1.0, -r * 0.35);
      ctx.bezierCurveTo(-r * 0.95, -r * 1.15, r * 0.95, -r * 1.15, r * 1.0, -r * 0.35); ctx.bezierCurveTo(r * 1.05, r * 0.15, r * 0.5, r * 0.6, 0, r * 0.95); ctx.closePath(); };
    env(); ctx.fillStyle = col.a; ctx.fill();
    ctx.save(); env(); ctx.clip();
    ctx.fillStyle = col.b;
    for (const sx of [-0.62, 0, 0.62]) { ctx.beginPath(); ctx.ellipse(r * sx, -r * 0.2, r * 0.16, r * 1.3, 0, 0, TAU); ctx.fill(); }
    const hl = ctx.createRadialGradient(-r * 0.4, -r * 0.6, 1, -r * 0.2, -r * 0.3, r * 1.3);
    hl.addColorStop(0, "rgba(255,255,255,.55)"); hl.addColorStop(0.4, "rgba(255,255,255,0)"); hl.addColorStop(1, "rgba(0,0,0,.25)");
    ctx.fillStyle = hl; ctx.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
    ctx.restore();
    env(); ctx.strokeStyle = "rgba(40,30,20,.55)"; ctx.lineWidth = 1.6; ctx.stroke();
    // what's inside, on a white disc
    ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(0, -r * 0.3, r * 0.42, 0, TAU); ctx.fill();
    ctx.strokeStyle = col.a; ctx.lineWidth = 2; ctx.stroke();
    if (b.kind === "turbo") {
      ctx.fillStyle = "#ff8a00"; ctx.beginPath();
      const s = r * 0.032;
      ctx.moveTo(1.5 * s, -r * 0.3 - 9 * s); ctx.lineTo(-5 * s, -r * 0.3 + 1.5 * s); ctx.lineTo(-0.5 * s, -r * 0.3 + 1.5 * s);
      ctx.lineTo(-2 * s, -r * 0.3 + 9 * s); ctx.lineTo(5 * s, -r * 0.3 - 2 * s); ctx.lineTo(0.5 * s, -r * 0.3 - 2 * s); ctx.closePath(); ctx.fill();
    } else if (b.kind === "crate") {
      const s = r * 0.42;
      ctx.fillStyle = "#c98b4a"; ctx.fillRect(-s * 0.5, -r * 0.3 - s * 0.42, s, s * 0.84);
      ctx.fillStyle = "#e63946"; ctx.fillRect(-s * 0.09, -r * 0.3 - s * 0.42, s * 0.18, s * 0.84); ctx.fillRect(-s * 0.5, -r * 0.3 - s * 0.09, s, s * 0.18);
    } else {
      const g = ctx.createRadialGradient(-r * 0.08, -r * 0.38, 1, 0, -r * 0.3, r * 0.3);
      g.addColorStop(0, "#fff3b0"); g.addColorStop(0.5, "#ffd23f"); g.addColorStop(1, "#d99a00");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, -r * 0.3, r * 0.27, 0, TAU); ctx.fill();
      ctx.strokeStyle = "rgba(160,100,0,.6)"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(0, -r * 0.3, r * 0.16, 0, TAU); ctx.stroke();
    }
    ctx.restore();
    // "Tap me": a soft ring
    ctx.globalAlpha = alpha * (0.3 + 0.3 * Math.sin(t * 5));
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.arc(p.x, p.y + r * 0.2, r * 1.45, 0, TAU); ctx.stroke();
    ctx.globalAlpha = 1;
  }
  drawEngines(ctx, tier, F, t, turbo) {
    const k = F / 100;
    for (const e of engines(tier)) {
      const x = e.x * k, y = e.y * k, r = e.r * k;
      if (e.kind === "jet") {
        const fl = (turbo ? 2.2 : 1.3) + Math.sin(t * 40 + e.x) * 0.25;
        const g = ctx.createLinearGradient(x, y, x, y + r * 3 * fl);
        g.addColorStop(0, "rgba(255,240,200,.95)"); g.addColorStop(0.4, turbo ? "rgba(255,150,40,.8)" : "rgba(140,200,255,.7)"); g.addColorStop(1, "rgba(255,120,40,0)");
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.ellipse(x, y + r * 1.4 * fl, r * 0.75, r * 1.6 * fl, 0, 0, TAU); ctx.fill();
      } else {
        // Two blades spinning: the picture already has the blur disc.
        const a = t * (e.kind === "rotor" ? 14 : 38) + e.x;
        ctx.strokeStyle = "rgba(40,44,52,.55)"; ctx.lineWidth = Math.max(1, r * 0.16); ctx.lineCap = "round";
        const sy = e.kind === "rotor" ? 1 : 0.32;
        ctx.beginPath(); ctx.moveTo(x - Math.cos(a) * r, y - Math.sin(a) * r * sy); ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r * sy); ctx.stroke();
      }
    }
  }
  drawBadge(ctx, r, tier, alpha) {
    const x = r.x + r.s * 0.8, y = r.y + r.s * 0.8, rad = r.s * 0.13;
    ctx.globalAlpha = alpha;
    ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.beginPath(); ctx.arc(x + 1, y + 2, rad, 0, TAU); ctx.fill();
    ctx.fillStyle = tint(tier); ctx.beginPath(); ctx.arc(x, y, rad, 0, TAU); ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.stroke();
    ctx.fillStyle = lum(tint(tier)) > 0.6 ? "#1d2430" : "#fff";
    ctx.font = `800 ${Math.round(rad * 1.15)}px ${getComputedStyle(document.body).fontFamily}`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(String(tier), x, y + 0.5);
  }
  /** A stand whose plane is flying: a small arrow going round. */
  drawAirborne(ctx, r, t) {
    const x = r.x + r.s * 0.2, y = r.y + r.s * 0.8, rad = r.s * 0.1, a = t * 3;
    ctx.fillStyle = "rgba(20,40,70,.55)"; ctx.beginPath(); ctx.arc(x, y, rad, 0, TAU); ctx.fill();
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.lineCap = "round";
    ctx.beginPath(); ctx.arc(x, y, rad * 0.55, a, a + 4.2); ctx.stroke();
    ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(x + Math.cos(a + 4.2) * rad * 0.55, y + Math.sin(a + 4.2) * rad * 0.55, 2, 0, TAU); ctx.fill();
  }
  drawCrate(ctx, r, t, dy, alpha) {
    const s = r.s * 0.5, bob = Math.sin(t * 3 + r.x) * 2, x = r.cx - s / 2, y = r.cy - s / 2 + dy + bob;
    ctx.globalAlpha = alpha;
    ctx.fillStyle = "rgba(0,0,0,.25)"; ctx.beginPath(); ctx.ellipse(r.cx + 3, r.cy + s * 0.5, s * 0.55, s * 0.16, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = "#c98b4a"; ctx.beginPath(); ctx.roundRect(x, y, s, s, 5); ctx.fill();
    ctx.strokeStyle = "#7a4c22"; ctx.lineWidth = 2; ctx.stroke();
    ctx.strokeStyle = "rgba(122,76,34,.6)"; ctx.lineWidth = 1.5;
    for (const k of [0.33, 0.66]) { ctx.beginPath(); ctx.moveTo(x + 3, y + s * k); ctx.lineTo(x + s - 3, y + s * k); ctx.stroke(); }
    ctx.fillStyle = "#e63946"; ctx.fillRect(x + s * 0.42, y, s * 0.16, s); ctx.fillRect(x, y + s * 0.42, s, s * 0.16);
    ctx.beginPath(); ctx.ellipse(r.cx - s * 0.14, y - 2, s * 0.16, s * 0.1, -0.5, 0, TAU); ctx.ellipse(r.cx + s * 0.14, y - 2, s * 0.16, s * 0.1, 0.5, 0, TAU); ctx.fill();
    // "Tap me": a soft pulse.
    ctx.globalAlpha = alpha * (0.35 + 0.35 * Math.sin(t * 5));
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(r.cx, r.cy + bob, r.s * 0.4, 0, TAU); ctx.stroke();
    ctx.globalAlpha = 1;
  }
}

/** The plane's picture as a data URL, for the HUD and cards (DOM). */
export function thumb(tier, size, look = "parked") {
  return sprite(tier, size * Math.min(window.devicePixelRatio || 1, 2), look).toDataURL();
}

function blob(g, R, x, y, r) {
  g.beginPath();
  const n = 9;
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * TAU, rr = r * (0.8 + R.float() * 0.35);
    if (i === 0) g.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); else g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  g.closePath(); g.fill();
}
function shadeHex(hex, amt) {
  const n = parseInt(hex.slice(1), 16);
  const f = (c) => Math.max(0, Math.min(255, Math.round(amt >= 0 ? c + (255 - c) * amt : c * (1 + amt))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}
function lum(hex) {
  const n = parseInt(hex.slice(1), 16);
  return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;
}
export { PLANES };
