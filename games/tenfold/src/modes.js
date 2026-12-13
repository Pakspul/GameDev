// The ways to play beside a run, and the missions: pure logic, no DOM, so Node tests use it as is.
//   levels      numbered and endless, the same for everyone, proven winnable by the autoplayer
//   sprint      a small board and a fixed number of deals
//   daily       today's seed with the weekday's twist (also for past days)
//   missions    three small goals that count in any game
import { CONFIG } from "./config.js";
import { hash32 } from "./rng.js";
import { Chips } from "./chips.js";
import { Hive } from "./hive.js";
import { autoplay } from "./bot.js";

export const make = (variant, seed, opts) => (variant === "chips" ? new Chips(seed, opts) : new Hive(seed, opts));

// ---- Levels ---------------------------------------------------------------------------------------------
export function levelTier(n) {
  let tier = CONFIG.levels.tiers[0][1];
  for (const [from, t] of CONFIG.levels.tiers) if (n >= from) tier = t;
  return tier;
}
export function levelSpec(variant, n) {
  const S = CONFIG.levels.spec[levelTier(n)];
  return { goal: S.goal, rules: { hold: true, ...S.rules }, setup: { strict: true } };
}
const LEVELS = new Map();
/** Level n: its seed and the turns the autoplayer needs (the par). A seed it can't win is passed over. */
export function buildLevel(variant, n) {
  const key = variant + n;
  if (LEVELS.has(key)) return LEVELS.get(key);
  const spec = levelSpec(variant, n);
  let out = null;
  for (let k = 0; k < 40 && !out; k++) {
    const seed = hash32("tenfold", "level", variant, n, k);
    const b = autoplay(make(variant, seed, spec), 1500);
    if (b.status === "won") out = { ...spec, seed, par: Math.max(1, b.turns) };
  }
  out ||= { ...spec, seed: hash32("tenfold", "level", variant, n, 0), par: variant === "chips" ? 20 : 40 };
  LEVELS.set(key, out);
  return out;
}
export const levelStars = (turns, par) => (turns <= par ? 3 : turns <= Math.ceil(par * CONFIG.levels.two) ? 2 : 1);

// ---- Sprint ---------------------------------------------------------------------------------------------
export function sprintSpec(variant) {
  const S = CONFIG.sprint[variant];
  return { goal: 0, rules: { hold: true, ...S.rules }, setup: { ...S.setup } };
}

// ---- The daily and its twist ----------------------------------------------------------------------------
export const twistOf = (date) => CONFIG.twists[new Date(date + "T12:00:00").getDay()];
export function dailySpec(variant, date) {
  const t = CONFIG.twist[twistOf(date)];
  return { goal: t.goal || CONFIG.daily[variant], rules: { hold: true, ...t.rules }, setup: { ...(t[variant] && t[variant].setup) } };
}
/** The days before `today` that had a daily, the latest first. */
export function pastDates(today) {
  const out = [];
  const d = new Date(today + "T12:00:00");
  for (;;) {
    d.setDate(d.getDate() - 1);
    const s = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    if (s < CONFIG.launch) return out;
    out.push(s);
  }
}

// ---- Missions -------------------------------------------------------------------------------------------
// `size` 0–2 sets the pay (economy.js). Three are open at a time; a finished one makes way for the next.
export const MISSIONS = [
  { id: "merge", need: 10, size: 0 },
  { id: "chain", need: 3, size: 0 },
  { id: "score", need: 1500, size: 1 },
  { id: "level", need: 2, size: 1 },
  { id: "order", need: 2, size: 1 },
  { id: "merge", need: 30, size: 2 },
  { id: "sprint", need: 2, size: 1 },
  { id: "six", need: 4, size: 1 },
  { id: "chain3", need: 2, size: 2 },
  { id: "score", need: 5000, size: 2 },
];
/** Fill the open missions up to three, no two of a kind. state: { open: [{ k, have }], next } */
export function fillMissions(state) {
  state.open ||= [];
  state.next ||= 0;
  for (let guard = 0; state.open.length < 3 && guard < 30; guard++) {
    const k = state.next++ % MISSIONS.length;
    if (!state.open.some((m) => MISSIONS[m.k].id === MISSIONS[k].id)) state.open.push({ k, have: 0 });
  }
  return state;
}
/** Count `amount` towards missions of kind `id`. Returns those it completed (and replaces them). */
export function progress(state, id, amount = 1) {
  const done = [];
  for (const m of state.open) {
    const M = MISSIONS[m.k];
    if (M.id !== id) continue;
    m.have = Math.min(M.need, m.have + amount);
    if (m.have >= M.need) done.push(M);
  }
  if (done.length) {
    state.open = state.open.filter((m) => m.have < MISSIONS[m.k].need);
    fillMissions(state);
  }
  return done;
}
