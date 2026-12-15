#!/usr/bin/env node
// Lasso's levels as the autoplayer sees them: par (three stars) and the move limit of each, with what it
// asks for. For tuning src/config.js (docs/LASSO.md).
//
//   npm run lasso:sim [from] [to]
import { makeLevel, dailyLevel } from "../games/lasso/src/levels.js";
import { levelTier } from "../games/lasso/src/config.js";

const from = +(process.argv[2] || 1), to = +(process.argv[3] || from + 29);
const t0 = performance.now();
for (let n = from; n <= to; n++) {
  const L = makeLevel(n);
  const dots = L.goal.map((g, c) => (g ? `${g}×c${c}` : "")).filter(Boolean).join(" ");
  console.log(`${String(n).padStart(3)} ${levelTier(n).padEnd(6)} par ${String(L.par).padStart(2)}  limit ${String(L.limit).padStart(2)}  ${L.colours} colours  ${dots.padEnd(22)} ${L.flies} fireflies${L.drift ? `, drift ${L.drift.toFixed(2)}` : ""}`);
}
const d = dailyLevel(new Date().toISOString().slice(0, 10));
console.log(`daily  par ${d.par}  limit ${d.limit}  ${d.flies} fireflies`);
console.log(`(${((performance.now() - t0) / (to - from + 2)).toFixed(0)} ms a level)`);
