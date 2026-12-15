// Levels and the daily, made from a number (or a date) and checked by the autoplayer. A level asks for
// dots of one to three colours and for a number of fireflies. The autoplayer plays it a few times from
// the start, each time guessing differently at the dots to come; its second-best number of moves is the
// level's par (three stars), and the move limit is its second-worst × slack + a few. A seed the
// autoplayer can't win often enough in CONFIG.levels.botCap moves, or whose runs differ too much (more
// luck than play), is skipped for the next one.
//
// FROZEN: a level is made from its number, so changing this file, rng.js, the board rules in core.js or
// the autoplayer (bot.js) changes the levels: saved stars would point at different boards and the daily
// would differ between versions. tests/lasso/rules.test.mjs fingerprints the first levels.
import { CONFIG, coloursFor, kindsFor } from "./config.js";
import { Game } from "./core.js";
import { hash32, rng } from "./rng.js";
import { playOut } from "./bot.js";

const cache = new Map();

/** The level's numbers before the autoplayer has played it. */
function draft(n, seed) {
  const L = CONFIG.levels, r = rng(hash32(seed, "goal"));
  const colours = coloursFor(n), kinds = kindsFor(n);
  const goal = new Array(CONFIG.maxColours + 1).fill(0);
  const pool = [...Array(colours).keys()].map((k) => k + 1);
  // Each asked-for colour gets the full amount when it is the only one, a little less when there are more.
  const per = Math.round(L.perColour(n) * (kinds === 1 ? 1 : kinds === 2 ? 0.8 : 0.66));
  for (let k = 0; k < kinds; k++) goal[pool.splice(r.int(pool.length), 1)[0]] = per;
  return { n, seed, colours, goal, flies: L.flies(n), drift: L.drift(n) };
}

/** Level n (1, 2, …). The same level on every device and in every version. */
export function makeLevel(n) {
  if (cache.has("L" + n)) return cache.get("L" + n);
  const lv = build(n, (attempt) => hash32("lasso", n, attempt));
  cache.set("L" + n, lv);
  return lv;
}

/** Today's daily: a level as hard as CONFIG.daily.level, from the date ("2026-12-15"). */
export function dailyLevel(date) {
  if (cache.has("D" + date)) return cache.get("D" + date);
  const lv = { ...build(CONFIG.daily.level, (attempt) => hash32("lasso-daily", date, attempt)), daily: date };
  cache.set("D" + date, lv);
  return lv;
}

function build(n, seedFor) {
  const L = CONFIG.levels;
  let lv = null;
  for (let attempt = 0; attempt < 40; attempt++) {
    lv = draft(n, seedFor(attempt));
    const runs = [];
    for (let k = 0; k < L.runs; k++) {
      const res = playOut(new Game({ ...lv, limit: L.botCap }), L.botCap, hash32("guess", k));
      runs.push(res.won ? res.moves : Infinity);
    }
    runs.sort((a, b) => a - b);
    const good = runs[L.parRun], slow = runs[L.limitRun];
    if (!Number.isFinite(slow) || slow > good * L.spread + 4) continue; // not won often enough, or too swingy
    lv.par = good;
    lv.limit = Math.ceil(slow * L.slack(n)) + L.extra;
    return lv;
  }
  // Never seen: no seed in 40 could be won. Fall back to the last one with a generous limit.
  lv.par = L.botCap; lv.limit = L.botCap;
  return lv;
}
