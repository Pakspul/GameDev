#!/usr/bin/env node
// How Wildpost's numbers work out: the autoplayer plays every seat. Prints, per route length, how many rounds a race
// takes, how close it is, who wins (does going first help?) and which animals the winners picked.
//
//   npm run wildpost:sim [-- games]        default 40 races per line
//   npm run wildpost:sim -- 40 --levels    also: one player of each level against two normal ones
import { Game } from "../games/wildpost/src/core.js";
import { think, autoplay } from "../games/wildpost/src/bot.js";

const n = Number(process.argv[2]) || 40, avg = (a) => (a.reduce((s, x) => s + x, 0) / a.length).toFixed(1);
for (const [tiles, rivals] of [[3, 2], [5, 1], [5, 2], [5, 3], [8, 2], [10, 3]]) {
  const rounds = [], gap = [], seat = Array(rivals + 1).fill(0), won = {}, moves = []; let there = 0, ms = 0;
  for (let s = 1; s <= n; s++) {
    const g = new Game(s, { tiles, rivals, level: "hard" }), t = performance.now();
    autoplay(g);
    ms += performance.now() - t;
    const [a, b] = g.ranking();
    rounds.push(g.round); moves.push(g.log.length / g.round / (rivals + 1)); there += !!a.there;
    gap.push(b.there ? 0 : g.ahead[b.at]);
    seat[(g.winner - g.first + rivals + 1) % (rivals + 1)]++;
    for (const c of [...a.deck, ...a.hand, ...a.used, ...a.pile]) won[c.k] = (won[c.k] || 0) + 1;
  }
  console.log(`${tiles} tiles, ${rivals + 1} players: ${avg(rounds)} rounds (${Math.min(...rounds)}-${Math.max(...rounds)}), ${avg(moves)} moves a turn, second ${avg(gap)} behind, wins by seat ${seat.join("/")}, arrived ${there}/${n}, ${(ms / n).toFixed(0)} ms`);
  console.log("   " + Object.entries(won).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${(v / n).toFixed(1)}`).join(", "));
}
if (process.argv.includes("--levels")) for (const level of ["easy", "normal", "hard"]) {
  let w = 0;
  for (let s = 1; s <= n; s++) {
    const g = new Game(s, { tiles: 5, rivals: 2, level: "normal" });
    while (!g.over) { g.o.level = g.turn === 0 ? level : "normal"; g.act(think(g)); }
    w += g.winner === 0;
  }
  console.log(`${level} against two normal ones: wins ${Math.round((100 * w) / n)}%`);
}
