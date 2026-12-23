// Freightown demo: simple toy pieces made in code: containers, logs, heaps, silos, tanks, a gantry crane, the farmyard.
// Few triangles each. They share the material of the Blender models, so a `paint` part takes a colour per copy.
import { THREE, lin } from "../src/kit.js";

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
  return o;
}
