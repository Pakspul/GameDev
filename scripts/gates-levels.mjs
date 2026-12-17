#!/usr/bin/env node
// Makes Gates' level list and daily pool with the generator (games/gates/src/levels.js) and writes them to
// games/gates/src/data.js, so the game reads boards instead of making them (hard ones take seconds).
// Every board is solved again here, and its par checked.
//
//   npm run gates:levels                 the whole list (a few minutes)
//   npm run gates:levels -- --jobs 4     in four processes
//
// The list is FROZEN once players have it: saved stars point at level numbers, the daily at the pool.
// Make it again only on purpose (and then raise the save key in game.js). docs/GATES.md has the numbers.
import { writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn } from "node:child_process";
import { availableParallelism } from "node:os";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const OUT = join(ROOT, "games/gates/src/data.js");
export const COUNT = { levels: 200, dailies: 60 };

const arg = (name, d) => { const i = process.argv.indexOf(name); return i >= 0 ? process.argv[i + 1] : d; };

// A worker: `--part levels 51 60` prints the packed boards as JSON.
if (arg("--part")) {
  const [kind, a, b] = [arg("--part"), +process.argv[process.argv.indexOf("--part") + 2], +process.argv[process.argv.indexOf("--part") + 3]];
  const { generate, generateDaily } = await import("../games/gates/src/levels.js");
  const { pack } = await import("../games/gates/src/boards.js");
  const out = [];
  for (let n = a; n <= b; n++) out.push(pack(kind === "levels" ? generate(n) : generateDaily(n)));
  process.stdout.write(JSON.stringify(out));
  process.exit(0);
}

const jobs = Math.max(1, +arg("--jobs", Math.min(8, availableParallelism())));
const tasks = [];
for (let a = 1; a <= COUNT.levels; a += 10) tasks.push(["levels", a, Math.min(COUNT.levels, a + 9)]);
for (let a = 0; a < COUNT.dailies; a += 10) tasks.push(["dailies", a, Math.min(COUNT.dailies - 1, a + 9)]);
const results = new Map();
const t0 = Date.now();
let next = 0;
async function worker() {
  while (next < tasks.length) {
    const t = tasks[next++];
    const out = await new Promise((resolve, reject) => {
      const p = spawn(process.execPath, [fileURLToPath(import.meta.url), "--part", ...t.map(String)], { stdio: ["ignore", "pipe", "inherit"] });
      let s = "";
      p.stdout.on("data", (d) => (s += d));
      p.on("close", (code) => (code ? reject(new Error(`part ${t} failed`)) : resolve(JSON.parse(s))));
    });
    results.set(t.join(":"), out);
    process.stderr.write(`  ${t[0]} ${t[1]}–${t[2]} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`);
  }
}
await Promise.all(Array.from({ length: jobs }, worker));
const levels = [], dailies = [];
for (const t of tasks) (t[0] === "levels" ? levels : dailies).push(...results.get(t.join(":")));

// Check: every board solved again, with the par it says.
const { unpack } = await import("../games/gates/src/boards.js");
const { solveLevel } = await import("../games/gates/src/solver.js");
for (const [name, list] of [["level", levels], ["daily", dailies]]) list.forEach((row, k) => {
  const r = solveLevel(unpack(row), 200000);
  if (r.moves !== row[2]) throw new Error(`${name} ${k + 1}: par ${row[2]}, solver says ${r.moves}`);
});

const line = (row) => "  " + JSON.stringify(row) + ",";
writeFileSync(OUT, `// Gates' boards, made by \`npm run gates:levels\` (scripts/gates-levels.mjs) with src/levels.js. Do not edit.
// FROZEN once players have them: saved stars point at level numbers. Packed as boards.js unpack() reads them:
// [cols, rows, par, gates [side, at, len, colour], stones, pieces [cells, colour, x, y, axis, ice]].
export const LEVELS = [
${levels.map(line).join("\n")}
];
export const DAILIES = [
${dailies.map(line).join("\n")}
];
`);
console.log(`${levels.length} levels and ${dailies.length} daily boards in ${((Date.now() - t0) / 1000).toFixed(0)} s → games/gates/src/data.js`);
