// Every ship, enemy, bullet and pickup, drawn in code once per screen size into its own small canvas, then
// stamped with drawImage. The look aims at small rendered 3D models seen from straight above: metal lit from
// the top left, a dark outline, panel lines, a glass canopy, and a soft shadow on the ground for anything
// that flies. Where a unit has been made in Blender (blender/ironwing/, docs/IRONWING.md "Units from Blender"),
// its rendered picture games/ironwing/sprites/<name>.png takes the place of the code drawing with that name,
// while the Blender switch in the menu drawer is on.
//
// Air enemies are drawn nose down (+y), the player's ship nose up. Sizes are in field units.

const TAU = Math.PI * 2;

// ---- Blender sprites ---------------------------------------------------------------------------------------
/** The sprites rendered in Blender, by name (blender/ironwing/<name>.py renders sprites/<name>.png). Each PNG
 *  is the whole box of its DEFS entry (width × height field units), drawn the same way up as the code drawing. */
export const ART = ["jet", "dart", "wasp", "pl10", "drone", "diver", "heli", "littlebird", "hydra", "brute", "warden", "zeppelin",
  "tank", "tankT", "ttank", "ttankT", "samtruck", "samtruckR", "samtruckRE", "loco", "locoT", "gunwagon", "gunwagonT", "armorwagon",
  "gunboat", "gunboatT", "hover", "hoverT", "icebreaker", "icebreakerT", "gondola",
  "s8", "emissile", "missile", "rocket",
  "turret", "turretT", "bunker", "bunkerT", "sam", "sam2", "samrack", "samrackE", "samrack2", "samrack2E",
  "radar", "dish", "fueltank", "hangar", "radarpost", "radardish"];
/** The ground's pictures from Blender (blender/ironwing/ground.py and basedecor.py): tileable textures (.webp) and
 *  stamps (.png), in sprites/ground/, used by the ground painters (render/regions/armybase.js) through groundArt. */
export const GROUND_ART = ["concrete.webp", "asphalt.webp", "gravel.webp",
  "hescoH.png", "hescoV.png", "tower.png", "gatehouse.png", "berm.png", "truck.png", "bowser.png", "jeep.png", "contR.png", "contS.png",
  "tent.png", "barracks.png", "ctower.png", "windsock.png", "crates.png", "net.png"];
const art = { on: true, img: new Map(), v: 0 };
/** Load the Blender sprites (once, at the start). A PNG that doesn't load leaves its code drawing in place; after
 *  `wait` ms the game goes on without the ones still loading (they're used from the next build on). */
export function loadArt(wait = 2500) {
  const one = (name, file) => new Promise((done) => {
    const im = new Image();
    im.onload = () => { art.img.set(name, im); art.v++; done(); };
    im.onerror = () => done();
    im.src = new URL(`../../sprites/${file}`, import.meta.url).href;
  });
  const all = ART.map((n) => one(n, n + ".png")).concat(GROUND_ART.map((f) => one("ground/" + f.replace(/\.\w+$/, ""), "ground/" + f)));
  return Promise.race([Promise.all(all), new Promise((done) => setTimeout(done, wait))]);
}
/** A picture of the ground from Blender by name ("concrete", "truck"), or null: not loaded, or the switch is off. */
export const groundArt = (name) => (art.on && art.img.get("ground/" + name)) || null;
/** Goes up whenever a picture loads or the switch changes: what was drawn with the pictures is out of date. */
export const artVersion = () => art.v;
/** Blender sprites on (true) or the code drawings (false), for comparing them in Intel. Sprites are rebuilt at
 *  their next build(). */
export function useArt(on) { if (art.on !== on) { art.on = on; art.v++; } }
/** Is there a Blender sprite for `name`, and is it used? */
export const hasArt = (name) => art.on && art.img.has(name);

export class Sprites {
  constructor() { this.map = new Map(); this.scale = 0; this.artV = -1; }

  /** Build everything at `scale` device pixels per field unit; with `max`, only what is at most that many units
   *  across (Intel's close up leaves out the bosses, which would be huge at its scale). */
  build(scale, max = Infinity) {
    if (scale === this.scale && max === this.max && this.artV === art.v) return;
    this.scale = scale; this.max = max; this.artV = art.v;
    this.map.clear();
    for (const [name, w, h, fn, shadow] of DEFS) if (Math.max(w, h) <= max) this.make(name, w, h, fn, shadow);
    for (let b = -2; b <= 2; b++) this.make("ship" + b, 40, 40, (c) => drawShip(c, b / 2), true);
  }
  make(name, w, h, fn, shadow) {
    const s = this.scale, cv = document.createElement("canvas");
    cv.width = Math.max(1, Math.ceil(w * s)); cv.height = Math.max(1, Math.ceil(h * s));
    const c = cv.getContext("2d");
    c.setTransform(s, 0, 0, s, (w * s) / 2, (h * s) / 2);
    c.lineJoin = "round"; c.lineCap = "round";
    const im = art.on && art.img.get(name);
    if (im) { c.imageSmoothingQuality = "high"; c.drawImage(im, -w / 2, -h / 2, w, h); }
    else fn(c);
    const spr = { cv, w, h, shadow: null };
    if (shadow) spr.shadow = silhouette(cv, w, h, s);
    this.map.set(name, spr);
  }
  get(name) { return this.map.get(name); }
  /** Let go of every canvas (Intel, when it closes). */
  free() { this.map.clear(); this.scale = 0; }
}

/** A dark, soft copy of a sprite, for its shadow on the ground. */
function silhouette(src, w, h, s) {
  const cv = document.createElement("canvas");
  const pad = Math.ceil(3 * s);
  cv.width = src.width + pad * 2; cv.height = src.height + pad * 2;
  const c = cv.getContext("2d");
  try { c.filter = `blur(${Math.max(1, 1.4 * s)}px)`; } catch (e) { /* no filter: a sharp shadow */ }
  c.drawImage(src, pad, pad);
  c.filter = "none";
  c.globalCompositeOperation = "source-in";
  c.fillStyle = "rgba(20, 12, 4, 0.42)";
  c.fillRect(0, 0, cv.width, cv.height);
  return { cv, w: w + (pad * 2) / s, h: h + (pad * 2) / s };
}

// ---- Drawing helpers --------------------------------------------------------------------------------------
function poly(c, pts) {
  c.beginPath();
  c.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
  c.closePath();
}
function mirror(pts) { // a half outline (x ≥ 0, top to bottom) → the whole closed outline
  const out = pts.slice();
  for (let i = pts.length - 2; i >= 0; i -= 2) out.push(-pts[i], pts[i + 1]);
  return out;
}
/** Metal lit from the top left: a light, a middle and a dark tone across the shape's box. */
function metal(c, r, [hi, mid, lo], outline = "#120c0a", lw = 0.9) {
  const g = c.createLinearGradient(-r, -r, r * 0.9, r * 1.1);
  g.addColorStop(0, hi); g.addColorStop(0.45, mid); g.addColorStop(1, lo);
  c.fillStyle = g; c.fill();
  c.strokeStyle = outline; c.lineWidth = lw; c.stroke();
}
function circle(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); }
/** Draw with the origin moved to (x, y), so a part's light comes from its own top left. */
function at(c, x, y, fn) { c.save(); c.translate(x, y); fn(); c.restore(); }
function glass(c, x, y, rx, ry, col = "#7fe8ff") {
  c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, TAU);
  const g = c.createRadialGradient(x - rx * 0.4, y - ry * 0.5, 0, x, y, Math.max(rx, ry) * 1.2);
  g.addColorStop(0, "#ffffff"); g.addColorStop(0.25, col); g.addColorStop(1, "#0b2433");
  c.fillStyle = g; c.fill();
  c.strokeStyle = "rgba(0,0,0,.6)"; c.lineWidth = 0.6; c.stroke();
}
function lines(c, segs, col = "rgba(0,0,0,.35)", lw = 0.5) {
  c.beginPath();
  for (let i = 0; i < segs.length; i += 4) { c.moveTo(segs[i], segs[i + 1]); c.lineTo(segs[i + 2], segs[i + 3]); }
  c.strokeStyle = col; c.lineWidth = lw; c.stroke();
}
function rivets(c, pts, col = "rgba(255,255,255,.35)") {
  c.fillStyle = col;
  for (let i = 0; i < pts.length; i += 2) { circle(c, pts[i], pts[i + 1], 0.55); c.fill(); }
}
function glow(c, x, y, r, inner, outer = "rgba(0,0,0,0)") {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, inner); g.addColorStop(1, outer);
  c.fillStyle = g; circle(c, x, y, r); c.fill();
}

// ---- The player's ship: steel and a cyan canopy, banking from -1 (left) to 1 (right) --------------------------
const STEEL = ["#eef3fb", "#8d9bb3", "#2b3345"];
function drawShip(c, bank) {
  const span = 1 - Math.abs(bank) * 0.22;
  for (const side of [-1, 1]) {
    const lift = side * bank; // > 0: this wing is raised, catches the light
    const tone = lift > 0 ? ["#ffffff", "#aab6cb", "#3b4459"] : lift < 0 ? ["#c9d2e2", "#6f7c94", "#1f2533"] : STEEL;
    c.save(); c.scale(side * span, 1);
    poly(c, [2.5, -4, 16, 7, 16.5, 11, 13, 12.5, 3.5, 9]);
    metal(c, 16, tone);
    poly(c, [12.5, 8.6, 16.3, 9.6, 16.4, 11, 13, 12.2]); c.fillStyle = "#e0662e"; c.fill(); // wing tip
    lines(c, [5, 2, 14, 9.5, 6, 6.5, 12, 10.5]);
    c.restore();
  }
  // Engines
  for (const x of [-4, 4]) at(c, x, 11.5, () => { c.beginPath(); c.roundRect(-2.2, -4.5, 4.4, 9, 1.4); metal(c, 5, ["#c5cfdf", "#5d6a80", "#1a1f2b"]); });
  // Fuselage
  poly(c, mirror([0, -18, 2.6, -12, 4.6, -4, 5.2, 6, 3.6, 13.5]));
  metal(c, 14, STEEL);
  poly(c, mirror([0, -18, 1.3, -14.5])); c.fillStyle = "#e0662e"; c.fill();
  lines(c, [0, -11, 0, 12, -4.2, 2, 4.2, 2], "rgba(0,0,0,.3)");
  glass(c, bank * 0.8, -5.5, 2.4, 4.8);
  rivets(c, [-3, 5, 3, 5, -3, 9, 3, 9]);
}

// ---- Enemies (nose down) --------------------------------------------------------------------------------------
const RUST = ["#ffc49a", "#c0533a", "#3e140d"];
const OLIVE = ["#efe08c", "#9a8a2c", "#2b260c"];
const GREY = ["#e4e4e8", "#888b96", "#26282f"];
const MAROON = ["#e2a3bd", "#7a2b4b", "#220c16"];
const CONCRETE = ["#e1d9c6", "#9a917f", "#3d382f"];
const SAND = ["#f0dca4", "#a88d55", "#3e321b"];
const TEAL = ["#bff0e3", "#3f8f80", "#0f2b27"];
const NIGHT = ["#a9aeb8", "#474b55", "#121419"];

function dart(c) {
  poly(c, [0, 10, 10.5, -7, 6, -8.5, 3, -5, 0, -9, -3, -5, -6, -8.5, -10.5, -7]);
  metal(c, 11, RUST);
  lines(c, [0, 8, 0, -7, -6, -5, 6, -5]);
  glass(c, 0, 2, 1.6, 2.6, "#ffd36b");
}
function wasp(c) {
  for (const s of [-1, 1]) {
    c.save(); c.scale(s, 1);
    at(c, 8.5, -3.5, () => { poly(c, [-5.5, -0.5, 4.5, -5.5, 5.5, 0.5, -4.5, 5.5]); metal(c, 7, OLIVE); });
    at(c, 7, 6, () => { poly(c, [-4, -3, 4, -1, 3, 3, -4, 1]); metal(c, 5, OLIVE); });
    c.restore();
  }
  c.beginPath(); c.ellipse(0, 0, 4.5, 10, 0, 0, TAU); metal(c, 10, OLIVE);
  c.fillStyle = "rgba(20,16,4,.75)";
  for (const y of [-5, -1, 3]) c.fillRect(-4, y, 8, 1.6);
  glass(c, 0, 6.5, 1.8, 2.2, "#ff9b5e");
}
function drone(c) {
  circle(c, 0, 0, 7.5); metal(c, 8, GREY);
  c.beginPath(); c.arc(0, 0, 5, 0, TAU); c.strokeStyle = "rgba(0,0,0,.45)"; c.lineWidth = 0.7; c.stroke();
  for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU + 0.4; circle(c, Math.cos(a) * 6.2, Math.sin(a) * 6.2, 1); c.fillStyle = "#3a3d47"; c.fill(); }
  glow(c, 0, 0, 3.4, "#ff6a5c", "rgba(120,0,0,.2)");
  circle(c, -0.8, -0.8, 0.9); c.fillStyle = "#fff"; c.fill();
}
/** A propeller seen from above, edge on and spinning: a blurred bar (the Shahed's behind its tail, the AC-130's four
 *  in front of its engines; config.js `props`). */
function prop(c) {
  c.save(); c.scale(1, 0.3);
  glow(c, 0, 0, 3.8, "rgba(40,42,48,.75)", "rgba(40,42,48,0)");
  c.restore();
  c.fillStyle = "rgba(25,26,30,.8)"; c.fillRect(-3.3, -0.25, 6.6, 0.5);
}
function diver(c) {
  poly(c, mirror([0, 12, 2.8, 6, 3.4, -2, 9, -6, 9, -10, 3, -8, 2, -12]));
  metal(c, 12, TEAL);
  lines(c, [0, 9, 0, -10, -8, -7.5, 8, -7.5]);
  glass(c, 0, 4, 1.5, 2.8, "#c8ff6b");
  c.fillStyle = "#e0662e"; c.fillRect(-1.2, -12, 2.4, 2);
}
function brute(c) {
  for (const x of [-15, -7, 7, 15]) at(c, x, -14.5, () => { c.beginPath(); c.roundRect(-3, -4.5, 6, 9, 1.5); metal(c, 5, ["#b9a2ad", "#58404c", "#1a1015"]); });
  poly(c, mirror([0, 20, 9, 17, 21, 6, 22, -4, 17, -12, 6, -15, 0, -14]));
  metal(c, 22, MAROON);
  poly(c, mirror([0, 15, 6, 11, 8, 0, 5, -8, 0, -9])); metal(c, 10, ["#f0c3d4", "#8d3c5c", "#2c1020"], "rgba(0,0,0,.6)", 0.6);
  lines(c, [-21, 0, -9, 0, 9, 0, 21, 0, -14, -10, -14, 10, 14, -10, 14, 10]);
  rivets(c, [-18, 4, 18, 4, -18, -4, 18, -4, 0, -11]);
  glow(c, 0, 4, 4, "#ffd36b", "rgba(255,120,0,0)");
}
function warden(c) {
  circle(c, 0, 0, 29); metal(c, 30, GREY, "#120c0a", 1.1);
  circle(c, 0, 0, 21); metal(c, 22, MAROON, "rgba(0,0,0,.6)", 0.8);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU;
    c.save(); c.translate(Math.cos(a) * 25, Math.sin(a) * 25);
    c.beginPath(); c.roundRect(-3, -4, 6, 8, 1.5); metal(c, 5, ["#ffe0a0", "#a0683a", "#2c1a0c"]);
    c.restore();
  }
  circle(c, 0, 0, 10); metal(c, 10, ["#ffd6b8", "#c0533a", "#3e140d"]);
  glow(c, 0, 0, 7, "#fff2b0", "rgba(255,90,0,0)");
}
/** The zeppelin (the code drawing, nose down, 54 × 146): the long hull with its rings, the cross of fins at the
 *  tail, four casemates with their cannons along each flank, the engine cars aft, the red chevron. */
function zeppelin(c) {
  const hull = (s) => {
    c.beginPath(); c.moveTo(0, 69 * s);
    c.bezierCurveTo(9 * s, 69 * s, 12 * s, 60 * s, 12 * s, 40 * s); c.lineTo(12 * s, -16 * s);
    c.bezierCurveTo(12 * s, -42 * s, 6 * s, -64 * s, 0, -69 * s);
    c.bezierCurveTo(-6 * s, -64 * s, -12 * s, -42 * s, -12 * s, -16 * s); c.lineTo(-12 * s, 40 * s);
    c.bezierCurveTo(-12 * s, 60 * s, -9 * s, 69 * s, 0, 69 * s);
  };
  poly(c, mirror([5, -41, 23, -56, 23, -67, 3, -67])); metal(c, 24, KHAKI);
  c.fillStyle = "#b8402e"; c.fillRect(19.5, -67, 3.5, 11); c.fillRect(-23, -67, 3.5, 11);
  for (const y of [45, 27, 9, -9]) for (const s of [1, -1]) {
    c.fillStyle = "#2a2c30"; c.fillRect(s > 0 ? 12 : -19, y - 0.7, 7, 1.4);
    at(c, s * 12.5, y, () => { c.beginPath(); c.ellipse(0, 0, 3, 3.9, 0, 0, TAU); metal(c, 4, KHAKI); });
  }
  for (const s of [1, -1]) at(c, s * 15.5, -26, () => { c.beginPath(); c.ellipse(0, 0, 2.2, 5.4, 0, 0, TAU); metal(c, 5, KHAKI); });
  hull(1); metal(c, 13, ["#efeee6", "#a8a596", "#3a382f"]);
  c.save(); hull(1); c.clip();
  lines(c, Array.from({ length: 13 }, (_, i) => [-12, 60 - i * 10, 12, 60 - i * 10]).flat(), "rgba(0,0,0,.16)", 0.5);
  c.fillStyle = "#b8402e"; c.fillRect(-12, -36, 24, 3);
  c.restore();
  c.fillStyle = "rgba(80,78,70,.8)"; c.fillRect(-0.7, -37, 1.4, 89);
  poly(c, [0, 44, 5.6, 35.8, 3, 35.8, 0, 40.2, -3, 35.8, -5.6, 35.8]); c.fillStyle = "#b8402e"; c.fill();
  circle(c, 0, 57, 3); metal(c, 3, GREY);
}
function groundBase(c, r, tone = CONCRETE) {
  const pts = [];
  for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU + TAU / 16; pts.push(Math.cos(a) * r, Math.sin(a) * r); }
  poly(c, pts); metal(c, r, tone);
  lines(c, pts.slice(0, 4).concat(pts.slice(8, 12)), "rgba(0,0,0,.18)");
}
function turret(c) {
  groundBase(c, 13);
  circle(c, 0, 0, 8); metal(c, 8, ["#d6c4b4", "#7b6656", "#2a1f18"]);
  rivets(c, [-10, 0, 10, 0, 0, -10, 0, 10], "rgba(0,0,0,.4)");
}
function barrel(c) { // points along +x
  c.beginPath(); c.roundRect(-2, -2.4, 16, 4.8, 1.2); metal(c, 8, ["#d0d4dc", "#5f6470", "#1a1c22"]);
  c.fillStyle = "#14161b"; c.fillRect(13, -1.4, 2, 2.8);
}
function tank(c) { // drives along +x
  for (const y of [-9, 9]) {
    c.beginPath(); c.roundRect(-13, y - 3.2, 26, 6.4, 1.6); c.fillStyle = "#2a2620"; c.fill();
    c.strokeStyle = "rgba(255,255,255,.12)"; c.lineWidth = 0.5;
    c.beginPath(); for (let x = -12; x <= 12; x += 2.4) { c.moveTo(x, y - 3); c.lineTo(x, y + 3); } c.stroke();
  }
  c.beginPath(); c.roundRect(-11, -7, 22, 14, 2.5); metal(c, 12, SAND);
  lines(c, [-11, -3, 11, -3, -11, 3, 11, 3]);
}
function bunker(c) {
  c.beginPath(); c.roundRect(-17, -17, 34, 34, 3); metal(c, 18, CONCRETE);
  c.beginPath(); c.roundRect(-12, -12, 24, 24, 2); metal(c, 13, ["#cfc6b2", "#857c6b", "#2f2b24"], "rgba(0,0,0,.5)", 0.6);
  c.fillStyle = "#1a1612";
  for (const [x, y, w, h] of [[-9, 13, 6, 2], [3, 13, 6, 2], [-15, -4, 2, 8], [13, -4, 2, 8]]) c.fillRect(x, y, w, h);
  circle(c, 0, 0, 7); metal(c, 7, ["#e8e0d0", "#8a8170", "#2c2822"]);
  rivets(c, [-14, -14, 14, -14, -14, 14, 14, 14], "rgba(0,0,0,.4)");
}

// ---- On an army base (levels/bases.js) --------------------------------------------------------------------
// Aircraft are drawn nose down (+y) like every air enemy; the renderer turns them to their heading, also while
// they stand on the base. A hangar's doors are at its +y end.
const KHAKI = ["#eceac8", "#8c8a5c", "#25251a"];
function jet(c) {
  // A swept fighter: long fuselage, big delta wings, twin tails.
  poly(c, mirror([0, 13.5, 1.8, 9, 2.6, 3, 11.5, -3, 11.5, -5.5, 3, -4.5, 3, -8.5, 6.5, -12, 6.5, -13.5, 1.6, -12.5, 0, -13.5]));
  metal(c, 13, KHAKI);
  lines(c, [0, 10, 0, -12, -9, -3.6, 9, -3.6, -2.6, -8.5, 2.6, -8.5]);
  c.fillStyle = "#b8402e"; poly(c, mirror([0, 13.5, 1.1, 10.8])); c.fill();       // a red nose
  glass(c, 0, 5.5, 1.5, 3.2, "#ffd36b");
  rivets(c, [-6, -2.8, 6, -2.8, -2, -6, 2, -6]);
}
function heli(c) {
  // Body with a glass nose (down), stub wings with rocket pods, a long tail boom and its little rotor.
  c.beginPath(); c.roundRect(-1.4, -15.5, 2.8, 15, 1.2); metal(c, 8, KHAKI, "#120c0a", 0.7);    // tail boom
  c.beginPath(); c.roundRect(-5.5, -16.5, 11, 2.4, 1); metal(c, 6, KHAKI, "#120c0a", 0.6);      // tail plane
  c.beginPath(); c.roundRect(-10, -1.5, 20, 3.4, 1.4); metal(c, 10, ["#c9c7a4", "#6e6c48", "#1f1f14"], "#120c0a", 0.7); // stub wings
  for (const x of [-9, 9]) { c.beginPath(); c.roundRect(x - 1.6, -3.5, 3.2, 7.4, 1.4); metal(c, 3, GREY, "#120c0a", 0.5); }
  c.beginPath(); c.ellipse(0, 2.5, 5.4, 9.5, 0, 0, TAU); metal(c, 9, KHAKI);
  glass(c, 0, 7.5, 2.8, 3.2, "#9fd8ff");
  lines(c, [-5, 0, 5, 0, -4.4, -4, 4.4, -4]);
}
function littlebird(c) {
  // The AH-6 from above: an egg-shaped cabin with its glass nose (down), a thin tail boom with a small tail plane,
  // and a rocket pod on a short pylon on each side. Dark, as the real ones are. Its rotor is the heli's, smaller.
  c.beginPath(); c.roundRect(-0.9, -10.5, 1.8, 10, 0.8); metal(c, 5, NIGHT, "#08090b", 0.6);        // tail boom
  c.beginPath(); c.roundRect(-3.4, -11, 6.8, 1.8, 0.8); metal(c, 4, NIGHT, "#08090b", 0.5);         // tail plane
  c.beginPath(); c.roundRect(-6.6, 0.4, 13.2, 1.6, 0.7); metal(c, 7, GREY, "#08090b", 0.5);         // pylons
  for (const x of [-6, 6]) { c.beginPath(); c.roundRect(x - 1.3, -1.8, 2.6, 5.6, 1.2); metal(c, 3, OLIVE, "#08090b", 0.5); }
  c.beginPath(); c.ellipse(0, 3, 3.8, 6.2, 0, 0, TAU); metal(c, 7, NIGHT, "#08090b");
  glass(c, 0, 5.8, 2.3, 2.4, "#9fd8ff");
  c.fillStyle = "#b8402e"; c.fillRect(-2.6, -11, 1.2, 1.8); c.fillRect(1.4, -11, 1.2, 1.8);       // the army's red tips
}
/** A main rotor from above, turning: a faint disc, and `n` tapered blades each with a fainter blur behind it. The
 *  renderer turns it over the helicopter's mast (the middle of its sprite). */
function rotorOf(n) {
  return (c) => {
    circle(c, 0, 0, 15.5); c.fillStyle = "rgba(30,32,28,.1)"; c.fill();
    for (let i = 0; i < n; i++) {
      c.save(); c.rotate((i / n) * TAU);
      poly(c, [1.5, 0, 15.5, 0, 15.3, 2.6, 1.5, 1.2]); c.fillStyle = "rgba(24,24,20,.13)"; c.fill();
      poly(c, [1.5, -0.75, 15.4, -0.5, 15.5, 0.5, 1.5, 0.75]); c.fillStyle = "rgba(24,24,20,.68)"; c.fill();
      c.restore();
    }
    circle(c, 0, 0, 1.4); metal(c, 1.4, ["#b8bcc4", "#5f636c", "#1e2026"], "#120c0a", 0.4);
  };
}
function fueltank(c) {
  // A round tank seen from above: a lit dome, a ring, a hatch and a red warning band.
  circle(c, 0, 0, 9.5); metal(c, 10, ["#ffffff", "#b9bcc4", "#4a4e58"]);
  c.beginPath(); c.arc(0, 0, 9.5, 0, TAU); c.strokeStyle = "rgba(190,40,30,.85)"; c.lineWidth = 1.4; c.stroke();
  circle(c, 0, 0, 6); c.strokeStyle = "rgba(0,0,0,.25)"; c.lineWidth = 0.6; c.stroke();
  circle(c, -2, -2, 1.8); metal(c, 2, GREY, "#120c0a", 0.4);
  lines(c, [6.5, -6.5, 9, -9], "rgba(0,0,0,.5)", 0.8);
}
function radarBase(c) {
  c.beginPath(); c.roundRect(-11, -11, 22, 22, 2.5); metal(c, 12, CONCRETE);
  c.fillStyle = "rgba(0,0,0,.35)";
  for (const [x, y] of [[-10, -10], [7, -10], [-10, 7], [7, 7]]) c.fillRect(x, y, 3, 3);
  circle(c, 0, 0, 5); metal(c, 5, GREY);
}
function dish(c) {
  // A long curved dish on its mount, turned by the renderer.
  c.beginPath(); c.moveTo(-13, -1.5); c.quadraticCurveTo(0, -7, 13, -1.5); c.lineTo(13, 1.5); c.quadraticCurveTo(0, -3.5, -13, 1.5); c.closePath();
  metal(c, 13, ["#ffffff", "#aeb7c6", "#3a4150"], "#120c0a", 0.7);
  lines(c, [0, -3, 0, 4, -6, -2.5, -6, 1.5, 6, -2.5, 6, 1.5], "rgba(0,0,0,.35)", 0.5);
  circle(c, 0, 4, 1.6); c.fillStyle = "#ff4a5a"; c.fill();
}
function hangar(c) {
  // An arched hangar from above: a curved roof (light on the left, dark on the right), ribs across, and its
  // doors at the +y end.
  c.beginPath(); c.roundRect(-17, -18, 34, 36, 2.5);
  const g = c.createLinearGradient(-17, 0, 17, 0);
  g.addColorStop(0, "#eae7da"); g.addColorStop(0.35, "#c3bfae"); g.addColorStop(0.7, "#85816f"); g.addColorStop(1, "#3c3a31");
  c.fillStyle = g; c.fill(); c.strokeStyle = "#120c0a"; c.lineWidth = 0.9; c.stroke();
  lines(c, [-17, -12, 17, -12, -17, -6, 17, -6, -17, 0, 17, 0, -17, 6, 17, 6, -17, 12, 17, 12], "rgba(0,0,0,.22)", 0.6);
  c.fillStyle = "#3a3830"; c.fillRect(-14, 15.5, 28, 3);                               // the doors
  lines(c, [-7, 15.5, -7, 18.5, 0, 15.5, 0, 18.5, 7, 15.5, 7, 18.5], "rgba(255,255,255,.25)", 0.5);
  c.fillStyle = "rgba(226,184,58,.9)"; c.fillRect(-14, 18.2, 28, 0.9);                 // a yellow sill
}
// ---- The Mountains (W8) --------------------------------------------------------------------------------------
const ALPINE = ["#dfe6d4", "#6f7f66", "#202a1e"];
function ttank(c) { // a tunnel tank, drives along +x: grey-green, a dozer blade in front
  for (const y of [-9, 9]) {
    c.beginPath(); c.roundRect(-13, y - 3.2, 26, 6.4, 1.6); c.fillStyle = "#23251f"; c.fill();
    c.strokeStyle = "rgba(255,255,255,.12)"; c.lineWidth = 0.5;
    c.beginPath(); for (let x = -12; x <= 12; x += 2.4) { c.moveTo(x, y - 3); c.lineTo(x, y + 3); } c.stroke();
  }
  c.beginPath(); c.roundRect(-11, -7, 22, 14, 2.5); metal(c, 12, ALPINE);
  c.beginPath(); c.roundRect(11, -10, 3.2, 20, 1.2); metal(c, 5, ["#f4e7a8", "#a28a2e", "#3a300c"]);  // the blade
  lines(c, [-11, -3, 11, -3, -11, 3, 11, 3]);
  glass(c, 8.5, -4.5, 0.9, 0.9, "#fff2a8"); glass(c, 8.5, 4.5, 0.9, 0.9, "#fff2a8");                // headlights
}
function radarpost(c) { // a radar post on a summit: a concrete pad with a mast; the dish turns (radardish)
  groundBase(c, 13, ["#e9e6df", "#9b968b", "#3a3731"]);
  circle(c, 0, 0, 6); metal(c, 6, GREY);
  glow(c, 0, 0, 3, "#ff5a4a", "rgba(120,0,0,.1)");
}
function radardish(c) { // along +x: a curved dish on an arm
  c.beginPath(); c.roundRect(-1, -1.5, 9, 3, 1); metal(c, 4, GREY);
  c.beginPath(); c.ellipse(9, 0, 3.2, 11, 0, -Math.PI / 2, Math.PI / 2); c.lineTo(9, -11); c.closePath();
  metal(c, 10, ["#ffffff", "#b8c0cc", "#3a414e"], "#12151a", 0.7);
  c.beginPath(); c.moveTo(9, 0); c.lineTo(14, 0); c.strokeStyle = "#20242c"; c.lineWidth = 1; c.stroke();
}
function gondola(c) { // a cabin hanging from the cable, armed: a gun under its floor
  c.beginPath(); c.moveTo(0, -11); c.lineTo(0, -6); c.strokeStyle = "#1c1e22"; c.lineWidth = 1.4; c.stroke();
  circle(c, 0, -11, 2.2); metal(c, 2.5, GREY);
  c.beginPath(); c.roundRect(-9, -6, 18, 14, 3); metal(c, 10, ["#ffd0b0", "#c0533a", "#3e140d"]);
  c.fillStyle = "#3a4656";
  for (const x of [-6.5, -1.5, 3.5]) c.fillRect(x, -3.5, 3.4, 4);
  glass(c, -5, -1.5, 1, 1.4, "#bfe4ff");
  c.beginPath(); c.roundRect(-3, 8, 6, 3, 1); metal(c, 3, GREY);
}

// ---- SAM sites ----------------------------------------------------------------------------------------------
// A pad with sandbags around it; the launch rack (drawn apart, turned towards the ship) carries the missiles,
// white with a red tip like the missiles they fire. "…E": the rack just after a launch, empty.
function sandbags(c, r, n) {
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU;
    c.save(); c.rotate(a); c.translate(r, 0);
    c.beginPath(); c.roundRect(-2.2, -3.6, 4.4, 7.2, 2); metal(c, 4, ["#efe0b8", "#b29a66", "#4a3b20"], "rgba(40,28,10,.8)", 0.5);
    c.restore();
  }
}
function sam(c) {
  sandbags(c, 11, 12);
  circle(c, 0, 0, 8.5); metal(c, 9, CONCRETE);
  lines(c, [-8, 0, 8, 0, 0, -8, 0, 8], "rgba(0,0,0,.2)");
  circle(c, 0, 0, 4); metal(c, 4, GREY);
}
function sam2(c) {
  c.beginPath(); c.roundRect(-14.5, -14.5, 29, 29, 4); metal(c, 15, CONCRETE);
  c.beginPath(); c.roundRect(-11, -11, 22, 22, 3); metal(c, 11, ["#d8cfb9", "#8d846f", "#33302a"], "rgba(0,0,0,.5)", 0.6);
  c.fillStyle = "#e2b83a";
  for (const [x, y] of [[-13, -13], [9, -13], [-13, 9], [9, 9]]) { c.fillRect(x, y, 4, 4); }
  circle(c, 0, 0, 5); metal(c, 5, GREY);
}
function samtruck(c) { // drives along +x
  for (const x of [-9, -3, 7]) for (const y of [-7.5, 7.5]) { c.beginPath(); c.roundRect(x - 2.4, y - 1.8, 4.8, 3.6, 1.2); c.fillStyle = "#1e1c18"; c.fill(); }
  c.beginPath(); c.roundRect(-13, -6.5, 19, 13, 1.6); metal(c, 12, SAND);
  c.beginPath(); c.roundRect(6, -6, 7.5, 12, 2); metal(c, 7, ["#f6e6b8", "#b39a5e", "#45381c"]);
  glass(c, 11, 0, 1.2, 4, "#9fd8ff");
  lines(c, [-13, -2.5, 6, -2.5, -13, 2.5, 6, 2.5]);
}
function rocket(c, x, y) { // along +x
  c.beginPath(); c.roundRect(x - 7, y - 1.5, 14, 3, 1.5); metal(c, 3, ["#ffffff", "#c9ced8", "#4a505c"], "#14171d", 0.4);
  c.beginPath(); c.moveTo(x + 7, y - 1.5); c.lineTo(x + 9.6, y); c.lineTo(x + 7, y + 1.5); c.closePath(); c.fillStyle = "#e0242e"; c.fill();
  c.fillStyle = "#5a606c"; c.fillRect(x - 7, y - 2.6, 2.4, 5.2);
}
function rack(n, loaded) {
  return (c) => { // points along +x
    const ys = n > 1 ? [-3.4, 3.4] : [0];
    c.beginPath(); c.roundRect(-8, -(n > 1 ? 6.4 : 3.4), 17, n > 1 ? 12.8 : 6.8, 1.4); metal(c, 9, ["#9aa2ae", "#4b515c", "#16181d"]);
    lines(c, ys.flatMap((y) => [-8, y, 9, y]), "rgba(0,0,0,.6)", 0.8);
    if (loaded) for (const y of ys) rocket(c, 1, y);
    circle(c, -5, 0, 2.6); metal(c, 3, GREY);
  };
}
/** The missile a SAM site fires: nose down (+y), white with a red tip and dark fins, so it never looks like a
 *  bullet (round, pink/violet) or one of your own shots (cyan). Its flame is drawn by the renderer. */
function emissile(c) {
  poly(c, mirror([0, -8, 4.2, -9.5, 4.2, -6.5, 1.8, -3.5])); c.fillStyle = "#3a3f4a"; c.fill();
  c.strokeStyle = "#0e1014"; c.lineWidth = 0.5; c.stroke();
  c.beginPath(); c.roundRect(-1.9, -8.5, 3.8, 14, 1.9); metal(c, 4, ["#ffffff", "#d7dbe3", "#5a606c"], "#101318", 0.6);
  poly(c, mirror([0, 9.6, 1.9, 5.5])); c.fillStyle = "#e3202c"; c.fill(); c.strokeStyle = "#3a0508"; c.lineWidth = 0.5; c.stroke();
  poly(c, mirror([0, 3, 3.4, 4.8, 3.4, 6.6, 1.8, 5.4])); c.fillStyle = "#3a3f4a"; c.fill();
}

// ---- The North Pole -----------------------------------------------------------------------------------------
// Arctic grey-blue with a red stripe: clearly a machine on the ice, never the pink or violet of a bullet.
const ARCTIC = ["#f4f7fa", "#9aa8b8", "#2a323e"];
function hover(c) { // slides along +x
  c.beginPath(); c.ellipse(0, 0, 14, 10, 0, 0, TAU); c.fillStyle = "#1c1f24"; c.fill();                // the skirt
  c.strokeStyle = "rgba(255,255,255,.12)"; c.lineWidth = 0.6; c.stroke();
  c.beginPath(); c.roundRect(-10, -7, 19, 14, 4); metal(c, 11, ARCTIC);
  c.fillStyle = "#c33a2c"; c.fillRect(-10, -1.2, 19, 2.4);                                           // the stripe
  for (const y of [-4.2, 4.2]) at(c, -9.5, y, () => {                                                // two fans
    circle(c, 0, 0, 3.6); metal(c, 4, ["#c9d0da", "#5a6270", "#171a20"]);
    c.strokeStyle = "rgba(0,0,0,.5)"; c.lineWidth = 0.6; c.beginPath(); c.moveTo(-3, 0); c.lineTo(3, 0); c.moveTo(0, -3); c.lineTo(0, 3); c.stroke();
  });
  glass(c, 5.5, 0, 2.6, 4.2, "#9fd8ff");
}
function icebreaker(c) { // sails along +x
  const hull = [34, 0, 24, -9, -26, -10, -33, -7, -33, 7, -26, 10, 24, 9];
  poly(c, hull); metal(c, 34, ["#e98a72", "#a8372a", "#3a0f0a"], "#14080a", 1.1);
  poly(c, [31, 0, 23, -6.5, -24, -7.2, -30, -5, -30, 5, -24, 7.2, 23, 6.5]); metal(c, 30, ["#5a6472", "#3a414c", "#1a1d22"], "rgba(0,0,0,.5)", 0.5); // the deck
  c.beginPath(); c.roundRect(-14, -6, 18, 12, 2); metal(c, 12, ARCTIC);                              // the bridge
  c.fillStyle = "#16323f"; c.fillRect(1.5, -4.5, 1.8, 9);                                            // its windows
  c.beginPath(); c.roundRect(-21, -3, 5, 6, 1.4); metal(c, 4, ["#f0c070", "#b8862e", "#3a2a0c"]);       // the funnel
  lines(c, [24, -6, 24, 6, -26, -6, -26, 6], "rgba(0,0,0,.35)", 0.6);
  rivets(c, [18, -4, 18, 4, -28, -3, -28, 3]);
}
function hatch(c) { // a missile hatch on the submarine's deck
  c.beginPath(); c.roundRect(-11, -11, 22, 22, 3); metal(c, 11, ["#b9c3cf", "#4e5866", "#14181e"]);
  c.beginPath(); c.roundRect(-7, -7, 14, 14, 2); c.fillStyle = "#0e1116"; c.fill();
  c.beginPath(); c.arc(0, 0, 3.2, 0, TAU); c.fillStyle = "#e3202c"; c.fill();
  c.beginPath(); c.arc(-0.8, -0.8, 1.1, 0, TAU); c.fillStyle = "#ffd0d0"; c.fill();
  rivets(c, [-9, -9, 9, -9, -9, 9, 9, 9], "rgba(255,255,255,.4)");
}
function submarine(c) { // bow down (+y)
  // Stern planes and the rudder at the top, bow planes near the front.
  for (const sgn of [-1, 1]) {
    poly(c, [sgn * 8, -104, sgn * 30, -112, sgn * 30, -102, sgn * 8, -92]); metal(c, 20, ["#9aa4b2", "#4a5260", "#14171c"]);
    poly(c, [sgn * 20, 70, sgn * 44, 64, sgn * 44, 74, sgn * 20, 82]); metal(c, 20, ["#9aa4b2", "#4a5260", "#14171c"]);
  }
  c.beginPath(); c.ellipse(0, 0, 34, 124, 0, 0, TAU); metal(c, 100, ["#aeb8c6", "#4d5664", "#12151a"], "#07090c", 1.4);
  c.beginPath(); c.ellipse(0, 4, 24, 108, 0, 0, TAU); metal(c, 80, ["#c3ccd8", "#5e6876", "#1a1e25"], "rgba(0,0,0,.55)", 0.7);
  lines(c, [-20, -70, 20, -70, -24, -20, 24, -20, -24, 60, 24, 60, 0, -112, 0, 118], "rgba(0,0,0,.3)", 0.7);
  // Slabs of ice still on the deck, and snow along the hull.
  for (const [x, y, w, h, a] of [[-10, -58, 14, 9, 0.3], [12, 6, 10, 7, -0.4], [-14, 74, 12, 8, 0.6], [8, -96, 9, 6, -0.2]]) {
    c.save(); c.translate(x, y); c.rotate(a);
    c.fillStyle = "rgba(20,30,40,.35)"; c.fillRect(-w / 2 + 1.2, -h / 2 + 1.5, w, h);
    c.fillStyle = "#e6eef5"; c.fillRect(-w / 2, -h / 2, w, h);
    c.restore();
  }
  // The sail (conning tower) around the core.
  c.beginPath(); c.roundRect(-15, -52, 30, 50, 12); metal(c, 30, ["#c9d2de", "#5a6472", "#161a20"], "#07090c", 1);
  rivets(c, [-24, -40, 24, -40, -24, 20, 24, 20, 0, 104, 0, -100]);
}
// ---- Europe: the armoured train and gunboats (drawn along +x, the way they move) --------------------------------
const FIELD = ["#d4dbc4", "#66735a", "#1d2319"];
function bogies(c, xs) {
  for (const x of xs) for (const y of [-7.2, 7.2]) { c.beginPath(); c.roundRect(x - 3.4, y - 1.6, 6.8, 3.2, 1.2); c.fillStyle = "#1b1a17"; c.fill(); }
}
function loco(c) {
  bogies(c, [-11, -3, 9]);
  poly(c, [-17, -7.5, 10, -7.5, 17, -3.5, 17, 3.5, 10, 7.5, -17, 7.5]); metal(c, 17, FIELD);
  c.beginPath(); c.roundRect(-16, -6, 10, 12, 1.4); metal(c, 8, ["#b9c2a8", "#4c5741", "#151a12"], "rgba(0,0,0,.6)", 0.6); // the cab
  glass(c, -8.5, 0, 1.2, 4, "#ffe08a");
  lines(c, [-4, -7, -4, 7, 3, -7, 3, 7, 10, -6, 10, 6]);
  rivets(c, [-1, -5.5, -1, 5.5, 6.5, -5.5, 6.5, 5.5, 13, -2.5, 13, 2.5]);
  c.fillStyle = "#e2b83a"; c.fillRect(15.4, -3.2, 1.6, 6.4); // the plough's warning stripe
}
function gunwagon(c) {
  bogies(c, [-9, 9]);
  c.beginPath(); c.roundRect(-15, -7, 30, 14, 1.6); metal(c, 15, FIELD);
  c.fillStyle = "rgba(0,0,0,.22)"; c.fillRect(-15, -7, 3, 14); c.fillRect(12, -7, 3, 14);
  rivets(c, [-12, -5, -12, 5, 12, -5, 12, 5], "rgba(0,0,0,.4)");
}
function armorwagon(c) {
  bogies(c, [-9, 9]);
  c.beginPath(); c.roundRect(-15, -7.5, 30, 15, 2); metal(c, 15, ["#c9cdbf", "#5c6152", "#1a1c16"]);
  lines(c, [-9, -7.5, -9, 7.5, -3, -7.5, -3, 7.5, 3, -7.5, 3, 7.5, 9, -7.5, 9, 7.5], "rgba(0,0,0,.3)", 0.6);
  c.fillStyle = "#1a1c16"; for (const x of [-12, -6, 0, 6]) c.fillRect(x + 1, -1, 3, 2); // gun slits
  rivets(c, [-13, -6, 13, -6, -13, 6, 13, 6]);
}
function gunboat(c) {
  poly(c, [-15, -6.5, 6, -6.5, 16, 0, 6, 6.5, -15, 6.5]); metal(c, 16, ["#d9dee4", "#6c7682", "#1b2028"]);
  poly(c, [-13, -4.5, 5, -4.5, 12, 0, 5, 4.5, -13, 4.5]); metal(c, 12, ["#c4c9b8", "#7d8270", "#2a2c24"], "rgba(0,0,0,.45)", 0.5); // the deck
  c.beginPath(); c.roundRect(-11, -3.5, 7, 7, 1.2); metal(c, 6, ["#eef0f2", "#8a929e", "#262b33"], "rgba(0,0,0,.6)", 0.5); // the bridge
  glass(c, -5.5, 0, 0.9, 2.6, "#9fd8ff");
}

// ---- Turrets: a vehicle's gun on a ring of its own, turned to the ship (render.js TURRETS), drawn along +x ------
/** A ring of radius r (none with r 0, a dark hole with `hole`) and the barrel `off` units out, `k` times its size. */
function turretOf(r, colors, off, k, hole = 0) {
  return (c) => {
    if (r) { circle(c, 0, 0, r); metal(c, r, colors); }
    if (hole) { circle(c, 0, 0, hole); c.fillStyle = "#2a2f24"; c.fill(); }
    c.save(); c.translate(off, 0); c.scale(k, k); barrel(c); c.restore();
  };
}
const FIELDTOP = ["#e6ead8", "#7d8870", "#23291e"];

// ---- Bosses -------------------------------------------------------------------------------------------------
/** Europe's boss: a twin-hulled armoured gunship, field grey, nose down. */
function bulwark(c) {
  for (const s of [-1, 1]) at(c, s * 92, 4, () => {
    c.beginPath(); c.ellipse(0, 0, 24, 64, 0, 0, TAU); metal(c, 60, ["#dfe5cf", "#66735a", "#1a2016"], "#0b0d08", 1.3);
    c.beginPath(); c.ellipse(0, 6, 15, 50, 0, 0, TAU); metal(c, 46, ["#c9d1b6", "#56634a", "#161b12"], "rgba(0,0,0,.55)", 0.7);
    for (const y of [-46, 54]) { c.beginPath(); c.roundRect(-7, y - 6, 14, 12, 3); metal(c, 8, ["#c0c6d0", "#555a66", "#15171c"]); }
  });
  poly(c, mirror([0, 58, 30, 54, 70, 30, 72, -30, 40, -52, 0, -56]));
  metal(c, 76, ["#e6ead8", "#77826a", "#1d2319"], "#0b0d08", 1.4);
  poly(c, mirror([0, 44, 22, 40, 44, 18, 46, -22, 24, -40, 0, -42])); metal(c, 46, ["#f0f2e6", "#8a9478", "#252b1f"], "rgba(0,0,0,.6)", 0.8);
  lines(c, [-70, 0, -46, 0, 46, 0, 70, 0, -60, -36, -60, 26, 60, -36, 60, 26, -26, -48, 26, -48], "rgba(0,0,0,.35)", 0.8);
  c.fillStyle = "#e2b83a"; for (const s of [-1, 1]) c.fillRect(s * 92 - 9, 60, 18, 3); // the bows' warning stripes
  rivets(c, [-64, 8, 64, 8, -36, -30, 36, -30, -36, 40, 36, 40, 0, -50, -92, -20, 92, -20, -92, 24, 92, 24]);
}
function sentry(c) {
  poly(c, mirror([0, 48, 30, 46, 62, 34, 84, 10, 84, -18, 66, -38, 34, -46, 0, -44]));
  metal(c, 80, ["#e9c2a6", "#8e4b3a", "#2a120d"], "#0d0705", 1.4);
  poly(c, mirror([0, 40, 26, 36, 46, 18, 48, -10, 32, -30, 0, -32])); metal(c, 50, ["#f2d6c2", "#a3624d", "#33170f"], "rgba(0,0,0,.6)", 0.8);
  lines(c, [-82, -4, -48, -4, 48, -4, 82, -4, -64, -34, -64, 30, 64, -34, 64, 30, -30, -40, 30, -40], "rgba(0,0,0,.35)", 0.8);
  for (const x of [-72, 72]) at(c, x, -36, () => { c.beginPath(); c.roundRect(-7, -8, 14, 16, 3); metal(c, 9, ["#c0c6d0", "#555a66", "#15171c"]); });
  rivets(c, [-76, 0, 76, 0, -40, -24, 40, -24, -40, 26, 40, 26, 0, -38]);
}
function hive(c) {
  c.beginPath(); c.ellipse(0, 0, 104, 58, 0, 0, TAU); metal(c, 100, ["#efe3a0", "#9a7c2c", "#2b200a"], "#0d0904", 1.4);
  c.beginPath(); c.ellipse(0, 4, 72, 40, 0, 0, TAU); metal(c, 72, ["#ffe9a8", "#b08832", "#3a2a0c"], "rgba(0,0,0,.6)", 0.8);
  c.strokeStyle = "rgba(40,26,4,.45)"; c.lineWidth = 0.7;
  for (let y = -30; y <= 40; y += 10) for (let x = -64 + ((y / 10) % 2 ? 5 : 0); x <= 64; x += 10) {
    if ((x / 72) ** 2 + ((y - 4) / 40) ** 2 > 0.85) continue;
    c.beginPath();
    for (let k = 0; k < 6; k++) { const a = (k / 6) * TAU; c.lineTo(x + Math.cos(a) * 4.6, y + Math.sin(a) * 4.6); }
    c.closePath(); c.stroke();
  }
  for (const s of [-1, 1]) at(c, s * 92, -30, () => { c.beginPath(); c.ellipse(0, 0, 16, 12, s * 0.5, 0, TAU); metal(c, 16, OLIVE); });
}
function crawler(c) {
  for (const s of [-1, 1]) for (const y of [-50, -10, 30]) {
    c.save(); c.translate(s * 108, y); c.rotate(s * 0.25);
    c.beginPath(); c.roundRect(-22, -6, 44, 12, 4); metal(c, 16, ["#c8c0b0", "#5a5248", "#16130f"]);
    c.restore();
  }
  poly(c, mirror([0, 74, 40, 70, 90, 50, 118, 14, 118, -34, 92, -66, 40, -74, 0, -72]));
  metal(c, 120, ["#e6c38f", "#8c5a2a", "#22140a"], "#0b0704", 1.6);
  poly(c, mirror([0, 62, 34, 56, 64, 34, 70, -8, 54, -44, 0, -50])); metal(c, 70, ["#f4d9a8", "#a8713a", "#2e1a0c"], "rgba(0,0,0,.6)", 0.8);
  lines(c, [-116, -10, -70, -10, 70, -10, 116, -10, -90, -60, -90, 46, 90, -60, 90, 46, -40, -70, 40, -70], "rgba(0,0,0,.35)", 0.9);
  for (const x of [-36, 0, 36]) at(c, x, -61, () => { c.beginPath(); c.roundRect(-6, -9, 12, 18, 3); metal(c, 9, ["#c0c6d0", "#555a66", "#15171c"]); });
  rivets(c, [-104, 0, 104, 0, -60, -40, 60, -40, -60, 40, 60, 40, 0, -60, -20, 66, 20, 66]);
}
/** The dam: its reservoir at the top (fading into the valley above), the curved wall with a road along its
 *  crown, the turbine hall in the middle, and spillways below with white water. Its parts sit on the wall. */
function dam(c) {
  const g = c.createLinearGradient(0, -85, 0, 20);
  g.addColorStop(0, "rgba(61,92,106,0)"); g.addColorStop(0.3, "rgba(61,92,106,.85)"); g.addColorStop(1, "#365564");
  c.beginPath(); c.moveTo(-180, -85); c.lineTo(180, -85); c.lineTo(180, 30); c.quadraticCurveTo(0, 4, -180, 30); c.closePath();
  c.fillStyle = g; c.fill();
  c.strokeStyle = "rgba(200,225,235,.22)"; c.lineWidth = 0.8;
  for (const y of [-40, -22, -6]) { c.beginPath(); c.moveTo(-120, y); c.quadraticCurveTo(0, y - 4, 120, y); c.stroke(); }
  // The spillways: white water down two chutes.
  for (const x of [-62, 62]) {
    c.fillStyle = "rgba(40,60,70,.8)"; c.fillRect(x - 11, 40, 22, 45);
    const w = c.createLinearGradient(0, 40, 0, 85); w.addColorStop(0, "rgba(240,248,250,.95)"); w.addColorStop(1, "rgba(240,248,250,0)");
    c.fillStyle = w; c.fillRect(x - 8, 40, 16, 45);
  }
  // The wall: a thick arch bowed towards the water, lit along its crown.
  const arch = (dy, w) => { c.beginPath(); c.moveTo(-182, 40 + dy); c.quadraticCurveTo(0, 10 + dy, 182, 40 + dy); c.lineWidth = w; };
  arch(6, 28); c.strokeStyle = "rgba(20,20,20,.35)"; c.stroke();
  arch(0, 24); c.strokeStyle = "#9d998e"; c.stroke();
  arch(-8, 6); c.strokeStyle = "#d6d2c6"; c.stroke();
  arch(8, 3); c.strokeStyle = "#6e6a62"; c.stroke();
  c.setLineDash([4, 5]); arch(-1, 0.8); c.strokeStyle = "rgba(255,255,255,.45)"; c.stroke(); c.setLineDash([]);
  // The turbine hall on the wall.
  c.beginPath(); c.roundRect(-30, 14, 60, 34, 4); metal(c, 34, ["#e4e0d6", "#8e897e", "#2e2b26"], "#121110", 1.1);
  lines(c, [-30, 22, 30, 22, -10, 14, -10, 48, 10, 14, 10, 48], "rgba(0,0,0,.3)", 0.7);
}
function sluice(c) { // a sluice gate: a steel gate in a concrete frame, its hoist on top
  c.beginPath(); c.roundRect(-17, -15, 34, 30, 3); metal(c, 18, ["#e2ddd2", "#8f8a80", "#2c2a26"], "#0d0c0b", 1);
  c.beginPath(); c.roundRect(-12, -9, 24, 20, 2); metal(c, 12, ["#c9d2dc", "#5d6878", "#1a1f27"], "rgba(0,0,0,.6)", 0.7);
  lines(c, [-12, -3, 12, -3, -12, 3, 12, 3, -12, 8, 12, 8], "rgba(0,0,0,.4)", 0.6);
  c.fillStyle = "#e2b83a"; c.fillRect(-15, -14, 30, 3);
  rivets(c, [-15, 12, 15, 12, -15, -10, 15, -10]);
}
function bturret(c) {
  circle(c, 0, 0, 15); metal(c, 15, ["#d8dde6", "#6a707c", "#1b1d23"]);
  circle(c, 0, 0, 9); metal(c, 9, ["#f0c0a0", "#9a4a32", "#2e120a"], "rgba(0,0,0,.6)", 0.7);
  rivets(c, [-12, 0, 12, 0, 0, -12, 0, 12, -8.5, -8.5, 8.5, 8.5, -8.5, 8.5, 8.5, -8.5]);
}
function plate(c) {
  const pts = [];
  for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU + TAU / 12; pts.push(Math.cos(a) * 18, Math.sin(a) * 18); }
  poly(c, pts); metal(c, 18, ["#e6e9ee", "#8890a0", "#24272f"], "#0b0c10", 1.1);
  const inner = pts.map((v) => v * 0.62);
  poly(c, inner); metal(c, 12, ["#cfd4dc", "#6c7484", "#1c1f26"], "rgba(0,0,0,.5)", 0.6);
  rivets(c, pts.map((v) => v * 0.82));
}
function core(c) {
  circle(c, 0, 0, 22); metal(c, 22, ["#c8ccd6", "#4a4e5a", "#121318"], "#08090c", 1.1);
  circle(c, 0, 0, 15); c.fillStyle = "#2a0a06"; c.fill();
}

// ---- Pods ---------------------------------------------------------------------------------------------------
function podgun(c) {
  c.beginPath(); c.roundRect(-3.5, -7, 7, 14, 3); metal(c, 7, STEEL);
  c.fillStyle = "#1a1f2b"; c.fillRect(-1, -8, 2, 3);
  c.fillStyle = "#e0662e"; c.fillRect(-3.5, 3, 7, 1.6);
}
function hunter(c) {
  c.beginPath(); c.roundRect(-4, -6, 8, 13, 3); metal(c, 7, STEEL);
  glow(c, 0, -2, 2.6, "#7dffb0", "rgba(0,255,120,0)");
  lines(c, [0, -6, 0, -10], "#c8d0e0", 0.8);
}
function guard(c) {
  circle(c, 0, 0, 5); metal(c, 6, STEEL);
  glass(c, 0, 0, 2.6, 2.6);
}

// ---- Bullets and shots ----------------------------------------------------------------------------------------
// Enemy bullets: hot pink, magenta and violet with a dark rim and a white core, never a colour of the ground; a real
// weapon's rounds (tracers, rockets, missiles) keep a red-pink glow for the same reason. The ship's own shots are
// cool and pale (white heads on pale cyan streaks), drawn a little see-through, and never glow red.
function orb(c) {
  circle(c, 0, 0, 5.2); c.fillStyle = "#2a0614"; c.fill();
  const g = c.createRadialGradient(-0.8, -0.8, 0, 0, 0, 4.2);
  g.addColorStop(0, "#ffffff"); g.addColorStop(0.35, "#ffb3d0"); g.addColorStop(0.7, "#ff2e7e"); g.addColorStop(1, "#c0105a");
  circle(c, 0, 0, 4.2); c.fillStyle = g; c.fill();
}
function edart(c) { // along +x
  c.beginPath(); c.ellipse(0, 0, 6.6, 3.4, 0, 0, TAU); c.fillStyle = "#26061f"; c.fill();
  c.beginPath(); c.ellipse(0.4, 0, 5.4, 2.3, 0, 0, TAU);
  const g = c.createLinearGradient(-5, 0, 6, 0); g.addColorStop(0, "#b0108a"); g.addColorStop(0.6, "#ff5ad9"); g.addColorStop(1, "#ffffff");
  c.fillStyle = g; c.fill();
}
/** The J-20's PL-10 missile, nose up (the renderer turns it along its flight). From Blender (pl10.py); this is
 *  the code drawing for the switch. */
function pl10(c) {
  for (const s of [-1, 1]) { poly(c, [s * 0.7, 2.6, s * 2.5, 4.9, s * 2.5, 5.6, s * 0.7, 5.4]); c.fillStyle = "#c9ccd2"; c.fill(); c.strokeStyle = "#101318"; c.lineWidth = 0.4; c.stroke(); }
  c.beginPath(); c.roundRect(-0.85, -5.5, 1.7, 11, 0.85); metal(c, 3, ["#ffffff", "#e4e6ea", "#80868f"], "#101318", 0.5);
  c.fillStyle = "#b8402e"; c.fillRect(-0.85, -3.4, 1.7, 0.8);
  c.beginPath(); c.ellipse(0, -4.6, 0.85, 1, 0, 0, TAU); c.fillStyle = "#3c4552"; c.fill();
}
/** The helicopters' Hydra 70 rocket, nose up. From Blender (hydra.py); this is the code drawing for the switch. */
function hydra(c) {
  for (const s of [-1, 1]) { poly(c, [s * 0.5, 2.6, s * 1.5, 3.4, s * 1.5, 4, s * 0.5, 3.9]); c.fillStyle = "#9a9ea6"; c.fill(); }
  c.beginPath(); c.roundRect(-0.6, -4, 1.2, 8, 0.6); metal(c, 2, ["#ffffff", "#d8d6cc", "#7a786e"], "#101318", 0.4);
  c.fillStyle = "#66673a"; c.fillRect(-0.6, -4, 1.2, 2.8);
  c.fillStyle = "#e2c23a"; c.fillRect(-0.6, -2.2, 1.2, 0.35);
}
/** The Mi-26's S-8 rocket, nose up. From Blender (s8.py); this is the code drawing for the switch. */
function s8(c) {
  for (const s of [-1, 1]) { poly(c, [s * 0.5, 3.1, s * 1.7, 4.6, s * 1.7, 5, s * 0.5, 4.3]); c.fillStyle = "#5a5e56"; c.fill(); }
  c.beginPath(); c.roundRect(-0.65, -4.5, 1.3, 9, 0.65); metal(c, 2, ["#b5bba6", "#7c8270", "#3a3d32"], "#101318", 0.4);
  c.fillStyle = "#7f7a4c"; c.beginPath(); c.moveTo(-0.65, -1.8); c.lineTo(0, -4.6); c.lineTo(0.65, -1.8); c.closePath(); c.fill();
  c.fillStyle = "#b8402e"; c.fillRect(-0.65, -1.9, 1.3, 0.4);
}
/** A cannon round in flight, flying up: what you see of a real one is its tracer, so it's light, not a thing, and
 *  drawn in code. A white-hot head (its middle `head` units above the sprite's middle; the renderer puts it on the
 *  bullet) on an orange streak that fades behind it, in a red-pink glow so it reads as an enemy bullet.
 *  The calibre sets the size: a machine gun's thin short spark, a 23 to 30 mm cannon's (the F-35A's 25 mm), a
 *  76 mm shell's fat bright one, a 120 mm tank round's long white streak (it flies fast and burns bright). */
function tracerOf({ len, w, head, glowR, hot = "#ffd27a", tail = "rgba(255,122,40,.9)" }) {
  return (c) => {
    const top = -head - w * 1.4;
    c.save(); c.translate(0, -head + len * 0.22); c.scale(1, (len * 0.5) / glowR + 0.6); glow(c, 0, 0, glowR, "rgba(255,46,126,.85)", "rgba(255,46,126,0)"); c.restore();
    // A dark rim round the streak, fading with it, as the orbs have: it reads on sand and snow too.
    const rim = c.createLinearGradient(0, top - 0.8, 0, top + len);
    rim.addColorStop(0, "rgba(58,4,24,.95)"); rim.addColorStop(0.5, "rgba(58,4,24,.6)"); rim.addColorStop(1, "rgba(58,4,24,0)");
    c.beginPath(); c.roundRect(-w / 2 - 0.85, top - 0.85, w + 1.7, len + 0.85, w / 2 + 0.85); c.fillStyle = rim; c.fill();
    c.save(); c.translate(0, -head); c.scale(1, 1.5); glow(c, 0, 0, w * 1.15, "rgba(255,60,130,.95)", "rgba(255,60,130,0)"); c.restore();
    const g = c.createLinearGradient(0, top, 0, top + len);
    g.addColorStop(0, "#ffffff"); g.addColorStop(0.18, hot); g.addColorStop(0.55, tail); g.addColorStop(1, "rgba(255,60,20,0)");
    c.beginPath(); c.roundRect(-w / 2, top, w, len, w / 2); c.fillStyle = g; c.fill();
    c.beginPath(); c.ellipse(0, -head, w * 0.4, w * 0.7, 0, 0, TAU); c.fillStyle = "#ffffff"; c.fill();
    c.strokeStyle = "rgba(120,10,40,.55)"; c.lineWidth = 0.5; c.stroke();
  };
}
/** A gun's muzzle flash, pointing along +x from the muzzle (at the sprite's left middle): a white-hot core, a tongue
 *  of flame ahead and two side jets (a muzzle brake), drawn for a few frames after a shot. Not a bullet: no glow. */
function muzzle(c) {
  c.translate(-7, 0);
  glow(c, 1.5, 0, 6, "rgba(255,220,150,.55)", "rgba(255,140,40,0)");
  const tongue = (a, l, w) => {
    c.save(); c.rotate(a);
    const g = c.createLinearGradient(0, 0, l, 0);
    g.addColorStop(0, "#ffffff"); g.addColorStop(0.35, "rgba(255,224,140,.95)"); g.addColorStop(1, "rgba(255,110,30,0)");
    c.beginPath(); c.moveTo(0, -w); c.quadraticCurveTo(l * 0.5, -w * 1.1, l, 0); c.quadraticCurveTo(l * 0.5, w * 1.1, 0, w); c.closePath();
    c.fillStyle = g; c.fill(); c.restore();
  };
  tongue(0, 13, 2.2); tongue(1.45, 5, 1.3); tongue(-1.45, 5, 1.3);
  glow(c, 0.8, 0, 2.2, "#ffffff", "rgba(255,255,255,0)");
}
/** A round from your own guns, flying up: a white head on a pale streak, cool colours and no glow, so it never looks
 *  like an enemy's tracer (warm, in a red-pink glow). `head` above the middle is on the shot. */
function roundOf({ len, w, head, col }) {
  return (c) => {
    const top = -head - w;
    const g = c.createLinearGradient(0, top, 0, top + len);
    g.addColorStop(0, "#ffffff"); g.addColorStop(0.2, col); g.addColorStop(1, "rgba(120,200,255,0)");
    c.beginPath(); c.roundRect(-w / 2, top, w, len, w / 2); c.fillStyle = g; c.fill();
    c.beginPath(); c.ellipse(0, -head, w * 0.42, w * 0.8, 0, 0, TAU); c.fillStyle = "#ffffff"; c.fill();
  };
}
/** A flak shell from your ship, flying up: a short warm-white spark (its time fuse burning) on a pale streak. */
function flakShell(c) {
  roundOf({ len: 9, w: 2.6, head: 3.2, col: "rgba(255,246,214,.95)" })(c);
  glow(c, 0, -3.2, 2.4, "rgba(255,250,225,.8)", "rgba(255,240,200,0)");
}
/** What comes out of a missile or rocket flying up: the motor's flame at the top (at the nozzle) and a trail of
 *  white smoke below it, fading. The renderer stretches it as the missile gets going. */
function rocketfire(c) {
  const g = c.createLinearGradient(0, -12, 0, 12);
  g.addColorStop(0, "rgba(245,244,238,.75)"); g.addColorStop(1, "rgba(225,224,218,0)");
  c.beginPath(); c.moveTo(-0.8, -11.2); c.lineTo(0.8, -11.2); c.lineTo(2.4, 12); c.lineTo(-2.4, 12); c.closePath(); c.fillStyle = g; c.fill();
  glow(c, 0, -10, 3.8, "rgba(255,236,170,1)", "rgba(255,110,30,0)");
  glow(c, 0, -10.8, 1.6, "#ffffff", "rgba(255,255,255,0)");
}
/** A soft red-pink glow under a missile or rocket, so it reads as an enemy bullet on any ground, as the orbs do. */
function rocketglow(c) {
  c.save(); c.scale(1, 1.6);
  glow(c, 0, 0, 6.8, "rgba(255,46,126,.55)", "rgba(255,46,126,0)");
  c.restore();
}
function big(c) {
  circle(c, 0, 0, 8.6); c.fillStyle = "#1a0630"; c.fill();
  const g = c.createRadialGradient(-1.2, -1.2, 0, 0, 0, 7.4);
  g.addColorStop(0, "#ffffff"); g.addColorStop(0.3, "#e3c2ff"); g.addColorStop(0.7, "#a24dff"); g.addColorStop(1, "#6a1fd0");
  circle(c, 0, 0, 7.4); c.fillStyle = g; c.fill();
}
function streak(col, w, h) {
  return (c) => {
    c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, w / 2);
    const g = c.createLinearGradient(0, -h / 2, 0, h / 2);
    g.addColorStop(0, "#ffffff"); g.addColorStop(0.35, col); g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g; c.fill();
  };
}
/** Your seekers' missile, nose up, body only (the renderer draws its flame and smoke). From Blender (seeker.py);
 *  this is the code drawing for the switch. The swarm's missiles are the same sprite, smaller. */
function missile(c) {
  for (const y of [4.5, -4.4]) {
    const big = y > 0;
    poly(c, mirror([0.6, y - (big ? 1.6 : 0.8), big ? 2.2 : 1.6, y + (big ? 0 : -0.1), big ? 2.2 : 1.6, y + (big ? 0.7 : 0.3), 0.6, y + 0.8]));
    c.fillStyle = "#b8c0cc"; c.fill(); c.strokeStyle = "#10131a"; c.lineWidth = 0.4; c.stroke();
  }
  c.beginPath(); c.roundRect(-0.65, -6.5, 1.3, 13, 0.65); metal(c, 2, ["#ffffff", "#e4e8ee", "#7e8796"], "#10131a", 0.45);
  c.fillStyle = "#e0662e"; c.fillRect(-0.65, -3.8, 1.3, 0.55);
  c.beginPath(); c.ellipse(0, -5.8, 0.62, 0.75, 0, 0, TAU); c.fillStyle = "#24384a"; c.fill();
}
/** Your ship's rocket, nose up, body only. From Blender (rocket.py); this is the code drawing for the switch. */
function rocket70(c) {
  for (const s of [-1, 1]) { poly(c, [s * 0.5, 3.6, s * 1.4, 4.2, s * 1.4, 4.7, s * 0.5, 4.8]); c.fillStyle = "#8d9bb3"; c.fill(); }
  c.beginPath(); c.roundRect(-0.6, -2.4, 1.2, 7.4, 0.5); metal(c, 2, ["#ffffff", "#c9ced8", "#5d6676"], "#10131a", 0.4);
  c.fillStyle = "#5d6a80"; c.beginPath(); c.moveTo(-0.6, -2.4); c.lineTo(0, -5); c.lineTo(0.6, -2.4); c.closePath(); c.fill();
  c.fillStyle = "#e0662e"; c.fillRect(-0.6, -2.4, 1.2, 0.4);
}

// ---- Pickups ------------------------------------------------------------------------------------------------
function coin(r, tone) {
  return (c) => {
    const pts = [];
    for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU; pts.push(Math.cos(a) * r, Math.sin(a) * r); }
    poly(c, pts); metal(c, r, tone, "#2a1a02", 0.8);
    poly(c, [0, -r * 0.5, r * 0.42, 0, 0, r * 0.5, -r * 0.42, 0]); c.fillStyle = "rgba(255,255,255,.75)"; c.fill();
  };
}
function capsule(col, mark) {
  return (c) => {
    glow(c, 0, 0, 11, col.replace(")", ",.45)").replace("rgb", "rgba"));
    c.beginPath(); c.roundRect(-7, -7, 14, 14, 4); metal(c, 7, ["#ffffff", col, "#0c1a24"], "#05090c", 0.8);
    c.fillStyle = "#ffffff"; c.strokeStyle = "#ffffff"; c.lineWidth = 2.2;
    if (mark === "P") { c.font = "900 10px system-ui, sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("P", 0, 0.6); }
    else if (mark === "+") { c.beginPath(); c.moveTo(-3.6, 0); c.lineTo(3.6, 0); c.moveTo(0, -3.6); c.lineTo(0, 3.6); c.stroke(); }
    else { c.beginPath(); c.arc(0, 0.5, 3.6, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); c.beginPath(); c.moveTo(0, -2.6); c.lineTo(0, 3.6); c.stroke(); }
  };
}

// name, width, height (field units), draw, with a shadow
const DEFS = [
  ["dart", 22, 24, dart, true], ["wasp", 30, 27, wasp, true], ["drone", 18, 18, drone, true], ["prop", 8, 3, prop], ["diver", 20, 26, diver, true],
  ["brute", 48, 44, brute, true], ["warden", 64, 70, warden, true], ["zeppelin", 54, 146, zeppelin, true],
  ["turret", 30, 30, turret], ["barrel", 34, 8, barrel], ["tank", 28, 26, tank, true], ["bunker", 38, 38, bunker],
  ["sam", 30, 30, sam], ["sam2", 32, 32, sam2], ["samtruck", 30, 22, samtruck, true],
  ["ttank", 32, 26, ttank, true], ["radarpost", 30, 30, radarpost], ["radardish", 30, 26, radardish], ["gondola", 22, 26, gondola, true],
  ["dam", 368, 176, dam], ["sluice", 38, 34, sluice],
  ["samrack", 26, 10, rack(1, true)], ["samrackE", 26, 10, rack(1, false)], ["samrack2", 26, 16, rack(2, true)], ["samrack2E", 26, 16, rack(2, false)],
  ["emissile", 10, 22, emissile, true],
  ["jet", 26, 30, jet, true], ["heli", 24, 42, heli, true], ["littlebird", 16, 26, littlebird, true], ["rotor", 34, 34, rotorOf(4)], ["rotor5", 34, 34, rotorOf(5)], ["rotor8", 34, 34, rotorOf(8)], ["fueltank", 22, 22, fueltank],
  ["radar", 26, 26, radarBase], ["dish", 30, 14, dish], ["hangar", 38, 42, hangar],
  ["hover", 32, 24, hover, true], ["icebreaker", 72, 26, icebreaker, true], ["hatch", 26, 26, hatch], ["submarine", 112, 254, submarine, true],
  ["loco", 36, 20, loco, true], ["gunwagon", 32, 18, gunwagon, true], ["armorwagon", 32, 18, armorwagon, true], ["gunboat", 46, 14, (c) => { c.scale(1.32, 1); gunboat(c); }, true],
  // Turrets, their ring in the middle (render.js TURRETS).
  ["tankT", 40, 16, turretOf(5.5, ["#fff0c0", "#b49660", "#3e321b"], 6, 0.6), true], ["ttankT", 40, 16, turretOf(5.5, ["#eef3e2", "#7d8c72", "#262e22"], 6, 0.6), true],
  ["samtruckR", 30, 14, (c) => { c.translate(3, 0); rack(1, true)(c); }, true], ["samtruckRE", 30, 14, (c) => { c.translate(3, 0); rack(1, false)(c); }, true],
  ["hoverT", 20, 10, turretOf(0, null, 4, 0.5), true], ["locoT", 30, 12, turretOf(4.6, FIELDTOP, 5, 0.65), true],
  ["gunwagonT", 32, 14, turretOf(6.2, FIELDTOP, 6, 0.65, 3), true], ["gunboatT", 28, 10, turretOf(3.6, GREY, 6, 0.5), true],
  ["icebreakerT", 30, 10, turretOf(0, null, 6, 0.62), true],
  ["turretT", 40, 14, turretOf(0, null, 7, 0.8), true], ["bunkerT", 36, 14, turretOf(0, null, 9, 0.6), true], // the gun nest's and the bunker's guns
  ["bulwark", 248, 138, bulwark, true], ["sentry", 172, 100, sentry, true], ["hive", 214, 124, hive, true], ["crawler", 264, 154, crawler, true],
  ["bturret", 32, 32, bturret], ["plate", 38, 38, plate], ["core", 46, 46, core], ["bbarrel", 40, 10, (c) => { c.scale(1.2, 1.3); barrel(c); }],
  ["podgun", 10, 16, podgun, true], ["hunter", 10, 22, hunter, true], ["guard", 12, 12, guard, true],
  ["orb", 12, 12, orb], ["dartb", 14, 8, edart], ["big", 18, 18, big], ["pl10", 6, 14, pl10], ["hydra", 4, 10, hydra], ["s8", 4, 11, s8], ["rocketfire", 8, 24, rocketfire], ["rocketglow", 14, 22, rocketglow],
  // Enemy tracers by calibre (render.js LOOKS), and the muzzle flash.
  ["tracerS", 7, 16, tracerOf({ len: 9, w: 1.7, head: 3.2, glowR: 3.4, hot: "#ffe3a0" })],
  ["tracer", 10, 20, tracerOf({ len: 15, w: 3, head: 4.2, glowR: 4.8 })],
  ["tracerM", 12, 26, tracerOf({ len: 19, w: 3.8, head: 5.5, glowR: 5.6, hot: "#fff0b8" })],
  ["tracerL", 12, 40, tracerOf({ len: 32, w: 3.2, head: 9, glowR: 5.4, hot: "#fff6dc", tail: "rgba(255,200,120,.85)" })],
  ["muzzle", 22, 14, muzzle], ["puff", 20, 20, (c) => glow(c, 0, 0, 10, "rgba(48,42,38,1)", "rgba(48,42,38,0)")],
  // Your own shots (render.js SHOTS): rounds as cool streaks, flak shells, missiles and rockets from Blender.
  ["needle", 4, 18, roundOf({ len: 15, w: 2.4, head: 5, col: "rgba(160,236,255,.9)" })], ["fan", 5, 10, roundOf({ len: 7, w: 2.6, head: 2, col: "rgba(170,240,255,.9)" })],
  ["lance", 12, 36, streak("#bfe6ff", 7, 34)],
  ["missile", 5, 15, missile], ["wing", 3, 14, roundOf({ len: 11, w: 1.8, head: 4, col: "rgba(150,236,255,.9)" })],
  ["twin", 5, 18, roundOf({ len: 14, w: 3, head: 5, col: "rgba(214,242,255,.95)" })],
  ["rocket", 4, 12, rocket70], ["flak", 6, 12, flakShell], ["pod", 3, 12, roundOf({ len: 10, w: 1.6, head: 3.6, col: "rgba(168,244,255,.9)" })],
  ["hunterShot", 4, 12, roundOf({ len: 10, w: 2.2, head: 3.6, col: "rgba(125,255,190,.95)" })],
  ["credit", 12, 12, coin(5, ["#fff6c0", "#e8b52c", "#6a4806"])], ["creditBig", 16, 16, coin(7, ["#ffffff", "#ffd23f", "#8a5a00"])],
  ["power", 24, 24, capsule("rgb(40,180,255)", "P")], ["shield", 24, 24, capsule("rgb(60,140,255)", "S")], ["hull", 24, 24, capsule("rgb(60,190,110)", "+")],
];
