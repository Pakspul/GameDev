#!/usr/bin/env node
// Lie Low by the autoplayer: how often each way of playing gets home four nights, per level, and how it ends.
// Splits the games over the processor cores.
//
//   npm run lie-low:sim [games per cell, default 200] [level or all] [style,style or all] [first seed] [changes to CONFIG as JSON]
import { Worker, isMainThread, parentPort, workerData } from "node:worker_threads";
import { availableParallelism } from "node:os";
import { CONFIG, LEVELS } from "../games/lie-low/src/config.js";
import { Game } from "../games/lie-low/src/core.js";
import { autoplay, CARE } from "../games/lie-low/src/bot.js";
import { homes, think, tables } from "../games/lie-low/src/hunters.js";

/** Try other numbers without editing config.js: '{"head":2,"levels":{"easy":{"officers":2}}}'. */
const merge = (a, b) => { for (const k in b) if (b[k] && typeof b[k] === "object" && !Array.isArray(b[k])) merge(a[k], b[k]); else a[k] = b[k]; };
const changes = isMainThread ? JSON.parse(process.argv[6] || "{}") : workerData;
{ const { care, ...rest } = changes; merge(CONFIG, rest); }
if (changes.care) merge(CARE, changes.care);
tables();

if (!isMainThread) {
  parentPort.on("message", ({ level, style, from, to }) => {
    const out = [];
    for (let s = from; s < to; s++) {
      const t0 = performance.now(), g = autoplay(new Game(s, level), style), ms = performance.now() - t0;
      const ends = g.facts.map((f, i) => (f.home !== null ? g.facts.slice(0, i + 1) : null)).filter(Boolean);
      out.push({ laid: g.laid, status: g.status, why: g.why, night: g.night, ms, ...g.summary(), homes: ends.map((F) => homes(g.map, F)), sure: ends.map((F) => think(g.map, F).hide[g.home]), len: g.facts.filter((f) => f.home).map((f) => f.home) });
    }
    parentPort.postMessage(out);
  });
} else {
  const N = +process.argv[2] || 200, first = +process.argv[5] || 1000, all = (a) => !a || a === "all";
  const cells = [], todo = [], CHUNK = Math.max(5, Math.ceil(N / 16));
  for (const level of LEVELS) for (const style of ["sly", "direct", "random"])
    if ((all(process.argv[3]) || process.argv[3].split(",").includes(level)) && (all(process.argv[4]) || process.argv[4].split(",").includes(style))) {
      const cell = { level, style, r: [] };
      cells.push(cell);
      for (let k = 0; k < N; k += CHUNK) todo.push({ cell, msg: { level, style, from: first + k, to: first + Math.min(N, k + CHUNK) } });
    }
  await Promise.all(Array.from({ length: Math.min(todo.length, availableParallelism()) }, () => new Promise((done, fail) => {
    const w = new Worker(new URL(import.meta.url), { workerData: changes });
    let job;
    const next = () => { job = todo.shift(); if (job) w.postMessage(job.msg); else { w.terminate(); done(); } };
    w.on("message", (r) => { job.cell.r.push(...r); next(); }); w.on("error", fail);
    next();
  })));
  const avg = (a, f = (x) => x) => (a.length ? (a.reduce((s, x) => s + f(x), 0) / a.length) : 0);
  console.log(`${N} games each, ${CONFIG.moves} moves a night\nlevel   style     won   arrest dawn  stuck | lost in night 1/2/3/4 | moves home | hideouts left after night 1/2/3 (yours, their guess) | traces  missed arrests | false clues | ms`);
  for (const { level, style, r } of cells) {
    const pct = (f) => (Math.round((r.filter(f).length / N) * 100) + "%").padStart(5);
    const per = (f, d = 0) => [0, 1, 2].map((i) => avg(r.filter((g) => g.homes.length > i), (g) => f(g)[i]).toFixed(d)).join("/");
    console.log(level.padEnd(8) + style.padEnd(8) + pct((g) => g.status === "won") + "  " + pct((g) => g.why === "arrest") + pct((g) => g.why === "dawn") + pct((g) => g.why === "stuck") + "  |  " +
      [1, 2, 3, 4].map((n) => r.filter((g) => g.status === "lost" && g.night === n).length).join("/").padEnd(20) + " | " + avg(r.flatMap((g) => g.len)).toFixed(1).padEnd(10) + " | " +
      `${per((g) => g.homes)} (${per((g) => g.sure, 2)})`.padEnd(40) + " | " + avg(r, (g) => g.traces).toFixed(1).padEnd(7) + avg(r, (g) => g.fails).toFixed(1).padEnd(14) + " | " + avg(r, (g) => g.laid).toFixed(1).padEnd(11) + " | " + avg(r, (g) => g.ms).toFixed(0));
  }
}
