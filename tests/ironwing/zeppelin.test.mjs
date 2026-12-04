// Europe's zeppelin, in Node: its blocks (Europe only, in the air), its long hit box (a capsule along its length),
// its broadsides (out of both flanks, bow to stern, from the ports where the model has its cannons), the drift down
// the screen, and how it goes down.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { H, ENEMIES, PATTERNS, START_SHIP } from "../../games/ironwing/src/config.js";
import { PATHS } from "../../games/ironwing/src/paths.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import { BLOCKS } from "../../games/ironwing/src/levels/blocks.js";
import { demoFits } from "../../games/ironwing/src/levels/generate.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { World, dist2, DT } from "../../games/ironwing/src/engine.js";

const Z = ENEMIES.zeppelin, B = PATTERNS.broadside;
const level = (script) => ({ id: "test", world: "earth", region: "europe", length: 20000, hp: 1, seed: 5, boss: null, map: { features: [] }, script });
const at = (tx, ty) => ({ tx, ty, dx: 0, dy: 0, special: false });
/** Step a world with input `inp`, calling `each(w)` after every step. */
function run(w, seconds, inp, each) { for (let i = 0; i < seconds * 60 && !w.over; i++) { w.step(inp); if (each) each(w); w.events.length = 0; } return w; }
const zep = (w) => w.enemies.items.slice(0, w.enemies.n).find((e) => e.alive && e.type === "zeppelin") || null;

test("the zeppelin: a big, slow unit of Europe's, in the air, always nose down, with a long hit box", () => {
  assert.ok(!Z.ground && Z.facing === "down" && Z.long > 4 * Z.r, "longer than it is wide");
  assert.deepEqual(Z.fire, ["broadside", "aimed"]);
  assert.ok(Z.hp > ENEMIES.brute.hp && Z.hp < ENEMIES.warden.hp, "between the AC-130 and the mini-boss");
  // Its ports lie along its hull, the cannons reach out past it: as the Blender model has them.
  for (const y of B.ports) assert.ok(Math.abs(y) < Z.long + Z.r, `port ${y} on the hull`);
  assert.ok(B.side > Z.r, "the cannons reach out past the hull");
  const own = BLOCKS.filter((b) => b.events.some((e) => e.wave === "zeppelin"));
  assert.ok(own.length >= 1);
  for (const b of own) {
    assert.equal(b.kind, "air", b.id);
    assert.deepEqual(b.regions, ["europe"], b.id);
    for (const e of b.events.filter((e) => e.wave === "zeppelin")) assert.equal(e.path, "drift", b.id);
  }
  assert.ok(PATHS.drift.speed < PATHS.slow.speed, "slower than anything else that flies");
  assert.ok(demoFits("zeppelin", "europe") && !demoFits("zeppelin", "sahara"), "Intel flies it over Europe only");
});

test("the hit box is a capsule: the nose and the tail can be hit, the air beside them can't", () => {
  const e = { x: 100, y: 300, long: Z.long };
  const hit = (x, y) => dist2(e, x, y) < Z.r * Z.r;
  assert.ok(hit(100, 300 + Z.long + Z.r - 1), "the nose");
  assert.ok(hit(100, 300 - Z.long - Z.r + 1), "the tail");
  assert.ok(hit(100 + Z.r - 1, 300 + Z.long), "the flank near the nose");
  assert.ok(!hit(100, 300 + Z.long + Z.r + 1), "just past the nose");
  assert.ok(!hit(100 + Z.r + 1, 300), "just beside it");
  assert.equal(dist2({ x: 0, y: 0 }, 3, 4), 25, "anything else: a circle as before");
});

test("broadsides: out of both flanks at the ports, bow to stern, angled down, eight cannon shots a volley", () => {
  const w = new World({ level: level([{ at: 0, wave: "zeppelin", path: "drift", x: 120 }]), ship: Shop.cloneShip(START_SHIP), seed: 3, god: true });
  const shots = [], mg = [];
  run(w, 9, at(330, 600), (w) => {
    const e = zep(w);
    if (!e) return;
    for (let i = 0; i < w.bullets.n; i++) {
      const b = w.bullets.items[i];
      if (b.t > DT + 1e-9) continue;
      const s = { x: b.x - b.vx * b.t - e.x, y: b.y - b.vy * b.t - e.y, vx: b.vx, vy: b.vy, t: w.t };
      if (b.look === "l70") shots.push(s); else if (b.look === "pkm") mg.push(s);
    }
  });
  assert.ok(shots.length >= 16, `${shots.length} cannon shots in 9 s`);
  for (const s of shots) {
    const side = Math.sign(s.x);
    assert.ok(Math.abs(Math.abs(s.x) - B.side) < 1.5, `from a flank: ${s.x.toFixed(1)}`);
    assert.ok(B.ports.some((p) => Math.abs(s.y - p) < 1.5), `from a port: ${s.y.toFixed(1)}`);
    assert.equal(Math.sign(s.vx), side, "straight out of its own flank");
    const a = Math.atan2(s.vy, Math.abs(s.vx));
    assert.ok(a >= B.tilt - B.sway - 1e-6 && a <= B.tilt + B.sway + 1e-6, `angled down: ${a.toFixed(2)}`);
  }
  // The first volley: four ports, each out of both flanks, bow first.
  const first = shots.filter((s) => s.t - shots[0].t < B.gap * 4);
  assert.equal(first.length, 8);
  const ys = [...new Set(first.map((s) => Math.round(s.y)))];
  assert.deepEqual(ys, B.ports.map((p) => Math.round(p)), "bow to stern");
  // And the machine gun on its nose (`from`) aims at you, down and to the right.
  assert.ok(mg.length >= 3, `${mg.length} machine-gun shots`);
  for (const s of mg) {
    assert.ok(Math.abs(s.x - Z.from[1][0]) < 1.5 && Math.abs(s.y - Z.from[1][1]) < 1.5, "from the nose");
    assert.ok(s.vx > 0 && s.vy > 0, "at you");
  }
});

test("it drifts slowly down the screen for about 25 seconds and leaves at the bottom if you let it", () => {
  const w = new World({ level: level([{ at: 0, wave: "zeppelin", path: "drift", x: 60 }]), ship: Shop.cloneShip(START_SHIP), seed: 3, god: true });
  let first = null, last = null, seen = 0;
  run(w, 40, at(330, 600), (w) => {
    const e = zep(w);
    if (!e) return;
    seen += DT;
    if (!first) first = { x: e.x, y: e.y };
    last = { x: e.x, y: e.y, hp: e.hp, max: e.max };
  });
  assert.ok(first.y + Z.long + Z.r < 10, "comes in with its whole length above the screen");
  assert.ok(last.y - Z.long - Z.r > H - 10, "goes out with its whole length below it");
  assert.ok(seen > 22 && seen < 30, `on the screen ${seen.toFixed(1)} s`);
  assert.ok(Math.abs(last.x - first.x) > 20 && Math.abs(last.x - first.x) < 50, "drifting a little sideways");
  assert.equal(w.kills, 0);
  assert.equal(zep(w), null, "gone");
});

test("shot down, it goes up end to end and pays", () => {
  const w = new World({ level: level([{ at: 0, wave: "zeppelin", path: "drift", x: 180 }]), ship: Shop.fullShip(START_SHIP, 10), seed: 3, god: true });
  let booms = 0;
  run(w, 30, at(180, 600), (w) => { booms += w.events.filter((e) => e.type === "boom" && e.size > Z.r * 1.5).length; });
  assert.equal(w.kills, 1, "shot down from below");
  assert.equal(booms, 5, "five explosions along the hull");
  assert.ok(w.credits >= Z.credit, `paid ${w.credits}`);
});

test("generated Europe levels bring zeppelins, and no other region does", () => {
  let n = 0;
  for (let k = 1; k <= 40; k++) if (L.getLevel("europe-" + k).script.some((e) => e.wave === "zeppelin")) n++;
  assert.ok(n >= 12, `${n} of 40 Europe levels have a zeppelin`);
  for (const r of ["sahara", "mountains", "northpole"]) for (let k = 6; k <= 30; k++) {
    const Lv = L.getLevel(r + "-" + k);
    if (Lv) assert.ok(!Lv.script.some((e) => e.wave === "zeppelin"), `${r}-${k}`);
  }
});
