// The map on the screen, in two layers: the land in 3D (world.js, models from Blender) and on top of it a sharp 2D layer with
// what you have to read: what a spot costs and what's in a parcel. The 3D part comes in after the lobby is up; until
// then, or on a phone that can't do 3D, the spots are flat colours and everything still works.
import { Camera, TOP } from "./camera.js";
import { SIGNS } from "./animals.js";

export const COLORS = ["#d8412f", "#f0b429", "#7a4fc0", "#16869a"]; // you, and the others
const FLAT = { m: "#a9d05a", w: "#3f8460", a: "#3d9fd0", r: "#d9a578", x: "#6d7391", h: "#e0705c", s: "#f0dfba", f: "#f0dfba", ice: "#d5eef7" };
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
/** What a spot looks like now. */
export const look = (g, i) => { const k = g.map.cells[i].k; return k === "a" && g.weather === "frost" ? "ice" : k; };

export class Renderer extends Camera {
  /** canvas: the 3D land; ink: the layer on top; wake: ask for a new frame. */
  constructor(canvas, ink, wake) {
    super();
    this.cv = canvas; this.ink = ink; this.c = ink.getContext("2d"); this.wake = wake; this.land = null; this.quality = 2; this.still = false;
    this.ready = import("./world.js").then((m) => m.World.load(canvas)).then((w) => { this.land = w; w.size(this.w, this.h, this.ratio); wake(); return true; }, (e) => { console.warn("Wildpost without 3D: " + e.message); wake(); return false; });
  }
  get ratio() { return Math.min(devicePixelRatio || 1, this.quality); }
  layout() {
    const r = this.cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 3);
    this.left = r.left; this.top = r.top; this.d = d;
    this.ink.width = Math.round(r.width * d); this.ink.height = Math.round(r.height * d);
    this.size(r.width, r.height);
    if (this.land && r.width && r.height) this.land.size(r.width, r.height, this.ratio);
  }
  /** Can't keep up: fewer pixels first, then no shadows, and at last nothing moves by itself any more. gap: seconds per frame. */
  slower(gap) {
    if (!this.land || this.still) return;
    if (gap > 0.09 && this.quality > 1) { this.quality = 1; this.land.plain(); }
    else if (this.quality > 1) this.quality = this.quality > 1.5 ? 1.5 : 1;
    else if (this.land.shades) this.land.plain();
    else this.still = true;
    this.land.size(this.w, this.h, this.ratio);
  }

  /** v: { game, lit (spots), path, from, pawns: [{ i, p, lift }], crew (world.js), note: { p, n, k: 0 to 1 }, turn, time, dt } */
  draw(v) {
    const { c, d } = this, g = v.game;
    if (this.land) this.land.draw(v, this);
    c.setTransform(d, 0, 0, d, 0, 0);
    c.clearRect(0, 0, this.w, this.h);
    if (!this.land) this.flat(v);
    const s = this.cam.s;
    for (let i = 0; i < this.P.length; i++) {
      const [x, y] = this.screen(this.P[i]);
      if (x < -s * 2 || x > this.w + s * 2 || y < -s * 2 || y > this.h + s * 2) continue;
      if (g.boxes.has(i)) this.parcel(i, g.boxes.get(i));
      this.number(i, look(g, i), g);
    }
    if (v.note) this.berries(v.note);
  }
  /** What a spot costs, red when the weather makes it worse. */
  number(i, k, g) {
    const { c } = this, need = g.cost(i);
    if (this.cam.s <= 15 || !need || !"war".includes(k)) return;
    const [x, y, s] = this.project(this.P[i][0], this.P[i][1] + 0.62, TOP[k]), worse = need.c > Math.max(1, g.map.cells[i].c - g.trod[i]), r = Math.max(7.5, s * 0.25);
    c.fillStyle = "rgba(20,26,46,.35)"; c.beginPath(); c.arc(x, y + r * 0.14, r * 1.1, 0, 7); c.fill();
    c.fillStyle = worse ? "#d8412f" : "#fffaf0"; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
    c.fillStyle = worse ? "#fff" : INK; c.font = `700 ${r * 1.6}px "Zilla Slab", serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(need.c, x, y + r * 0.08);
  }
  /** The label on a parcel says what's in it. */
  parcel(i, what) {
    const { c } = this, [x, y, s] = this.project(this.P[i][0], this.P[i][1] - 0.02, TOP[this.map.cells[i].k] + 0.4), w = Math.max(15, s * 0.56), im = sign(what, "#5b3a14", this.wake);
    c.fillStyle = "rgba(20,26,46,.35)"; c.beginPath(); c.roundRect(x - w / 2 - 1, y - w / 2, w + 2, w + 2, w * 0.2); c.fill();
    c.fillStyle = "#fff6e0"; c.beginPath(); c.roundRect(x - w / 2, y - w / 2, w, w, w * 0.18); c.fill();
    if (im.complete) c.drawImage(im, x - w * 0.41, y - w * 0.41, w * 0.82, w * 0.82);
  }

  /** Berries found: they float up from the courier. */
  berries({ p, n, k }) {
    const { c } = this, [x, y, s] = this.project(p[0], p[1], 1.5 + k * 0.7), w = Math.max(20, s * 0.62), im = sign("berry", "#ffffff", this.wake);
    c.globalAlpha = Math.min(1, k * 8, (1 - k) * 4);
    c.fillStyle = "#8c2f55"; c.beginPath(); c.roundRect(x - w, y - w / 2, w * 2, w, w / 2); c.fill();
    c.fillStyle = "#fff"; c.font = `700 ${w * 0.76}px "Zilla Slab", serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("+" + n, x - w * 0.38, y + w * 0.04);
    if (im.complete) c.drawImage(im, x + w * 0.08, y - w * 0.36, w * 0.72, w * 0.72);
    c.globalAlpha = 1;
  }

  // ---- Without 3D ---------------------------------------------------------------------------------------------
  hex(i, r) { const { c } = this, [x, y] = this.P[i]; c.beginPath(); for (const [a, b] of CORNERS) { const q = this.project(x + a * r, y + b * r); c.lineTo(q[0], q[1]); } c.closePath(); }
  flat(v) {
    const { c } = this, s = this.cam.s, line = (i, r, w, f) => { this.hex(i, r); c.strokeStyle = f; c.lineWidth = s * w; c.stroke(); };
    c.fillStyle = "#7cc9de"; c.fillRect(0, 0, this.w, this.h);
    for (let i = 0; i < this.P.length; i++) { this.hex(i, 0.97); c.fillStyle = FLAT[look(v.game, i)]; c.fill(); }
    for (const i of v.lit || []) line(i, 0.88, 0.1, "#fff");
    if (v.path) {
      c.lineJoin = c.lineCap = "round"; c.strokeStyle = "#ffd257"; c.lineWidth = s * 0.2; c.beginPath();
      for (const i of [v.from, ...v.path]) { const q = this.screen(this.P[i]); c.lineTo(q[0], q[1]); } c.stroke();
      line(v.path[v.path.length - 1], 0.88, 0.14, "#ffd257");
    }
    for (const { i, p, lift = 0 } of v.pawns) { const [x, y] = this.project(p[0], p[1], 0.7 + lift), r = Math.max(9, s * 0.4); c.fillStyle = "#fff"; c.beginPath(); c.arc(x, y, r * 1.15, 0, 7); c.fill(); c.fillStyle = COLORS[i]; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.fillStyle = "#fff"; mark(c, i, x, y, r * 0.42); }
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
