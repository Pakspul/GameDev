// The things that stand around a track, made in code: heaps of crushed cars, tyre stacks, containers,
// cacti, street lamps, tanks, pines. Each is one merged geometry with colours per vertex, drawn as one
// instanced mesh per kind (tinted per copy). `r` is how much room it needs; `glow` parts are unlit (lamps,
// windows) so they shine at night; `tint` is a palette to pick each copy's colour from.
import { THREE, part, merge, box, cyl, taper } from "./geo.js";

const P = (geo, color, t) => part(geo, color, t);

export const PROPS = {
  heap: {
    r: 3, tint: ["#ffffff", "#e6d3b8", "#c9d2d6"], scale: [0.8, 1.25],
    geo: () => merge([
      P(box(4, 1, 2), "#8a4a2a", { y: 0.5 }), P(box(3.8, 0.9, 1.9), "#5b6a72", { y: 1.45, ry: 0.35, x: 0.3 }),
      P(box(3.6, 0.8, 1.8), "#9b7b3a", { y: 2.3, ry: -0.25, x: -0.2 }), P(box(2.2, 0.5, 1.6), "#3d3d3d", { y: 2.95, ry: 0.6 }),
    ]),
  },
  tyres: {
    r: 1.2, tint: ["#ffffff"], scale: [0.9, 1.1],
    geo: () => merge([0, 1, 2].map((k) => P(cyl(0.55, 0.55, 0.36, 12), k % 2 ? "#2a2a2a" : "#1d1d1d", { y: 0.18 + k * 0.37 }))
      .concat([0, 1].map((k) => P(cyl(0.55, 0.55, 0.36, 12), "#232323", { x: 1.15, y: 0.18 + k * 0.37 })))),
  },
  barrel: {
    r: 0.8, tint: ["#2f5d8a", "#8a3a2a", "#3f7a3a", "#c2a03a", "#555555"], scale: [0.9, 1.1],
    geo: () => merge([P(cyl(0.42, 0.42, 1.1, 10), "#ffffff", { y: 0.55 }), P(cyl(0.44, 0.44, 0.08, 10), "#cccccc", { y: 0.35 }), P(cyl(0.44, 0.44, 0.08, 10), "#cccccc", { y: 0.8 })]),
  },
  crate: {
    r: 1.2, tint: ["#ffffff", "#e8dcc8", "#d0c0a0"], scale: [0.8, 1.3],
    geo: () => merge([P(box(1.5, 1.5, 1.5), "#9b7a4a", { y: 0.75 }), P(box(1.56, 0.18, 1.56), "#6e5533", { y: 0.3 }), P(box(1.56, 0.18, 1.56), "#6e5533", { y: 1.2 })]),
  },
  container: {
    r: 3.4, tint: ["#c0392b", "#2e86c1", "#27ae60", "#d4ac0d", "#8e44ad", "#d35400", "#7f8c8d"], scale: [1, 1],
    geo: () => merge([P(box(6, 2.6, 2.4), "#e8e8e8", { y: 1.3 }), ...[-2, -1, 0, 1, 2].map((k) => P(box(0.12, 2.5, 2.46), "#c8c8c8", { x: k * 1.2, y: 1.3 }))]),
  },
  stack: {
    r: 4, tint: ["#c0392b", "#2e86c1", "#27ae60", "#d4ac0d", "#7f8c8d"], scale: [1, 1],
    geo: () => merge([P(box(6, 2.6, 2.4), "#e8e8e8", { y: 1.3 }), P(box(6, 2.6, 2.4), "#b5b5b5", { y: 3.9, x: 0.4 }), P(box(6, 2.6, 2.4), "#d0d0d0", { z: 2.5, y: 1.3 })]),
  },
  bollard: {
    r: 0.5, tint: ["#ffffff"], scale: [1, 1],
    geo: () => merge([P(cyl(0.22, 0.3, 0.75, 8), "#303438", { y: 0.37 }), P(cyl(0.3, 0.3, 0.12, 8), "#d8b23f", { y: 0.8 })]),
  },
  crane: {
    r: 4, tint: ["#ffffff"], scale: [1, 1.2],
    geo: () => merge([
      P(box(1.6, 30, 1.6), "#d8a52a", { y: 15 }), P(box(26, 1.4, 1.4), "#d8a52a", { y: 30, x: 7 }), P(box(4, 3, 3), "#b0402a", { y: 29, x: -3 }),
      P(box(5, 1, 5), "#555555", { y: 0.5 }), P(box(0.15, 14, 0.15), "#222222", { y: 23, x: 16 }),
    ]),
  },
  cactus: {
    r: 1, tint: ["#ffffff", "#e6f0d8"], scale: [0.8, 1.4],
    geo: () => merge([
      P(cyl(0.35, 0.42, 3.2, 8), "#4f7a3a", { y: 1.6 }), P(cyl(0.22, 0.25, 1.2, 8), "#4f7a3a", { x: 0.6, y: 1.8 }),
      P(cyl(0.22, 0.22, 0.8, 8), "#4f7a3a", { x: 0.85, y: 2.6 }), P(cyl(0.2, 0.22, 0.9, 8), "#4f7a3a", { x: -0.55, y: 1.3, rz: 0.4 }),
    ]),
  },
  rock: {
    r: 1.8, tint: ["#ffffff", "#e0d6cc", "#c8bfb4"], scale: [0.6, 1.6],
    geo: () => merge([P(new THREE.DodecahedronGeometry(1.5, 0), "#8d7461", { y: 0.6, sy: 0.65 }), P(new THREE.DodecahedronGeometry(0.8, 0), "#7d6553", { x: 1.2, y: 0.3, sy: 0.6 })]),
  },
  mesa: {
    r: 16, tint: ["#ffffff", "#e8d8c8"], scale: [0.7, 1.4],
    geo: () => merge([P(taper(30, 12, 22, 0.75, 0.75), "#b4673f", { y: 6 }), P(taper(22, 2, 16, 0.9, 0.9), "#c97c4f", { y: 12.8 })]),
  },
  lamp: {
    r: 0.6, tint: ["#ffffff"], scale: [1, 1],
    geo: () => merge([P(cyl(0.1, 0.14, 6.5, 6), "#5a6070", { y: 3.25 }), P(box(1.6, 0.12, 0.12), "#5a6070", { y: 6.4, x: 0.7 })]),
    glow: () => merge([P(box(0.6, 0.2, 0.4), "#fff2c0", { y: 6.3, x: 1.4 }), P(new THREE.CircleGeometry(3.2, 16), "#3a3420", { rx: -Math.PI / 2, y: 0.05, x: 1.4 })]),
  },
  building: {
    r: 14, tint: ["#ffffff", "#d8dcf0", "#e8d8e0"], scale: [1, 1], tall: true,
    geo: () => merge([P(box(1, 1, 1), "#2a2f3a", { y: 0.5 }), P(box(1.02, 0.02, 1.02), "#ff3fa4", { y: 0.995 })]),
  },
  pipe: {
    r: 7.5, tint: ["#ffffff", "#e8d0c0"], scale: [0.8, 1.1],
    geo: () => merge([P(cyl(0.6, 0.6, 14, 10), "#8b9298", { y: 2.2, rz: Math.PI / 2 }), P(box(0.4, 2.2, 1.6), "#5b6166", { x: -5, y: 1.1 }), P(box(0.4, 2.2, 1.6), "#5b6166", { x: 5, y: 1.1 })]),
  },
  tank: {
    r: 4.5, tint: ["#ffffff", "#e8e4d8"], scale: [0.8, 1.3],
    geo: () => merge([P(cyl(4, 4, 6, 16), "#c9cdd0", { y: 3 }), P(cyl(0.6, 4, 1.6, 16), "#b3b7ba", { y: 6.8 }), P(cyl(4.05, 4.05, 0.3, 16), "#d6ad25", { y: 1.5 })]),
  },
  chimney: {
    r: 2, tint: ["#ffffff"], scale: [0.9, 1.2],
    geo: () => merge([P(cyl(1.3, 1.8, 26, 12), "#9b9b9b", { y: 13 }), ...[0, 1, 2].map((k) => P(cyl(1.35 - k * 0.05, 1.4 - k * 0.05, 1.6, 12), k % 2 ? "#eeeeee" : "#c0392b", { y: 20 + k * 1.6 }))]),
  },
  shed: {
    r: 12, tint: ["#ffffff", "#d0dce8"], scale: [0.8, 1.2],
    geo: () => merge([P(box(20, 7, 14), "#6c7f8f", { y: 3.5 }), P(taper(20.4, 3, 14.4, 1, 0.1), "#4c5a66", { y: 8.5 })]),
  },
  pine: {
    r: 1.6, tint: ["#ffffff", "#e0f0e8"], scale: [0.7, 1.5],
    geo: () => merge([
      P(cyl(0.22, 0.28, 1.2, 6), "#5a4030", { y: 0.6 }), P(cyl(0, 1.7, 2.6, 7), "#2f5a44", { y: 2.2 }), P(cyl(0, 1.3, 2.2, 7), "#386a50", { y: 3.6 }),
      P(cyl(0, 0.8, 1.6, 7), "#f4f8fb", { y: 4.8 }),
    ]),
  },
  snowbank: {
    r: 2.4, tint: ["#ffffff", "#eef6fb"], scale: [0.7, 1.4],
    geo: () => merge([P(taper(4.5, 1.1, 2.6, 0.6, 0.5), "#f2f7fa", { y: 0.55 }), P(taper(2.4, 0.8, 1.6, 0.5, 0.5), "#e4eef4", { y: 1.4, x: 0.5 })]),
  },
};
