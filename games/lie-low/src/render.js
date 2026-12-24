// Draws the country, you, the hunters' cars and the traces. The paper map (sea, land, roads, railway, towns,
// names) is drawn once per size and theme and kept; what changes goes on top. Themes: "paper" while you
// play, "room" (the hunters' control room) when you watch the hunt back.
import { rng, hash32 } from "./rng.js";

const TAU = Math.PI * 2;
const THEME = {
  paper: { sea: "#a9cfe0", wave: "rgba(255,255,255,.5)", land: "#efe6cd", edge: "#8fa9ab", wood: "#d5ddb0", road: "#ffffff", roadEdge: "#b9ab88", rail: "#5a5f6b", town: "#ffffff", ring: "#1c2433", name: "#1c2433", halo: "#f4ecd8" },
  room: { sea: "#0a101a", wave: "rgba(120,150,200,.10)", land: "#172234", edge: "#32445f", wood: "#1a283b", road: "#2f4160", roadEdge: "#22304a", rail: "#3d4d69", town: "#22304a", ring: "#8ea3c7", name: "#c4d0e6", halo: "#121b2a" },
};
const FONT = '"Barlow Semi Condensed", system-ui, sans-serif';

export class Renderer {
  constructor(cv) { this.cv = cv; this.c = cv.getContext("2d"); this.base = null; this.key = ""; }
  setMap(map) { this.map = map; this.key = ""; }
  layout() {
    const r = this.cv.parentElement.getBoundingClientRect(), dpr = Math.min(3, window.devicePixelRatio || 1);
    this.w = Math.max(1, r.width); this.h = Math.max(1, r.height); this.dpr = dpr; this.left = r.left; this.top = r.top;
    this.cv.width = Math.round(this.w * dpr); this.cv.height = Math.round(this.h * dpr);
    if (!this.map) return;
    const m = this.map;
    this.k = Math.min(this.w / m.w, (this.h - 20) / m.h); // room above for the pin of a town at the top
    this.ox = (this.w - m.w * this.k) / 2; this.oy = 20 + (this.h - 20 - m.h * this.k) / 2;
    this.key = "";
  }
  X(x) { return this.ox + x * this.k; }
  Y(y) { return this.oy + y * this.k; }
  at(i) { const t = this.map.towns[i]; return [this.X(t.x), this.Y(t.y)]; }
  /** The town under a finger (page point), or −1. */
  hit(px, py) {
    let best = -1, bd = 34 * 34;
    this.map.towns.forEach((t, i) => { const d = (this.X(t.x) + this.left - px) ** 2 + (this.Y(t.y) + this.top - py) ** 2; if (d < bd) { bd = d; best = i; } });
    return best;
  }

  // ---- The map itself ---------------------------------------------------------------------------------------
  drawBase(theme) {
    const key = [theme, this.map.seed, this.cv.width, this.cv.height, document.fonts ? document.fonts.status : ""].join();
    if (key === this.key) return;
    this.key = key;
    const T = THEME[theme], m = this.map, b = (this.base ??= document.createElement("canvas"));
    b.width = this.cv.width; b.height = this.cv.height;
    const c = b.getContext("2d"), k = this.k, R = rng(hash32("lie-low decor", m.seed));
    c.scale(this.dpr, this.dpr);
    c.fillStyle = T.sea; c.fillRect(0, 0, this.w, this.h);
    c.strokeStyle = T.wave; c.lineWidth = 1.2; c.lineCap = "round";
    for (let i = 0; i < 26; i++) { const x = R.float() * Math.max(30, this.X(16)), y = R.float() * this.h; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 5, y - 4, x + 10, y); c.quadraticCurveTo(x + 15, y + 4, x + 20, y); c.stroke(); }
    const coast = () => { c.beginPath(); c.moveTo(this.w + 9, -9); for (let y = -6; y <= m.h + 6; y += 1.5) c.lineTo(this.X(m.coastAt(y)), this.Y(y)); c.lineTo(this.X(m.coastAt(m.h)), this.h + 9); c.lineTo(this.w + 9, this.h + 9); c.closePath(); };
    // The land runs on past the map's top edge when the screen is taller.
    c.save(); coast(); c.fillStyle = T.land; c.fill(); c.strokeStyle = T.edge; c.lineWidth = 2; c.stroke(); c.clip();
    c.fillStyle = T.wood;
    for (let i = 0; i < 9; i++) { const x = this.X(25 + R.float() * 75), y = R.float() * this.h; for (let j = 0; j < 5; j++) { c.beginPath(); c.arc(x + (R.float() - 0.5) * 11 * k, y + (R.float() - 0.5) * 8 * k, (2.4 + R.float() * 3) * k, 0, TAU); c.fill(); } }
    c.restore();
    const line = ([a, z]) => { c.beginPath(); c.moveTo(...this.at(a)); c.lineTo(...this.at(z)); };
    c.strokeStyle = T.roadEdge; c.lineWidth = 6; for (const e of m.roads) { line(e); c.stroke(); }
    c.strokeStyle = T.road; c.lineWidth = 3.6; for (const e of m.roads) { line(e); c.stroke(); }
    // Railway: a dark line with light dashes, bent a little aside so it never hides a road.
    for (const e of m.rails) { this.railLine(c, e); c.strokeStyle = T.rail; c.lineWidth = 4; c.stroke(); c.strokeStyle = theme === "paper" ? "#fff" : T.land; c.lineWidth = 2; c.setLineDash([6, 6]); c.lineCap = "butt"; c.stroke(); c.setLineDash([]); c.lineCap = "round"; }
    this.labels = [];
    m.towns.forEach((t, i) => this.drawTown(c, t, i, T, theme));
  }
  railBend(a, z) { const [x0, y0] = this.at(a), [x1, y1] = this.at(z), f = a < z ? 1 : -1; return [(x0 + x1) / 2 + (y1 - y0) * 0.12 * f, (y0 + y1) / 2 - (x1 - x0) * 0.12 * f]; }
  railLine(c, [a, z]) { c.beginPath(); c.moveTo(...this.at(a)); c.quadraticCurveTo(...this.railBend(a, z), ...this.at(z)); }
  drawTown(c, t, i, T, theme) {
    const [x, y] = this.at(i);
    c.lineWidth = 2; c.strokeStyle = T.ring; c.fillStyle = T.town;
    c.beginPath();
    if (t.station) c.roundRect(x - 7.5, y - 7.5, 15, 15, 3); else c.arc(x, y, t.harbour ? 9 : 6, 0, TAU);
    if (t.station && theme === "paper") c.fillStyle = "#ffc917";
    if (t.harbour) c.fillStyle = theme === "paper" ? "#17459b" : "#22304a";
    c.fill(); c.stroke();
    if (t.harbour) { c.strokeStyle = "#fff"; c.lineWidth = 1.6; c.beginPath(); c.arc(x, y - 3.6, 1.5, 0, TAU); c.moveTo(x, y - 2); c.lineTo(x, y + 4.8); c.moveTo(x - 2.4, y - 0.4); c.lineTo(x + 2.4, y - 0.4); c.moveTo(x - 4.4, y + 1.6); c.quadraticCurveTo(x - 3.6, y + 4.8, x, y + 4.8); c.quadraticCurveTo(x + 3.6, y + 4.8, x + 4.4, y + 1.6); c.stroke(); }
    // Name below, with what's there in front of it.
    c.font = `600 12.5px ${FONT}`; c.textBaseline = "middle"; c.textAlign = "left"; c.lineJoin = "round";
    const extra = (t.machine && !t.harbour && !t.station ? 11 : 0) + (t.friend ? 12 : 0), w = c.measureText(t.name).width + extra;
    let tx = Math.max(4, Math.min(this.w - w - 4, x - w / 2)); 
    // Below the town, or above it when another name is already there.
    const free = (yy) => !this.labels.some((l) => tx < l.x + l.w + 3 && l.x < tx + w + 3 && Math.abs(l.y - yy) < 13);
    const ty = free(y + 17) || !free(y - 17) ? y + 17 : y - 17;
    this.labels.push({ x: tx, y: ty, w });
    if (t.friend) { c.fillStyle = theme === "paper" ? "#c8321f" : "#ff9a86"; const hx = tx + 5, hy = ty; c.beginPath(); c.moveTo(hx, hy + 4.4); c.bezierCurveTo(hx - 8, hy - 1.5, hx - 3.5, hy - 7, hx, hy - 2.4); c.bezierCurveTo(hx + 3.5, hy - 7, hx + 8, hy - 1.5, hx, hy + 4.4); c.fill(); tx += 12; }
    const text = (s, px, col) => { c.strokeStyle = T.halo; c.lineWidth = 3.4; c.strokeText(s, px, ty); c.fillStyle = col; c.fillText(s, px, ty); };
    if (t.machine && !t.harbour && !t.station) { c.font = `800 12.5px ${FONT}`; text("€", tx, theme === "paper" ? "#1d6b36" : "#8fe388"); tx += 11; c.font = `600 12.5px ${FONT}`; }
    text(t.name, tx, T.name);
  }

  // ---- On top --------------------------------------------------------------------------------------------------
  /** A point `f` (0..1) along a list of towns; by rail when `rail`. */
  along(path, f, rail) {
    if (path.length < 2) return this.at(path[0]);
    const p = Math.min(0.99999, Math.max(0, f)) * (path.length - 1), i = Math.floor(p), u = p - i, a = this.at(path[i]), z = this.at(path[i + 1]);
    if (!rail) return [a[0] + (z[0] - a[0]) * u, a[1] + (z[1] - a[1]) * u];
    const b = this.railBend(path[i], path[i + 1]), v = 1 - u;
    return [v * v * a[0] + 2 * v * u * b[0] + u * u * z[0], v * v * a[1] + 2 * v * u * b[1] + u * u * z[1]];
  }
  car(c, x, y, { ghost = false, light = false, n = 0 } = {}) {
    c.save(); c.translate(x, y); if (ghost) c.globalAlpha = 0.42;
    c.fillStyle = light ? "#ffffff" : "#1c2433"; c.strokeStyle = light ? "#0d1420" : "#fff"; c.lineWidth = 2;
    c.beginPath(); c.roundRect(-13, -7, 26, 13, 4); c.stroke(); c.fill();
    c.fillStyle = light ? "#6e84ab" : "#8fb4e8"; c.beginPath(); c.roundRect(3, -4.5, 7, 5, 1.5); c.fill(); c.beginPath(); c.roundRect(-9.5, -4.5, 9, 5, 1.5); c.fill();
    c.fillStyle = light ? "#0d1420" : "#000"; for (const wx of [-7, 7]) { c.beginPath(); c.arc(wx, 6.5, 3.2, 0, TAU); c.fill(); c.stroke(); }
    if (!ghost) { c.fillStyle = n % 2 ? "#3c82ff" : "#ff3b22"; c.beginPath(); c.arc(0, -8.5, 2.6, 0, TAU); c.fill(); }
    c.restore();
  }
  you(c, x, y, pulse, col = "#e4572e") {
    c.strokeStyle = col; c.globalAlpha = 0.55 * (1 - pulse); c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9 + pulse * 15, 0, TAU); c.stroke(); c.globalAlpha = 1;
    c.fillStyle = col; c.strokeStyle = "#fff"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(x, y + 1); c.bezierCurveTo(x - 4, y - 7, x - 11, y - 11, x - 11, y - 19); c.arc(x, y - 19, 11, Math.PI, 0); c.bezierCurveTo(x + 11, y - 11, x + 4, y - 7, x, y + 1); c.stroke(); c.fill();
    c.fillStyle = "#fff"; c.beginPath(); c.arc(x, y - 21.5, 3.3, 0, TAU); c.fill(); c.beginPath(); c.arc(x, y - 13.5, 5, Math.PI, 0); c.fill();
  }
  flag(c, x, y, known) {
    c.strokeStyle = "#1c2433"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - 19); c.stroke();
    c.fillStyle = known ? "#c8321f" : "#fff"; c.lineWidth = 1.2; c.beginPath(); c.moveTo(x, y - 19); c.lineTo(x + 12, y - 15); c.lineTo(x, y - 11); c.closePath(); c.fill(); c.stroke();
  }
  start(theme) { this.drawBase(theme); const c = this.c; c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(this.base, 0, 0); c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0); c.lineCap = "round"; return c; }

  /** While playing. v: { game, sel, time, anim: { rec, f, cars } | null, belief } */
  play(v) {
    const c = this.start("paper"), g = v.game, m = g.map, A = v.anim;
    if (v.belief) this.heat(c, v.belief, 0.5);
    if (g.announced) { const [x, y] = this.at(g.boat); c.strokeStyle = "#ffc917"; c.lineWidth = 5; c.beginPath(); c.arc(x, y, 15, 0, TAU); c.stroke(); c.strokeStyle = "#17459b"; c.lineWidth = 1.5; c.beginPath(); c.arc(x, y, 18, 0, TAU); c.stroke(); }
    if (!A && g.status === "play") {
      c.strokeStyle = "#e4572e"; c.lineWidth = 4;
      for (const n of m.next[g.town]) { c.beginPath(); c.moveTo(...this.at(g.town)); c.lineTo(...this.at(n)); c.stroke(); this.dot(c, n); }
    }
    if (v.sel >= 0) { const [x, y] = this.at(v.sel); c.strokeStyle = "#17459b"; c.lineWidth = 3.5; c.setLineDash([6, 5]); c.lineDashOffset = -v.time * 12; c.beginPath(); c.arc(x, y, 20, 0, TAU); c.stroke(); c.setLineDash([]); }
    // Part of the day: dusk and night fall over the paper.
    const part = (A ? A.rec.slot : g.slot) % 4;
    if (part >= 2) { c.fillStyle = part === 3 ? "rgba(18,30,78,.38)" : "rgba(214,110,40,.16)"; c.fillRect(0, 0, this.w, this.h); }
    const flags = {};
    for (const t of g.traces) if (!t.hidden && t.at >= g.slot - 5) flags[t.town] = flags[t.town] || t.known <= g.slot;
    for (const i in flags) { const [x, y] = this.at(+i); this.flag(c, x + 8, y - 4, flags[i]); }
    const seen = A ? A.cars : v.belief ? g.teams.map((_, i) => i) : g.sees().map((t) => t.i);
    for (const i in g.lastSeen) if (!seen.includes(+i) && g.slot - g.lastSeen[i].slot < 8) { const [x, y] = this.at(g.lastSeen[i].at); this.car(c, x - 15, y - 13, { ghost: true }); }
    const spot = this.parking();
    for (const i of seen) {
      const [x, y] = A ? this.along(A.rec.teams[i].path, A.f) : this.at(g.teams[i].at), [dx, dy] = spot(A ? -1 : g.teams[i].at);
      this.car(c, x - 17 + dx, y - 12 + dy, { n: i + Math.floor(v.time * 4) });
    }
    const p = A ? this.along(A.rec.move.path || [A.rec.from, A.rec.to], A.f, A.rec.move.do === "train") : this.at(g.town);
    this.you(c, p[0], p[1], (v.time * 0.7) % 1);
  }
  /** Cars in the same town stand next to each other. */
  parking() { const n = {}; return (i) => { const k = (n[i] = (n[i] ?? -1) + 1); return [0, -k * 17]; }; }
  dot(c, i) { const [x, y] = this.at(i); c.save(); c.lineWidth = 3; c.beginPath(); c.arc(x, y, 11, 0, TAU); c.stroke(); c.restore(); }
  heat(c, b, a = 1) {
    b.forEach((p, i) => {
      if (p < 0.012) return;
      const [x, y] = this.at(i), r = 14 + Math.sqrt(p) * 46, g = c.createRadialGradient(x, y, 2, x, y, r), s = Math.min(1, 0.25 + p * 1.6) * a;
      g.addColorStop(0, `rgba(255,70,40,${s})`); g.addColorStop(0.55, `rgba(255,70,40,${s * 0.5})`); g.addColorStop(1, "rgba(255,70,40,0)");
      c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    });
  }
  /** The hunt, watched back. v: { game, n: record, f: 0..1 within it, time } */
  replay(v) {
    const c = this.start("room"), H = v.game.history, r = H[v.n];
    this.heat(c, r.belief);
    c.strokeStyle = "rgba(143,227,136,.55)"; c.lineWidth = 3; c.setLineDash([2, 7]);
    for (const h of H.slice(0, v.n)) {
      const rail = h.move.do === "train", path = rail ? h.move.path : [h.from, h.to], q = h.end !== undefined ? [h.to, h.end] : null;
      for (const p of [path, q]) if (p) for (let i = 0; i + 1 < p.length; i++) { if (p[i] === p[i + 1]) continue; if (rail && p === path) this.railLine(c, [p[i], p[i + 1]]); else { c.beginPath(); c.moveTo(...this.at(p[i])); c.lineTo(...this.at(p[i + 1])); } c.stroke(); }
    }
    c.setLineDash([]);
    for (const t of r.news) if (!t.hidden) { const [x, y] = this.at(t.town); c.strokeStyle = t.fake ? "#ffc917" : "#ff9a86"; c.lineWidth = 2.5; c.beginPath(); c.arc(x, y, 12 + ((v.time * 1.2) % 1) * 14, 0, TAU); c.stroke(); }
    const spot = this.parking();
    r.teams.forEach((t, i) => { const [x, y] = this.along(t.path, v.f), [dx, dy] = spot(v.f >= 1 ? t.path[t.path.length - 1] : "m" + i); this.car(c, x - 17 + dx, y - 12 + dy, { light: true, n: i + Math.floor(v.time * 4) }); });
    const p = this.along(r.move.path || [r.from, r.to], v.f, r.move.do === "train");
    this.you(c, p[0], p[1], (v.time * 0.7) % 1, "#3fae52");
  }
}
