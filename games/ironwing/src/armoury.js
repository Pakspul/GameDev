// Intel's weapons chapter, the armoury (docs/IRONWING.md, "Intel: weapons"): every gun, pod and special the ship
// can carry, its numbers at any level 1–MAX_LV, how much stronger it gets, what it costs to get there, and the
// firing range it's tried on. Data and rules only, no drawing: the page is in game.js, the live range in
// render/range.js. Texts: "part.<id>" and "part.<id>.what" (the hangar's), "arms.*" in strings.js.
import { PARTS, MAX_LV, START_SHIP, ref, W, H } from "./config.js";
import { dps, focusDps, energyPerSecond, volleyEnergy } from "./weapons.js";
import { spent, upPrice, cloneShip } from "./shop.js";

/** The groups of the chapter, in order: the hangar's slots that hold something that fights. */
export const ARM_GROUPS = ["front", "rear", "pod", "special"];
/** Every weapon: { id (a PARTS id, and its text key), group }, in the order of PARTS within each group. */
export const WEAPONS = ARM_GROUPS.flatMap((g) => Object.keys(PARTS).filter((id) => PARTS[id].slot === g).map((id) => ({ id, group: g })));
export const weaponById = (id) => WEAPONS.find((w) => w.id === id) || null;
export const isWeapon = (id) => !!weaponById(id);
const clampLv = (lv) => Math.max(1, Math.min(MAX_LV, Math.round(lv) || 1));

/** One number for how strong a weapon is at a level, for the chart and "× level 1": a gun's damage per second
 *  (every shot hitting); a special's damage per use (pulse: per target on the screen; sunbeam: over its whole
 *  length; swarm: every missile); a guard pod's bullets blocked per minute. */
export function strength(id, lv) {
  const P = PARTS[id], i = clampLv(lv) - 1;
  if (P.rate) return dps(id, i + 1);
  if (P.guard) return 60 / P.cool[i];
  if (P.dps) return P.dps[i] * P.dur;
  if (P.n) return P.n[i] * P.dmg[i];
  return P.dmg[i];
}
/** What the strength is measured in (a text key: "arms.unit.<k>"). */
export const strengthUnit = (id) => (PARTS[id].rate ? "dps" : PARTS[id].guard ? "blocks" : "use");

/** The numbers of a weapon at a level, as rows { k (the text key "arms.stat.<k>"), v (a number), d (decimals) }.
 *  Only the rows that matter for that kind of weapon. */
export function statsAt(id, lv) {
  const P = PARTS[id], L = clampLv(lv), i = L - 1, out = [];
  const row = (k, v, d = 0) => out.push({ k, v: +v, d });
  if (P.rate) {
    row("dps", dps(id, L), 1);
    if (P.focus || P.hits) row("focus", focusDps(id, L), 1);
    row("rate", P.rate[i], 1);
    row(P.hits ? "jumps" : id === "seekers" ? "missiles" : "streams", P.n[i]);
    row("dmg", P.dmg[i], 2);
    if (P.arc) row("spread", (P.arc[i] * 180) / Math.PI);
    if (P.blast) row("blast", P.blast[i]);
    row("volley", volleyEnergy(id, L), 1);
    row("eps", energyPerSecond(id, L), 1);
  } else if (P.guard) {
    row("guard", P.guard[i], 1);
    row("cool", P.cool[i], 2);
    row("blocks", 60 / P.cool[i], 1);
  } else {
    row("charge", P.charge[i], 1);
    if (P.dps) { row("beamDps", P.dps[i], 0); row("dur", P.dur, 1); }
    else if (P.n) { row("missiles", P.n[i]); row("dmg", P.dmg[i], 1); }
    else row("hitAll", P.dmg[i], 0);
    row("perUse", strength(id, L), 0);
  }
  return out;
}

/** Where the level-L gun sits against the damage curve (config.js CURVE), on one big target: 1 = on it, the same
 *  at every level (its `mult`). Guns only. */
export const vsCurve = (id, lv) => (PARTS[id].rate ? focusDps(id, clampLv(lv)) / ref(clampLv(lv)) : null);

/** What a weapon costs: to buy, everything spent to have it at `lv`, and the next upgrade (0 at the top). */
export function costAt(id, lv) {
  const L = clampLv(lv);
  return { price: PARTS[id].price, total: spent(id, L), next: L < MAX_LV ? upPrice(id, L) : 0 };
}

/** The levels the upgrade table shows: 1–10 (tuned by hand), then every fifth up to MAX_LV. */
export const TABLE_LEVELS = [...Array.from({ length: 10 }, (_, i) => i + 1), ...Array.from({ length: (MAX_LV - 10) / 5 }, (_, k) => 15 + k * 5)];

/** The ship the range flies: only this weapon (both pods for a pod), the rest as the start ship but without a
 *  front gun or a special unless that's the weapon. `own` (a ship): use its generator, shield and hull instead. */
export function rangeShip(id, lv, own = null) {
  const s = cloneShip(own || START_SHIP), P = PARTS[id], L = clampLv(lv);
  s.front = null; s.rear = null; s.podL = null; s.podR = null; s.special = null;
  if (P.slot === "pod") { s.podL = { id, lv: L }; s.podR = { id, lv: L }; }
  else s[P.slot] = { id, lv: L };
  return s;
}

/** How tough the range's targets are. fixed: the same at every level (so a higher level kills faster: the impact
 *  of an upgrade); level: as tough as the weapon's level would meet (threat on the curve: hp × ref(L) / ref(1)). */
export const ARMOURS = ["fixed", "level"];
export const armourFor = (armour, lv) => (armour === "level" ? ref(clampLv(lv)) / ref(1) : 1);

/** One round of the range, ~1,150 map units (32 s): formations from both sides, a dive, one that holds still, a
 *  heavy gunship, a swarm, divers from behind, ground targets. Positions relative to the round's start. */
const ROUND = [
  { at: 0, wave: "dart", path: "swoopL", n: 5, gap: 0.35 },
  { at: 110, wave: "dart", path: "dive", x: 110, n: 3, gap: 0.45 },
  { at: 130, wave: "dart", path: "dive", x: 250, n: 3, gap: 0.45 },
  { at: 230, wave: "wasp", path: "hold", x: 180 },
  { at: 330, wave: "diver", path: "rise", x: 120, n: 2, gap: 0.7 },
  { at: 360, wave: "dart", path: "sideL", n: 4, gap: 0.4 },
  { at: 420, ground: "tank", x: 20, dir: 1 },
  { at: 470, wave: "brute", path: "slow", x: 180 },
  { at: 640, wave: "dart", path: "crossR", n: 5, gap: 0.35 },
  { at: 700, ground: "turret", x: 80 },
  { at: 730, wave: "diver", path: "rise", x: 250, n: 2, gap: 0.7 },
  { at: 760, wave: "dart", path: "sideR", n: 4, gap: 0.4 },
  { at: 860, wave: "drone", path: "zigzag", x: 180, n: 6, gap: 0.25 },
  { at: 960, wave: "wasp", path: "sweepR", n: 4, gap: 0.5 },
  { at: 1040, ground: "turret", x: 280 },
];
export const ROUND_LEN = 1150;
/** More for a rear gun, which only reaches what's behind or beside the ship: divers from behind, formations that
 *  cross the whole screen, tanks that drive across. */
const REAR = [
  { at: 60, wave: "diver", path: "riseL", n: 3, gap: 0.6 },
  { at: 200, wave: "dart", path: "crossL", n: 5, gap: 0.35 },
  { at: 290, ground: "tank", x: 340, dir: -1 },
  { at: 560, wave: "diver", path: "rise", x: 180, n: 3, gap: 0.6 },
  { at: 600, ground: "tank", x: 20, dir: 1 },
  { at: 820, wave: "diver", path: "riseR", n: 3, gap: 0.6 },
  { at: 930, wave: "dart", path: "crossR", n: 5, gap: 0.35 },
  { at: 1000, ground: "tank", x: 340, dir: -1 },
];

/** The range: a region's ground (levels/ground.js, about 18 minutes long) with rounds of targets all the way, no
 *  boss, no pay. fire: the targets fire back (harmless: the range's ship can't be hit, but a guard pod needs
 *  bullets to block). armour: × the targets' hit points (armourFor). rear: more from behind and across (REAR). */
export function rangeLevel(ground, { fire = false, armour = 1, rear = false } = {}) {
  const script = [], round = rear ? [...ROUND, ...REAR].sort((a, b) => a.at - b.at) : ROUND;
  for (let m = 120; m + ROUND_LEN < ground.length - 200; m += ROUND_LEN) {
    for (const ev of round) script.push(fire ? { ...ev, at: m + ev.at } : { ...ev, at: m + ev.at, fire: null });
  }
  return { ...ground, id: "range", range: true, script, boss: null, hp: +armour.toFixed(3), pay: 1e-6, fire: 1, dmg: 1 }; // pay: next to nothing (0 would mean 1)
}

/** Do the range's targets fire: as asked, and always for a guard pod (it blocks bullets, so it needs some). */
export const rangeFire = (id, fire) => !!fire || !!PARTS[id].guard;

/** How quickly (per second) the range's ship eases towards where rangeAim wants it: a rear gun has to keep
 *  its place above or beside what it shoots at, so it's quicker. */
export const rangeEase = (id) => (PARTS[id].slot === "rear" ? 5 : 1.6);
/** Where the range's ship wants to be on its own (a World `w` flying weapon `id`): in reach of the nearest target,
 *  below it for a gun that fires ahead, above it for a rear gun (only what's low enough to get above), level with it for the side sweep; with a little
 *  sway so a spread shows. With nothing about, a slow weave near the bottom. */
export function rangeAim(w, id) {
  const s = w.ship, E = w.enemies, sway = Math.sin(w.t * 0.8) * 26, rear = PARTS[id].slot === "rear";
  // A rear gun's ship only goes after what's low enough to get above.
  const fits = (e) => e.alive && !e.def.missile && e.y >= (rear ? 260 : 10) && e.y <= H - 10;
  // Stay on one target until it's down or out of reach, so the ship doesn't dither between two.
  let best = w.rangeAim && w.rangeAim.id === w.rangeAimId && fits(w.rangeAim) ? w.rangeAim : null;
  if (!best) {
    let bd = Infinity;
    for (let i = 0; i < E.n; i++) {
      const e = E.items[i];
      if (!fits(e)) continue;
      const d = (e.x - s.x) ** 2 + (e.y - s.y) ** 2;
      if (d < bd) { bd = d; best = e; }
    }
    w.rangeAim = best; w.rangeAimId = best ? best.id : 0;
  }
  if (!best) return { x: W / 2 + Math.sin(w.t * 0.45) * 80, y: 520 + Math.sin(w.t * 0.9) * 14 };
  const clampY = (y, lo, hi) => Math.max(lo, Math.min(hi, y)), side = s.x < best.x ? -1 : 1;
  if (id === "sweep") return { x: best.x + side * 110, y: clampY(best.y, 120, 570) };
  // The tail gun fires backwards and out to both sides (about 18° off straight back): stand off to one side.
  if (id === "tail") return { x: best.x + side * 52, y: clampY(best.y - 160, 120, 570) };
  if (rear) return { x: best.x + sway, y: clampY(best.y - 170, 120, 570) };
  return { x: best.x + sway, y: clampY(best.y + 190, 330, 570) };
}
/** The range's level for weapon `id` (rangeLevel with its own options). */
export const rangeLevelFor = (ground, id, { fire = false, armour = 1 } = {}) => rangeLevel(ground, { fire: rangeFire(id, fire), armour, rear: PARTS[id].slot === "rear" });
/** Make a World a firing range: no ramming (targets fly through the ship, so only the weapon does damage), and
 *  as much energy as the guns want unless `own` (the ship's own generator). */
export function asRange(w, own = false) {
  w.contact = () => {};
  if (!own) { w.stats.genRate = 1e9; w.ship.energyMax = w.ship.energy = 1e9; }
  return w;
}
