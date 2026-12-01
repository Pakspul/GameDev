// Every number of Water's drop economy. The rules behind them: docs/ECONOMY.md.
// The same numbers as Nuts & Bolts (a level of each takes about as long), but its own wallet:
// each Sortery variant keeps its own currency and shop.
const ECO = Economy.register("water", {
  // Drops for a first 3-star clear. Each star pays a third, and only new stars pay.
  rewards: { easy: 24, medium: 45, hard: 75, expert: 120 },
  anchor: "medium",
  daily: "hard",                       // the daily puzzle is a Hard level
  items: { hint: "peek", spare: "boost" }
});
