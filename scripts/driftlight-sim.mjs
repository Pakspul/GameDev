#!/usr/bin/env node
// npm run driftlight:sim — the autoplayer (games/driftlight/src/bot.js) plays a fresh game of Driftlight and
// prints when each milestone was first reached, looking every 2 seconds and every 30 seconds. Use it after
// changing a number in games/driftlight/src/config.js. Add --log to see every milestone as it happens, and
// --until <milestone> to play on past the finale into the Rift (for example --until "claimed x3").
import { autoplay, fmt } from "../games/driftlight/src/bot.js";

const log = process.argv.includes("--log");
const at = process.argv.indexOf("--until"), until = at > 0 ? process.argv[at + 1] : "finale";
const runs = [2, 30].map((every) => ({ every, ...autoplay({ every, maxHours: until === "finale" ? 8 : 12, until, log: log && every === 2 }) }));
const keys = [...new Set(runs.flatMap((r) => Object.keys(r.times)))].sort((a, b) => (runs[0].times[a] ?? 1e9) - (runs[0].times[b] ?? 1e9));
console.log("milestone".padEnd(28) + runs.map((r) => `every ${r.every} s`.padStart(16)).join(""));
for (const k of keys) console.log(k.padEnd(28) + runs.map((r) => (r.times[k] == null ? "—" : fmt(r.times[k])).padStart(16)).join(""));
for (const r of runs) {
  const w = r.world;
  console.log(`\nevery ${r.every} s: ${r.runs} expeditions, wrecked ${r.wrecks}×, ship ${JSON.stringify(w.ship.up)}, buildings:`);
  for (const { site, b, s } of w.each()) console.log(`  ${site.padEnd(16)} ${b.padEnd(9)} lvl ${s.lvl}`);
  console.log("  rates", Object.entries(w.rate).map(([r, n]) => r + " " + n.toFixed(1)).join(", "), " power", w.power.supply.toFixed(0) + "/" + w.power.demand.toFixed(0));
}
