// Skyloop's 30 planes as data: a cheap top-down drawing for each (src/sprites.js draws it), seen from above,
// nose up, in a box of 100 × 100 units with the middle at (50, 50). Every plane is our own made-up design;
// names live in strings.js ("p.<tier>") so they can be translated.
//
// These drawings are placeholders. A plane made in Blender replaces its drawing by adding sprites/t<NN>.png
// and its tier to ART below; the game uses the picture where there is one and the drawing where there isn't
// (see docs/SKYLOOP.md, "Models from Blender"). The `engines` stay data either way: the game spins the
// propellers and lights the exhausts there, so a Blender model must put its engines on the same spots.
//
// Parts (all optional except body; x is measured from the middle line, the drawing is mirrored):
//   body:    { len, w, y0, nose: "round" | "point" | "blunt", tail }   y0: where the nose is; tail: width at the end
//   wing:    { y, root, tip, span, sweep, kink }   y: leading edge at the root; sweep: how far back the tip's
//            leading edge is; kink: { at (0..1 of the half span), sweep } for a bent wing
//   wing2:   a second wing (a biplane's upper wing, a canard, a double delta)
//   tail:    { y, root, tip, span, sweep }        the tailplane
//   fin:     true for a fin along the middle (seen edge-on from above)
//   floats:  { x, y, len, w }                     two floats (and booms use the same shape)
//   booms:   { x, y, len, w }                     a twin-boom plane's two booms
//   canopy:  { y, len, w }
//   engines: [{ x, y, kind: "prop" | "jet" | "rotor", r }]   x ≥ 0 is mirrored; x = 0 sits on the middle
//   stripe:  { kind: "tips" | "band" | "nose" | "check" | "line", c }
//   c:       { main, accent, glass, dark }
//   special: "flying" (no body: a flying wing), "ring" (a ring wing), "saucer"
export const ART = {
  // 5: "sprites/t05.png",   // ← a plane rendered in Blender goes here
};

const C = (main, accent, glass = "#7fd3ff", dark = "#26313f") => ({ main, accent, glass, dark });

export const PLANES = [
  null,
  // 1 · a wooden glider: long thin wings, no engine
  { body: { len: 66, w: 7, y0: 16, nose: "round", tail: 2 }, wing: { y: 36, root: 10, tip: 6, span: 96, sweep: 1 },
    tail: { y: 76, root: 7, tip: 4, span: 24, sweep: 2 }, fin: true, canopy: { y: 24, len: 12, w: 5 },
    stripe: { kind: "tips", c: "#e63946" }, c: C("#f1e3c4", "#e63946"), scale: 0.86 },
  // 2 · a tiny high-wing single seater
  { body: { len: 58, w: 13, y0: 20, nose: "round", tail: 3 }, wing: { y: 32, root: 14, tip: 12, span: 72, sweep: 0 },
    tail: { y: 70, root: 9, tip: 6, span: 28, sweep: 2 }, fin: true, canopy: { y: 30, len: 12, w: 8 },
    engines: [{ x: 0, y: 19, kind: "prop", r: 10 }], stripe: { kind: "band", c: "#264cbe" }, c: C("#ffd23f", "#264cbe"), scale: 0.82 },
  // 3 · a low-wing trainer
  { body: { len: 68, w: 12, y0: 16, nose: "round", tail: 3 }, wing: { y: 36, root: 15, tip: 10, span: 80, sweep: 2 },
    tail: { y: 74, root: 9, tip: 6, span: 32, sweep: 3 }, fin: true, canopy: { y: 28, len: 16, w: 8 },
    engines: [{ x: 0, y: 15, kind: "prop", r: 11 }], stripe: { kind: "tips", c: "#ff7a1a" }, c: C("#f4f6f8", "#ff7a1a"), scale: 0.86 },
  // 4 · a biplane
  { body: { len: 66, w: 13, y0: 17, nose: "blunt", tail: 3 }, wing: { y: 36, root: 13, tip: 13, span: 74, sweep: 0 },
    wing2: { y: 28, root: 14, tip: 14, span: 84, sweep: 0, top: true }, tail: { y: 72, root: 10, tip: 7, span: 30, sweep: 2 }, fin: true,
    canopy: { y: 44, len: 9, w: 7 }, engines: [{ x: 0, y: 16, kind: "prop", r: 12 }],
    stripe: { kind: "band", c: "#f3e9cf" }, c: C("#3c8d4f", "#f3e9cf"), scale: 0.88 },
  // 5 · a crop duster
  { body: { len: 70, w: 14, y0: 14, nose: "blunt", tail: 3 }, wing: { y: 34, root: 15, tip: 13, span: 88, sweep: 0 },
    tail: { y: 72, root: 10, tip: 7, span: 32, sweep: 2 }, fin: true, canopy: { y: 30, len: 12, w: 9 },
    engines: [{ x: 0, y: 13, kind: "prop", r: 12 }], stripe: { kind: "tips", c: "#1d1d1d" }, c: C("#f5c400", "#1d1d1d"), scale: 0.9 },
  // 6 · an air racer: short wings, a long nose
  { body: { len: 80, w: 12, y0: 10, nose: "point", tail: 2 }, wing: { y: 40, root: 17, tip: 9, span: 64, sweep: 4 },
    tail: { y: 78, root: 9, tip: 5, span: 26, sweep: 3 }, fin: true, canopy: { y: 46, len: 12, w: 7 },
    engines: [{ x: 0, y: 10, kind: "prop", r: 11 }], stripe: { kind: "check", c: "#ffffff" }, c: C("#d62828", "#ffffff"), scale: 0.88 },
  // 7 · a floatplane
  { body: { len: 66, w: 12, y0: 16, nose: "round", tail: 3 }, wing: { y: 30, root: 14, tip: 12, span: 90, sweep: 0 },
    tail: { y: 72, root: 9, tip: 6, span: 30, sweep: 2 }, fin: true, canopy: { y: 28, len: 12, w: 8 },
    floats: { x: 14, y: 22, len: 46, w: 7 }, engines: [{ x: 0, y: 15, kind: "prop", r: 11 }],
    stripe: { kind: "line", c: "#ffffff" }, c: C("#1f9e94", "#ffffff"), scale: 0.92 },
  // 8 · a light twin
  { body: { len: 76, w: 13, y0: 12, nose: "round", tail: 3 }, wing: { y: 36, root: 15, tip: 9, span: 92, sweep: 2 },
    tail: { y: 76, root: 10, tip: 6, span: 34, sweep: 3 }, fin: true, canopy: { y: 20, len: 14, w: 9 },
    engines: [{ x: 21, y: 30, kind: "prop", r: 11 }], stripe: { kind: "line", c: "#2e5cff" }, c: C("#d9dee5", "#2e5cff") },
  // 9 · a mail plane, big single engine
  { body: { len: 80, w: 16, y0: 10, nose: "blunt", tail: 3 }, wing: { y: 34, root: 16, tip: 11, span: 94, sweep: 1 },
    tail: { y: 78, root: 10, tip: 6, span: 34, sweep: 3 }, fin: true, canopy: { y: 34, len: 12, w: 10 },
    engines: [{ x: 0, y: 9, kind: "prop", r: 14 }], stripe: { kind: "tips", c: "#f2b705" }, c: C("#7d1f2c", "#f2b705") },
  // 10 · a warbird: elliptic-ish wings, four-blade prop
  { body: { len: 82, w: 12, y0: 9, nose: "round", tail: 2 }, wing: { y: 36, root: 21, tip: 8, span: 84, sweep: 5 },
    tail: { y: 80, root: 10, tip: 5, span: 30, sweep: 3 }, fin: true, canopy: { y: 44, len: 14, w: 7 },
    engines: [{ x: 0, y: 9, kind: "prop", r: 13 }], stripe: { kind: "nose", c: "#f2c230" }, c: C("#5b6b3a", "#f2c230") },
  // 11 · a flying boat: high wing, two engines, a wide hull, floats at the tips
  { body: { len: 80, w: 16, y0: 10, nose: "round", tail: 4 }, wing: { y: 28, root: 13, tip: 9, span: 98, sweep: 0 },
    tail: { y: 76, root: 10, tip: 6, span: 36, sweep: 2 }, fin: true, canopy: { y: 16, len: 10, w: 11 },
    floats: { x: 44, y: 32, len: 12, w: 4 }, engines: [{ x: 16, y: 24, kind: "prop", r: 11 }],
    stripe: { kind: "line", c: "#ffffff" }, c: C("#1d3557", "#ffffff") },
  // 12 · a four-engine propliner
  { body: { len: 90, w: 13, y0: 6, nose: "round", tail: 3 }, wing: { y: 36, root: 16, tip: 7, span: 98, sweep: 4 },
    tail: { y: 82, root: 10, tip: 5, span: 36, sweep: 4 }, fin: true, canopy: { y: 10, len: 7, w: 9 },
    engines: [{ x: 15, y: 31, kind: "prop", r: 9 }, { x: 30, y: 33, kind: "prop", r: 9 }],
    stripe: { kind: "line", c: "#2a6fdb" }, c: C("#f5f7fa", "#2a6fdb") },
  // 13 · a bent-wing navy fighter
  { body: { len: 82, w: 13, y0: 9, nose: "round", tail: 2 }, wing: { y: 38, root: 18, tip: 9, span: 86, sweep: 4, kink: { at: 0.35, sweep: 0 } },
    tail: { y: 80, root: 10, tip: 5, span: 30, sweep: 3 }, fin: true, canopy: { y: 40, len: 14, w: 8 },
    engines: [{ x: 0, y: 9, kind: "prop", r: 14 }], stripe: { kind: "tips", c: "#ffffff" }, c: C("#1e3a8a", "#ffffff") },
  // 14 · an early jet: straight wings, engines in the roots
  { body: { len: 84, w: 12, y0: 8, nose: "round", tail: 4 }, wing: { y: 40, root: 18, tip: 10, span: 84, sweep: 3 },
    tail: { y: 80, root: 10, tip: 6, span: 30, sweep: 4 }, fin: true, canopy: { y: 18, len: 14, w: 7 },
    engines: [{ x: 10, y: 60, kind: "jet", r: 4 }], stripe: { kind: "nose", c: "#c1121f" }, c: C("#c9ced6", "#c1121f") },
  // 15 · a swept-wing jet fighter
  { body: { len: 88, w: 11, y0: 6, nose: "blunt", tail: 5 }, wing: { y: 38, root: 24, tip: 9, span: 76, sweep: 22 },
    tail: { y: 76, root: 12, tip: 5, span: 30, sweep: 9 }, fin: true, canopy: { y: 16, len: 14, w: 7 },
    engines: [{ x: 0, y: 94, kind: "jet", r: 4.5 }], stripe: { kind: "band", c: "#1d4ed8" }, c: C("#9aa5b1", "#1d4ed8") },
  // 16 · a business jet: T-tail, engines on the tail
  { body: { len: 86, w: 12, y0: 8, nose: "round", tail: 3 }, wing: { y: 40, root: 17, tip: 7, span: 80, sweep: 14 },
    tail: { y: 84, root: 9, tip: 5, span: 30, sweep: 7 }, fin: true, canopy: { y: 12, len: 7, w: 8 },
    floats: { x: 10, y: 66, len: 14, w: 6, engine: true }, engines: [{ x: 10, y: 81, kind: "jet", r: 3 }],
    stripe: { kind: "line", c: "#c8a24a" }, c: C("#fbfbfb", "#c8a24a") },
  // 17 · a delta-wing interceptor
  { body: { len: 92, w: 10, y0: 4, nose: "point", tail: 6 }, wing: { y: 38, root: 52, tip: 3, span: 66, sweep: 48 },
    fin: true, canopy: { y: 20, len: 14, w: 6 }, engines: [{ x: 0, y: 96, kind: "jet", r: 5 }],
    stripe: { kind: "tips", c: "#ff6b00" }, c: C("#eef1f4", "#ff6b00") },
  // 18 · a twin-boom with a pusher prop
  { body: { len: 46, w: 15, y0: 14, nose: "round", tail: 8 }, wing: { y: 38, root: 15, tip: 10, span: 92, sweep: 1 },
    booms: { x: 17, y: 30, len: 52, w: 6 }, tail: { y: 78, root: 9, tip: 9, span: 40, sweep: 0 },
    canopy: { y: 18, len: 14, w: 10 }, engines: [{ x: 0, y: 61, kind: "prop", r: 12 }],
    stripe: { kind: "tips", c: "#e9c46a" }, c: C("#4a6b4f", "#e9c46a") },
  // 19 · a regional jet: engines under the wings
  { body: { len: 92, w: 13, y0: 4, nose: "round", tail: 3 }, wing: { y: 42, root: 18, tip: 6, span: 90, sweep: 18 },
    tail: { y: 84, root: 10, tip: 5, span: 34, sweep: 8 }, fin: true, canopy: { y: 8, len: 6, w: 8 },
    floats: { x: 20, y: 38, len: 15, w: 7, engine: true }, engines: [{ x: 20, y: 53, kind: "jet", r: 3.5 }],
    stripe: { kind: "line", c: "#7b2cbf" }, c: C("#f7f5fb", "#7b2cbf") },
  // 20 · a jumbo: four engines, a big body
  { body: { len: 96, w: 17, y0: 2, nose: "round", tail: 3 }, wing: { y: 40, root: 26, tip: 7, span: 98, sweep: 26 },
    tail: { y: 84, root: 11, tip: 5, span: 40, sweep: 9 }, fin: true, canopy: { y: 6, len: 6, w: 9 },
    floats: { x: 17, y: 42, len: 13, w: 6, engine: true, more: 32 }, engines: [{ x: 17, y: 55, kind: "jet", r: 3 }, { x: 32, y: 62, kind: "jet", r: 3 }],
    stripe: { kind: "line", c: "#d62828" }, c: C("#fdfdfd", "#d62828") },
  // 21 · a swing-wing strike jet
  { body: { len: 94, w: 13, y0: 3, nose: "point", tail: 8 }, wing: { y: 40, root: 20, tip: 8, span: 72, sweep: 30 },
    wing2: { y: 36, root: 18, tip: 2, span: 26, sweep: 14 }, tail: { y: 80, root: 15, tip: 5, span: 40, sweep: 12 }, fin: true,
    canopy: { y: 16, len: 16, w: 8 }, engines: [{ x: 4, y: 97, kind: "jet", r: 4 }],
    stripe: { kind: "band", c: "#3a4250" }, c: C("#7c8a6e", "#3a4250") },
  // 22 · a supersonic liner: a slim body and a long ogee delta
  { body: { len: 98, w: 9, y0: 1, nose: "point", tail: 2 }, wing: { y: 40, root: 56, tip: 2, span: 58, sweep: 50, kink: { at: 0.4, sweep: 0.5 } },
    fin: true, canopy: { y: 8, len: 6, w: 6 }, engines: [{ x: 9, y: 97, kind: "jet", r: 3 }, { x: 15, y: 96, kind: "jet", r: 3 }],
    stripe: { kind: "line", c: "#2b2d42" }, c: C("#ffffff", "#2b2d42") },
  // 23 · a flying wing
  { special: "flying", wing: { y: 22, root: 58, tip: 6, span: 98, sweep: 44 }, canopy: { y: 30, len: 10, w: 8 },
    engines: [{ x: 8, y: 72, kind: "jet", r: 3.5 }], stripe: { kind: "tips", c: "#4c5a6b" }, c: C("#2f3a47", "#4c5a6b", "#c9a227") },
  // 24 · a forward-swept fighter with canards
  { body: { len: 92, w: 12, y0: 4, nose: "point", tail: 7 }, wing: { y: 54, root: 22, tip: 9, span: 74, sweep: -16 },
    wing2: { y: 30, root: 10, tip: 4, span: 34, sweep: 6 }, fin: true, canopy: { y: 16, len: 16, w: 7 },
    engines: [{ x: 0, y: 97, kind: "jet", r: 5 }], stripe: { kind: "tips", c: "#0b0f14" }, c: C("#2563eb", "#0b0f14") },
  // 25 · a tiltrotor
  { body: { len: 84, w: 15, y0: 8, nose: "round", tail: 4 }, wing: { y: 36, root: 15, tip: 15, span: 66, sweep: 0 },
    tail: { y: 78, root: 10, tip: 8, span: 36, sweep: 2 }, fin: true, canopy: { y: 12, len: 12, w: 11 },
    floats: { x: 33, y: 28, len: 22, w: 6 }, engines: [{ x: 33, y: 30, kind: "rotor", r: 22 }],
    stripe: { kind: "band", c: "#5c4d3c" }, c: C("#c2a878", "#5c4d3c") },
  // 26 · a hypersonic wedge
  { body: { len: 98, w: 12, y0: 1, nose: "point", tail: 14 }, wing: { y: 58, root: 38, tip: 4, span: 46, sweep: 32 },
    tail: { y: 88, root: 9, tip: 4, span: 30, sweep: 5 }, canopy: { y: 24, len: 12, w: 5 },
    engines: [{ x: 4, y: 98, kind: "jet", r: 4 }], stripe: { kind: "band", c: "#ff5400" }, c: C("#1b1b1f", "#ff5400") },
  // 27 · a spaceplane: double delta, three engines
  { body: { len: 92, w: 18, y0: 4, nose: "round", tail: 14 }, wing: { y: 50, root: 42, tip: 6, span: 74, sweep: 34, kink: { at: 0.25, sweep: 1.6 } },
    fin: true, canopy: { y: 14, len: 10, w: 10 }, engines: [{ x: 0, y: 96, kind: "jet", r: 4 }, { x: 6, y: 95, kind: "jet", r: 3.5 }],
    stripe: { kind: "tips", c: "#202020" }, c: C("#f4f4f4", "#202020") },
  // 28 · a ring-wing
  { special: "ring", body: { len: 90, w: 12, y0: 5, nose: "point", tail: 5 }, ring: { y: 58, r: 34, w: 7 },
    wing2: { y: 26, root: 9, tip: 3, span: 28, sweep: 6 }, canopy: { y: 20, len: 14, w: 7 },
    engines: [{ x: 0, y: 96, kind: "jet", r: 4.5 }], stripe: { kind: "band", c: "#00c2a8" }, c: C("#e7ecef", "#00c2a8") },
  // 29 · a solar glider: a very long wing, six small props
  { body: { len: 56, w: 10, y0: 26, nose: "round", tail: 3 }, wing: { y: 42, root: 12, tip: 11, span: 100, sweep: 0 },
    tail: { y: 76, root: 7, tip: 6, span: 22, sweep: 1 }, fin: true, canopy: { y: 30, len: 9, w: 6 }, solar: true,
    engines: [{ x: 14, y: 40, kind: "prop", r: 6 }, { x: 28, y: 40, kind: "prop", r: 6 }, { x: 42, y: 40, kind: "prop", r: 6 }],
    stripe: { kind: "tips", c: "#ffd400" }, c: C("#f6f8fb", "#ffd400") },
  // 30 · the starliner: a lifting body with a glowing ring
  { special: "saucer", body: { len: 92, w: 40, y0: 4, nose: "round", tail: 30 }, canopy: { y: 18, len: 18, w: 14 },
    engines: [{ x: 0, y: 95, kind: "jet", r: 5 }, { x: 14, y: 93, kind: "jet", r: 4 }],
    stripe: { kind: "band", c: "#ffd166" }, c: C("#f1f4ff", "#ffd166", "#8be9fd") },
];

/** A plane's main colour (for badges and the shop). */
export const tint = (t) => (PLANES[t] ? PLANES[t].c.main : "#999");
