// Every number of Tenfold's sparks. The rules behind them: docs/ECONOMY.md.
const ECO = Economy.register("tenfold", {
  // Sparks for a first 3-star clear of a tier. Tenfold has runs instead of levels: making a number for the
  // first time ever (per variant) pays like a level of that number's tier (src/config.js tierOf: up to 6
  // Easy, 7–9 Medium, 10–12 Hard, then Expert). The daily is priced and paid as Hard.
  rewards: { easy: 20, medium: 35, hard: 60, expert: 100 },
  anchor: "medium",
  items: {
    hint: "peek",   // show a good move
    undo: "boost",  // take back the last move, placement or deal
    clear: "heavy", // take the top run off one stack
  },
});

// What the extras pay, counted in levels like everything else (Levels and past days use levelPay).
ECO.extra = {
  order: 0.3,               // of a level of the run's tier, per order handed in
  mission: [0.5, 1, 1.5],   // of a Medium level, by the mission's size
  sprint: { score: { chips: 35, hive: 25 }, max: 1 }, // one spark per this much score, at most a Medium level
};
