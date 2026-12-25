#!/usr/bin/env node
// Report on Unscrew's 3D models (docs/UNSCREW-BLENDER.md). It loads the real game in a headless
// browser and generates each model at every difficulty and a spread of levels, then prints:
//   - screws: how many screws the level has (compare with the other models);
//   - kept:   the share of built parts that survived. finalize() silently drops a part that gets no
//             screw (a slot too close to another screw, a cover plate too thin, a deadlock between two
//             parts). A dropped part is a hole in the model, so aim for 90% or more;
//   - tries:  how many seeds generation needed (1 is normal; 10 failures is an error).
// With --drops it also lists every dropped part (its name and position). To find out why: npm run unscrew:why.
// Screenshots: npm run unscrew:shot.
//
//   node scripts/unscrew-models.mjs                    every model (some minutes)
//   node scripts/unscrew-models.mjs turtle,lighthouse only these
//   node scripts/unscrew-models.mjs turtle --drops     plus the parts that were dropped
// A name may start with "real:", as older notes write it. ms = time to build a level.
import { createRequire } from "node:module";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const drops = args.includes("--drops");
const only = args.find((a) => !a.startsWith("--"))?.split(",").map((n) => n.replace(/^real:/, ""));
const DIFFS = ["easy", "normal", "hard", "expert"], LEVELS = [1, 4, 8, 12, 20];

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 420, height: 860 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
const url = `http://127.0.0.1:${server.address().port}/games/unscrew/index.html`;
await page.goto(url);
await page.waitForTimeout(500);

const names = only || (await page.evaluate(() => GENS_REAL.map((g) => g[0])));
for (const n of names) await page.evaluate((m) => REAL.load(m), n).catch(() => {}); // an unknown name is reported below
const report = await page.evaluate(({ names, DIFFS, LEVELS }) => names.map((name) => {
  const g = GENS_REAL.find((g) => g[0] === name), mode = "real";
  if (!g) return { name, missing: true };
  const f = (n) => n.toFixed(2), at = (v) => `(${f(v.x)}, ${f(v.y)}, ${f(v.z)})`;
  const describe = (p) => `at ${at(p.mesh.position)}, ${p.slots.length} slot(s)`;
  return { name, rows: DIFFS.map((diff) => LEVELS.map((level) => {
    const cfg = cfgFor(diff, level);
    const t0 = performance.now();
    for (let attempt = 0; attempt < 10; attempt++) {
      const R = rng(`${mode}|${diff}|${level}|report|${attempt}`);
      BLD = { group: new THREE.Group(), parts: [] }; g[1](R, cfg);
      const built = BLD.parts.filter((p) => !p.static), lv = finalize(R, cfg, mode);
      if (lv) {
        const live = new Set(lv.parts), lost = built.filter((p) => !live.has(p)).map((p) => `${p.label}: ${describe(p)}`);
        disposeTree(lv.group); return { diff, level, screws: lv.screws.length, kept: 1 - lost.length / built.length, tries: attempt + 1, lost, ms: performance.now() - t0 };
      }
      disposeTree(BLD.group);
    }
    return { diff, level, failed: true };
  })) };
}), { names, DIFFS, LEVELS });

let failures = 0;
const pad = (s, n) => String(s).padEnd(n);
console.log(pad("model", 12) + DIFFS.map((d) => pad(d, 22)).join(""));
for (const m of report) {
  if (m.missing) { failures++; console.log(`✗ ${m.name}: no such model in real/real.js`); continue; }
  const cells = m.rows.map((row) => {
    const ok = row.filter((r) => !r.failed);
    failures += row.length - ok.length;
    if (!ok.length) return pad("FAILED", 22);
    const sc = ok.map((r) => r.screws), kept = Math.min(...ok.map((r) => r.kept)), tries = Math.max(...ok.map((r) => r.tries));
    const ms = Math.max(...ok.map((r) => r.ms)), slow = ms > 400 ? ` ${Math.round(ms)}ms` : "";
    return pad(`${Math.min(...sc)}-${Math.max(...sc)} scr, ${Math.round(kept * 100)}%${tries > 1 ? ` ${tries}t` : ""}${slow}${ok.length < row.length ? " FAIL" : ""}`, 22 + slow.length);
  });
  console.log(pad(m.name, 12) + cells.join(""));
}
console.log("\nscr = screws per level (lowest-highest), % = lowest share of parts kept, Nt = most seeds needed, ms = slowest build (over 400 ms)");
if (drops) for (const m of report.filter((m) => m.rows)) {
  console.log(`\nDropped parts: ${m.name}`);
  const lines = m.rows.flat().filter((r) => r.lost?.length).map((r) => `  ${r.diff} ${r.level}:\n${r.lost.map((l) => `      ${l}`).join("\n")}`);
  console.log(lines.length ? lines.join("\n") : "  none");
}

if (errors.length) { failures += errors.length; console.log("Errors:\n  " + errors.join("\n  ")); }
await browser.close();
server.close();
process.exit(failures ? 1 : 0);
