// Draws the table: felt, empty places, and every card, faces and backs drawn in code (suits as paths, not
// font glyphs, so they look the same on every phone) and cached as sprites per size. Cards animate by id:
// when a card's place changes it glides from where it was drawn to where it belongs now, turning over on
// the way if it changed face. Frames are drawn only while something moves (game.js asks via busy()).
import { suit, rank, red, RANKS } from "./cards.js";

export const FELTS = {
  green: ["#1f6b47", "#0f3f2a"],
  blue: ["#1f4f7a", "#0e2944"],
  plum: ["#5b2a55", "#2c1230"],
  slate: ["#3b4651", "#1c232b"],
};
export const BACKS = {
  burgundy: { bg: "#7a1f2b", deep: "#521119", line: "#e3b85a" },
  navy: { bg: "#213a6b", deep: "#14244a", line: "#d9c27a" },
  forest: { bg: "#245a3a", deep: "#143823", line: "#e8cf8a" },
  ink: { bg: "#2a2a33", deep: "#16161c", line: "#c9a45c" },
};
const INK = { red: "#c3203a", black: "#1d1d29" };
const FONT = '"Fraunces", Georgia, "Times New Roman", serif';
const ease = (x) => 1 - Math.pow(1 - x, 3);

/** A suit as a filled path, centred on (cx, cy), `s` high. */
export function drawSuit(x, su, cx, cy, s) {
  const w = s, h = s;
  x.beginPath();
  if (su === 1) { // heart
    x.moveTo(cx, cy + h * 0.46);
    x.bezierCurveTo(cx - w * 0.12, cy + h * 0.3, cx - w * 0.52, cy + h * 0.06, cx - w * 0.5, cy - h * 0.2);
    x.bezierCurveTo(cx - w * 0.48, cy - h * 0.48, cx - w * 0.1, cy - h * 0.54, cx, cy - h * 0.24);
    x.bezierCurveTo(cx + w * 0.1, cy - h * 0.54, cx + w * 0.48, cy - h * 0.48, cx + w * 0.5, cy - h * 0.2);
    x.bezierCurveTo(cx + w * 0.52, cy + h * 0.06, cx + w * 0.12, cy + h * 0.3, cx, cy + h * 0.46);
  } else if (su === 2) { // diamond
    x.moveTo(cx, cy - h * 0.5);
    x.quadraticCurveTo(cx + w * 0.16, cy - h * 0.2, cx + w * 0.4, cy);
    x.quadraticCurveTo(cx + w * 0.16, cy + h * 0.2, cx, cy + h * 0.5);
    x.quadraticCurveTo(cx - w * 0.16, cy + h * 0.2, cx - w * 0.4, cy);
    x.quadraticCurveTo(cx - w * 0.16, cy - h * 0.2, cx, cy - h * 0.5);
  } else if (su === 0) { // spade
    x.moveTo(cx, cy - h * 0.5);
    x.bezierCurveTo(cx + w * 0.12, cy - h * 0.3, cx + w * 0.52, cy - h * 0.12, cx + w * 0.5, cy + h * 0.12);
    x.bezierCurveTo(cx + w * 0.48, cy + h * 0.34, cx + w * 0.18, cy + h * 0.38, cx + w * 0.05, cy + h * 0.2);
    x.quadraticCurveTo(cx + w * 0.08, cy + h * 0.4, cx + w * 0.17, cy + h * 0.5);
    x.lineTo(cx - w * 0.17, cy + h * 0.5);
    x.quadraticCurveTo(cx - w * 0.08, cy + h * 0.4, cx - w * 0.05, cy + h * 0.2);
    x.bezierCurveTo(cx - w * 0.18, cy + h * 0.38, cx - w * 0.48, cy + h * 0.34, cx - w * 0.5, cy + h * 0.12);
    x.bezierCurveTo(cx - w * 0.52, cy - h * 0.12, cx - w * 0.12, cy - h * 0.3, cx, cy - h * 0.5);
  } else { // club
    const r = w * 0.22;
    x.arc(cx, cy - h * 0.24, r, 0, Math.PI * 2);
    x.moveTo(cx - w * 0.23 + r, cy + h * 0.06);
    x.arc(cx - w * 0.23, cy + h * 0.06, r, 0, Math.PI * 2);
    x.moveTo(cx + w * 0.23 + r, cy + h * 0.06);
    x.arc(cx + w * 0.23, cy + h * 0.06, r, 0, Math.PI * 2);
    x.moveTo(cx - w * 0.08, cy);
    x.lineTo(cx + w * 0.08, cy);
    x.quadraticCurveTo(cx + w * 0.06, cy + h * 0.38, cx + w * 0.18, cy + h * 0.5);
    x.lineTo(cx - w * 0.18, cy + h * 0.5);
    x.quadraticCurveTo(cx - w * 0.06, cy + h * 0.38, cx - w * 0.08, cy);
  }
  x.fill();
}
function rrect(x, l, t, w, h, r) {
  x.beginPath();
  x.moveTo(l + r, t);
  x.arcTo(l + w, t, l + w, t + h, r);
  x.arcTo(l + w, t + h, l, t + h, r);
  x.arcTo(l, t + h, l, t, r);
  x.arcTo(l, t, l + w, t, r);
  x.closePath();
}
/** A crown, tiara or cap for the court cards, in the card's colour. */
function courtMark(x, r, cx, cy, s) {
  x.beginPath();
  if (r === 13) { // crown: three points with balls
    x.moveTo(cx - s * 0.5, cy + s * 0.3);
    x.lineTo(cx - s * 0.5, cy - s * 0.12);
    x.lineTo(cx - s * 0.25, cy + s * 0.08);
    x.lineTo(cx, cy - s * 0.3);
    x.lineTo(cx + s * 0.25, cy + s * 0.08);
    x.lineTo(cx + s * 0.5, cy - s * 0.12);
    x.lineTo(cx + s * 0.5, cy + s * 0.3);
    x.closePath();
    x.fill();
    for (const [dx, dy] of [[-0.5, -0.2], [0, -0.38], [0.5, -0.2]]) { x.beginPath(); x.arc(cx + dx * s, cy + dy * s, s * 0.08, 0, Math.PI * 2); x.fill(); }
  } else if (r === 12) { // tiara: an arc with three jewels
    x.moveTo(cx - s * 0.5, cy + s * 0.25);
    x.quadraticCurveTo(cx, cy - s * 0.45, cx + s * 0.5, cy + s * 0.25);
    x.quadraticCurveTo(cx, cy - s * 0.05, cx - s * 0.5, cy + s * 0.25);
    x.fill();
    for (const dx of [-0.26, 0, 0.26]) { x.beginPath(); x.arc(cx + dx * s, cy - s * (dx ? 0.02 : 0.16), s * 0.08, 0, Math.PI * 2); x.fill(); }
  } else { // cap with a feather
    x.moveTo(cx - s * 0.45, cy + s * 0.25);
    x.quadraticCurveTo(cx - s * 0.4, cy - s * 0.25, cx + s * 0.05, cy - s * 0.2);
    x.quadraticCurveTo(cx + s * 0.45, cy - s * 0.15, cx + s * 0.45, cy + s * 0.25);
    x.closePath();
    x.fill();
    x.lineWidth = s * 0.07;
    x.beginPath();
    x.moveTo(cx + s * 0.1, cy - s * 0.18);
    x.quadraticCurveTo(cx + s * 0.5, cy - s * 0.6, cx + s * 0.62, cy - s * 0.3);
    x.stroke();
  }
}

/** One card face into a canvas of w × h (CSS pixels, at ratio d). */
function paintFace(c, w, h, d) {
  const cv = document.createElement("canvas");
  cv.width = Math.ceil(w * d); cv.height = Math.ceil(h * d);
  const x = cv.getContext("2d");
  x.scale(d, d);
  const r = rank(c), su = suit(c), col = red(c) ? INK.red : INK.black, rad = Math.max(3, w * 0.08);
  rrect(x, 0.5, 0.5, w - 1, h - 1, rad);
  const g = x.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, "#fffdf7"); g.addColorStop(1, "#f3ecdc");
  x.fillStyle = g; x.fill();
  x.strokeStyle = "rgba(60, 45, 20, .35)"; x.lineWidth = 1; x.stroke();
  x.fillStyle = col; x.strokeStyle = col;
  // Corner: rank big at the top left, the suit at the top right, readable when cards overlap.
  const fs = Math.round(w * (r === 10 ? 0.34 : 0.4));
  x.font = `800 ${fs}px ${FONT}`;
  x.textBaseline = "alphabetic";
  x.textAlign = "left";
  const top = w * 0.06 + fs * 0.78;
  if (r === 10) { x.save(); x.translate(w * 0.05, top); x.scale(0.82, 1); x.fillText("10", 0, 0); x.restore(); }
  else x.fillText(RANKS[r], w * 0.08, top);
  drawSuit(x, su, w * 0.77, w * 0.06 + fs * 0.42, w * 0.28);
  // Middle.
  const cx = w / 2, cy = h * 0.6;
  if (r >= 11) {
    const pw = w * 0.7, ph = h * 0.52, pl = cx - pw / 2, pt = cy - ph / 2;
    rrect(x, pl, pt, pw, ph, w * 0.06);
    x.fillStyle = red(c) ? "rgba(195, 32, 58, .1)" : "rgba(29, 29, 41, .08)";
    x.fill();
    x.lineWidth = Math.max(1, w * 0.025);
    x.strokeStyle = col; x.stroke();
    x.fillStyle = col;
    courtMark(x, r, cx, pt + ph * 0.3, pw * 0.42);
    x.font = `800 ${Math.round(ph * 0.42)}px ${FONT}`;
    x.textAlign = "center";
    x.fillText(RANKS[r], cx, pt + ph * 0.86);
    drawSuit(x, su, pl + pw * 0.16, pt + ph * 0.84, pw * 0.16);
    drawSuit(x, su, pl + pw * 0.84, pt + ph * 0.84, pw * 0.16);
  } else if (r === 1) {
    drawSuit(x, su, cx, cy, w * 0.62);
    x.lineWidth = Math.max(1, w * 0.02);
    x.beginPath(); x.arc(cx, cy, w * 0.42, 0, Math.PI * 2); x.globalAlpha = 0.25; x.stroke(); x.globalAlpha = 1;
  } else {
    drawSuit(x, su, cx, cy, w * 0.52);
  }
  return cv;
}
function paintBack(w, h, d, B) {
  const cv = document.createElement("canvas");
  cv.width = Math.ceil(w * d); cv.height = Math.ceil(h * d);
  const x = cv.getContext("2d");
  x.scale(d, d);
  const rad = Math.max(3, w * 0.08);
  rrect(x, 0.5, 0.5, w - 1, h - 1, rad);
  x.fillStyle = "#fbf6ea"; x.fill();
  x.strokeStyle = "rgba(0, 0, 0, .3)"; x.lineWidth = 1; x.stroke();
  const m = Math.max(2, w * 0.07);
  rrect(x, m, m, w - 2 * m, h - 2 * m, rad * 0.6);
  const g = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, h * 0.7);
  g.addColorStop(0, B.bg); g.addColorStop(1, B.deep);
  x.fillStyle = g; x.fill();
  x.save();
  x.clip();
  // A lattice of thin gold lines and a lozenge in the middle.
  x.strokeStyle = B.line; x.globalAlpha = 0.35; x.lineWidth = Math.max(0.6, w * 0.012);
  const step = w * 0.16;
  for (let k = -h; k < w + h; k += step) {
    x.beginPath(); x.moveTo(k, 0); x.lineTo(k + h, h); x.stroke();
    x.beginPath(); x.moveTo(k, h); x.lineTo(k + h, 0); x.stroke();
  }
  x.globalAlpha = 0.9;
  x.fillStyle = B.deep;
  x.beginPath(); x.moveTo(w / 2, h * 0.3); x.lineTo(w * 0.78, h / 2); x.lineTo(w / 2, h * 0.7); x.lineTo(w * 0.22, h / 2); x.closePath(); x.fill();
  x.lineWidth = Math.max(1, w * 0.025); x.strokeStyle = B.line; x.stroke();
  x.fillStyle = B.line;
  drawSuit(x, 0, w / 2, h / 2, w * 0.22);
  x.restore();
  return cv;
}

export class Renderer {
  constructor(canvas) {
    this.cv = canvas;
    this.x = canvas.getContext("2d");
    this.top = 70; this.bottom = 80;
    this.felt = "green"; this.back = "burgundy";
    this.table = null;
    this.cards = new Map();   // id → { x, y, fx, fy, t0, dur, up, flipT0, z }
    this.piles = [];          // the view, laid out in pixels
    this.drag = null;         // { pile, i, n, dx, dy, x, y }
    this.hint = null;         // { from: [pile, i], to: pile, t0 }
    this.picked = null;       // pyramid: the card waiting for its partner
    this.pops = [];           // little effects: { kind, x, y, t0, text }
    this.party = null;        // the win: bouncing cards
    this.sprites = new Map();
    this.busyUntil = 0;
  }
  resize() {
    const d = Math.min(2, window.devicePixelRatio || 1);
    this.d = d;
    this.W = window.innerWidth; this.H = window.innerHeight;
    this.cv.width = Math.round(this.W * d); this.cv.height = Math.round(this.H * d);
    if (this.table) this.layout(false);
  }
  setStyle(felt, back) { this.felt = felt; this.back = back; this.sprites.clear(); }
  /** Show a table. deal: cards fly in from the stock (a new deal); otherwise they appear in place. */
  setTable(table, deal = false, t = 0) {
    this.table = table;
    this.cards.clear();
    this.party = null; this.hint = null; this.picked = null; this.drag = null; this.pops.length = 0;
    this.layout(false);
    if (deal) {
      const src = this.piles.find((p) => p.id === "s") || { px: this.W / 2 - this.cw / 2, py: this.top };
      let k = 0;
      for (const p of this.piles) for (const c of p.cards) {
        const o = this.cards.get(c);
        if (!o || p.id === "s") continue;
        o.fx = src.px; o.fy = src.py; o.t0 = t + k * 0.025; o.dur = 0.32; o.flipT0 = o.up ? t + k * 0.025 + 0.2 : -9; k++;
      }
      this.busyUntil = t + k * 0.025 + 0.6;
    }
  }

  /** Card size and every pile's place in pixels; then every card's target. */
  layout(animate = true, t = performance.now() / 1000) {
    const V = this.table.V, view = V.view(this.table.s), cols = V.cols;
    const W = this.W, side = Math.max(8, Math.min(14, W * 0.025));
    const whole = this.table.V.id === "pyramid" || this.table.V.id === "tripeaks";
    // Pyramid and TriPeaks overlap rows: cards side by side nearly touch, so covered cards don't peek through.
    const gap = whole ? 2 : Math.max(3, Math.min(10, W * 0.012));
    let cw = Math.min(100, (W - 2 * side - (cols - 1) * gap) / cols);
    const areaTop = this.top + 6, areaBottom = this.H - this.bottom - 6, areaH = areaBottom - areaTop;
    // Pyramid and TriPeaks are laid out as a whole: fit their height too, and centre them.
    const ys = view.filter((p) => typeof p.y === "number").map((p) => p.y);
    const span = Math.max(...ys) + 1;
    if (whole) cw = Math.min(cw, areaH / (span * 1.4 + 0.3));
    const ch = cw * 1.4;
    this.cw = cw; this.ch = ch; this.gap = gap;
    const left = (W - (cols * cw + (cols - 1) * gap)) / 2;
    const top0 = whole ? areaTop + Math.max(0, (areaH - span * ch) / 2.4) : areaTop;
    const bottomRow = areaBottom - ch;
    this.piles = view.map((p) => {
      const px = left + p.x * (cw + gap), py = p.y === "bottom" ? bottomRow : top0 + p.y * ch;
      return { ...p, px, py };
    });
    // Fans that go down stop at the bottom of the play area (or above Spider's bottom row).
    const floor = view.some((p) => p.y === "bottom") ? bottomRow - gap : areaBottom;
    for (const p of this.piles) {
      p.pos = [];
      const n = p.cards.length;
      if (p.fan === "down") {
        let fd = ch * 0.12, fu = ch * 0.27;
        const need = p.up * fd + Math.max(0, n - p.up - 1) * fu;
        const room = floor - p.py - ch;
        if (need > room && need > 0) { const k = Math.max(0.3, room / need); fd *= k; fu *= k; }
        let y = p.py;
        for (let i = 0; i < n; i++) { p.pos.push([p.px, y]); y += i < p.up ? fd : fu; }
        p.h = (n ? y - (n > p.up ? fu : fd) - p.py : 0) + ch;
      } else if (p.fan === "right3") {
        for (let i = 0; i < n; i++) p.pos.push([p.px + Math.max(0, i - (n - 3)) * cw * 0.32, p.py]);
        p.h = ch;
      } else if (p.fan === "deals") { // Spider's stock: one card per deal left, to the left
        const deals = Math.ceil(n / 10);
        for (let i = 0; i < n; i++) p.pos.push([p.px - (deals - 1 - Math.floor(i / 10)) * cw * 0.22, p.py]);
        p.h = ch;
      } else if (p.fan === "runs") {
        for (let i = 0; i < n; i++) p.pos.push([p.px + i * cw * 0.22, p.py]);
        p.h = ch;
      } else if (p.fan === "stockRight") { // TriPeaks' stock: spread a little, so you can count it
        for (let i = 0; i < n; i++) p.pos.push([p.px - (n - 1 - i) * Math.min(cw * 0.09, 3.2), p.py]);
        p.h = ch;
      } else {
        for (let i = 0; i < n; i++) p.pos.push([p.px, p.py]);
        p.h = ch;
      }
    }
    // Spider's full runs are shown by their king only; the other twelve cards of a run sit under it.
    const seen = new Set();
    let z = 0;
    for (const p of this.piles) for (let i = 0; i < p.cards.length; i++) {
      const c = p.cards[i], [x, y] = p.pos[i];
      seen.add(c);
      this.target(c, x, y, i >= p.up, z++, p.dim, animate, t);
    }
    if (this.table.V.id === "spider") for (const run of this.table.s.done) {
      const king = run[0], o = this.cards.get(king);
      for (const c of run.slice(1)) { seen.add(c); this.target(c, o.x, o.y, true, o.z - 0.5, false, animate, t, true); }
    }
    for (const c of [...this.cards.keys()]) if (!seen.has(c)) this.cards.delete(c);
  }
  target(c, x, y, up, z, dim, animate, t, hidden = false) {
    let o = this.cards.get(c);
    if (!o) { o = { x, y, fx: x, fy: y, t0: -9, dur: 0, up, flipT0: -9, z, dim, hidden }; this.cards.set(c, o); return; }
    if (animate && (Math.abs(o.x - x) > 0.5 || Math.abs(o.y - y) > 0.5)) {
      const [cx, cy] = this.posAt(o, t);
      o.fx = cx; o.fy = cy; o.t0 = t;
      o.dur = Math.min(0.34, 0.16 + Math.hypot(cx - x, cy - y) / 2600);
      this.busyUntil = Math.max(this.busyUntil, t + o.dur);
    }
    if (o.up !== up) { o.flipT0 = animate ? t : -9; this.busyUntil = Math.max(this.busyUntil, t + 0.3); }
    o.x = x; o.y = y; o.up = up; o.z = z; o.dim = dim; o.hidden = hidden;
  }
  posAt(o, t) {
    if (t < o.t0) return [o.fx, o.fy];
    const k = o.dur ? Math.min(1, (t - o.t0) / o.dur) : 1;
    if (k >= 1) return [o.x, o.y];
    const e = ease(k);
    return [o.fx + (o.x - o.fx) * e, o.fy + (o.y - o.fy) * e];
  }
  moving(o, t) { return t < o.t0 + o.dur || t < o.flipT0 + 0.24; }
  busy(t) {
    if (this.drag || this.party || this.pops.length || t < this.busyUntil) return true;
    if (this.hint && t < this.hint.t0 + 2.4) return true;
    return false;
  }

  // ---- Sprites -------------------------------------------------------------------------------------------------
  sprite(c, up) {
    const k = (up ? c % 52 : "back") + "@" + Math.round(this.cw * 10);
    let s = this.sprites.get(k);
    if (!s) { s = up ? paintFace(c, this.cw, this.ch, this.d) : paintBack(this.cw, this.ch, this.d, BACKS[this.back] || BACKS.burgundy); this.sprites.set(k, s); }
    return s;
  }

  // ---- Finding things under a finger ---------------------------------------------------------------------------
  /** The card or empty place under a point: { pile, i } (i = cards.length for an empty place), or null. */
  hit(px, py) {
    const order = [];
    for (const p of this.piles) for (let i = 0; i < p.cards.length; i++) {
      const o = this.cards.get(p.cards[i]);
      if (o && !o.hidden) order.push({ p, i, o });
    }
    order.sort((a, b) => b.o.z - a.o.z);
    for (const { p, i, o } of order) if (px >= o.x && px <= o.x + this.cw && py >= o.y && py <= o.y + this.ch) return { pile: p.id, i };
    // Empty places, and the space under a fanned column.
    for (const p of this.piles) {
      const pad = 6;
      if (px >= p.px - pad && px <= p.px + this.cw + pad && py >= p.py - pad && py <= p.py + Math.max(this.ch, p.h || 0) + pad) {
        if (p.cards.length && p.fan === "down") return { pile: p.id, i: p.cards.length - 1 };
        if (!p.cards.length && (p.slot || p.id === "s")) return { pile: p.id, i: 0 };
      }
    }
    return null;
  }
  /** Piles the dragged cards overlap, most overlap first. */
  dropTargets(x, y) {
    const out = [];
    for (const p of this.piles) {
      const top = p.cards.length ? this.cards.get(p.cards[p.cards.length - 1]) : null;
      const bx = top ? top.x : p.px, by = top ? top.y : p.py;
      const ox = Math.min(x + this.cw, bx + this.cw) - Math.max(x, bx);
      const oy = Math.min(y + this.ch, by + this.ch) - Math.max(y, by);
      if (ox > 0 && oy > 0) out.push([ox * oy, p.id]);
    }
    return out.sort((a, b) => b[0] - a[0]).map((a) => a[1]);
  }
  pileCenter(id) {
    const p = this.piles.find((q) => q.id === id);
    if (!p) return [this.W / 2, this.H / 2];
    const c = p.cards.length ? this.cards.get(p.cards[p.cards.length - 1]) : null;
    return c ? [c.x + this.cw / 2, c.y + this.ch / 2] : [p.px + this.cw / 2, p.py + this.ch / 2];
  }
  /** Where a card is drawn (for tests: page coordinates of its middle). */
  cardCenter(pile, i) {
    const p = this.piles.find((q) => q.id === pile);
    if (!p) return null;
    const c = p.cards.length ? this.cards.get(p.cards[Math.min(i, p.cards.length - 1)]) : null;
    if (!c) return [p.px + this.cw / 2, p.py + this.ch / 2];
    const nextUp = p.cards[i + 1] != null ? this.cards.get(p.cards[i + 1]) : null;
    const visible = nextUp && nextUp.y > c.y ? nextUp.y - c.y : nextUp && nextUp.x > c.x ? this.ch : this.ch;
    return [c.x + this.cw / 2, c.y + Math.min(this.ch / 2, visible / 2)];
  }

  pop(kind, x, y, t, text = "") { this.pops.push({ kind, x, y, t0: t, text }); }
  celebrate(t) {
    // Every card leaves its place and bounces off the bottom of the screen, one after another.
    const list = [...this.cards.entries()].filter(([, o]) => !o.hidden).sort((a, b) => b[1].z - a[1].z);
    this.party = { t0: t, cards: list.map(([c, o], k) => ({ c, x: o.x, y: o.y, vx: (k % 2 ? 1 : -1) * (90 + ((k * 37) % 120)), vy: -60 - ((k * 53) % 160), start: t + k * 0.06, done: false })), last: t };
    this.trail = document.createElement("canvas");
    this.trail.width = this.cv.width; this.trail.height = this.cv.height;
  }

  // ---- Drawing -------------------------------------------------------------------------------------------------
  draw(t) {
    const x = this.x, d = this.d;
    x.setTransform(d, 0, 0, d, 0, 0);
    this.felt_(x);
    if (!this.table) return;
    if (this.party) { this.drawParty(x, t); return; }
    const { cw, ch } = this;
    // Empty places.
    for (const p of this.piles) {
      if (!p.slot) continue;
      const hl = this.dropGlow && this.dropGlow === p.id;
      rrect(x, p.px + 1, p.py + 1, cw - 2, ch - 2, Math.max(3, cw * 0.08));
      x.fillStyle = hl ? "rgba(255, 230, 150, .22)" : "rgba(0, 0, 0, .14)";
      x.fill();
      x.lineWidth = 1.5;
      x.strokeStyle = hl ? "rgba(255, 225, 140, .9)" : "rgba(255, 255, 255, .18)";
      x.stroke();
      this.mark(x, p);
    }
    // Cards, lowest first; moving and dragged cards on top.
    const list = [];
    const dragged = new Set();
    if (this.drag) { const p = this.piles.find((q) => q.id === this.drag.pile); if (p) for (let i = this.drag.i; i < this.drag.i + this.drag.n; i++) dragged.add(p.cards[i]); }
    for (const [c, o] of this.cards) {
      if (dragged.has(c)) continue;
      list.push([this.moving(o, t) && t >= o.t0 ? o.z + 1000 : o.z, c, o]);
    }
    list.sort((a, b) => a[0] - b[0]);
    for (const [, c, o] of list) {
      if (o.hidden && !this.moving(o, t)) continue;
      const [px, py] = this.posAt(o, t);
      this.card(x, c, o, px, py, t);
    }
    // Hint: the cards to move glow, and so does where they go.
    if (this.hint && t < this.hint.t0 + 2.4) this.drawHint(x, t);
    if (this.picked) {
      const p = this.piles.find((q) => q.id === this.picked);
      const c = p && p.cards.length ? this.cards.get(p.cards[p.cards.length - 1]) : null;
      if (c) this.glow(x, c.x, c.y, 1, "rgba(255, 214, 102, .95)");
    }
    if (this.drag) {
      const p = this.piles.find((q) => q.id === this.drag.pile);
      if (p) for (let k = 0; k < this.drag.n; k++) {
        const c = p.cards[this.drag.i + k], o = this.cards.get(c);
        const gapY = k && p.pos[this.drag.i + k] ? p.pos[this.drag.i + k][1] - p.pos[this.drag.i][1] : 0;
        const gx = this.drag.x - this.drag.dx, gy = this.drag.y - this.drag.dy + gapY;
        x.save(); x.shadowColor = "rgba(0, 0, 0, .45)"; x.shadowBlur = 14; x.shadowOffsetY = 6;
        this.card(x, c, o, gx, gy, t, true);
        x.restore();
      }
    }
    this.drawPops(x, t);
  }
  felt_(x) {
    const [a, b] = FELTS[this.felt] || FELTS.green;
    const g = x.createRadialGradient(this.W / 2, this.H * 0.38, 10, this.W / 2, this.H * 0.45, Math.max(this.W, this.H) * 0.8);
    g.addColorStop(0, a); g.addColorStop(1, b);
    x.fillStyle = g;
    x.fillRect(0, 0, this.W, this.H);
  }
  mark(x, p) {
    const { cw, ch } = this, cx = p.px + cw / 2, cy = p.py + ch / 2;
    x.fillStyle = "rgba(255, 255, 255, .2)"; x.strokeStyle = "rgba(255, 255, 255, .22)";
    if (p.mark && p.mark.startsWith("suit")) drawSuit(x, +p.mark.slice(4), cx, cy, cw * 0.42);
    else if (p.mark === "K") { x.font = `800 ${Math.round(cw * 0.42)}px ${FONT}`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("K", cx, cy); }
    else if (p.mark === "redeal" && !p.cards.length) {
      x.lineWidth = Math.max(2, cw * 0.06); x.lineCap = "round";
      x.beginPath(); x.arc(cx, cy, cw * 0.22, -Math.PI * 0.2, Math.PI * 1.45); x.stroke();
      const a = Math.PI * 1.45, ex = cx + Math.cos(a) * cw * 0.22, ey = cy + Math.sin(a) * cw * 0.22;
      x.beginPath(); x.moveTo(ex - cw * 0.1, ey - cw * 0.02); x.lineTo(ex + cw * 0.02, ey - cw * 0.1); x.lineTo(ex + cw * 0.06, ey + cw * 0.06); x.fill();
    }
    if (p.left != null && p.id === "s") {
      x.font = `800 ${Math.round(cw * 0.2)}px ${FONT}`; x.textAlign = "center"; x.textBaseline = "top";
      x.fillStyle = "rgba(255, 255, 255, .6)";
      x.fillText("↺ " + p.left, cx, p.py + ch + 4);
    }
  }
  card(x, c, o, px, py, t, lifted = false) {
    const { cw, ch } = this;
    let sx = 1, up = o.up;
    if (t < o.flipT0 + 0.24 && t >= o.flipT0) {
      const k = (t - o.flipT0) / 0.24;
      sx = Math.abs(Math.cos(k * Math.PI));
      up = k < 0.5 ? !o.up : o.up;
    }
    const img = this.sprite(c, up);
    if (!lifted) { x.fillStyle = "rgba(0, 0, 0, .18)"; rrect(x, px + 0.5, py + 1.5, cw, ch, Math.max(3, cw * 0.08)); x.fill(); }
    if (sx < 0.999) { x.save(); x.translate(px + cw / 2, 0); x.scale(Math.max(0.02, sx), 1); x.drawImage(img, -cw / 2, py, cw, ch); x.restore(); }
    else x.drawImage(img, px, py, cw, ch);
    if (o.dim) { x.fillStyle = "rgba(20, 30, 25, .18)"; rrect(x, px, py, cw, ch, Math.max(3, cw * 0.08)); x.fill(); }
  }
  glow(x, px, py, a, col = "rgba(255, 220, 120, .95)", h = this.ch) {
    x.save();
    x.globalAlpha = a;
    x.lineWidth = 3;
    x.strokeStyle = col;
    x.shadowColor = col; x.shadowBlur = 12;
    rrect(x, px - 1.5, py - 1.5, this.cw + 3, h + 3, Math.max(4, this.cw * 0.1));
    x.stroke();
    x.restore();
  }
  drawHint(x, t) {
    const h = this.hint, k = (t - h.t0) / 2.4, a = Math.min(1, k * 6) * (0.55 + 0.45 * Math.sin(k * Math.PI * 6)) * Math.min(1, (1 - k) * 4);
    for (const [pile, i] of h.from) {
      const p = this.piles.find((q) => q.id === pile);
      if (!p) continue;
      if (!p.cards.length) { this.glow(x, p.px, p.py, a); continue; }
      const first = this.cards.get(p.cards[Math.min(i, p.cards.length - 1)]), last = this.cards.get(p.cards[p.cards.length - 1]);
      this.glow(x, first.x, first.y, a, undefined, p.fan === "down" ? last.y - first.y + this.ch : this.ch);
    }
    if (h.to) {
      const p = this.piles.find((q) => q.id === h.to);
      if (p) {
        const c = p.cards.length ? this.cards.get(p.cards[p.cards.length - 1]) : null;
        this.glow(x, c ? c.x : p.px, c ? c.y : p.py, a, "rgba(140, 235, 255, .95)");
      }
    }
  }
  drawPops(x, t) {
    this.pops = this.pops.filter((p) => t < p.t0 + 1.1);
    for (const p of this.pops) {
      const k = (t - p.t0) / 1.1;
      if (k < 0) continue;
      x.save();
      x.globalAlpha = Math.min(1, (1 - k) * 3);
      if (p.kind === "spark") {
        for (let i = 0; i < 10; i++) {
          const a = (i / 10) * Math.PI * 2 + p.t0, r = 8 + k * this.cw * 0.9;
          x.fillStyle = i % 2 ? "#ffe39a" : "#fff7d6";
          x.beginPath(); x.arc(p.x + Math.cos(a) * r, p.y + Math.sin(a) * r, Math.max(1, 3 * (1 - k)), 0, Math.PI * 2); x.fill();
        }
      } else {
        x.font = `800 ${Math.round(Math.max(18, this.cw * 0.42))}px ${FONT}`;
        x.textAlign = "center"; x.textBaseline = "middle";
        x.lineWidth = 4; x.strokeStyle = "rgba(0, 0, 0, .45)";
        const y = p.y - k * 40;
        x.strokeText(p.text, p.x, y);
        x.fillStyle = "#ffe08a"; x.fillText(p.text, p.x, y);
      }
      x.restore();
    }
  }
  drawParty(x, t) {
    const P = this.party, tc = this.trail.getContext("2d"), d = this.d;
    const dt = Math.min(0.05, t - P.last);
    P.last = t;
    tc.setTransform(d, 0, 0, d, 0, 0);
    const floor = this.H - 4;
    let live = 0;
    for (const c of P.cards) {
      if (c.done || t < c.start) { if (!c.done) live++; continue; }
      live++;
      c.vy += 1500 * dt;
      c.x += c.vx * dt; c.y += c.vy * dt;
      if (c.y + this.ch > floor) { c.y = floor - this.ch; c.vy *= -0.72; if (Math.abs(c.vy) < 120) c.vy = -260; }
      if (c.x < -this.cw * 1.2 || c.x > this.W + this.cw * 0.2) { c.done = true; continue; }
      tc.drawImage(this.sprite(c.c, true), c.x, c.y, this.cw, this.ch);
    }
    x.drawImage(this.trail, 0, 0, this.W, this.H);
    if (!live || t > P.t0 + 14) this.party = null;
  }
}
