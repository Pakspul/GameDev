// Intel: the unit manual (docs/IRONWING.md, "Intel"). Every enemy, vehicle and building, in the chapter of the
// region where you first meet it, in one of three groups. This file is data and rules only: what's in the book,
// the numbers a page shows, where a unit is found, and what you may see. The screen is in game.js, the moving
// picture in render/specimen.js. Texts: "intel.<id>" (the name) and "intel.<id>.what" in strings.js.
import { ENEMIES } from "./config.js";
import { LEVELS, CAMPAIGN, REGIONS, regionOpen } from "./levels/index.js";
import { MISSIONS } from "./levels/missions/index.js";
import { expandBases } from "./levels/bases.js";
import { demoFits, countOf } from "./levels/generate.js";

/** The rules (step I2): chapters open with their region, and a unit you haven't met shows as a dark shape. Off
 *  while Ironwing is experimental, so everything can always be looked at. `save.seen` is recorded either way. */
export const INTEL_RULES = false;

/** The groups of a chapter, in order. Vehicles: anything that drives, sails or rides a cable. Buildings: anything
 *  that stands. */
export const GROUPS = ["air", "vehicle", "building"];

/** The book: { id (an ENEMIES type, and the text key), region (where you first meet it), group, also (more enemy
 *  types the same page stands for: a parked plane is a plane) }. In the order of the pages. */
export const INTEL = [
  { id: "dart", region: "sahara", group: "air" },
  { id: "wasp", region: "sahara", group: "air" },
  { id: "drone", region: "sahara", group: "air" },
  { id: "diver", region: "sahara", group: "air" },
  { id: "brute", region: "sahara", group: "air" },
  { id: "warden", region: "sahara", group: "air" },
  { id: "jet", region: "sahara", group: "air", also: ["parked"] },
  { id: "heli", region: "sahara", group: "air" },
  { id: "littlebird", region: "sahara", group: "air" },
  { id: "tank", region: "sahara", group: "vehicle" },
  { id: "samtruck", region: "sahara", group: "vehicle" },
  { id: "turret", region: "sahara", group: "building" },
  { id: "bunker", region: "sahara", group: "building" },
  { id: "sam", region: "sahara", group: "building", also: ["missile"] },
  { id: "sam2", region: "sahara", group: "building" },
  { id: "radar", region: "sahara", group: "building" },
  { id: "fueltank", region: "sahara", group: "building" },
  { id: "hangar", region: "sahara", group: "building" },
  { id: "zeppelin", region: "europe", group: "air" },
  { id: "loco", region: "europe", group: "vehicle" },
  { id: "gunwagon", region: "europe", group: "vehicle" },
  { id: "armorwagon", region: "europe", group: "vehicle" },
  { id: "gunboat", region: "europe", group: "vehicle" },
  { id: "tunneltank", region: "mountains", group: "vehicle" },
  { id: "gondola", region: "mountains", group: "vehicle" },
  { id: "radarpost", region: "mountains", group: "building" },
  { id: "hover", region: "northpole", group: "vehicle" },
  { id: "icebreaker", region: "northpole", group: "vehicle" },
];
export const byId = (id) => INTEL.find((u) => u.id === id) || null;
/** The regions with a chapter, in the order they open. */
export const CHAPTERS = Object.keys(REGIONS).filter((r) => INTEL.some((u) => u.region === r));
/** A chapter's pages, group by group. */
export const pagesOf = (region) => GROUPS.flatMap((g) => INTEL.filter((u) => u.region === region && u.group === g));

// ---- What a page shows ----------------------------------------------------------------------------------------
const span = (key) => { const v = INTEL.map((u) => ENEMIES[u.id][key]); return [Math.min(...v), Math.max(...v)]; };
const HP = span("hp"), PAY = span("credit");
/** 1–5 on a log scale, from the weakest unit in the book to the strongest. */
const bars = (v, [lo, hi]) => Math.max(1, Math.min(5, Math.round(1 + (4 * Math.log(v / lo)) / Math.log(hi / lo))));

/** How a unit fights, as text keys ("intel.fire.<k>"): its guns' patterns, missiles, drones it calls, a blast. */
export function fireKeys(id) {
  const D = ENEMIES[id], out = [];
  for (const f of D.fire ? (Array.isArray(D.fire) ? D.fire : [D.fire]) : []) out.push(f);
  if (D.launcher) out.push(D.launcher.n > 1 ? "missiles2" : "missiles");
  if (D.call) out.push("call");
  if (D.blast) out.push("blast");
  if (D.radar) out.push("radar");
  if (!out.length) out.push(D.behind ? "behind" : D.secret ? "secret" : D.ground ? "none" : "ram");
  return out;
}

/** The numbers on a page: armour and pay as 1–5 bars, the real hit points and credits at threat 1. */
export function statsOf(id) {
  const D = ENEMIES[id];
  return { armour: bars(D.hp, HP), pay: bars(D.credit, PAY), hp: D.hp, credit: D.credit, fire: fireKeys(id) };
}

const types = (u) => [u.id, ...(u.also || [])];
const MET = new Map();
/** Where you meet a unit: the hand-made levels and missions that have it (ids, and mission names), and the
 *  regions whose generated levels can have it. */
export function foundIn(id) {
  if (MET.has(id)) return MET.get(id);
  const u = byId(id), ts = u ? types(u) : [id];
  const has = (L) => ts.some((t) => countOf(expandBases(L).script, t) > 0);
  const out = {
    levels: CAMPAIGN.filter((c) => has(LEVELS[c.id])).map((c) => c.id),
    missions: MISSIONS.filter((m) => has(m)).map((m) => m.name),
    regions: Object.keys(REGIONS).filter((r) => demoFits(id, r)),
  };
  MET.set(id, out);
  return out;
}

// ---- The rules ----------------------------------------------------------------------------------------------
/** Has a unit come into play in a campaign level (seen: the enemy types met, from the save)? */
export const isSeen = (seen, u) => types(u).some((t) => seen.includes(t));
/** Is a chapter open: always while the rules are off, else once its region is. */
export const chapterOpen = (done, region) => !INTEL_RULES || regionOpen(done, region);
/** A page's state: "open", "unseen" (a dark shape, no text) or "locked" (its chapter isn't open). */
export function pageState(save, u) {
  if (!INTEL_RULES) return "open";
  if (!regionOpen(save.done, u.region)) return "locked";
  return isSeen(save.seen, u) ? "open" : "unseen";
}
/** A saved `seen` checked: known enemy types only, each once. */
export const cleanSeen = (raw) => (Array.isArray(raw) ? [...new Set(raw.filter((t) => typeof t === "string" && ENEMIES[t]))] : []);
/** Where "Watch it fly" flies a unit: the region asked for if it can be shown there, else its own region. */
export const demoRegion = (id, region) => (demoFits(id, region) ? region : demoFits(id, byId(id).region) ? byId(id).region : null);
