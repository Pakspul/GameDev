#!/usr/bin/env node
// Skyloop's balance at a glance: the autoplayer (games/skyloop/src/bot.js) plays a fresh game, and this prints
// when each plane tier was first made, how long it took after the one before, and the airfield it opened.
//
//   npm run skyloop:sim                 look every 2 seconds (an attentive player)
//   npm run skyloop:sim -- --every 30   look every 30 seconds (someone who checks in now and then)
//   npm run skyloop:sim -- --seasons 5  play five seasons in a row (half an hour more after each last plane,
//                                       then a new season, stars spent on the cheapest perks first)
import { Sky } from "../games/skyloop/src/core.js";
import { autoplay, seasons } from "../games/skyloop/src/bot.js";
import { CONFIG } from "../games/skyloop/src/config.js";

const ei = process.argv.indexOf("--every");
const every = ei > 0 ? Number(process.argv[ei + 1]) : 2;
const hms = (s) => (s >= 3600 ? `${Math.floor(s / 3600)}h${String(Math.floor((s % 3600) / 60)).padStart(2, "0")}` : `${Math.floor(s / 60)}m${String(Math.floor(s % 60)).padStart(2, "0")}`);
const si = process.argv.indexOf("--seasons");
if (si > 0) {
  const sky = new Sky({ coins: 50 });
  console.log(`season  weather    tier 10   tier 22   tier 30   stars  perks after   (${every}s between looks)`);
  for (const r of seasons(sky, Number(process.argv[si + 1]) || 5, every)) {
    const perks = Object.entries(r.perks).map(([k, v]) => k + v).join(" ");
    console.log(String(r.season).padStart(6) + "  " + String(r.weather || "-").padEnd(9) + hms(r.reached[10] ?? 0).padStart(9) + hms(r.reached[22] ?? 0).padStart(10) + hms(r.reached[30] ?? r.time).padStart(10) + String(r.stars).padStart(7) + "  " + perks);
  }
  process.exit(0);
}
const sky = new Sky({ coins: 50 });
const { reached, time } = autoplay(sky, 72 * 3600, every);
const goals = new Map(CONFIG.airfields.map((f, i) => [f.goal, CONFIG.airfields[i + 1]?.id || "the end"]));
console.log(`tier   reached   step   ${every}s between looks`);
let prev = 0;
for (let t = 1; t <= CONFIG.tiers; t++) {
  if (reached[t] == null) { console.log(String(t).padStart(4) + "   (not reached)"); continue; }
  console.log(String(t).padStart(4) + hms(reached[t]).padStart(10) + hms(reached[t] - prev).padStart(8) + (goals.has(t) ? "   → " + goals.get(t) : ""));
  prev = reached[t];
}
console.log(`played ${hms(time)}, best ${sky.best}`);
