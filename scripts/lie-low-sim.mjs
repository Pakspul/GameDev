#!/usr/bin/env node
// Lie Low by the autoplayer: how often each way of playing gets away, per level, and how it ends.
// Runs the cells of the table next to each other, one per processor core.
//
//   npm run lie-low:sim [games per cell, default 200] [level or all] [style,style or all] [first seed]
import { Worker, isMainThread, parentPort, workerData } from "node:worker_threads";
import { availableParallelism } from "node:os";
import { Game } from "../games/lie-low/src/core.js";
import { autoplay } from "../games/lie-low/src/bot.js";
import { LEVELS } from "../games/lie-low/src/config.js";

if (!isMainThread) {
  parentPort.on("message", ({ level, style }) => {
    const out = [];
    for (let i = 0; i < workerData.n; i++) { const g = autoplay(new Game(workerData.first + i, level), style); out.push({ status: g.status, ...g.summary(), sure: g.history.filter((r) => r.notes.some((n) => n.k === "cornered")).map((r) => r.belief[r.to]) }); }
    parentPort.postMessage(out);
  });
} else {
  const N = +process.argv[2] || 200;
  const cells = [], all = (a) => !a || a === "all";
  for (const level of LEVELS) for (const style of ["careful", "honest", "bike", "random"])
    if ((all(process.argv[3]) || process.argv[3] === level) && (all(process.argv[4]) || process.argv[4].split(",").includes(style))) cells.push({ level, style });
  const todo = cells.slice();
  await Promise.all(Array.from({ length: Math.min(cells.length, availableParallelism()) }, () => new Promise((done, fail) => {
    const w = new Worker(new URL(import.meta.url), { workerData: { n: N, first: +process.argv[5] || 1000 } });
    let cell;
    const next = () => { cell = todo.shift(); if (cell) w.postMessage(cell); else { w.terminate(); done(); } };
    w.on("message", (r) => { cell.r = r; next(); }); w.on("error", fail);
    next();
  })));
  const avg = (a, f) => (a.reduce((s, x) => s + f(x), 0) / a.length).toFixed(1);
  console.log(`${N} escapes each\nlevel   style     away  caught  missed boat | cornered (how sure)  just missed  tricks (worked)  towns`);
  for (const { level, style, r } of cells) {
    const pct = (st) => (Math.round((r.filter((g) => g.status === st).length / N) * 100) + "%").padStart(5);
    const sure = r.flatMap((g) => g.sure).sort((a, b) => a - b), mid = Math.round((sure[sure.length >> 1] || 0) * 100) + "%";
    console.log(level.padEnd(8) + style.padEnd(9) + pct("escaped") + "  " + pct("caught") + "   " + pct("missed").padEnd(12) + "|  " +
      `${avg(r, (s) => s.cornered)} (${mid})`.padEnd(20) + avg(r, (s) => s.missed).padEnd(13) + `${avg(r, (s) => s.tricks)} (${avg(r, (s) => s.worked)})`.padEnd(17) + avg(r, (s) => s.towns));
  }
}
