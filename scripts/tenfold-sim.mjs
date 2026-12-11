#!/usr/bin/env node
// Plays many Tenfold runs with the autoplayer (games/tenfold/src/bot.js) and prints how far they get, to
// tune games/tenfold/src/config.js. The bot is simple, so a person does better; it is a floor, not a target.
//
//   node scripts/tenfold-sim.mjs [chips|hive] [runs]
import { Chips } from "../games/tenfold/src/chips.js";
import { Hive } from "../games/tenfold/src/hive.js";
import { autoplay } from "../games/tenfold/src/bot.js";

const variants = process.argv[2] ? [process.argv[2]] : ["chips", "hive"];
const runs = Number(process.argv[3] || 40);
for (const v of variants) {
  const highs = [], acts = [], t0 = Date.now();
  for (let s = 1; s <= runs; s++) {
    const b = autoplay(v === "chips" ? new Chips(s * 7919) : new Hive(s * 7919));
    highs.push(b.high); acts.push(b.actions);
  }
  highs.sort((a, b) => a - b); acts.sort((a, b) => a - b);
  const q = (arr, p) => arr[Math.min(arr.length - 1, Math.floor(p * arr.length))];
  const dist = {};
  for (const h of highs) dist[h] = (dist[h] || 0) + 1;
  console.log(`${v}: ${runs} runs in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  console.log(`  highest number   min ${highs[0]}  median ${q(highs, 0.5)}  p90 ${q(highs, 0.9)}  max ${highs.at(-1)}`);
  console.log(`  actions          median ${q(acts, 0.5)}  p90 ${q(acts, 0.9)}`);
  console.log(`  spread           ${Object.entries(dist).map(([h, n]) => h + ":" + n).join("  ")}`);
}
