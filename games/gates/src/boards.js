// The levels and the daily as the game gets them: from the list made offline (data.js, by
// `npm run gates:levels`, with the generator in levels.js). Past the end of the list, levels come round
// again from its hard part, mirrored and in other colours: a mirror image of a board is the same puzzle
// with the same par, but doesn't look it. The daily is one of a pool of boards, picked and mirrored by the
// date.
//
// FROZEN: saved stars point at a level number and the daily at a date, so data.js, this file and rng.js
// stay as they are once players have them. tests/gates/rules.test.mjs fingerprints the first levels.
import { LEVELS, DAILIES } from "./data.js";
import { CONFIG } from "./config.js";
import { hash32, rng } from "./rng.js";

const SIDE = ["top", "right", "bottom", "left"];
const AXIS = ["", "h", "v"];
const REPEAT_FROM = 101; // past the list, levels repeat from this one on

/** A board from its packed form in data.js. */
export function unpack(row) {
  const [cols, rows, par, gates, stones, pieces] = row;
  return {
    cols, rows, par,
    gates: gates.map(([s, at, len, colour]) => ({ side: SIDE[s], at, len, colour })),
    stones: stones.slice(),
    pieces: pieces.map(([cells, colour, x, y, axis, ice]) => ({
      cells: cells.match(/../g).map((d) => [+d[0], +d[1]]), colour, x, y, axis: AXIS[axis], ice,
    })),
  };
}
/** The packed form of a board (scripts/gates-levels.mjs). */
export function pack(lv) {
  return [lv.cols, lv.rows, lv.par,
    lv.gates.map((g) => [SIDE.indexOf(g.side), g.at, g.len, g.colour]),
    lv.stones.slice(),
    lv.pieces.map((p) => [p.cells.map(([x, y]) => `${x}${y}`).join(""), p.colour, p.x, p.y, AXIS.indexOf(p.axis || ""), p.ice || 0])];
}

/** The same board mirrored (left to right and/or top to bottom) and with its colours swapped by `colours`. */
export function transform(lv, flipX, flipY, colours) {
  const { cols, rows } = lv;
  const fx = (x, w) => (flipX ? cols - x - w : x), fy = (y, h) => (flipY ? rows - y - h : y);
  const side = (s) => (flipX && (s === "left" || s === "right") ? (s === "left" ? "right" : "left") : flipY && (s === "top" || s === "bottom") ? (s === "top" ? "bottom" : "top") : s);
  return {
    ...lv,
    gates: lv.gates.map((g) => {
      const across = g.side === "top" || g.side === "bottom";
      const at = across ? fx(g.at, g.len) : fy(g.at, g.len);
      return { side: side(g.side), at, len: g.len, colour: colours[g.colour] };
    }),
    stones: lv.stones.map((i) => fy(Math.floor(i / cols), 1) * cols + fx(i % cols, 1)),
    pieces: lv.pieces.map((p) => {
      const w = Math.max(...p.cells.map((c) => c[0])) + 1, h = Math.max(...p.cells.map((c) => c[1])) + 1;
      const cells = p.cells.map(([x, y]) => [flipX ? w - 1 - x : x, flipY ? h - 1 - y : y]).sort((a, b) => a[1] - b[1] || a[0] - b[0]);
      return { ...p, cells, colour: colours[p.colour], x: fx(p.x, w), y: fy(p.y, h) };
    }),
  };
}

/** A shuffled colour map (1..8 to 1..8) and two mirror flags, from a seed. */
function look(seed) {
  const r = rng(seed), pool = [...Array(CONFIG.maxColours).keys()].map((k) => k + 1), colours = [0];
  while (pool.length) colours.push(pool.splice(r.int(pool.length), 1)[0]);
  return { flipX: r.chance(0.5), flipY: r.chance(0.5), colours };
}

const cache = new Map();

/** Level n (1, 2, …). The same level on every device and in every version. */
export function makeLevel(n) {
  if (cache.has("L" + n)) return cache.get("L" + n);
  let lv;
  if (n <= LEVELS.length) lv = unpack(LEVELS[n - 1]);
  else {
    const span = LEVELS.length - REPEAT_FROM + 1, k = REPEAT_FROM + ((n - LEVELS.length - 1) % span);
    const L = look(hash32("gates-repeat", n));
    lv = transform(unpack(LEVELS[k - 1]), L.flipX, L.flipY, L.colours);
  }
  lv = { ...lv, n };
  cache.set("L" + n, lv);
  return lv;
}

/** Today's daily, from the date ("2026-12-17"). */
export function dailyLevel(date) {
  if (cache.has("D" + date)) return cache.get("D" + date);
  const h = hash32("gates-daily", date), L = look(h);
  const lv = { ...transform(unpack(DAILIES[h % DAILIES.length]), L.flipX, L.flipY, L.colours), n: CONFIG.daily.level, daily: date };
  cache.set("D" + date, lv);
  return lv;
}

export const LEVEL_COUNT = LEVELS.length;
