// Army bases: one line in a level script sets out a whole base, both its drawing and everything on it.
//
//   { at, base: "army", x, w, len, sam, heli, jets, seed? }
//     at    the scroll position at which the base's near edge comes in at the top of the screen
//     x, w  its left edge and width on the field (w 200–340)
//     len   its length along the map (420–640)
//     sam   SAM sites on it: 0, 1 (a sam) or 2 (a sam and a sam2)
//     heli  helicopters on their pads: 0–2
//     jets  planes at the far end of the runway that take off when the base comes near: 0–2
//     seed  optional; picks the runway's side and the small differences
//   Defaults: x centred, w 300, len 520, sam 1, heli 1, jets 1.
//
// expandBases(level) turns every base line into a map feature { type: "armybase", from, to, x, w, side, seed,
// sam, heli, jets, bid } (painted by render/regions/common.js paintArmyBase) and level-script events for what
// stands on it: two turrets at the gate, fuel tanks, a radar, helicopters, planes, hangars and parked planes,
// SAM sites. Every one of them carries `bid` (the base's number) so the engine can link them: while a base's
// radar stands, its SAM sites aim better. baseLayout(feature) says where everything stands; the painter and the
// expansion both use it, so the pads, the runway and the things on them always line up.
//
// Pure and deterministic: the same level gives the same bases every time, in Node and in the browser. A level
// without base lines comes back unchanged (the same object).
import { W, H, ENEMIES } from "../config.js";
import { hash32 } from "../rng.js";

export const BASE_DEFAULTS = { w: 300, len: 520, sam: 1, heli: 1, jets: 1 };
/** Feature types a base removes where it lies on them (roads and railways run on under it). */
const KEEP = new Set(["road", "rail"]);

/** The feature a base line makes. `bid` numbers the bases of a level from 1. */
export function baseFeature(ev, bid) {
  const w = Math.max(200, Math.min(340, ev.w || BASE_DEFAULTS.w));
  const x = Math.max(0, Math.min(W - w, ev.x != null ? ev.x : (W - w) / 2));
  const len = Math.max(420, Math.min(640, ev.len || BASE_DEFAULTS.len));
  const seed = ev.seed != null ? ev.seed >>> 0 : hash32("base", ev.at | 0, x | 0, w | 0);
  const pick = (k, max) => Math.max(0, Math.min(max, ev[k] != null ? ev[k] | 0 : BASE_DEFAULTS[k]));
  return {
    type: "armybase", from: Math.round(ev.at + H), to: Math.round(ev.at + H + len), x: Math.round(x), w: Math.round(w),
    side: seed & 1 ? "left" : "right", seed, sam: pick("sam", 2), heli: pick("heli", 2), jets: pick("jets", 2), bid,
  };
}

/** Where everything on a base stands, in map coordinates (x across, m along the map), from its feature alone.
 *  { runway: { x0, x1, m0, m1 }, taxi: { x0, x1, m0, m1 }, apron: { x0, x1 }, gate: x, parts: [{ type, x, m, ang, pad }] }
 *  pad: what the ground under it gets (a helipad, a tank bund, a slab, a gun pit); ang: its heading (radians,
 *  the engine's: 0 = +x, π/2 = down the screen). */
export function baseLayout(f) {
  const L = f.to - f.from, left = f.side === "left";
  const rx0 = left ? f.x + 10 : f.x + f.w - 40;
  const runway = { x0: rx0, x1: rx0 + 30, m0: f.from + 50, m1: f.to - 34 };
  const apron = { x0: left ? f.x + 52 : f.x + 12, x1: left ? f.x + f.w - 12 : f.x + f.w - 52 };
  const near = left ? apron.x0 : apron.x1, far = left ? apron.x1 : apron.x0, dir = left ? 1 : -1; // towards the far side
  const ax = (k) => near + dir * k;   // k units from the runway's side of the apron
  const m = (v) => f.from + v;
  // The taxiway: from the runway across to the apron, by the parked planes.
  const taxi = { x0: left ? runway.x1 : near - 40, x1: left ? near + 40 : runway.x0, m0: m(L * 0.52 - 8), m1: m(L * 0.52 + 8) };
  const toRunway = left ? Math.PI : 0;
  const parts = [];
  const add = (type, x, mm, ang, pad) => parts.push({ type, x: Math.round(x), m: Math.round(mm), ang, pad });
  // The gate: a turret on each side.
  add("turret", f.x + 18, m(22), Math.PI / 2, "pit");
  add("turret", f.x + f.w - 18, m(22), Math.PI / 2, "pit");
  // Fuel tanks in a bund on the far side, near the front: close enough to set each other off.
  add("fueltank", far - dir * 16, m(72), 0, "bund");
  add("fueltank", far - dir * 38, m(72), 0, "bund");
  add("fueltank", far - dir * 27, m(94), 0, "bund");
  // Helicopters on their pads, on the runway's side of the apron.
  for (let i = 0; i < f.heli; i++) add("heli", ax(26), m(118 + i * 58), Math.PI / 2, "helipad");
  // Parked planes along the apron's edge by the taxiway, nose to the runway.
  add("parked", ax(14), m(L * 0.58), toRunway, "stand");
  add("parked", ax(14), m(L * 0.58 + 34), toRunway, "stand");
  // The radar in the middle, the SAM sites it guides on either side.
  add("radar", (apron.x0 + apron.x1) / 2, m(L * 0.5), 0, "radarpad");
  if (f.sam >= 1) add("sam", far - dir * 20, m(L * 0.36), Math.PI / 2, "pit");
  if (f.sam >= 2) add("sam2", ax(22), m(L - 44), Math.PI / 2, "pit");
  // Hangars on the far side, doors to the runway.
  add("hangar", far - dir * 30, m(L * 0.7), toRunway, "slab");
  if (L >= 500) add("hangar", far - dir * 30, m(L * 0.7 + 52), toRunway, "slab");
  // Planes at the far end of the runway, nose down the runway (towards the near edge: down the screen).
  for (let i = 0; i < f.jets; i++) add("jet", (runway.x0 + runway.x1) / 2, runway.m1 - 26 - i * 40, Math.PI / 2, null);
  return { runway, taxi, apron, gate: f.x + f.w / 2, parts };
}

/** The x-range a feature covers (full width for flats, mesas and rivers across the map). */
function span(f) {
  if (f.type === "coast") return f.side === "left" ? [0, (f.w || 100) + 40] : [W - (f.w || 100) - 40, W];
  if (f.x != null && f.w != null) return [f.x, f.x + f.w];
  if (f.x != null) return [f.x - 20, f.x + 20];
  return [0, W];
}

/** The level with every base line expanded into its feature and its events (or the level itself if it has none). */
export function expandBases(level) {
  const lines = level.script.filter((e) => e.base);
  if (!lines.length) return level;
  const script = level.script.filter((e) => !e.base), feats = [];
  lines.forEach((ev, i) => {
    const f = baseFeature(ev, i + 1);
    feats.push(f);
    for (const p of baseLayout(f).parts) {
      const D = ENEMIES[p.type];
      if (!D) continue;
      // A ground enemy spawned at scroll `at` appears at y = −r − 6, which is map position at + H + r + 6.
      const at = Math.max(0, Math.round(p.m - H - D.r - 6));
      const e = { at, ground: p.type, x: Math.max(0, Math.min(W, p.x)), bid: f.bid, ang: p.ang };
      script.push(e);
    }
  });
  script.sort((a, b) => a.at - b.at);
  // What the bases lie on goes, apart from roads and railways that run on under them.
  const old = (level.map && level.map.features) || [];
  const features = old.filter((g) => KEEP.has(g.type) || !feats.some((f) => {
    if (g.to < f.from - 20 || g.from > f.to + 20) return false;
    const [a, b] = span(g);
    return a < f.x + f.w + 10 && b > f.x - 10;
  }));
  return { ...level, map: { ...level.map, features: features.concat(feats) }, script };
}
