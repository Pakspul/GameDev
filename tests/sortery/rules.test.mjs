// Sortery's shared rules (games/sortery/core.js), without a browser:
//   1. Nuts & Bolts' levels are exactly what they were before Sortery existed. The fingerprints below were
//      taken from the old games/nuts-and-bolts/game.js, before its generator moved to core.js. If one of
//      them changes, every Nuts & Bolts level of that difficulty changed under players' saved progress.
//   2. Water's levels are fixed too, for the same reason (its progress points at level numbers).
//   3. Every Water level type on every difficulty generates, follows the rules, and the solver's moves
//      really solve it when replayed one by one under canMove.
//
//   node --test tests/sortery/        (npm test runs it)
//   PRINT=1 node --test tests/sortery/rules.test.mjs   prints fresh fingerprints after an intended change
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../..");
const SortCore = new Function(readFileSync(join(ROOT, "games/sortery/core.js"), "utf8") + "\nreturn SortCore;")();
const C = SortCore();
const DAYS = ["2026-11-29", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"];

// Water's level order and seeds, as games/sortery/water/game.js has them (frozen there too).
const WATER_TYPES = ["classic", "deep", "flasks", "labels", "murky"];
const waterType = (level) => (level <= 2 ? "classic" : WATER_TYPES[(level - 1) % WATER_TYPES.length]);

function fingerprint(levels) {
  const h = createHash("sha256");
  for (const g of levels) h.update(JSON.stringify(g));
  return h.digest("hex").slice(0, 16);
}
const range = (n) => Array.from({ length: n }, (_, i) => i + 1);

const NUTS = {
  easy: "210006ac966822aa",
  medium: "d83ff0fd5e22067c",
  hard: "80daac3dd72f73bf",
  expert: "219aff38fc64acd3",
  daily: "3d02d0bdd299e919",
};
const WATER = {
  easy: "3913d5e32686bc60",
  medium: "48e4f969e8e19f3f",
  hard: "665dcb8ebd2ff3a5",
  expert: "24146d0ad5c7640a",
  daily: "44939a28244c3490",
};

function nutsPrints() {
  const out = {};
  for (const d of C.DIFF_KEYS) out[d] = fingerprint(range(15).map((L) => C.generate(d, L)));
  out.daily = fingerprint(DAYS.flatMap((day) => ["mixed", "tall", "mystery", "short", "keyed"].map((t) => C.generate("hard", 16, t, "daily:" + day))));
  return out;
}
function waterPrints() {
  const out = {};
  for (const d of C.DIFF_KEYS) out[d] = fingerprint(range(15).map((L) => C.generate(d, L, waterType(L), "water:" + d + ":" + L)));
  out.daily = fingerprint(DAYS.flatMap((day) => WATER_TYPES.map((t) => C.generate("hard", 16, t, "water-daily:" + day))));
  return out;
}

if (process.env.PRINT) console.log({ nuts: nutsPrints(), water: waterPrints() });

test("Nuts & Bolts: every level is the same as before the move to Sortery", () => {
  assert.deepEqual(nutsPrints(), NUTS);
});

test("Water: levels and daily puzzles stay the same", () => {
  assert.deepEqual(waterPrints(), WATER);
});

test("Water: every type and difficulty generates levels that follow the rules and can be solved", () => {
  for (const type of WATER_TYPES) for (const d of C.DIFF_KEYS) for (const L of [1, 2, 7, 25, 60]) {
    const where = `${type} ${d} level ${L}`;
    const g = C.generate(d, L, type, "water:" + d + ":" + L);
    assert.ok(g, `${where}: generated`);
    assert.equal(g.type, type, `${where}: type`);
    const { bolts, caps, counts, keys } = g;
    assert.equal(bolts.length, caps.length, `${where}: one capacity per bottle`);
    // every colour has exactly as many layers as its count, and no bottle is overfull or already done
    const seen = {};
    bolts.forEach((b, i) => {
      assert.ok(b.length <= caps[i], `${where}: bottle ${i} overfull`);
      assert.ok(!C.isComplete(b, counts), `${where}: bottle ${i} starts finished`);
      b.forEach((c) => (seen[c] = (seen[c] || 0) + 1));
    });
    for (const c in counts) assert.equal(seen[c], counts[c], `${where}: colour ${c} count`);
    if (type === "classic" || type === "murky" || type === "labels") assert.ok(caps.every((c) => c === 4), `${where}: classic bottles hold 4`);
    if (type === "labels") assert.ok(keys.some((k) => k >= 0), `${where}: has labelled bottles`);
    else assert.ok(keys.every((k) => k < 0), `${where}: no labels`);
    // replay the solver's moves under the rules
    const state = bolts.map((b) => b.slice());
    const res = C.solve(bolts, caps, counts, 200000, keys);
    assert.ok(res.solved, `${where}: solvable`);
    for (const mv of res.moves) {
      assert.ok(C.canMove(state, caps, counts, mv.from, mv.to, keys), `${where}: legal move ${mv.from}→${mv.to}`);
      const n = Math.min(C.topGroup(state[mv.from]), caps[mv.to] - state[mv.to].length);
      assert.equal(n, mv.n, `${where}: a pour moves the whole top group that fits`);
      for (let k = 0; k < n; k++) state[mv.to].push(state[mv.from].pop());
    }
    assert.ok(state.every((b) => !b.length || C.isComplete(b, counts)), `${where}: solved after replay`);
    assert.ok(g.par >= g.solution, `${where}: par is at least the solution`);
  }
});
