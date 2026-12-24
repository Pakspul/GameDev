// Freightown: simple toy pieces made in code: containers, logs, heaps, silos, tanks, a gantry crane, the farmyard.
// Few triangles each. They share the material of the Blender models, so a `paint` part takes a colour per copy.
import { THREE, lin } from "./kit.js";

class Prop {
  constructor() { this.p = []; this.n = []; this.c = []; this.k = []; }
  tri(a, b, c, col, kind) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; for (const q of [a, b, c]) { this.p.push(...q); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.c.push(col.r, col.g, col.b); this.k.push(...kind); } }
  quad(a, b, c, d, col, kind) { this.tri(a, b, c, col, kind); this.tri(a, c, d, col, kind); }
  /** col: a colour, "paint" (each copy's own), or "window" (lights up at night). */
  look(col) { return col === "paint" ? [lin("#ffffff"), [1, 0, 0]] : col === "window" ? [lin("#7fb2c9"), [0, 1, 0]] : [lin(col), [0, 0, 0]]; }
  box(x0, y0, z0, x1, y1, z1, col) {
    const [c, k] = this.look(col), P = (i, j, l) => [i ? x1 : x0, j ? y1 : y0, l ? z1 : z0];
    this.quad(P(0, 1, 0), P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), c, k); this.quad(P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1), c, k); this.quad(P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0), c, k); this.quad(P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), c, k); this.quad(P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0), c, k); return this;
  }
  /** Round, from radius r0 at the bottom to r1 at the top. axis "y", or "x" for lying down. */
  cyl(x, y, z, r0, r1, h, col, seg = 12, axis = "y") {
    const [c, k] = this.look(col), P = (a, r, t) => { const u = Math.cos(a) * r, v = Math.sin(a) * r; return axis === "y" ? [x + u, y + t, z + v] : [x + t, y + u, z + v]; };
    for (let i = 0; i < seg; i++) { const a = i / seg * 2 * Math.PI, b = (i + 1) / seg * 2 * Math.PI, f = axis === "y"; const A = P(a, r0, 0), B = P(b, r0, 0), C = P(b, r1, h), D = P(a, r1, h); if (f) { this.quad(B, A, D, C, c, k); if (r1 > 0.01) this.tri(P(0, 0, h), C, D, c, k); } else { this.quad(A, B, C, D, c, k); this.tri(P(0, 0, h), D, C, c, k); this.tri(P(0, 0, 0), B, A, c, k); } } return this;
  }
  /** A saddle roof over a box: the ridge runs along x. */
  gable(x0, z0, x1, z1, y, h, col, wall, over = 0.18) {
    const [c, k] = this.look(col), [w, kw] = this.look(wall), m = (z0 + z1) / 2, a = x0 - over, b = x1 + over, p = z0 - over, q = z1 + over, e = y - over * h / ((z1 - z0) / 2);
    this.quad([a, e, q], [b, e, q], [b, y + h, m], [a, y + h, m], c, k); this.quad([b, e, p], [a, e, p], [a, y + h, m], [b, y + h, m], c, k); this.tri([x1, y, z1], [x1, y, z0], [x1, y + h, m], w, kw); this.tri([x0, y, z0], [x0, y, z1], [x0, y + h, m], w, kw); return this;
  }
  done() { const g = new THREE.BufferGeometry(), f = (n, a) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, 3)); f("position", this.p); f("normal", this.n); f("color", this.c); f("aKind", this.k); g.computeBoundingBox(); g.computeBoundingSphere(); return g; }
}

/** { name: geometry }, to add to the models from Blender. */
export function props() {
  const o = {}, make = (name, f) => { const p = new Prop(); f(p); o[name] = p.done(); };
  make("plot", (p) => p.box(-0.5, 0, -0.5, 0.5, 0.05, 0.5, "paint")); make("post", (p) => { p.box(-0.05, 0, -0.05, 0.05, 1.1, 0.05, "#6a5138"); p.box(-0.5, 0.62, 0.05, 0.5, 1.2, 0.12, "paint"); }); make("rock", (p) => p.cyl(0, -0.05, 0, 0.62, 0.3, 0.5, "paint", 6));
  make("box", (p) => { p.box(-0.88, 0, -0.33, 0.88, 0.62, 0.33, "paint"); for (const x of [-0.89, 0.83]) p.box(x, 0, -0.34, x + 0.06, 0.63, 0.34, "#4a4f55"); });
  make("log", (p) => p.cyl(-1.35, 0.17, 0, 0.17, 0.17, 2.7, "paint", 7, "x"));
  make("heap", (p) => { p.cyl(0, 0, 0, 1.6, 0.9, 0.75, "paint", 9).cyl(0, 0.75, 0, 0.9, 0.12, 0.62, "paint", 9); });
  make("bunker", (p) => { p.box(-1.95, 0, -1.6, 1.95, 0.85, -1.45, "#b9b6ab"); for (const x of [-1.95, 1.8]) p.box(x, 0, -1.6, x + 0.15, 0.85, 1.5, "#b9b6ab"); });
  make("tank", (p) => { p.cyl(0, 0, 0, 1.55, 1.55, 2, "#e4e3dc", 18); p.cyl(0, 1.5, 0, 1.57, 1.57, 0.2, "#c9503f", 18); p.box(1.5, 0, -0.12, 1.66, 2.1, 0.12, "#7b858d"); });
  make("tank_top", (p) => p.cyl(0, 0, 0, 1.4, 1.4, 0.06, "paint", 18));
  make("silo", (p) => { for (const x of [-0.92, 0.92]) { p.cyl(x, 0, 0, 0.82, 0.82, 3.1, "#dfe2e0", 12).cyl(x, 3.1, 0, 0.86, 0.1, 0.6, "#8fa0ab", 12); p.box(x - 0.13, 0.3, 0.78, x + 0.13, 2.9, 0.84, "#39424a"); } p.box(-0.5, 3.4, -0.12, 0.5, 3.62, 0.12, "#e0a92f"); });
  make("level", (p) => p.box(-0.1, 0, 0, 0.1, 1, 0.06, "paint"));
  // A crane over the storage: it rides along it on two rails (z is across).
  make("gantry", (p) => { for (const z of [-2.2, 2.2]) { for (const x of [-0.8, 0.8]) p.box(x - 0.09, 0, z - 0.09, x + 0.09, 3.9, z + 0.09, "#efb62f"); p.box(-1, 0, z - 0.14, 1, 0.22, z + 0.14, "#4a4f55"); p.box(-0.9, 1.9, z - 0.06, 0.9, 2.02, z + 0.06, "#efb62f"); } for (const x of [-0.8, 0.8]) p.box(x - 0.12, 3.9, -2.9, x + 0.12, 4.2, 2.9, "#efb62f"); });
  make("trolley", (p) => { p.box(-0.95, 4.2, -0.35, 0.95, 4.5, 0.35, "#4a4f55"); p.box(-0.03, 1.9, -0.03, 0.03, 4.2, 0.03, "#39424a"); p.box(-0.7, 1.75, -0.25, 0.7, 1.9, 0.25, "#c9503f"); });
  make("canopy", (p) => { for (const x of [-1.9, 1.9]) p.box(x - 0.07, 0.3, -0.07, x + 0.07, 1.9, 0.07, "#4a4f55"); p.box(-2.1, 1.9, -0.72, 2.1, 2.02, 0.72, "paint"); });
  make("office", (p) => { p.box(-1.7, 0, -1.3, 1.7, 1.75, 1.3, "#b8664b"); p.gable(-1.7, -1.3, 1.7, 1.3, 1.75, 0.95, "#5d6b78", "#b8664b"); for (const x of [-1.1, 0.05, 1.2]) { p.box(x - 0.28, 0.65, 1.3, x + 0.28, 1.3, 1.33, "window"); p.box(x - 0.28, 0.65, -1.33, x + 0.28, 1.3, -1.3, "window"); } p.box(-0.55, 1.6, 0.8, 0.55, 3, 1.4, "#efe9db"); p.gable(-0.55, 0.8, 0.55, 1.4, 3, 0.4, "#5d6b78", "#efe9db", 0.08); p.box(-0.25, 2.25, 1.4, 0.25, 2.75, 1.43, "window"); });
  make("buffer", (p) => { p.box(-0.45, 0.25, -0.12, 0.45, 0.6, 0.12, "#c9503f"); for (const x of [-0.32, 0.32]) p.box(x - 0.06, 0, -0.1, x + 0.06, 0.3, 0.1, "#4a4f55"); });
  make("signal", (p) => { p.box(-0.04, 0, -0.04, 0.04, 1.7, 0.04, "#4a4f55"); p.box(-0.12, 1.2, -0.06, 0.12, 1.75, 0.08, "#22282d"); });
  make("light", (p) => { p.box(-0.035, 0, -0.035, 0.035, 1.25, 0.035, "#3a4148"); p.box(-0.1, 1.05, -0.05, 0.1, 1.5, 0.07, "#22282d"); });
  make("bulb", (p) => p.box(-0.065, -0.065, 0.07, 0.065, 0.065, 0.1, "paint"));
  // The yard of a farm: a barn, a house, a silo. Its fields you paint yourself.
  make("farmyard", (p) => {
    p.box(-4.4, 0, -3.9, 4.4, 0.05, 3.9, "#d8c79b"); p.box(-3.9, 0, -3.3, 0.3, 1.9, -0.2, "paint"); p.gable(-3.9, -3.3, 0.3, -0.2, 1.9, 1.5, "#6d7985", "paint"); p.box(-2.6, 0, -0.2, -1, 1.5, -0.16, "#f3eee2"); p.box(-2.5, 0, -0.17, -1.1, 1.4, -0.13, "#8d3a2f"); p.box(-1.83, 0, -0.16, -1.77, 1.4, -0.11, "#f3eee2");
    p.box(1.9, 0, 0.6, 4, 1.5, 2.6, "#f0e4cb"); p.gable(1.9, 0.6, 4, 2.6, 1.5, 1, "#c9694a", "#f0e4cb"); for (const x of [2.35, 3.5]) p.box(x - 0.2, 0.55, 2.6, x + 0.2, 1.1, 2.63, "window"); p.box(2.75, 0, 2.6, 3.1, 0.95, 2.64, "#7a5433");
    p.cyl(1.7, 0, -2.5, 0.75, 0.75, 3.1, "#cfd5d8", 12).cyl(1.7, 3.1, -2.5, 0.75, 0.2, 0.5, "#8fa0ab", 12); for (const [x, z] of [[-3.4, 1.4], [-2.8, 1.5], [-3.1, 2.1]]) p.cyl(x, 0.26, z, 0.26, 0.26, 0.45, "#dcb64e", 9, "x");
    p.box(-0.7, 0.18, 1.6, 0.25, 0.55, 2.15, "#3f8a4c"); p.box(-0.55, 0.55, 1.65, -0.1, 0.95, 2.1, "window"); for (const [x, r] of [[-0.5, 0.3], [0.12, 0.2]]) for (const z of [1.5, 2.1]) p.cyl(x - 0, r, z, r, r, 0.12, "#2c3036", 8, "x");
  });
  make("hedge", (p) => p.box(-0.5, 0, -0.13, 0.5, 0.34, 0.13, "#5b9a48"));
  make("shrub", (p) => { p.cyl(0, 0, 0, 0.24, 0.3, 0.2, "paint", 7).cyl(0, 0.2, 0, 0.3, 0.1, 0.2, "paint", 7); });
  make("pool", (p) => { p.box(-0.75, 0, -0.45, 0.75, 0.07, 0.45, "#e9e5d8"); p.box(-0.62, 0.05, -0.32, 0.62, 0.085, 0.32, "#4fb4d8"); });
  make("shed", (p) => { p.box(-0.35, 0, -0.3, 0.35, 0.55, 0.3, "#9c7a55"); p.gable(-0.35, -0.3, 0.35, 0.3, 0.55, 0.25, "paint", "#9c7a55", 0.08); });
  make("bin", (p) => p.box(-0.12, 0, -0.12, 0.12, 0.3, 0.12, "#3f7a55"));
  make("sign", (p) => { for (const x of [-1.5, 1.5]) p.box(x - 0.06, 0, -0.06, x + 0.06, 2.7, 0.06, "#8b949b"); p.box(-1.75, 1.75, 0.04, 1.75, 2.95, 0.12, "#f4f3ec"); p.box(-1.68, 1.82, 0.1, 1.68, 2.88, 0.14, "#17704f"); p.box(-1.4, 2.5, 0.14, 0.5, 2.64, 0.16, "#f4f3ec"); p.box(-1.4, 2.15, 0.14, 0.1, 2.27, 0.16, "#f4f3ec"); p.box(0.95, 2.05, 0.14, 1.05, 2.65, 0.16, "#f4f3ec"); });
  // Trees from far away: a blob and a cone are enough.
  const blob = (r, y0, y1, seg = 6) => (p) => { const m = (y0 + y1) / 2; p.cyl(0, y0, 0, r * 0.55, r, m - y0, "paint", seg).cyl(0, m, 0, r, r * 0.45, y1 - m, "paint", seg); };
  make("tree_a_lo", blob(0.62, 0.45, 1.95)); make("tree_c_lo", blob(0.6, 0.2, 1.2)); make("tree_b_lo", (p) => p.cyl(0, 0.2, 0, 0.62, 0, 2.1, "paint", 6));
  // Passenger trains: yellow and blue, a cab at each end, windows all along that light up at night.
  const side = (p, z0, z1, doors) => { p.box(-0.52, 0.16, z0, 0.52, 0.52, z1, "#26457f"); p.box(-0.52, 0.52, z0, 0.52, 1.16, z1, "#f5c417"); p.box(-0.46, 1.16, z0, 0.46, 1.3, z1, "#8d959b"); p.box(-0.4, 0, z0 + 0.25, 0.4, 0.16, z1 - 0.25, "#2c3036"); p.box(-0.535, 0.68, z0 + 0.12, 0.535, 1, z1 - 0.12, "window"); for (const z of doors) p.box(-0.55, 0.2, z - 0.15, 0.55, 1.08, z + 0.15, "#f4f3ec"); };
  make("coach", (p) => { side(p, -1.42, 1.42, [-0.78, 0.78]); p.box(-0.3, 1.3, -0.5, 0.3, 1.38, 0.5, "#6d757c"); });
  make("cab", (p) => {
    side(p, -1.5, 0.95, [-0.8]); const Y = p.look("#f5c417"), B = p.look("#26457f"), W = p.look("window"), G = p.look("#8d959b"), q = (a, b, c, d, [col, k]) => p.quad(a, b, c, d, col, k), n = 1.66, z = 0.95;
    q([-0.46, 1.3, z], [-0.34, 1.02, n - 0.32], [0.34, 1.02, n - 0.32], [0.46, 1.3, z], W); q([-0.34, 1.02, n - 0.32], [-0.42, 0.62, n], [0.42, 0.62, n], [0.34, 1.02, n - 0.32], Y); q([-0.42, 0.62, n], [-0.42, 0.16, n], [0.42, 0.16, n], [0.42, 0.62, n], B);
    for (const m of [-1, 1]) { const f = (a, b, c, d, k) => (m > 0 ? q(a, b, c, d, k) : q(d, c, b, a, k)); f([m * 0.52, 0.52, z], [m * 0.52, 0.16, z], [m * 0.42, 0.16, n], [m * 0.42, 0.62, n], B); f([m * 0.52, 1.16, z], [m * 0.52, 0.52, z], [m * 0.42, 0.62, n], [m * 0.34, 1.02, n - 0.32], Y); f([m * 0.46, 1.3, z], [m * 0.52, 1.16, z], [m * 0.34, 1.02, n - 0.32], [m * 0.34, 1.02, n - 0.32], G); p.box(m * 0.3 - 0.07, 0.4, n - 0.02, m * 0.3 + 0.07, 0.5, n + 0.02, "#fff3c4"); }
  });
  // The hall of a passenger station: a high middle with a big window and a clock, and two wings.
  make("hall", (p) => {
    p.box(-6.4, 0, -1.5, 6.4, 1.9, 1.5, "#b8664b"); p.box(-6.55, 1.9, -1.65, 6.55, 2.08, 1.65, "#efe9db"); p.box(-6.45, 0, -1.55, 6.45, 0.25, 1.55, "#8b8478"); for (const m of [-1, 1]) for (let k = 0; k < 5; k++) { const x = m * (2.55 + k * 0.85); p.box(x - 0.24, 0.55, 1.5, x + 0.24, 1.5, 1.54, "window"); p.box(x - 0.24, 0.55, -1.54, x + 0.24, 1.5, -1.5, "window"); }
    p.box(-1.95, 0, -1.8, 1.95, 3.1, 1.9, "#c27355"); p.gable(-1.95, -1.8, 1.95, 1.9, 3.1, 1.1, "#5d6b78", "#c27355"); for (const z of [1.9, -1.84]) { p.box(-1.35, 1.05, z, 1.35, 2.7, z + 0.04, "window"); for (const x of [-0.72, -0.03, 0.66]) p.box(x, 1.05, z - 0.01, x + 0.07, 2.7, z + 0.06, "#efe9db"); } p.box(-1.5, 0.85, 1.9, 1.5, 1.02, 2.75, "#efe9db"); for (const x of [-1.4, 1.3]) p.box(x, 0, 2.6, x + 0.1, 0.85, 2.7, "#4a4f55"); p.box(-0.8, 0, 1.9, 0.8, 0.8, 1.95, "#39424a");
    p.box(2.1, 0, -0.6, 3.3, 4.9, 0.6, "#c27355"); p.box(2.0, 4.9, -0.7, 3.4, 5.1, 0.7, "#efe9db"); p.cyl(2.7, 5.1, 0, 0.75, 0, 1.1, "#5d6b78", 4); for (const z of [0.6, -0.64]) { p.box(2.3, 3.8, z, 3.1, 4.6, z + 0.04, "#f6f3e8"); p.box(2.67, 4.18, z - 0.01, 2.73, 4.5, z + 0.06, "#22282d"); p.box(2.67, 4.17, z - 0.01, 2.95, 4.23, z + 0.06, "#22282d"); } p.box(3.3, 3.8, -0.4, 3.34, 4.6, 0.4, "#f6f3e8"); p.box(2.06, 3.8, -0.4, 2.1, 4.6, 0.4, "#f6f3e8");
  });
  // Where goods wait for a train: a shed with doors for trucks, a tank park, and a yard of containers.
  const plot = (p) => p.box(-4.1, 0, -4.1, 4.1, 0.05, 4.1, "#a9a8a0");
  make("warehouse_a", (p) => { plot(p); p.box(-3.8, 0, -3.8, 3.8, 2.5, 1.9, "#e6e4dc"); p.box(-3.84, 1.75, -3.84, 3.84, 2.2, 1.94, "paint"); p.gable(-3.8, -3.8, 3.8, 1.9, 2.5, 0.7, "#8f9aa3", "#e6e4dc", 0.12); for (let k = 0; k < 4; k++) { const x = -2.85 + k * 1.9; p.box(x - 0.55, 0.3, 1.9, x + 0.55, 1.4, 1.96, "#5d6b78"); p.box(x - 0.65, 1.4, 1.9, x + 0.65, 1.52, 2.25, "#efb62f"); p.box(x - 0.6, 0, 1.9, x + 0.6, 0.3, 2.15, "#7b858d"); } for (const x of [-2.2, 0, 2.2]) p.box(x - 0.6, 3.05, -1.35, x + 0.6, 3.24, -0.55, "window"); });
  make("warehouse_b", (p) => { plot(p); for (const [x, z, r, h] of [[-2.2, -2.1, 1.55, 2.6], [1.5, -2.2, 1.55, 2.6], [-2.4, 1.3, 1.2, 2]]) { p.cyl(x, 0, z, r, r, h, "#eceae2", 16).cyl(x, h, z, r + 0.03, r * 0.35, 0.35, "#cfd5d8", 16); p.cyl(x, h * 0.66, z, r + 0.03, r + 0.03, 0.3, "paint", 16); } p.box(0.2, 0, 0.6, 3.6, 1.5, 2.6, "#e6e4dc"); p.box(0.1, 1.5, 0.5, 3.7, 1.66, 2.7, "#8f9aa3"); for (const x of [0.9, 1.9, 2.9]) p.box(x - 0.3, 0.6, 2.6, x + 0.3, 1.2, 2.63, "window"); p.box(-3.7, 0.7, -0.45, 3.4, 0.85, -0.3, "#c9694a"); p.box(-3.7, 0.95, -0.45, 3.4, 1.05, -0.35, "#efb62f"); });
  make("warehouse_c", (p) => { plot(p); const C = ["paint", "#c9503f", "#2f7fc4", "#e0a13a", "#4c9a55", "#efe9db"]; let k = 0; for (const z of [-3.2, -2.35, -1.1, -0.25, 1]) for (const x of [-2.8, -0.9, 1]) { const n = 1 + (k * 7) % 3; for (let j = 0; j < n; j++) p.box(x - 0.88, 0.05 + j * 0.63, z - 0.36, x + 0.88, 0.05 + j * 0.63 + 0.6, z + 0.36, C[(k * 5 + j) % 6]); k++; } for (const x of [-3.95, 2.2]) { for (const z of [-3.8, 1.6]) p.box(x, 0, z, x + 0.18, 3.1, z + 0.18, "#efb62f"); p.box(x - 0.04, 3.1, -3.9, x + 0.22, 3.3, 1.9, "#efb62f"); } p.box(-4, 3.3, -1.5, 2.6, 3.55, -1.1, "#efb62f"); p.box(2.8, 0, -3.4, 3.9, 1.2, -1, "#e6e4dc"); p.box(2.75, 1.2, -3.45, 3.95, 1.32, -0.95, "#5d6b78"); p.box(3.9, 0.4, -2.8, 3.93, 0.95, -1.6, "window"); });
  // Stairs down to the subway, in the pavement: they lie along z, with a sign on a pole.
  make("subway_in", (p) => { p.box(-0.34, 0, -0.85, 0.34, 0.03, 0.85, "#d8d3c5"); p.box(-0.24, 0.02, -0.74, 0.24, 0.04, 0.6, "#14191d"); for (let k = 0; k < 4; k++) p.box(-0.24, 0.03, 0.3 + k * 0.1, 0.24, 0.05, 0.35 + k * 0.1, "#8b949b"); for (const x of [-0.31, 0.25]) p.box(x, 0, -0.8, x + 0.06, 0.36, 0.62, "paint"); p.box(-0.31, 0, -0.84, 0.31, 0.36, -0.78, "paint"); p.box(-0.3, 0, 0.74, -0.24, 1.75, 0.8, "#39424a"); p.box(-0.55, 1.45, 0.72, 0.01, 2, 0.82, "paint"); for (const z of [0.705, 0.82]) { p.box(-0.46, 1.55, z, -0.4, 1.9, z + 0.015, "#ffffff"); p.box(-0.14, 1.55, z, -0.08, 1.9, z + 0.015, "#ffffff"); p.box(-0.4, 1.72, z, -0.14, 1.8, z + 0.015, "#ffffff"); } });
  // A metro stop in a road: a shelter on the pavement (the road is on the side of +x), and what holds a stop up on level 2.
  make("tram_stop", (p) => { p.box(-0.2, 0, -1.05, -0.16, 0.95, 1.05, "#bcd6de"); for (const z of [-1.05, 0, 1]) p.box(-0.21, 0, z, -0.15, 1.02, z + 0.05, "#39424a"); p.box(-0.26, 1.02, -1.15, 0.2, 1.09, 1.15, "paint"); p.box(-0.14, 0.22, -0.8, 0.02, 0.27, 0.8, "#a5763f"); p.box(-0.06, 0, 1.6, 0, 1.95, 1.66, "#39424a"); p.box(-0.08, 1.5, 1.42, 0.02, 1.98, 1.84, "paint"); for (const x of [-0.095, 0.022]) { p.box(x, 1.57, 1.48, x + 0.013, 1.91, 1.53, "#ffffff"); p.box(x, 1.57, 1.73, x + 0.013, 1.91, 1.78, "#ffffff"); p.box(x, 1.74, 1.53, x + 0.013, 1.82, 1.73, "#ffffff"); } });
  make("metro_leg", (p) => { for (const x of [-1.6, 1.3]) for (const z of [-1.6, 1.3]) p.box(x, 0, z, x + 0.3, 1, z + 0.3, "#b9b6ab"); p.box(-1.75, 0.93, -1.75, 1.75, 1, 1.75, "#d6d4cb"); });
  // What stands on the squares of the city.
  make("planter", (p) => { p.box(-0.7, 0, -0.28, 0.7, 0.24, 0.28, "#d8d3c5"); p.cyl(-0.32, 0.2, 0, 0.26, 0.2, 0.34, "#6fa656", 7).cyl(0.32, 0.2, 0, 0.28, 0.18, 0.42, "#7db45c", 7); });
  make("bench", (p) => { p.box(-0.45, 0.16, -0.13, 0.45, 0.21, 0.1, "#a5763f"); p.box(-0.45, 0.24, -0.16, 0.45, 0.42, -0.12, "#a5763f"); for (const x of [-0.36, 0.3]) p.box(x, 0, -0.12, x + 0.06, 0.16, 0.08, "#4a4f55"); });
  make("stall", (p) => { p.box(-0.55, 0, -0.32, 0.55, 0.42, 0.32, "#c8a878"); for (const x of [-0.6, 0.54]) for (const z of [-0.42, 0.36]) p.box(x, 0, z, x + 0.06, 0.95, z + 0.06, "#7a5433"); p.gable(-0.62, -0.45, 0.62, 0.45, 0.95, 0.3, "paint", "#f4f3ec", 0.06); });
  return o;
}
