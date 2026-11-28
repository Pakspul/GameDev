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
import { W, H, THREAT, ENEMIES, BOSSES, fireFor, dmgFor, payFor } from "../config.js";
import { railAt, coastAt, seaWidth } from "../track.js";
import { PATHS } from "../paths.js";
import { rng, hash32 } from "../rng.js";
import { GROUND } from "./ground.js";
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
    if (e.ground) { e.x = W - e.x; if (e.dir) e.dir = -e.dir; }
    if (e.base) e.x = W - (e.x != null ? e.x : (W - (e.w || 300)) / 2) - (e.w || 300);
    return e;
  });
}

/** Pick one block from `list`: never `not` (the one just placed), and never one of a group placed less than its
 *  `spacing` ago (`groups`: group → where it was last placed, at `m`). */
function pickBlock(r, list, not, groups, m) {
  const ok = list.filter((b) => b !== not && !(b.group && groups[b.group] != null && m - groups[b.group] < b.spacing));
  const from = ok.length ? ok : list;
  return from[r.int(from.length)];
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
  // A block that `needs` a railway or a coast fits only where one runs when its first enemy comes in (at the top
  // of the screen): a train needs rails under it as it drives down, gunboats need open sea.
  const placeable = (b, m) => {
    if (!b.needs) return true;
    const top = m + b.events[0].at + H + 20;
    if (b.needs === "rail") { const f = railAt(features, top); return !!f && f.from <= top - 260 && f.to >= top + 40; }
    const f = coastAt(lseed, features, top);
    return !!f && seaWidth(lseed, f, top) >= 44 && seaWidth(lseed, f, top + 120) >= 30;
  };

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
      // The region's own ground enemies (blocks that need a railway or a coast) come first where they fit.
      const here = ground.filter((g) => placeable(g, m)), own = here.filter((g) => g.needs);
      b = pickBlock(r, own.length && r() < 0.6 ? own : here.filter((g) => !g.needs).length ? here.filter((g) => !g.needs) : here, last, groups, m);
    }
    else b = pickBlock(r, air, last, groups, m);
    // An army base is drawn a screen ahead of where its parts come in (bases.js): it needs `reach` scroll units
    // before the end of the map. Too late for one: an ordinary ground block instead.
    if (b.reach && m + b.reach > length - 60) b = pickBlock(r, ground.filter((g) => !g.reach && !g.needs), last, groups, m);
    if (m + b.len > end) break;
    script.push(...placeEvents(b, m, r() < 0.5));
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

  // The drops.
  let nextPower = 300, nextShield = 900;
  for (const ev of script) {
    if (ev.wave && (ev.n || 1) >= 4 && ev.at >= nextPower && ev.wave !== "warden") { ev.drop = "power"; nextPower = ev.at + 1100; }
    else if (ev.ground && ev.at >= nextShield) { ev.drop = "shield"; nextShield = ev.at + 2000; }
  }
  if (finale) { const w = script.find((e) => e.at >= length - 240 && e.wave); if (w) w.drop = "hull"; }
  const wm = script.find((e) => e.wave === "warden" && e.at < length - 300);
  if (wm) wm.drop = "power";

  // Army bases first (they take away the ground they lie on), then ships that sail (an icebreaker) go where
  // the map still has open water, or not at all (levels/ice.js).
  return sailOnWater(expandBases({
    id: genId(region.id, n), world: region.world, region: region.id, n, gen: true, threat: +threat.toFixed(3),
    length, hp: +threat.toFixed(3), pay: +payFor(threat).toFixed(3), fire: +fireFor(threat).toFixed(3), dmg: +dmgFor(threat).toFixed(3),
    seed: lseed, boss: boss ? (() => { const t = bossTurn(region.id); return t[(n / THREAT.bossEvery - 1) % t.length]; })() : null,
    map: { features }, script,
  }));
}
