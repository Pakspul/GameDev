// What destroyed ground enemies leave on the ground for the rest of the level: a scorch mark, a crater with
// a lit rim and rubble, or a burnt-out wreck for anything with tracks or wheels. Painted once into the cached
// ground strips (background.js: Terrain.addDecal), so they cost nothing per frame. Dark and dull on purpose:
// they must never be mistaken for a bullet, a pickup or anything still alive.
//
// A decal: { x, m (map position: distance flown, growing upwards), r (the enemy's radius), kind (its type),
// ang (its heading), seed (for the small differences) }.
import { hashUnit } from "../rng.js";

const TAU = Math.PI * 2;
const WRECKS = { tank: 1, samtruck: 1, hover: 1, loco: 1, gunwagon: 1, armorwagon: 1 };
/** Aircraft shot on the ground, and hangars: their own wrecks (an army base, levels/bases.js). */
const PLANES = { parked: 1, jet: 1, heli: 1 };

/** How far a decal reaches from its centre (for finding the strips it touches). */
export const decalReach = (d) => d.r * 1.9 + 4;

/** Paint the decals that touch the map range [m0, m1) into a strip whose top is at m1 (y = m1 − m). */
export function paintDecals(c, decals, m0, m1) {
  for (const d of decals) {
    const R = decalReach(d);
    if (d.m + R < m0 || d.m - R > m1) continue;
    c.save();
    c.translate(d.x, m1 - d.m);
    if (d.kind === "icehole") { iceHole(c, d); c.restore(); continue; }
    if (d.kind === "icebreaker") { sunk(c, d); c.restore(); continue; }
    scorch(c, d, R);
    if (WRECKS[d.kind]) wreck(c, d);
    else if (PLANES[d.kind]) planeWreck(c, d);
    else if (d.kind === "hangar") hangarWreck(c, d);
    else { crater(c, d); rubble(c, d); }
    c.restore();
  }
}

const h = (d, i) => hashUnit(d.seed, 77, i);

function scorch(c, d, R) {
  const g = c.createRadialGradient(0, 0, 0, 0, 0, R);
  g.addColorStop(0, "rgba(26,18,12,.55)"); g.addColorStop(0.55, "rgba(30,22,14,.3)"); g.addColorStop(1, "rgba(30,22,14,0)");
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fill();
  // Uneven edges: soft blots of soot scattered around, none of them in a pattern.
  for (let i = 0; i < 7; i++) {
    const a = h(d, i) * TAU, r = R * (0.3 + h(d, i + 10) * 0.5), s = R * (0.12 + h(d, i + 20) * 0.16);
    const x = Math.cos(a) * r, y = Math.sin(a) * r, b = c.createRadialGradient(x, y, 0, x, y, s);
    b.addColorStop(0, "rgba(24,16,10,.22)"); b.addColorStop(1, "rgba(24,16,10,0)");
    c.fillStyle = b; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill();
  }
}

function crater(c, d) {
  const r = d.r * (0.62 + h(d, 30) * 0.15);
  c.beginPath(); c.ellipse(0, 0, r, r * 0.88, h(d, 31) * TAU, 0, TAU);
  const g = c.createRadialGradient(-r * 0.25, -r * 0.25, 0, 0, 0, r);
  g.addColorStop(0, "rgba(22,15,10,.85)"); g.addColorStop(0.7, "rgba(48,34,22,.7)"); g.addColorStop(1, "rgba(70,52,34,.45)");
  c.fillStyle = g; c.fill();
  // The rim: lit on the lower right (light from the top left), in shade on the upper left.
  c.lineWidth = 1.4;
  c.strokeStyle = "rgba(255,236,200,.28)"; c.beginPath(); c.arc(0, 0, r + 0.8, -0.2, Math.PI * 0.85); c.stroke();
  c.strokeStyle = "rgba(20,12,6,.4)"; c.beginPath(); c.arc(0, 0, r + 0.8, Math.PI * 0.95, Math.PI * 1.75); c.stroke();
}

function rubble(c, d) {
  const n = d.kind === "bunker" ? 10 : 7, concrete = d.kind === "bunker" || d.kind === "sam" || d.kind === "sam2" || d.kind === "radar";
  for (let i = 0; i < n; i++) {
    const a = h(d, 40 + i) * TAU, r = d.r * (0.35 + h(d, 50 + i) * 0.9), s = 1.2 + h(d, 60 + i) * (concrete ? 2.8 : 2);
    c.save(); c.translate(Math.cos(a) * r, Math.sin(a) * r); c.rotate(h(d, 70 + i) * TAU);
    c.fillStyle = concrete && i % 2 ? "rgba(150,142,126,.85)" : "rgba(58,54,50,.85)";
    c.fillRect(-s / 2, -s / 2, s, s * 0.7);
    c.restore();
  }
  // A launcher's rails, bent and thrown aside.
  if (d.kind === "sam" || d.kind === "sam2") {
    c.save(); c.rotate(h(d, 80) * TAU);
    c.strokeStyle = "rgba(40,42,48,.9)"; c.lineWidth = 1.6;
    c.beginPath(); c.moveTo(-d.r * 0.2, 2); c.lineTo(d.r * 0.5, 0); c.lineTo(d.r * 0.95, -4); c.stroke();
    c.beginPath(); c.moveTo(-d.r * 0.1, -3); c.lineTo(d.r * 0.6, -5); c.stroke();
    c.restore();
  }
}

function wreck(c, d) {
  c.save(); c.rotate(d.ang + (h(d, 90) - 0.5) * 0.5);
  // Tracks or wheels, thrown off, and the burnt hull.
  c.fillStyle = "rgba(20,18,16,.9)";
  c.fillRect(-12, -10, 23, 5); c.fillRect(-11 + h(d, 91) * 3, 5.5, 22, 5);
  c.beginPath(); c.roundRect(-10.5, -6.5, 21, 13, 2.2);
  const g = c.createLinearGradient(-10, -6, 10, 6);
  g.addColorStop(0, "#5a4c3e"); g.addColorStop(0.5, "#2e2620"); g.addColorStop(1, "#15110e");
  c.fillStyle = g; c.fill();
  c.strokeStyle = "rgba(10,8,6,.9)"; c.lineWidth = 0.8; c.stroke();
  // Rust and the turret ring, its hatch open.
  c.fillStyle = "rgba(150,70,30,.55)";
  for (let i = 0; i < 4; i++) c.fillRect(-8 + h(d, 92 + i) * 15, -5 + h(d, 96 + i) * 9, 2, 1.4);
  c.beginPath(); c.arc(-1, 0, 4.2, 0, TAU); c.fillStyle = "#1a1512"; c.fill();
  c.strokeStyle = "rgba(120,100,80,.6)"; c.lineWidth = 0.7; c.stroke();
  c.restore();
}

/** A plane or helicopter burnt out where it stood: a charred fuselage, a wing broken off, scattered bits. */
function planeWreck(c, d) {
  c.save(); c.rotate(d.ang - Math.PI / 2 + (h(d, 100) - 0.5) * 0.4);
  c.fillStyle = "rgba(22,20,18,.92)";
  c.beginPath(); c.moveTo(0, 11); c.lineTo(2.2, 3); c.lineTo(9 - h(d, 101) * 3, -2); c.lineTo(8, -4.5); c.lineTo(2.4, -3.5); c.lineTo(2, -10);
  c.lineTo(-2, -10); c.lineTo(-2.4, -3.5); c.lineTo(-5, -4); c.lineTo(-2.2, 3); c.closePath(); c.fill();
  // The other wing, thrown aside.
  c.save(); c.translate(-9, 2 + h(d, 102) * 4); c.rotate(-0.6 - h(d, 103));
  c.fillRect(-4, -1.6, 8, 3.2); c.restore();
  c.fillStyle = "rgba(150,70,30,.55)";
  for (let i = 0; i < 3; i++) c.fillRect(-1.5 + h(d, 104 + i) * 3, -6 + h(d, 107 + i) * 12, 1.6, 1.2);
  c.restore();
}
/** A hangar collapsed: the roof's ribs fallen in, black inside, a door hanging. */
function hangarWreck(c, d) {
  c.save(); c.rotate(d.ang - Math.PI / 2);
  c.fillStyle = "rgba(18,14,10,.85)"; c.fillRect(-16, -17, 32, 34);
  c.strokeStyle = "rgba(120,112,98,.85)"; c.lineWidth = 1.2;
  c.beginPath();
  for (let i = 0; i < 6; i++) { const y = -14 + i * 5.6, k = (h(d, 110 + i) - 0.5) * 6; c.moveTo(-15, y + k); c.quadraticCurveTo(0, y - k, 15, y + k * 0.5); }
  c.stroke();
  c.fillStyle = "rgba(90,86,76,.9)"; c.save(); c.translate(-6, 17); c.rotate(0.3 + h(d, 117) * 0.4); c.fillRect(0, -1.2, 12, 2.4); c.restore();
  c.restore();
}
// ---- The North Pole -----------------------------------------------------------------------------------------
/** Where the submarine broke through: a hole of open water (d.w × d.h half-sizes) with a ragged lip of snow,
 *  broken slabs tipped up around it and loose chips in the water. */
function iceHole(c, d) {
  const n = 28, pts = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU, k = 0.86 + h(d, i) * 0.2;
    pts.push(Math.cos(a) * d.w * k, Math.sin(a) * d.h * k);
  }
  const shape = (s) => { c.beginPath(); for (let i = 0; i < pts.length; i += 2) c.lineTo(pts[i] * s, pts[i + 1] * s); c.closePath(); };
  shape(1.08); c.fillStyle = "rgba(226,234,241,.9)"; c.fill();
  shape(1.02); c.fillStyle = "#8fa6ba"; c.fill();
  shape(1);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, Math.max(d.w, d.h));
  g.addColorStop(0, "#14283a"); g.addColorStop(1, "#22405a");
  c.fillStyle = g; c.fill();
  // Slabs around the lip, tipped up: a lit face and a dark one.
  for (let i = 0; i < 16; i++) {
    const a = h(d, 100 + i) * TAU, k = 1.02 + h(d, 120 + i) * 0.16, x = Math.cos(a) * d.w * k, y = Math.sin(a) * d.h * k, s = 4 + h(d, 140 + i) * 6;
    c.save(); c.translate(x, y); c.rotate(a + (h(d, 160 + i) - 0.5));
    c.fillStyle = "rgba(60,84,110,.35)"; c.fillRect(-s / 2 + 1.5, -s * 0.35 + 2, s, s * 0.7);
    c.fillStyle = "#e7eef4"; c.fillRect(-s / 2, -s * 0.35, s, s * 0.7);
    c.fillStyle = "#9fb3c6"; c.fillRect(-s / 2, s * 0.05, s, s * 0.3);
    c.restore();
  }
  c.fillStyle = "rgba(200,216,230,.6)";
  for (let i = 0; i < 40; i++) {
    const a = h(d, 200 + i) * TAU, k = 0.25 + h(d, 240 + i) * 0.7, s = 1 + h(d, 280 + i) * 2.4;
    c.beginPath(); c.arc(Math.cos(a) * d.w * k, Math.sin(a) * d.h * k, s, 0, TAU); c.fill();
  }
}
/** A sunk icebreaker: a dark slick on the water with debris and a few chips of ice. */
function sunk(c, d) {
  const R = d.r * 1.6;
  const g = c.createRadialGradient(0, 0, 0, 0, 0, R);
  g.addColorStop(0, "rgba(8,12,16,.7)"); g.addColorStop(0.6, "rgba(14,20,26,.45)"); g.addColorStop(1, "rgba(14,20,26,0)");
  c.fillStyle = g; c.beginPath(); c.ellipse(0, 0, R * 0.7, R, 0, 0, TAU); c.fill();
  for (let i = 0; i < 9; i++) {
    const a = h(d, 300 + i) * TAU, r = R * (0.2 + h(d, 310 + i) * 0.6), s = 1.4 + h(d, 320 + i) * 2.6;
    c.save(); c.translate(Math.cos(a) * r * 0.7, Math.sin(a) * r); c.rotate(h(d, 330 + i) * TAU);
    c.fillStyle = i % 3 ? "rgba(70,40,30,.85)" : "rgba(160,70,50,.8)";
    c.fillRect(-s / 2, -s / 3, s, s * 0.66);
    c.restore();
  }
}
