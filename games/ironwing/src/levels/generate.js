// Endless levels: a level built from a region, its number and a seed, in exactly the format of a hand-made
// level file, so the engine doesn't know the difference. The same region and number give the same level for
// everyone, every time (the seed comes from hash32(region, n)).
//
// How a level is built:
//   1. its length (4,400–5,400 units, more for a boss level) and its ground, from the region's maker in ground.js
//   2. blocks (blocks.js) one after the other along the scroll, with short gaps, until the level's budget is
//      spent or the map runs out: air and ground mixed (never more than two air blocks before a ground one),
//      a quiet stretch now and then, and at most one warden halfway
//   3. the end: a boss every THREAT.bossEvery levels (the existing bosses in turn, scaled by threat), otherwise
//      a finale block just before the map ends (a warden, a guarded warden, or brutes with drones)
//   4. the drops: a power-up from a whole formation about every 1,100 units, a shield repair from a ground
//      enemy about every 2,000, and a hull repair from the finale
// Threat sets hp, fire, dmg and pay (config.js THREAT) and the budget (BUDGET below).
import { W, H, THREAT, ENEMIES, BOSSES, TRAIN, fireFor, dmgFor, payFor } from "../config.js";
import { railAt, coastAt, seaWidth } from "../track.js";
import { PATHS } from "../paths.js";
import { rng, hash32 } from "../rng.js";
import { GROUND, cableM } from "./ground.js";
import { BLOCKS } from "./blocks.js";
import { expandBases } from "./bases.js";
import { waterX } from "./ice.js";

/** How much danger a level holds: base × threat^exp, at most max. Threat already makes every enemy tougher,
 *  so the number of enemies grows only a little. */
export const BUDGET = { base: 36, exp: 0.3, max: 60 };
/** The share of a block's length before the next one may start. */
const OVERLAP = 0.7;
export const budgetFor = (t) => Math.min(BUDGET.max, BUDGET.base * Math.pow(t, BUDGET.exp));
/** The bosses of boss levels, in turn: level 5 (or 10 in the Sahara) the first, and so on. The bosses every
 *  region shares, then the region's own (BOSSES entries with `regions: [...]`). */
export const BOSS_TURN = ["sentry", "hive", "crawler"];
export function bossTurn(regionId) {
  const own = Object.keys(BOSSES).filter((k) => BOSSES[k].regions && BOSSES[k].regions.includes(regionId));
  // A region with bosses of its own meets them first, then the shared ones from the biggest down.
  return own.length ? [...own, ...BOSS_TURN.slice().reverse()] : BOSS_TURN;
}
/** A hand-made mission (missions/) at depth n of a region, with the region's threat at that depth. */
export function missionLevel(mission, region, n, threat) {
  return expandBases({
    ...mission, id: genId(region.id, n), world: region.world, region: region.id, n, gen: true, mission: mission.name, threat: +threat.toFixed(3),
    hp: +threat.toFixed(3), pay: +payFor(threat).toFixed(3), fire: +fireFor(threat).toFixed(3), dmg: +dmgFor(threat).toFixed(3),
  });
}
export const isBossLevel = (n) => n % THREAT.bossEvery === 0;
export const genId = (regionId, n) => regionId + "-" + n;

/** A block's events moved to `m`, mirrored left ↔ right if asked. */
function placeEvents(block, m, mirror) {
  return block.events.map((ev) => {
    const e = { ...ev, at: Math.round(m + ev.at) };
    if (!mirror) return e;
    if (e.path && /[LR]$/.test(e.path) && PATHS[e.path.slice(0, -1) + (e.path.endsWith("L") ? "R" : "L")]) e.path = e.path.slice(0, -1) + (e.path.endsWith("L") ? "R" : "L");
    else if (e.path && PATHS[e.path].rel) { if (e.x != null) e.x = W - e.x; if (e.n) e.flip = !e.flip; }
    if (e.ground) { e.x = W - e.x; if (e.dir) e.dir = -e.dir; if (e.slope) e.slope = -e.slope; }
    if (e.base) e.x = W - (e.x != null ? e.x : (W - (e.w || 300)) / 2) - (e.w || 300);
    return e;
  });
}
/** A block's own map features (a tunnel, a cableway, a summit) moved to `m`, mirrored if asked. Features are
 *  plain data (levels/ground.js): from/to, and x/w, x0/x1, cx/cm, pts or a cable's m0/slope. */
function placeFeatures(block, m, mirror) {
  return (block.features || []).map((f0) => {
    const f = { ...f0, from: Math.round(m + f0.from), to: Math.round(m + f0.to) };
    if (f.cm != null) f.cm = Math.round(m + f.cm);
    if (f.pts) f.pts = f.pts.map(([pm, x]) => [Math.round(m + pm), mirror ? W - x : x]);
    if (f.m0 != null) { f.m0 = Math.round(m + f.m0 + (mirror ? f.slope * W : 0)); if (mirror) f.slope = -f.slope; }
    if (mirror) {
      if (f.x != null) f.x = f.w != null ? W - f.x - f.w : W - f.x;
      if (f.x0 != null) { f.x0 = W - f.x0; f.x1 = W - f.x1; }
      if (f.cx != null) f.cx = W - f.cx;
    }
    return f;
  });
}

/** Does block `b` fit the map at `m`? A block that `needs` a railway or a coast fits only where one runs when its
 *  first enemy comes in (at the top of the screen): a train needs rails under it as it drives down, gunboats need
 *  open sea. lseed: the level's seed (the coast's shape comes from it). */
function fitsMap(b, m, features, lseed) {
  if (!b.needs) return true;
  const top = m + b.events[0].at + H + 20;
  if (b.needs === "rail") { const f = railAt(features, top); return !!f && f.from <= top - 260 && f.to >= top + 40; }
  const f = coastAt(lseed, features, top);
  return !!f && seaWidth(lseed, f, top) >= 44 && seaWidth(lseed, f, top + 120) >= 30;
}
/** Is there room for block `b`'s own map features at `m`: they end before the level does, and keep clear of
 *  another block's features of the kinds it avoids. */
function roomFor(b, m, features, length) {
  return (!b.features || m + Math.max(...b.features.map((f) => f.to)) <= length - 50) &&
    (!b.avoid || !features.some((f) => f.blk && b.avoid.includes(f.type) && f.from < m + b.len + 900 && f.to > m - 100));
}
/** Add block `b`'s own features at `m` to the map. The ground's own features of the kinds the block avoids make
 *  way for it (a road with its tunnels goes). */
function addFeatures(b, m, mirror, features) {
  const a = m - 100, z = m + b.len + 900;
  const gone = features.filter((f) => !f.blk && b.avoid && b.avoid.includes(f.type) && f.from < z && f.to > a);
  for (const g of gone) if (g.type === "road") for (const t of features) if (t.type === "tunnel" && !t.blk && t.from >= g.from && t.to <= g.to) gone.push(t);
  for (const g of gone) { const i = features.indexOf(g); if (i >= 0) features.splice(i, 1); }
  features.push(...placeFeatures(b, m, mirror).map((f) => ({ ...f, blk: true })));
}

/** Pick one block from `list`: never `not` (the one just placed), and never one of a group placed less than its
 *  `spacing` ago (`groups`: group → where it was last placed, at `m`). */
function pickBlock(r, list, not, groups, m) {
  const ok = list.filter((b) => b !== not && !(b.group && groups[b.group] != null && m - groups[b.group] < b.spacing));
  const from = ok.length ? ok : list;
  if (!from.some((b) => b.weight)) return from[r.int(from.length)];
  // Some blocks count more than once (a region's own pieces, so they show up often enough).
  let t = r() * from.reduce((a, b) => a + (b.weight || 1), 0);
  for (const b of from) { t -= b.weight || 1; if (t < 0) return b; }
  return from[from.length - 1];
}

/** Enemies that sit on a piece of map (event `y`): a tunnel tank at a tunnel's lower mouth, a gondola on a
 *  cable, a radar post on a summit. Something else on the map may have taken that piece away (an army base
 *  clears the ground under it), so an enemy whose piece is gone is left out. Call it last, on the final map. */
/** A whole level, with only the enemies whose piece of map is still on it (see anchored). */
function anchorAll(level) {
  const kept = anchored(level.script, level.map.features);
  return { ...level, script: kept };
}
export function anchored(script, features) {
  const on = (ev) => ev.at + H - ev.y; // where on the map the event puts its enemy
  return script.filter((ev) => {
    if (ev.y == null || !ev.ground) return true;
    const m = on(ev);
    if (ev.ground === "tunneltank") return features.some((f) => f.type === "tunnel" && Math.abs(f.from - (m + 8)) <= 1 && Math.abs(f.x0 - ev.x) <= 1);
    if (ev.ground === "gondola") return features.some((f) => f.type === "cable" && Math.abs(cableM(f, ev.x) - m) <= 1.5);
    if (ev.ground === "radarpost") return features.some((f) => f.type === "peak" && Math.abs(f.cm - m) <= 1 && Math.abs(f.cx - ev.x) <= 1);
    return true;
  });
}

/** Put every ship that sails on the open water of the level's map, or leave it out where there's none (an army
 *  base may have taken the water away): icebreakers on a lead of the ice, gunboats on the sea of a coast. */
function sailOnWater(level) {
  const script = level.script, F = level.map.features;
  for (let i = script.length - 1; i >= 0; i--) {
    const ev = script[i], D = ev.ground && ENEMIES[ev.ground];
    if (D && D.sea) { const top = ev.at + H + 20, f = coastAt(level.seed, F, top); if (!f || seaWidth(level.seed, f, top) < 34) script.splice(i, 1); continue; }
    if (!D || !D.water) continue;
    const x = waterX(level.map.features, level.seed, ev.at + H + D.r + 6);
    if (x == null) script.splice(i, 1); else ev.x = Math.round(x);
  }
  return level;
}

/** The level `n` of `region` ({ id, world }) at `threat`, or null if the region's ground can't be drawn. */
export function generateLevel(region, n, threat) {
  const make = GROUND[region.id];
  if (!make) return null;
  const seed = hash32(region.id, n);
  const r = rng(seed);
  const boss = isBossLevel(n);
  const length = Math.round(r.range(4400, 5400) + (boss ? 400 : 0));
  // The ground, kept inside the level (a maker may run a feature on past the end).
  const features = make(rng(hash32(region.id, n, 7)), length)
    .map((f) => ({ ...f, to: Math.min(f.to, length - 50) })).filter((f) => f.to - f.from >= 100);
  const known = (b) => b.events.every((e) => e.base || ENEMIES[e.wave || e.ground]);
  const fits = (b) => (!b.regions || b.regions.includes(region.id)) && b.min <= threat && known(b);
  // A region's own blocks come up twice as often as the ones every region shares.
  const favour = (list) => list.concat(list.filter((b) => b.regions));
  const air = favour(BLOCKS.filter((b) => b.kind === "air" && fits(b)));
  const ground = favour(BLOCKS.filter((b) => b.kind === "ground" && fits(b)));
  const minis = BLOCKS.filter((b) => b.kind === "mini" && fits(b));
  const finales = BLOCKS.filter((b) => b.kind === "finale" && fits(b));
  const quiet = BLOCKS.find((b) => b.kind === "quiet");
  const lseed = (seed % 1000000) + 1; // the level's seed: the ground painter and the world use it too
  const placeable = (b, m) => fitsMap(b, m, features, lseed);

  const script = [];
  const budget = budgetFor(threat);
  const finale = boss ? null : finales[r.int(finales.length)];
  const end = length - (boss ? 200 : 260 + (finale ? finale.len : 0));
  let m = 140, spent = 0, last = null, airRun = 0, placed = 0, mini = false;
  const groups = {};
  while (m < end && spent < budget) {
    let b;
    if (placed >= 3 && placed % 4 === 3 && r() < 0.6) b = quiet;
    else if (!mini && !boss && minis.length && m > length * 0.38 && m < length * 0.62 && threat >= 1.5) { b = minis[r.int(minis.length)]; mini = true; }
    else if (airRun >= 2 || r() < 0.34) {
      // The region's own ground enemies (blocks that need a railway or a coast) come first where they fit. A block
      // that brings its own map features keeps clear of another block's features of those kinds (`avoid`), and its
      // features must fit on the map before the level ends.
      const here = ground.filter((g) => placeable(g, m) && roomFor(g, m, features, length));
      const own = here.filter((g) => g.needs), plain = here.filter((g) => !g.needs);
      b = pickBlock(r, own.length && r() < 0.6 ? own : plain.length ? plain : here.length ? here : ground.filter((g) => !g.features && !g.needs), last, groups, m);
    }
    else b = pickBlock(r, air, last, groups, m);
    // An army base is drawn a screen ahead of where its parts come in (bases.js): it needs `reach` scroll units
    // before the end of the map. Too late for one: an ordinary ground block instead.
    if (b.reach && m + b.reach > length - 60) b = pickBlock(r, ground.filter((g) => !g.reach && !g.needs && !g.features), last, groups, m);
    if (m + b.len > end) break;
    const mirror = r() < 0.5;
    script.push(...placeEvents(b, m, mirror));
    if (b.features) addFeatures(b, m, mirror, features);
    spent += b.cost; placed++;
    if (b.group) groups[b.group] = m;
    airRun = b.kind === "air" ? airRun + 1 : b.kind === "ground" ? 0 : airRun;
    last = b;
    // The next block starts a little before this one has quite finished, as in the hand-made levels; a quiet
    // stretch and the mini-boss get their full length.
    m += (b.kind === "air" || b.kind === "ground" ? b.len * OVERLAP : b.len) + r.range(0, 60);
  }
  if (finale) script.push(...placeEvents(finale, length - 230, r() < 0.5).map((e) => ({ ...e, at: Math.min(e.at, length - 10) })));
  script.sort((a, b) => a.at - b.at);
  features.sort((a, b) => a.from - b.from);
  for (const f of features) delete f.blk;

  // The drops.
  let nextPower = 300, nextShield = 900;
  for (const ev of script) {
    if (ev.wave && (ev.n || 1) >= 4 && ev.at >= nextPower && ev.wave !== "warden") { ev.drop = "power"; nextPower = ev.at + 1100; }
    else if (ev.ground && ev.at >= nextShield) { ev.drop = "shield"; nextShield = ev.at + 2000; }
  }
  if (finale) { const w = script.find((e) => e.at >= length - 240 && e.wave); if (w) w.drop = "hull"; }
  const wm = script.find((e) => e.wave === "warden" && e.at < length - 300);
  if (wm) wm.drop = "power";

  // Army bases first (they take away the ground they lie on), then ships that sail go where the map still has
  // open water, and last the enemies that sit on a piece of map (a tunnel, a cable, a summit) that's still there.
  return anchorAll(sailOnWater(expandBases({
    id: genId(region.id, n), world: region.world, region: region.id, n, gen: true, threat: +threat.toFixed(3),
    length, hp: +threat.toFixed(3), pay: +payFor(threat).toFixed(3), fire: +fireFor(threat).toFixed(3), dmg: +dmgFor(threat).toFixed(3),
    seed: lseed, boss: boss ? (() => { const t = bossTurn(region.id); return t[(n / THREAT.bossEvery - 1) % t.length]; })() : null,
    map: { features }, script,
  })));
}

// ---- Intel's "Watch it fly" ----------------------------------------------------------------------------------
// A short level with only the blocks that hold one enemy type, on the region's own ground, so Intel (src/intel.js)
// can show it where it really stands: a train on the railway, gunboats at sea, tanks out of their tunnels. Not
// part of any campaign: nothing about it is saved.

/** How long a demo flight is: about 95 seconds at the normal scroll speed. */
export const DEMO_LENGTH = 3400;
/** The enemy types that only stand on an army base (levels/bases.js). */
const ON_BASE = Object.keys(ENEMIES).filter((k) => ENEMIES[k].base);
/** Does block `b` bring enemy `type`: as a wave, a ground enemy, a train's car, or (for what stands on an army
 *  base) a base with one on it. */
export function holds(b, type) {
  if (ON_BASE.includes(type)) return b.events.some((e) => e.base && (type !== "heli" || e.heli !== 0) && (type !== "jet" || e.jets !== 0));
  return b.events.some((e) => e.wave === type || e.ground === type || (e.ground === "loco" && TRAIN.cars.slice(0, e.cars == null ? 3 : e.cars).includes(type)));
}
/** Can enemy `type` be shown flying in `regionId` (some block that holds it fits there)? */
export const demoFits = (type, regionId) => !!GROUND[regionId] && BLOCKS.some((b) => b.kind !== "quiet" && (!b.regions || b.regions.includes(regionId)) && holds(b, type));
/** How many of `type` a level's script brings in (a train's cars come with their locomotive). */
export const countOf = (script, type) => script.filter((e) => e.wave === type || e.ground === type || (e.ground === "loco" && TRAIN.cars.includes(type))).length;

/** The demo level for enemy `type` in `region` ({ id, world }) at `threat`, or null if it can't be shown there.
 *  The same type and region give the same level every time. Of a few grounds tried, the one with the most of
 *  `type` on it, coming in soonest, is kept (a train needs a railway early on). */
export function demoLevel(type, region, threat = 1) {
  const make = GROUND[region.id];
  if (!make || !ENEMIES[type]) return null;
  const pool = BLOCKS.filter((b) => b.kind !== "quiet" && (!b.regions || b.regions.includes(region.id)) && holds(b, type));
  if (!pool.length) return null;
  const length = DEMO_LENGTH;
  let best = null, bestScore = -1;
  const tries = pool.some((b) => b.needs) ? 96 : 24; // a railway or a coast near the start is rarer
  const cut = pool.some((b) => b.needs === "rail") ? 1400 : 0;
  for (let k = 0; k < tries; k++) {
    const seed = hash32("intel", type, region.id, k), r = rng(seed), lseed = (seed % 1000000) + 1;
    // Europe's railway never starts in the first 1,500 units: for a train, the ground's start is cut off.
    const features = placeFeatures({ features: make(rng(hash32("intel", region.id, k, 7)), length + cut) }, -cut, false)
      .map((f) => ({ ...f, to: Math.min(f.to, length - 50) })).filter((f) => f.to > 0 && f.to - f.from >= 100);
    const script = [];
    let m = 140, last = null;
    while (m < length - 380) {
      const here = pool.filter((b) => fitsMap(b, m, features, lseed) && roomFor(b, m, features, length) && (!b.reach || m + b.reach <= length - 60) && m + b.len <= length - 200);
      if (!here.length) { m += 40; continue; }
      const b = pickBlock(r, here, last, {}, m), mirror = r() < 0.5;
      script.push(...placeEvents(b, m, mirror));
      if (b.features) addFeatures(b, m, mirror, features);
      last = b;
      m += b.len + 60 + r.range(0, 40);
    }
    script.sort((a, b) => a.at - b.at);
    features.sort((a, b) => a.from - b.from);
    for (const f of features) delete f.blk;
    const level = anchorAll(sailOnWater(expandBases({
      id: "intel-" + type, world: region.world, region: region.id, demo: type, threat: +threat.toFixed(3),
      length, hp: +threat.toFixed(3), pay: +payFor(threat).toFixed(3), fire: +fireFor(threat).toFixed(3), dmg: +dmgFor(threat).toFixed(3),
      seed: lseed, boss: null, map: { features }, script,
    })));
    const mine = level.script.filter((e) => countOf([e], type));
    const n = mine.length, first = n ? mine[0].at : length;
    const score = n * 1000 - first;
    if (score > bestScore) { best = level; bestScore = score; }
    if (n >= 4 && first <= 600) break;
  }
  return bestScore >= 1000 ? best : null;
}
