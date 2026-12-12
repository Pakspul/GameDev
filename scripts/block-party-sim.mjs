#!/usr/bin/env node
// Plays Block Party with the autoplayer (games/block-party/src/bot.js) and prints how it does, to tune
// games/block-party/src/config.js. The bot is simple, so a person does better; it is a floor, not a target.
//
//   node scripts/block-party-sim.mjs classic [runs]      scores of classic runs
//   node scripts/block-party-sim.mjs levels [from] [to]  each gem level: won or not, pieces against par
import { Board } from "../games/block-party/src/core.js";
import { makeLevel } from "../games/block-party/src/levels.js";
import { autoplay } from "../games/block-party/src/bot.js";

const [what = "classic", a, b] = process.argv.slice(2);
const median = (xs) => { const s = xs.slice().sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
if (what === "classic") {
  const runs = +a || 20, scores = [], placed = [];
  for (let i = 0; i < runs; i++) {
    const r = autoplay(new Board({ mode: "classic", seed: 1000 + i }), { max: 1500 });
    scores.push(r.score); placed.push(r.placed);
  }
  console.log(`classic, ${runs} runs: median score ${median(scores)} (min ${Math.min(...scores)}, max ${Math.max(...scores)}), median pieces ${median(placed)}`);
} else {
  const from = +a || 1, to = +b || 40;
  let wins = 0; const stars = [0, 0, 0, 0];
  for (let n = from; n <= to; n++) {
    const L = makeLevel(n);
    const r = autoplay(new Board({ level: L }), { max: 400 });
    if (r.status === "won") wins++;
    stars[r.stars]++;
    console.log(`level ${String(n).padStart(3)} ${L.tier.padEnd(6)} gems ${String(L.total).padStart(2)} par ${String(L.par).padStart(2)}: ${r.status.padEnd(4)} in ${String(r.placed).padStart(3)} pieces, ${r.stars}★`);
  }
  console.log(`won ${wins} of ${to - from + 1}; stars 0/1/2/3: ${stars.join(" / ")}`);
}
