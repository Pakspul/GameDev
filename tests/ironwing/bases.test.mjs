// Ironwing's army bases (W6): one line in a level script that sets out a whole base. The expansion is valid
// and the same every time, every part comes in, fuel tanks set each other off, the radar makes the base's SAM
// sites aim better until it's shot, planes and helicopters take off, secrets are counted (and not for the
// stars), and generated levels get bases from their threat.
//
//   node scripts/run-tests.mjs tests/ironwing
import test from "node:test";
import assert from "node:assert/strict";
import { W, H, ENEMIES, CONFIG, START_SHIP } from "../../games/ironwing/src/config.js";
import { expandBases, baseFeature, baseLayout } from "../../games/ironwing/src/levels/bases.js";
import { BLOCK } from "../../games/ironwing/src/levels/blocks.js";
import * as L from "../../games/ironwing/src/levels/index.js";
import * as Shop from "../../games/ironwing/src/shop.js";
import { World } from "../../games/ironwing/src/engine.js";

const ship = () => Shop.cloneShip(START_SHIP);
const idle = () => ({ tx: null, ty: null, dx: 0, dy: 0, special: false });
const level = (script, extra = {}) => ({ id: "test", world: "earth", region: "sahara", length: 100000, hp: 1, seed: 1, boss: null, map: { features: [] }, script, ...extra });
const BASE = { at: 100, base: "army", x: 30, w: 300, len: 520, sam: 2, heli: 2, jets: 2, seed: 3 };
/** A world with no guns, so nothing gets shot by accident; it can't be hurt. */
function quiet(lv) { const w = new World({ level: lv, ship: ship(), seed: 5, god: true }); w.mounts.length = 0; return w; }
function run(w, seconds, input = idle(), each = null) {
  for (let i = 0; i < seconds * 60 && !w.over; i++) { w.step(input); w.events.length = 0; if (each) each(w); }
  return w;
}
const alive = (w, type) => w.enemies.items.slice(0, w.enemies.n).filter((e) => e.alive && (!type || e.type === type));

test("a base line expands into its feature and its parts, the same every time, on the base", () => {
  const lv = expandBases(level([{ at: 50, wave: "dart", path: "swoopL", n: 3 }, BASE, { at: 900, ground: "turret", x: 100 }]));
  assert.deepEqual(expandBases(level([{ at: 50, wave: "dart", path: "swoopL", n: 3 }, BASE, { at: 900, ground: "turret", x: 100 }])), lv, "the same every time");
  assert.ok(!lv.script.some((e) => e.base), "the line itself is gone");
  const f = lv.map.features.find((g) => g.type === "armybase");
  assert.ok(f, "an armybase feature");
  assert.equal(f.from, BASE.at + H); assert.equal(f.to, BASE.at + H + BASE.len);
  let last = -1;
  for (const e of lv.script) { assert.ok(e.at >= last, "in order"); last = e.at; }
  const parts = lv.script.filter((e) => e.bid);
  const want = { turret: 2, fueltank: 3, heli: 2, parked: 2, radar: 1, sam: 1, sam2: 1, hangar: 2, jet: 2 };
  for (const [t, n] of Object.entries(want)) assert.equal(parts.filter((e) => e.ground === t).length, n, `${n} ${t}`);
  for (const e of parts) {
    const D = ENEMIES[e.ground];
    assert.ok(D && D.ground, `${e.ground}: a ground enemy`);
    const m = e.at + H + D.r + 6; // where it appears on the map
    assert.ok(m >= f.from && m <= f.to, `${e.ground} at m ${m}: on the base`);
    assert.ok(e.x >= f.x && e.x <= f.x + f.w, `${e.ground} at x ${e.x}: on the base`);
  }
  // Nothing on the base overlaps anything else on it.
  const P = baseLayout(f).parts;
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
    const a = P[i], b = P[j], r = ENEMIES[a.type].r + ENEMIES[b.type].r;
    if (a.type === "fueltank" && b.type === "fueltank") continue; // a bund of tanks stands close on purpose
    assert.ok((a.x - b.x) ** 2 + (a.m - b.m) ** 2 >= (r * 0.9) ** 2, `${a.type} and ${b.type} apart`);
  }
  // A level without a base comes back as it was.
  const plain = level([{ at: 50, wave: "dart", path: "swoopL", n: 3 }]);
  assert.equal(expandBases(plain), plain);
  // What the base lies on goes; roads stay.
  const on = expandBases(level([BASE], { map: { features: [{ type: "mesa", from: 500, to: 2000 }, { type: "road", from: 300, to: 3000, x: 160 }, { type: "canyon", from: 3000, to: 3500, x: 40, w: 200 }] } }));
  assert.deepEqual(on.map.features.map((g) => g.type).sort(), ["armybase", "canyon", "road"]);
  // Widths, lengths and counts stay in their ranges.
  const g = baseFeature({ at: 0, base: "army", x: -50, w: 900, len: 5, sam: 9, heli: -1 }, 1);
  assert.ok(g.w === 340 && g.x === 0 && g.to - g.from === 420 && g.sam === 2 && g.heli === 0 && g.jets === 1);
});

test("every part of a base comes in, and planes and helicopters take off and fly", () => {
  const w = quiet(expandBases(level([BASE])));
  const seen = new Set(), flew = new Set();
  run(w, 40, idle(), (w) => { for (const e of alive(w)) { seen.add(e.type); if (e.def.takeoff && !e.ground) flew.add(e.type); } });
  for (const t of ["turret", "fueltank", "heli", "parked", "radar", "sam", "sam2", "hangar", "jet"]) assert.ok(seen.has(t), `${t} came in`);
  assert.ok(flew.has("jet") && flew.has("heli"), "a plane and a helicopter took off");
  assert.equal(w.secretTotal, 4, "two hangars and two parked planes");
});

test("fuel tanks set each other off, and their blast hurts what stands next to them", () => {
  const ev = (x, at, type = "fueltank") => ({ at, ground: type, x, bid: 1 });
  const w = quiet(level([ev(150, 0), ev(172, 0), ev(161, 22), ev(200, 0, "turret"), ev(320, 0, "turret")]));
  run(w, 3);
  const tanks = alive(w, "fueltank");
  assert.equal(tanks.length, 3);
  const hp = alive(w, "turret").map((e) => e.hp);
  w.damage(tanks[0], 100);
  run(w, 1);
  assert.equal(alive(w, "fueltank").length, 0, "the whole bund went up");
  const t = alive(w, "turret");
  assert.ok(t.length === 1 && t[0].x === 320, "the turret next to the tanks went too; the far one stands");
  assert.ok(t[0].hp === hp[1] || t[0].hp === hp[0], "the far one unhurt");
});

test("while the radar stands, the base's SAM sites fire sooner and their missiles turn faster; not after", () => {
  // A radar and a SAM site on one base, a ship that sits still.
  const w = quiet(level([{ at: 0, ground: "radar", x: 180, bid: 1 }, { at: 0, ground: "sam", x: 60, bid: 1 }]));
  const missiles = [];
  // Eight seconds (the first 2.2 are the fly-in): the site launches at least twice while in front of the ship.
  let guided = 0;
  run(w, 8, idle(), (w) => { for (const e of alive(w, "missile")) if (!missiles.includes(e.id)) { missiles.push(e.id); if (e.guided) guided++; } });
  const radar = alive(w, "radar")[0], site = alive(w, "sam")[0];
  assert.ok(radar && site, "both still stand");
  assert.ok(w.radarOf(1) === radar, "the radar guides base 1");
  // A launch while the radar stands: guided, and the next one comes sooner.
  const lt0 = (() => { const w2 = quiet(level([{ at: 0, ground: "radar", x: 180, bid: 1 }, { at: 0, ground: "sam", x: 60, bid: 1 }])); let lt = null; run(w2, 14, idle(), (w2) => { const s = alive(w2, "sam")[0]; if (s && s.fired === 0) lt = s.lt; }); return lt; })();
  const lt1 = (() => { const w2 = quiet(level([{ at: 0, ground: "sam", x: 60, bid: 1 }])); let lt = null; run(w2, 14, idle(), (w2) => { const s = alive(w2, "sam")[0]; if (s && s.fired === 0) lt = s.lt; }); return lt; })();
  assert.ok(lt0 && lt1 && Math.abs(lt0 / lt1 - CONFIG.base.radarEvery) < 0.01, `sooner with the radar: ${lt0} against ${lt1}`);
  assert.ok(lt0 > ENEMIES.sam.launcher.warn, "the warning still fits before every launch");
  // Shoot the radar: missiles launched after that aren't guided.
  w.damage(radar, 1e4);
  assert.equal(w.radarOf(1), null);
  for (const e of alive(w, "missile")) e.alive = false;
  let after = null;
  run(w, 4, idle(), (w) => { const m = alive(w, "missile")[0]; if (m && after === null) after = m.guided; });
  assert.equal(after, false, "unguided after the radar is gone");
  assert.ok(missiles.length >= 2 && guided === missiles.length, `guided missiles while the radar stood: ${guided} of ${missiles.length}`);
  // Guided missiles turn faster: one step of turning against a ship at a right angle.
  const w3 = quiet(level([]));
  const turn = (g) => { const m = w3.launch(180, 100, 0); m.guided = g; w3.ship.x = 180; w3.ship.y = 400; const a0 = Math.atan2(m.vy, m.vx); w3.moveMissile(m, 1 / 60); m.alive = false; return Math.atan2(m.vy, m.vx) - a0; };
  assert.ok(Math.abs(turn(true) / turn(false) - CONFIG.base.radarTurn) < 0.01, "turns radarTurn × faster");
});

test("hangars and parked planes are secrets: counted when found, never for the stars", () => {
  const w = quiet(level([{ at: 0, ground: "hangar", x: 100, bid: 1 }, { at: 0, ground: "parked", x: 220, bid: 1, ang: Math.PI }, { at: 0, ground: "turret", x: 300 }]));
  run(w, 3);
  assert.equal(w.secretTotal, 2);
  assert.equal(w.spawned, 1, "only the turret counts for the stars");
  for (const e of alive(w)) if (e.def.secret) w.damage(e, 1e4);
  assert.equal(w.secretsFound, 2);
  assert.equal(w.kills, 0);
  assert.ok(w.decals.some((d) => d.kind === "hangar") && w.decals.some((d) => d.kind === "parked"), "they leave wrecks");
});

test("generated levels get army bases from their block's threat; The Furnace has one", () => {
  const blk = BLOCK["army-base"], heavy = BLOCK["army-base-heavy"];
  assert.ok(blk && heavy && blk.min < heavy.min);
  let bases = 0, heavies = 0;
  for (const r of L.ORDER.filter((id) => L.REGIONS[id].ready)) {
    for (let n = L.firstGen(r); n < L.firstGen(r) + 40; n++) {
      const lv = L.getLevel(L.idAt(r, n));
      for (const f of lv.map.features.filter((g) => g.type === "armybase")) {
        bases++;
        assert.ok(lv.threat >= blk.min, `${lv.id}: a base from threat ${blk.min}`);
        if (f.sam === 2) { heavies++; assert.ok(lv.threat >= heavy.min, `${lv.id}: a heavy base from threat ${heavy.min}`); }
        assert.ok(f.to <= lv.length, `${lv.id}: the base inside the level`);
        assert.ok(lv.script.some((e) => e.bid === f.bid && e.ground === "radar"), `${lv.id}: its parts`);
      }
    }
  }
  assert.ok(bases > 10 && heavies > 0, `bases in generated levels: ${bases} (${heavies} heavy)`);
  const F = L.LEVELS.furnace;
  assert.equal(F.map.features.filter((g) => g.type === "armybase").length, 1);
  assert.ok(F.map.features.some((g) => g.type === "canyon"), "the canyon before it stays");
});

// The base's ground with the Blender art (render/regions/armybase.js): decoration placed from the layout.
test("a base's decoration fits on every shape of base: off the runway, the roads and everything on it", async () => {
  const { basePlan, STAMPS, CLEAR } = await import("../../games/ironwing/src/render/regions/armybase.js");
  const { GROUND_ART } = await import("../../games/ironwing/src/render/sprites.js");
  const have = new Set(GROUND_ART.map((f) => f.replace(/\.\w+$/, "")));
  const FREE = new Set(["hescoH", "hescoV", "berm", "gatehouse", "tower"]); // the wall and what's built into it
  for (const w of [200, 260, 300, 340]) for (const len of [420, 520, 640]) for (const seed of [1, 2, 7, 8]) for (const n of [0, 1, 2]) {
    const f = baseFeature({ at: 0, base: "army", x: (W - w) / 2, w, len, sam: n, heli: n, jets: n, seed }, 1);
    const lay = baseLayout(f), P = basePlan(f), tag = `w${w} len${len} seed${seed} n${n}`;
    assert.deepEqual(basePlan({ ...f }), P, `${tag}: the same every time`);
    const names = P.stamps.map((s) => s.name);
    for (const s of P.stamps) {
      assert.ok(have.has(s.name) && STAMPS[s.name], `${tag}: ${s.name} has a picture`);
      assert.ok(s.x >= f.x && s.x <= f.x + f.w && s.m >= f.from && s.m <= f.to, `${tag}: ${s.name} on the base`);
      if (FREE.has(s.name)) continue;
      const S = STAMPS[s.name], r = [s.x - S[4] / 2, s.m - S[5] / 2, s.x + S[4] / 2, s.m + S[5] / 2];
      const R = lay.runway;
      assert.ok(r[2] <= R.x0 || r[0] >= R.x1 || r[3] <= R.m0 - 20 || r[1] >= R.m1 + 20, `${tag}: ${s.name} off the runway`);
      for (const q of P.roads) assert.ok(r[2] <= q[0] || r[0] >= q[2] || r[3] <= q[1] || r[1] >= q[3], `${tag}: ${s.name} off the road`);
      for (const p of lay.parts) {
        const dx = Math.max(r[0] - p.x, 0, p.x - r[2]), dm = Math.max(r[1] - p.m, 0, p.m - r[3]);
        assert.ok(Math.hypot(dx, dm) >= (CLEAR[p.type] || 16), `${tag}: ${s.name} clear of the ${p.type}`);
      }
    }
    // The tanks stand inside their earth wall; the wall leaves the gate open.
    const berm = P.stamps.find((s) => s.name === "berm");
    for (const p of lay.parts.filter((p) => p.type === "fueltank")) assert.ok(Math.abs(p.x - berm.x) < 20 && Math.abs(p.m - berm.m) < 20, `${tag}: tank in its wall`);
    for (const s of P.stamps.filter((s) => s.name === "hescoH" && s.m < f.from + 10)) assert.ok(Math.abs(s.x - lay.gate) >= 18 + 6, `${tag}: the gate is open`);
    // Every base has life on it, also the smallest.
    for (const want of ["gatehouse", "ctower", "barracks", "truck", "tent", "tower"]) assert.ok(names.includes(want), `${tag}: has a ${want}`);
  }
});
