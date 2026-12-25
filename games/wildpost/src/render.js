// The map: hexes with trees, waves and peaks, the trails, the parcels and the couriers, drawn in code on one canvas.
// World units: a hex has radius 1. cam: the middle of the view and how many pixels a unit is.
import { place } from "./map.js";
import { SIGNS } from "./animals.js";
import { hash32 } from "./rng.js";

export const COLORS = ["#d8412f", "#f0b429", "#7a4fc0", "#16869a"]; // you, and the others
const DARK = ["#8f2115", "#94660a", "#4b2b85", "#0b5361"];
const TOP = { m: "#cddb8c", w: "#3f8460", a: "#4a9cc4", r: "#c08a6a", x: "#5b6076", h: "#cddb8c", s: "#f4ecd9", f: "#f4ecd9", ice: "#d8edf4" };
const SIDE = { m: "#94a557", w: "#24563c", a: "#2b6d92", r: "#865740", x: "#383c50", h: "#94a557", s: "#c2b48f", f: "#c2b48f", ice: "#9fc3d1" };
const CORNERS = Array.from({ length: 6 }, (_, i) => [Math.sin((Math.PI / 3) * i), -Math.cos((Math.PI / 3) * i)]);
const INK = "#20263a";

const signs = {};
/** A sign as a picture, in a colour. Loads by itself; until then nothing is drawn. */
function sign(name, color, done) {
  const key = name + color;
  if (!signs[key]) {
    const img = new Image();
    img.onload = done;
    img.src = "data:image/svg+xml," + encodeURIComponent(SIGNS[name].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" ').replaceAll("currentColor", color));
    signs[key] = img;
  }
  return signs[key];
}

export class Renderer {
  constructor(canvas, wake) { this.cv = canvas; this.c = canvas.getContext("2d"); this.wake = wake; this.cam = { x: 0, y: 0, s: 30 }; this.goal = null; this.w = this.h = 0; }
  setMap(map) {
    this.map = map;
    this.P = map.cells.map(place);
    const xs = this.P.map((p) => p[0]), ys = this.P.map((p) => p[1]);
    this.box = [Math.min(...xs) - 1.6, Math.min(...ys) - 2.2, Math.max(...xs) + 1.6, Math.max(...ys) + 1.8];
    // Back to front, so whatever stands up covers what's behind it.
    this.order = map.cells.map((_, i) => i).sort((a, b) => this.P[a][1] - this.P[b][1]);
    this.goal = null;
  }
  layout() {
    const r = this.cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 3);
    this.w = r.width; this.h = r.height; this.left = r.left; this.top = r.top; this.d = d;
    this.cv.width = Math.round(r.width * d); this.cv.height = Math.round(r.height * d);
    this.near = Math.max(24, Math.min(40, this.w / 12.8));
    if (this.box) this.cam = this.clamp(this.cam);
  }
  /** The scale at which the whole route fits. */
  get whole() { const b = this.box; return Math.min(this.near, this.w / (b[2] - b[0]), this.h / (b[3] - b[1])); }
  get zoomed() { return this.cam.s > this.whole * 1.05; }
  clamp({ x, y, s }) {
    s = Math.max(this.whole, Math.min(70, s));
    const b = this.box, hw = this.w / 2 / s, hh = this.h / 2 / s, fit = (v, a, z, h) => (z - a <= 2 * h ? (a + z) / 2 : Math.max(a + h, Math.min(z - h, v)));
    return { x: fit(x, b[0], b[2], hw), y: fit(y, b[1], b[3], hh), s };
  }
  go(x, y, s, now) { const g = this.clamp({ x, y, s }); if (now) { this.cam = g; this.goal = null; } else this.goal = g; }
  /** Glide towards the goal; true while it moves. */
  glide(dt) {
    const g = this.goal, c = this.cam;
    if (!g) return false;
    const k = 1 - Math.exp(-dt * 7);
    c.x += (g.x - c.x) * k; c.y += (g.y - c.y) * k; c.s += (g.s - c.s) * k;
    if (Math.hypot(g.x - c.x, g.y - c.y) * c.s < 0.6 && Math.abs(g.s - c.s) < 0.08) { this.cam = { ...g }; this.goal = null; }
    return true;
  }
  screen(p) { return [(p[0] - this.cam.x) * this.cam.s + this.w / 2, (p[1] - this.cam.y) * this.cam.s + this.h / 2]; }
  world(x, y) { return [(x - this.w / 2) / this.cam.s + this.cam.x, (y - this.h / 2) / this.cam.s + this.cam.y]; }
  hit(x, y) { const [u, v] = this.world(x, y); let b = -1, d = 1; this.P.forEach((p, i) => { const e = Math.hypot(p[0] - u, p[1] - v); if (e < d) { d = e; b = i; } }); return b; }

  hex(x, y, r) { const c = this.c; c.beginPath(); for (const [a, b] of CORNERS) c.lineTo(x + a * r, y + b * r); c.closePath(); }

  /** v: { game, lit (Set), path, target, pawns: [{ i, p, lift }], turn, time, weather } */
  draw(v) {
    const { c, d } = this, g = v.game, s = this.cam.s;
    c.setTransform(d, 0, 0, d, 0, 0);
    c.fillStyle = "#c3d8e0"; c.fillRect(0, 0, this.w, this.h);
    const seen = this.order.filter((i) => { const [x, y] = this.screen(this.P[i]); return x > -s * 1.5 && x < this.w + s * 1.5 && y > -s * 2.5 && y < this.h + s * 2.5; });
    // The paper's shadow, the sides, then the tops.
    c.fillStyle = "rgba(32,38,58,.16)";
    for (const i of seen) { const [x, y] = this.screen(this.P[i]); this.hex(x, y + s * 0.42, s * 1.06); c.fill(); }
    const look = (i) => { const k = g.map.cells[i].k; return k === "a" && g.weather === "frost" ? "ice" : k; };
    for (const i of seen) { const [x, y] = this.screen(this.P[i]); c.fillStyle = SIDE[look(i)]; this.hex(x, y + s * 0.2, s * 0.985); c.fill(); }
    for (const i of seen) {
      const [x, y] = this.screen(this.P[i]), k = look(i);
      c.fillStyle = TOP[k]; this.hex(x, y, s * 0.985); c.fill();
      c.strokeStyle = "rgba(255,255,255,.28)"; c.lineWidth = Math.max(1, s * 0.05); this.hex(x, y, s * 0.94); c.stroke();
    }
    this.seams(seen);
    for (const i of seen) this.land(i, look(i), g);
    if (v.lit) {
      const a = 0.88 + 0.12 * Math.sin(v.time * 4);
      for (const i of v.lit) { const [x, y] = this.screen(this.P[i]); c.fillStyle = `rgba(255,255,255,${0.05 + 0.1 * a})`; this.hex(x, y, s * 0.94); c.fill(); c.strokeStyle = "rgba(32,38,58,.6)"; c.lineWidth = s * 0.2; this.hex(x, y, s * 0.88); c.stroke(); c.strokeStyle = `rgba(255,255,255,${a})`; c.lineWidth = s * 0.12; this.hex(x, y, s * 0.88); c.stroke(); }
    }
    for (const i of seen) this.number(i, look(i), g);
    if (v.path) this.route(v.path, v.from);
    for (const p of v.pawns.slice().sort((a, b) => a.p[1] - b.p[1])) this.pawn(p, p.i === v.turn, v.time);
  }
  /** The edges where one tile ends and the next begins. */
  seams(seen) {
    const { c } = this, s = this.cam.s, cells = this.map.cells, set = new Set(seen);
    c.strokeStyle = "rgba(32,38,58,.5)"; c.lineWidth = Math.max(1.2, s * 0.07); c.lineCap = "round";
    c.beginPath();
    for (const i of seen) for (const j of cells[i].next) {
      if (j < i || cells[j].tile === cells[i].tile || !set.has(j)) continue;
      const a = this.P[i], b = this.P[j], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = (b[1] - a[1]) / Math.sqrt(3) / 2, dy = -(b[0] - a[0]) / Math.sqrt(3) / 2;
      c.moveTo(...this.screen([mx - dx, my - dy])); c.lineTo(...this.screen([mx + dx, my + dy]));
    }
    c.stroke();
  }
  land(i, k, g) {
    const { c } = this, s = this.cam.s, [x, y] = this.screen(this.P[i]), h = hash32(i, 77), need = g.cost(i), n = need ? need.c : 0, trod = g.trod[i];
    const poly = (pts, f) => { c.fillStyle = f; c.beginPath(); for (const [a, b] of pts) c.lineTo(x + a * s, y + b * s); c.closePath(); c.fill(); };
    const pic = (name, dx, dy, w, color) => { const im = sign(name, color, this.wake); if (im.complete) c.drawImage(im, x + (dx - w / 2) * s, y + (dy - w / 2) * s, w * s, w * s); };
    if (trod && !"sf".includes(k)) { // footprints
      c.fillStyle = k === "a" ? "rgba(255,255,255,.75)" : "rgba(255,244,214,.85)";
      for (let q = 0; q < 6; q++) { c.beginPath(); c.ellipse(x + (-0.55 + q * 0.22) * s, y + (0.62 + (q % 2 ? -0.09 : 0.03)) * s, s * 0.075, s * 0.05, 0, 0, 7); c.fill(); }
    }
    const spots = [[[0, -0.12]], [[-0.3, -0.08], [0.32, -0.2]], [[0, -0.4], [-0.4, 0], [0.38, -0.02]]][Math.min(3, Math.max(1, n)) - 1];
    if (k === "w") for (const [a, b] of spots) {
      poly([[a, b - 0.44], [a + 0.27, b + 0.02], [a - 0.27, b + 0.02]], "#23583f"); poly([[a, b - 0.22], [a + 0.33, b + 0.3], [a - 0.33, b + 0.3]], "#1c4a35");
      poly([[a, b - 0.44], [a, b + 0.3], [a - 0.33, b + 0.3], [a - 0.16, b + 0.02], [a - 0.27, b + 0.02]], "#2f7051");
    } else if (k === "r") for (const [a, b] of spots) {
      poly([[a, b - 0.4], [a + 0.36, b + 0.28], [a - 0.36, b + 0.28]], "#7f4e38"); poly([[a, b - 0.4], [a + 0.05, b + 0.28], [a - 0.36, b + 0.28]], "#a56b4d"); poly([[a, b - 0.4], [a + 0.12, b - 0.17], [a, b - 0.1], [a - 0.12, b - 0.17]], "#ecd9c6");
    } else if (k === "a") {
      c.strokeStyle = "rgba(255,255,255,.8)"; c.lineWidth = Math.max(1, s * 0.075); c.lineCap = "round";
      for (let q = 0; q < Math.min(3, n); q++) { const yy = y + ((n === 1 ? -0.1 : n === 2 ? -0.32 + q * 0.38 : -0.48 + q * 0.32)) * s, w = 0.42; c.beginPath(); c.moveTo(x - w * s, yy); for (let u = 0; u < 3; u++) c.quadraticCurveTo(x + (-w + (u + 0.5) * w * 2 / 3) * s, yy + (u % 2 ? 0.17 : -0.17) * s, x + (-w + (u + 1) * w * 2 / 3) * s, yy); c.stroke(); }
    } else if (k === "ice") {
      c.strokeStyle = "rgba(74,130,160,.55)"; c.lineWidth = Math.max(1, s * 0.045);
      c.beginPath(); c.moveTo(x - s * 0.5, y - s * 0.2); c.lineTo(x - s * 0.05, y); c.lineTo(x + s * 0.2, y - s * 0.4); c.moveTo(x - s * 0.05, y); c.lineTo(x + s * 0.15, y + s * 0.4); c.stroke();
    } else if (k === "x") {
      poly([[0.02, -0.98], [0.78, 0.42], [-0.76, 0.42]], "#454a61"); poly([[0.02, -0.98], [0.12, 0.42], [-0.76, 0.42]], "#747a93"); poly([[0.02, -0.98], [0.29, -0.48], [0.1, -0.34], [-0.04, -0.5], [-0.17, -0.34], [-0.27, -0.45]], "#fff");
    } else if (k === "m") {
      for (let q = 0; q < 3; q++) { const a = ((h >>> (q * 5)) % 100) / 100 - 0.5, b = ((h >>> (q * 5 + 3)) % 80) / 100 - 0.35; c.strokeStyle = "#8fa14e"; c.lineWidth = Math.max(1, s * 0.055); c.lineCap = "round"; c.beginPath(); c.moveTo(x + a * s - s * 0.07, y + b * s - s * 0.13); c.lineTo(x + a * s, y + b * s); c.lineTo(x + a * s + s * 0.09, y + b * s - s * 0.12); c.stroke(); }
      if (h % 3 === 0) { c.fillStyle = "#fff"; c.beginPath(); c.arc(x + 0.35 * s, y - 0.3 * s, s * 0.08, 0, 7); c.fill(); c.fillStyle = "#f0b429"; c.beginPath(); c.arc(x + 0.35 * s, y - 0.3 * s, s * 0.035, 0, 7); c.fill(); }
    } else if (k === "h") {
      poly([[-0.42, -0.1], [0.42, -0.1], [0.42, 0.42], [-0.42, 0.42]], "#8a4b2f"); poly([[-0.1, 0.06], [0.14, 0.06], [0.14, 0.42], [-0.1, 0.42]], "#ffd98a"); poly([[0, -0.68], [0.6, -0.06], [-0.6, -0.06]], "#d8412f"); poly([[0, -0.68], [0.12, -0.06], [-0.6, -0.06]], "#ee6a55");
    } else if (k === "s") { // the edge of an airmail envelope
      for (let q = 0; q < 6; q++) poly([[-0.6 + q * 0.2, 0.36], [-0.48 + q * 0.2, 0.36], [-0.54 + q * 0.2, 0.52], [-0.66 + q * 0.2, 0.52]], q % 2 ? "#3a6ea5" : "#d8412f");
      pic("leave", 0, -0.1, 0.72, "#3a6ea5");
    } else if (k === "f") {
      if (i === g.map.finish[0]) {
        poly([[-0.3, 0.42], [-0.2, -0.95], [0.2, -0.95], [0.3, 0.42]], "#fff"); poly([[-0.275, 0.1], [-0.25, -0.22], [0.25, -0.22], [0.275, 0.1]], "#d8412f"); poly([[-0.225, -0.55], [-0.205, -0.85], [0.205, -0.85], [0.225, -0.55]], "#d8412f");
        poly([[-0.17, -0.95], [-0.17, -1.22], [0.17, -1.22], [0.17, -0.95]], "#ffd257"); poly([[-0.26, -1.2], [0, -1.5], [0.26, -1.2]], INK);
      } else for (let q = 0; q < 6; q++) poly([[-0.6 + q * 0.2, -0.08], [-0.48 + q * 0.2, -0.08], [-0.54 + q * 0.2, 0.12], [-0.66 + q * 0.2, 0.12]], q % 2 ? "#3a6ea5" : "#d8412f");
    }
    if (g.boxes.has(i)) {
      const a = 0.4;
      c.fillStyle = "rgba(32,38,58,.35)"; c.fillRect(x - a * s, y - 0.42 * s + s * 0.09, 2 * a * s, 0.8 * s);
      c.fillStyle = "#e9c48f"; c.fillRect(x - a * s, y - 0.46 * s, 2 * a * s, 0.8 * s); c.strokeStyle = "#8d6330"; c.lineWidth = Math.max(1, s * 0.06); c.strokeRect(x - a * s, y - 0.46 * s, 2 * a * s, 0.8 * s);
      pic(g.boxes.get(i), 0, -0.06, 0.58, "#5b3a14");
    }
  }
  /** What a spot costs, red when the weather makes it worse. */
  number(i, k, g) {
    const { c } = this, s = this.cam.s, need = g.cost(i);
    if (s <= 15 || !need || !"war".includes(k)) return;
    const [x, y] = this.screen(this.P[i]), worse = need.c > Math.max(1, g.map.cells[i].c - g.trod[i]), r = s * 0.25;
    c.fillStyle = worse ? "#d8412f" : "#fffaf0"; c.beginPath(); c.arc(x, y + s * 0.58, r, 0, 7); c.fill();
    c.fillStyle = worse ? "#fff" : INK; c.font = `700 ${s * 0.4}px "Zilla Slab", serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(need.c, x, y + s * 0.6);
  }
  route(path, from) {
    const { c } = this, s = this.cam.s, pts = [this.P[from], ...path.map((i) => this.P[i])].map((p) => this.screen(p)), end = pts[pts.length - 1];
    c.lineJoin = c.lineCap = "round";
    for (const [w, f] of [[0.34, INK], [0.2, "#ffd257"]]) { c.strokeStyle = f; c.lineWidth = s * w; c.beginPath(); for (const p of pts) c.lineTo(...p); c.stroke(); }
    c.strokeStyle = INK; c.lineWidth = s * 0.2; this.hex(...end, s * 0.86); c.stroke(); c.strokeStyle = "#ffd257"; c.lineWidth = s * 0.12; c.stroke();
  }
  /** A courier: hat, coat, and a letter. The mark on the coat tells them apart without colour. */
  pawn({ i, p, lift = 0 }, mine, time) {
    const { c } = this, s = Math.max(this.cam.s, 17), [x, y0] = this.screen(p), y = y0 - (lift + (mine ? 0.05 * (1 + Math.sin(time * 5)) : 0)) * s;
    c.fillStyle = "rgba(20,24,40,.4)"; c.beginPath(); c.ellipse(x, y0 + s * 0.4, s * 0.42, s * 0.16, 0, 0, 7); c.fill();
    c.lineJoin = "round"; c.strokeStyle = "#fff"; c.lineWidth = s * 0.16;
    const body = () => { c.beginPath(); c.moveTo(x - s * 0.4, y + s * 0.42); c.quadraticCurveTo(x - s * 0.34, y - s * 0.3, x, y - s * 0.34); c.quadraticCurveTo(x + s * 0.34, y - s * 0.3, x + s * 0.4, y + s * 0.42); c.closePath(); };
    const head = () => { c.beginPath(); c.arc(x, y - s * 0.52, s * 0.25, 0, 7); }, hat = () => { c.beginPath(); c.moveTo(x - s * 0.34, y - s * 0.56); c.quadraticCurveTo(x, y - s * 1.12, x + s * 0.34, y - s * 0.56); c.closePath(); };
    body(); c.stroke(); head(); c.stroke(); hat(); c.stroke();
    c.fillStyle = COLORS[i]; body(); c.fill(); c.fillStyle = "#f3cfa8"; head(); c.fill(); c.fillStyle = DARK[i]; hat(); c.fill();
    c.fillStyle = "#fff"; mark(c, i, x, y + s * 0.12, s * 0.17);
  }
}
/** Circle, triangle, square, star. */
export function mark(c, i, x, y, r) {
  c.beginPath();
  if (i === 0) c.arc(x, y, r, 0, 7);
  else { const n = [0, 3, 4, 10][i]; for (let k = 0; k < n; k++) { const a = (k / n) * Math.PI * 2 - Math.PI / 2 + (i === 2 ? Math.PI / 4 : 0), q = i === 3 && k % 2 ? r * 0.55 : r * 1.25; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } c.closePath(); }
  c.fill();
}
/** The same mark for the race line on top. */
export const badge = (i) => `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="${COLORS[i]}" stroke="#fff" stroke-width="2"/>${['<circle cx="12" cy="12" r="4" fill="#fff"/>', '<path d="M12 6.500l5 8.800H7z" fill="#fff"/>', '<path d="M8 8h8v8H8z" fill="#fff"/>', '<path d="M12 5.500l1.900 4.200 4.600.500-3.400 3 1 4.500-4.100-2.300-4.100 2.300 1-4.500-3.400-3 4.600-.500z" fill="#fff"/>'][i]}</svg>`;
