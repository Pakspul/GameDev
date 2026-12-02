// Every number of Tenfold in one place. Tune here, not in the code.
// Prices and pay are not here: they follow the arcade's rules and live in ../economy.js.
//
// The rule both variants share: ten pieces of one number on top of a stack become one piece of the next
// number. Deals bring low numbers; you build the high ones.

export const CONFIG = {
  merge: 10,                 // this many of one number on top of a stack become one of the next number
  startHigh: 4,              // a new run starts as if 4 were the highest number made, so the first target is 5

  // ---- What a deal brings -----------------------------------------------------------------------------
  // Numbers from a window that climbs with the highest number made: the top `span` numbers up to it.
  // The window widens as the run climbs ([from highest, numbers]): more numbers to sort is what ends a run.
  // Weights from the lowest number in the window to the highest: low ones are common, the top one rare.
  // A lower number still on the board stays in the draw with weight `straggler` until it is gone (core.js).
  window: { span: [[0, 4], [9, 5], [12, 6], [15, 7], [18, 8]], weights: [5, 4, 3, 2, 2, 2, 2, 2], straggler: 3 },

  // ---- Chips: numbered chips in columns ---------------------------------------------------------------
  chips: {
    cols: 4, rows: 3,
    cap: 10,                 // a column holds ten chips; ten of one number merge, so a full column is always mixed
    open: [4, 5, 6, 8, 9, 10, 11], // columns open at the start (0–3 is the top row)
    // Reaching a number for the first time in a run opens a column: [number, column].
    unlocks: [[6, 7], [8, 3], [10, 2], [12, 1], [14, 0]],
    // Deal: a few chips on some of the open columns that have room.
    deal: {
      share: 0.6,            // ...on this share of the open columns (rounded up), the shortest ones first...
      runs: [1, 2],          // ...each a packet of 1–2 runs of one number...
      runLen: [1, 4],        // ...of 1–4 chips each, cut to the room left
    },
    startDeals: 2,           // deals on the board when a run starts
  },

  // ---- Honeycomb: stacks of hexagons on a honeycomb ---------------------------------------------------
  hive: {
    radius: 3,               // a hexagon of hexagons, 37 cells
    // The six corners start shut; reaching these numbers opens them one by one (in this corner order).
    unlocks: [6, 7, 8, 9, 10, 11],
    tray: 3,                 // stacks offered at a time; a new three come when all three are placed
    stack: { min: 2, max: 6, runs: [1, 3] }, // tiles per offered stack, and how many runs of one number
    startStacks: 4,          // stacks already on the board when a run starts
    // Honeycomb's own deal window. Cells are what runs out here (a merge leaves a piece behind), so it
    // starts with three numbers instead of four and widens more slowly than Chips'.
    window: { span: [[0, 3], [8, 4], [12, 5], [16, 6]], weights: [5, 4, 3, 2, 2, 2], straggler: 3 },
  },

  // ---- Score ------------------------------------------------------------------------------------------
  score: {
    merge: 10,               // a merge into number n scores n × this...
    chain: 1,                // ...times (1 + this × merges before it in the same move), for chain reactions
  },

  // ---- Daily: reach this number for 3 stars; one and two less give 2 and 1 stars, and stuck before that
  // is a loss. The autoplayer reaches 9 in nearly every seed (scripts/tenfold-sim.mjs), so 10 asks a bit more.
  daily: { chips: 10, hive: 10 },

  // ---- Feel -------------------------------------------------------------------------------------------
  anim: {
    move: 0.22,              // seconds for pieces to fly from one stack to another
    stagger: 0.035,          // between pieces in one flight
    merge: 0.35,             // the squash and pop of a merge
    deal: 0.28,
  },
};

/** Tier of the highest number made, for prices and pay (economy.js). */
export function tierOf(n) {
  return n <= 6 ? "easy" : n <= 9 ? "medium" : n <= 12 ? "hard" : "expert";
}
