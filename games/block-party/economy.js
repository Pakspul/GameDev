// Every number of Block Party's coins. The rules behind them: docs/ECONOMY.md.
const ECO = Economy.register("block-party", {
  // Coins for a first 3-star clear of a gem level of that tier (levels 1–10 Easy, 11–25 Medium, 26–50 Hard,
  // then Expert; src/config.js levels.tiers). Classic pays the same for a score reached for the first time
  // ever (src/config.js milestones). The daily is priced and paid as Hard.
  rewards: { easy: 20, medium: 35, hard: 60, expert: 100 },
  anchor: "medium",
  items: {
    undo: "boost",  // take back the last piece
    swap: "boost",  // new pieces for the ones not yet placed
    bomb: "heavy",  // blow up a 3×3 square of blocks (their gems count)
  },
});
