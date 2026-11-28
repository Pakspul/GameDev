// Scrap Circuit's rules (games/scrap-circuit/src), checked in Node: every track is a sound closed loop with
// a racing line inside the road; the car model gives the same result for the same input; a full-lock
// "thumb" can drive every track (the two-zone controls); computer cars finish every track and a race of
// four always ends; weapons hit what they should; the garage's sums keep money right; the season's offers,
// pay-outs and ranking behave; and a whole season can be won without ever running out of money.
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, DT } from "../../games/scrap-circuit/src/config.js";
import { TRACK_DEFS, TRACK_IDS, track } from "../../games/scrap-circuit/src/tracks/index.js";
import { Car, specOf } from "../../games/scrap-circuit/src/sim/car.js";
import { wall } from "../../games/scrap-circuit/src/sim/collide.js";
import { Race, IDLE } from "../../games/scrap-circuit/src/sim/race.js";
import { driver } from "../../games/scrap-circuit/src/sim/ai.js";
import * as G from "../../games/scrap-circuit/src/season/garage.js";
import * as S from "../../games/scrap-circuit/src/season/season.js";
import { RIVALS, CHAMPION, PLAYER_ID } from "../../games/scrap-circuit/src/season/rivals.js";
import { rng, wrapAngle } from "../../games/scrap-circuit/src/rng.js";

const STYLES = ["clean", "bully", "sneaky", "grudge"];
function fourCars(cls = "tincan", armed = true) {
  return [0, 1, 2, 3].map((k) => ({
    id: "c" + k, name: "c" + k, cls, up: {}, hp: 1,
    stock: armed ? { ammo: 80, mines: 3, oil: 1, turbo: 2 } : {},
    ai: { skill: [0.5, 0.7, 0.85, 1][k], style: armed ? STYLES[k] : "clean" },
  }));
}
function runRace(r) { while (!r.over) { r.step(); r.events.length = 0; } return r; }

// ---- Tracks ----------------------------------------------------------------------------------------------------
test("every track is a closed loop with room in every bend, no overlap, and a racing line on the road", () => {
  assert.equal(new Set(TRACK_IDS).size, TRACK_DEFS.length, "unique ids");
  assert.ok(TRACK_DEFS.length >= 6, "six tracks or more");
  for (const d of TRACK_DEFS) {
    const t = track(d.id);
    assert.ok(t.length > 600 && t.length < 1200, `${d.id}: ${t.length.toFixed(0)} m a lap`);
    assert.ok(Math.hypot(t.X[0] - t.X[t.n - 1], t.Y[0] - t.Y[t.n - 1]) < t.step * 1.5, `${d.id} closes`);
    assert.ok(d.laps >= 3 && d.laps <= 5, `${d.id}: ${d.laps} laps`);
    for (let i = 0; i < t.n; i++) {
      // The centre line's bend is wider than half the road (so the road's edges never fold over).
      const inner = 1 / Math.max(1e-6, Math.abs(t.K[i])) - t.W[i];
      assert.ok(inner > 5, `${d.id}: bend at ${i} leaves ${inner.toFixed(1)} m on the inside`);
      assert.ok(Math.abs(t.O[i]) <= t.W[i] - 2.1, `${d.id}: racing line off the road at ${i}`);
      assert.ok(t.V[i] > 8 && Number.isFinite(t.V[i]), `${d.id}: target speed ${t.V[i]} at ${i}`);
    }
    // Parts of the road that are far apart along the lap never come close on the ground.
    for (let i = 0; i < t.n; i += 2) for (let j = i + 2; j < t.n; j += 2) {
      const arc = Math.min(j - i, t.n - (j - i)) * t.step;
      if (arc < (t.W[i] + t.W[j]) * 3 + 25) continue;
      const gap = Math.hypot(t.X[i] - t.X[j], t.Y[i] - t.Y[j]) - t.W[i] - t.W[j];
      assert.ok(gap > 20, `${d.id}: road at ${i} and ${j} only ${gap.toFixed(1)} m apart`);
    }
    for (const p of [...t.grid, ...t.pickups]) {
      const at = t.locate(p.x, p.y);
      assert.ok(Math.abs(at.lat) < at.half - 1, `${d.id}: grid place or pickup off the road`);
    }
  }
});

// ---- The car ---------------------------------------------------------------------------------------------------
test("the car model gives the same result for the same input", () => {
  const tr = track("rustyard");
  const drive = () => {
    const c = new Car({ id: "a", cls: "hornet", up: { engine: 2, tyres: 1 }, hp: 1 }, tr.grid[0]);
    const r = rng(5);
    for (let k = 0; k < 120 * 20; k++) {
      c.step(DT, { steer: Math.sin(k / 90) + (r() - 0.5) * 0.3, throttle: 1, brake: k % 400 < 30 ? 1 : 0, handbrake: k % 700 < 40 });
      wall(c, tr, [], k * DT);
    }
    return [c.x, c.y, c.h, c.vx, c.vy, c.w, c.hp];
  };
  assert.deepEqual(drive(), drive());
});

test("upgrades make a car faster, grippier and tougher; damage slows it down", () => {
  const base = specOf("mule"), up = specOf("mule", { engine: 3, tyres: 3, armour: 3, gun: 3 }, true);
  assert.ok(up.top > base.top && up.accel > base.accel && up.grip > base.grip && up.hp > base.hp && up.gunDamage > base.gunDamage && up.ram > base.ram);
  // Each class as bought is quicker than the one before.
  for (let k = 1; k < CONFIG.carOrder.length; k++) assert.ok(specOf(CONFIG.carOrder[k]).top > specOf(CONFIG.carOrder[k - 1]).top);
  const tr = track("dustdevil");
  const topSpeed = (hp) => {
    const c = new Car({ id: "a", cls: "tincan", hp }, { x: 0, y: 0, heading: 0 });
    for (let k = 0; k < 120 * 12; k++) c.step(DT, { steer: 0, throttle: 1 });
    return c.speed;
  };
  assert.ok(topSpeed(0.1) < topSpeed(1) * 0.85, "a wreck-to-be is slower");
  assert.ok(tr.grip === 0.94);
});

test("steering with a thumb (full lock or nothing, a little late) gets round every track", () => {
  // The two-zone controls give only full left, full right or straight. Full lock turns no faster than
  // the tyres can hold, so a late, all-or-nothing thumb still laps close to a smooth driver.
  for (const d of TRACK_DEFS) {
    const tr = track(d.id);
    const lapTime = (thumb) => {
      const car = new Car({ id: "p", cls: "tincan", hp: 1 }, tr.grid[0]);
      car.surface = tr.grip;
      wall(car, tr, [], 0);
      let dist = car.s > tr.length / 2 ? car.s - tr.length : car.s, prev = car.s, t = 0, lap1 = 0;
      const late = [];
      while (dist < tr.length * 2 && t < 150) {
        const sp = Math.hypot(car.vx, car.vy), j = tr.idx(car.seg + Math.round((7 + sp * 0.42) / tr.step));
        const diff = wrapAngle(Math.atan2(tr.LY[j] - car.y, tr.LX[j] - car.x) - car.h);
        let steer = Math.max(-1, Math.min(1, diff * 2.6));
        if (thumb) { late.push(Math.abs(diff) < 0.06 ? 0 : Math.sign(diff)); steer = late.length > 14 ? late.shift() : 0; }
        car.step(DT, { steer, throttle: 1 });
        wall(car, tr, [], t);
        let ds = car.s - prev; if (ds > tr.length / 2) ds -= tr.length; else if (ds < -tr.length / 2) ds += tr.length;
        dist += ds; prev = car.s; t += DT;
        if (!lap1 && dist >= tr.length) lap1 = t;
      }
      return t - lap1;
    };
    const smooth = lapTime(false), thumb = lapTime(true);
    assert.ok(thumb < smooth * 1.3, `${d.id}: thumb ${thumb.toFixed(1)} s against ${smooth.toFixed(1)} s`);
  }
});

// ---- Races -----------------------------------------------------------------------------------------------------
test("a computer car alone finishes two laps of every track without getting stuck", () => {
  for (const d of TRACK_DEFS) {
    const tr = track(d.id);
    const r = new Race({ track: tr, entrants: [{ id: "a", cls: "tincan", hp: 1, ai: { skill: 0.6, style: "clean" } }], laps: 2, seed: 3 });
    let still = 0;
    while (!r.over) {
      r.step(); r.events.length = 0;
      const c = r.cars[0];
      if (r.state === "race" && Math.hypot(c.vx, c.vy) < 1) still += DT;
    }
    const c = r.cars[0];
    assert.ok(c.finished, `${d.id}: finished`);
    assert.ok(c.finishT < 2 * 50, `${d.id}: two laps in ${c.finishT.toFixed(1)} s`);
    assert.ok(still < 1, `${d.id}: stood still for ${still.toFixed(1)} s`);
  }
});

test("a race of four armed computer cars always ends, on every track, before the time limit", () => {
  let wrecks = 0, races = 0;
  for (const d of TRACK_DEFS) for (const seed of [1, 2]) {
    const r = runRace(new Race({ track: track(d.id), entrants: fourCars(), seed }));
    assert.ok(r.cars.every((c) => c.finished || c.wrecked), `${d.id}/${seed}: everyone finished or was wrecked`);
    assert.ok(r.t < r.laps * CONFIG.race.lapLimit, `${d.id}/${seed}: ended by the rules, not the time limit`);
    assert.deepEqual(r.final.map((x) => x.place), [1, 2, 3, 4]);
    wrecks += r.cars.filter((c) => c.wrecked).length; races++;
  }
  // Combat matters but doesn't wipe the field: about one wreck a race among small cars with full weapons.
  const avg = wrecks / races;
  assert.ok(avg > 0.3 && avg < 2, `${avg.toFixed(2)} wrecks a race`);
});

test("same seed, same race", () => {
  const a = runRace(new Race({ track: track("foundry"), entrants: fourCars(), seed: 9 })).final;
  const b = runRace(new Race({ track: track("foundry"), entrants: fourCars(), seed: 9 })).final;
  assert.deepEqual(a, b);
});

test("you finishing ends the race; the others are placed by how far they got", () => {
  const ents = fourCars("tincan", false);
  ents[3] = { ...ents[3], id: PLAYER_ID, player: true, cls: "viper", up: { engine: 3, tyres: 3 } };
  const r = new Race({ track: track("rustyard"), entrants: ents, seed: 4 });
  r.autopilot = true;
  runRace(r);
  const me = r.final.find((x) => x.player);
  assert.ok(me.finished && me.place === 1, "the fast car won");
  assert.equal(r.final.filter((x) => x.finished).length, 1, "only you crossed the line");
  for (let k = 1; k < 4; k++) assert.ok(r.cars.find((c) => c.id === r.final[k].id).dist >= r.cars.find((c) => c.id === r.final[Math.min(3, k + 1)].id).dist);
});

test("a wrecked player can skip: the rest is raced at once, and there's no prize", () => {
  const save = { cash: 0, car: G.newCar("tincan"), season: S.newSeason(), stats: { races: 0, wins: 0, wrecks: 0 } };
  const offer = S.offers(save.season)[0];
  const r = new Race({ track: track(offer.track), entrants: S.entrants(save, offer, "You"), laps: offer.laps, seed: offer.seed, tier: offer.tier });
  for (let k = 0; k < 120 * 6; k++) r.step(IDLE);
  r.player.hurt(9999, "penny", r.t);
  r.runOut();
  assert.ok(r.over);
  const sum = S.finishDay(save, offer, r.final);
  assert.equal(sum.prize, 0);
  assert.equal(sum.points, 0);
  assert.equal(sum.place, 4);
});

test("dropping out parks your car: no explosion, no prize, no points, no damage", () => {
  const save = { cash: 0, car: G.newCar("tincan"), season: S.newSeason(), stats: { races: 0, wins: 0, wrecks: 0 } };
  const offer = S.offers(save.season)[1];
  const r = new Race({ track: track(offer.track), entrants: S.entrants(save, offer, "You"), laps: offer.laps, seed: offer.seed, tier: offer.tier });
  for (let k = 0; k < 120 * 5; k++) { r.step(IDLE); r.events.length = 0; }
  const hp = r.player.hp;
  r.retire();
  r.step(IDLE);
  assert.ok(!r.events.some((e) => e.type === "wreck" || e.type === "boom"), "no explosion");
  r.runOut();
  const me = r.final.find((x) => x.player);
  assert.ok(me.retired && me.place === 4);
  assert.equal(r.player.hp, hp, "the car isn't hurt by stopping");
  const sum = S.finishDay(save, offer, r.final);
  assert.equal(sum.prize + sum.points, 0);
});

// ---- Weapons ---------------------------------------------------------------------------------------------------
function duel() {
  const tr = track("dustdevil");
  const r = new Race({ track: tr, entrants: [
    { id: "a", cls: "tincan", hp: 1, stock: { ammo: 50, mines: 2, oil: 1, turbo: 1 }, ai: { skill: 1, style: "clean" } },
    { id: "b", cls: "tincan", hp: 1, ai: { skill: 1, style: "clean" } },
  ], seed: 1 });
  r.state = "race";
  return r;
}
test("the gun hits the car in front, never the one that fired", () => {
  const r = duel(), [a, b] = r.cars, tr = r.track;
  const p = tr.at(40), q = tr.at(52);
  Object.assign(a, { x: p.x, y: p.y, h: Math.atan2(q.y - p.y, q.x - p.x) });
  Object.assign(b, { x: q.x, y: q.y, h: a.h });
  const before = b.hp, ammo = a.stock.ammo;
  for (let k = 0; k < 60; k++) { r.arms.fire(a, r.events); r.arms.step(DT, r.cars, r.events, k * DT); }
  assert.ok(b.hp < before, "b was hit");
  assert.equal(a.hp, a.hpMax, "a never hit itself");
  assert.ok(a.stock.ammo < ammo, "rounds were used");
  assert.ok(r.events.some((e) => e.type === "hit" && e.car === "b" && e.by === "a"));
});
test("a mine arms, blows up under the next car, and the one who dropped it gets the credit", () => {
  const r = duel(), [a, b] = r.cars;
  Object.assign(a, { x: 0, y: 0, h: 0 });
  r.arms.drop(a, "mines", r.events);
  assert.equal(r.arms.mines.length, 1);
  const m = r.arms.mines[0];
  Object.assign(b, { x: m.x + 0.5, y: m.y, h: 0 });
  r.arms.step(CONFIG.mine.arm / 2, r.cars, r.events, 0);
  assert.equal(r.arms.mines.length, 1, "not armed yet");
  r.arms.step(CONFIG.mine.arm, r.cars, r.events, 1);
  assert.equal(r.arms.mines.length, 0, "it went off");
  assert.ok(b.hp < b.hpMax && b.lastHitBy === "a");
});
test("oil takes the grip away and spins a car", () => {
  const r = duel(), [a, b] = r.cars;
  Object.assign(a, { x: 0, y: 0, h: 0 });
  r.arms.drop(a, "oil", r.events);
  const o = r.arms.oils[0];
  Object.assign(b, { x: o.x, y: o.y, h: 0, vx: 20, vy: 0 });
  r.arms.step(0.5, r.cars, r.events, 1);
  assert.ok(b.oilT > 0);
  const h0 = b.h;
  for (let k = 0; k < 40; k++) b.step(DT, { steer: 0, throttle: 1 });
  assert.ok(Math.abs(b.h - h0) > 0.3, "it spun");
});

// ---- The garage ------------------------------------------------------------------------------------------------
test("the garage's sums: never below zero, every price paid exactly, trade-ins give back what they say", () => {
  const r = rng(77);
  const save = { cash: 5000, car: G.newCar() };
  for (let k = 0; k < 3000; k++) {
    const before = save.cash, what = r.int(8);
    let res;
    if (what === 0) res = G.buyUpgrade(save, r.pick(G.UPGRADES));
    else if (what === 1) res = G.buyStock(save, r.pick(G.STOCK));
    else if (what === 2) res = G.buyRam(save);
    else if (what === 3) { const cls = r.pick(CONFIG.carOrder), value = G.carValue(save.car); res = G.buyCar(save, cls); if (res.ok) assert.equal(before - save.cash, CONFIG.cars[cls].price - value); }
    else if (what === 4) { save.car.hp = Math.max(0.05, save.car.hp - r() * 0.6); res = { ok: false }; }
    else if (what === 5) res = G.repair(save);
    else if (what === 6) { const could = G.canPatch(save.car); assert.equal(G.patch(save), could); if (could) assert.equal(save.car.hp, CONFIG.freeRepair); res = { ok: false }; }
    else { save.cash += r.int(3000); continue; }
    assert.ok(save.cash >= 0, "never below zero");
    if (res.ok) assert.equal(before - save.cash, res.cost, "paid exactly the price");
    else if (what < 3 || what === 5) assert.equal(save.cash, before, "a refused buy costs nothing");
    for (const kind of G.STOCK) assert.ok(save.car.stock[kind] <= CONFIG.cars[save.car.cls][kind], "never more than the car carries");
    for (const u of G.UPGRADES) assert.ok(save.car.up[u] <= CONFIG.upgrades.max);
  }
});
test("a car is never stuck: free patch-up below half, and free ammo for every race", () => {
  const save = { cash: 0, car: G.newCar("mule") };
  save.car.hp = 0.1;
  assert.equal(G.repair(save).ok, false);
  assert.ok(G.patch(save));
  assert.equal(save.car.hp, CONFIG.freeRepair);
  assert.equal(G.patch(save), false, "only below half");
  save.car.stock.ammo = 0;
  assert.equal(G.raceStock(save.car).ammo, CONFIG.race.freeAmmo);
  // A broken save comes back as a sound starter car.
  assert.deepEqual(G.cleanCar({ cls: "spaceship" }), G.newCar());
  assert.equal(G.cleanCar({ cls: "viper", up: { engine: 9 }, hp: 7 }).up.engine, CONFIG.upgrades.max);
});

// ---- The season ------------------------------------------------------------------------------------------------
test("three races a day: easy, medium and hard, each with rivals from its band, the same on every reload", () => {
  const season = S.newSeason();
  const a = S.offers(season), b = S.offers({ ...S.newSeason(), offers: null });
  assert.deepEqual(a, b);
  assert.deepEqual(a.map((o) => o.tier), ["easy", "medium", "hard"]);
  assert.equal(new Set(a.map((o) => o.track)).size, 3, "three different tracks");
  const ranked = S.standings(season).filter((s) => !s.player).map((s) => s.id);
  const band = { hard: ranked.slice(0, 5), medium: ranked.slice(5, 10), easy: ranked.slice(10) };
  for (const o of a) {
    assert.equal(o.rivals.length, 3);
    for (const id of o.rivals) assert.ok(band[o.tier].includes(id), `${id} in the ${o.tier} band`);
  }
  assert.equal(S.rankOf(season), RIVALS.length + 1, "you start last");
});
test("at number one the champion challenges you instead of the hard race, and beating them wins the season", () => {
  const save = { cash: 0, car: G.newCar("viper"), season: S.newSeason(), stats: { races: 0, wins: 0, wrecks: 0 } };
  save.season.points[PLAYER_ID] = 999;
  const list = S.offers(save.season);
  assert.equal(list[2].tier, "champion");
  assert.ok(list[2].rivals.includes(CHAMPION.id));
  const res = list[2].rivals.map((id, k) => ({ id, player: false, place: k + 2, wrecked: false, wrecks: [], cash: 0, hp: 1, stock: {} }));
  res.unshift({ id: PLAYER_ID, player: true, place: 1, wrecked: false, wrecks: [CHAMPION.id], cash: 2, hp: 0.6, stock: { ammo: 10, mines: 0, oil: 0, turbo: 0 } });
  const sum = S.finishDay(save, list[2], res);
  const P = S.prizeOf("champion", 1);
  assert.ok(sum.champWon && save.season.won);
  assert.equal(sum.total, P.prize[0] + P.wreck + 2 * P.cash);
  assert.equal(save.cash, sum.total);
  assert.equal(save.season.grudges[CHAMPION.id], PLAYER_ID, "the champion remembers");
  assert.equal(save.car.hp, 0.6, "the car comes back as it finished");
  S.nextSeason(save);
  assert.equal(save.season.n, 2);
  assert.equal(S.rankOf(save.season), RIVALS.length + 1);
  assert.ok(S.prizeOf("easy", 2).prize[0] > S.prizeOf("easy", 1).prize[0], "the next season pays more");
  assert.ok(S.rivalNow("penny", 2).skill > S.rivalNow("penny", 1).skill, "and the rivals drive better");
});

test("a season played by a good driver is won, and money never runs out", () => {
  // The autopilot drives your car; between races it repairs, upgrades and buys the next car when it can,
  // and moves up a tier after two top-two places (down after two fourth places).
  const save = { cash: CONFIG.startCash, car: G.newCar(), season: S.newSeason(), stats: { races: 0, wins: 0, wrecks: 0 } };
  let tier = 0, good = 0, bad = 0, won = 0;
  for (let day = 1; day <= 70 && !won; day++) {
    const off = S.offers(save.season);
    if (good >= 2 && tier < 2) { tier++; good = bad = 0; }
    if (bad >= 2 && tier > 0) { tier--; good = bad = 0; }
    const pick = off[off[2].tier === "champion" ? 2 : tier];
    const ent = S.entrants(save, pick, "You");
    ent.find((e) => e.player).ai = { skill: 0.95, style: "clean" };
    const r = new Race({ track: track(pick.track), entrants: ent, laps: pick.laps, seed: pick.seed, tier: pick.tier });
    r.autopilot = true;
    runRace(r);
    const res = S.finishDay(save, pick, r.final);
    if (res.place <= 2 && !res.wrecked) { good++; bad = 0; } else if (res.place === 4 || res.wrecked) { bad++; good = 0; }
    assert.ok(save.cash >= 0);
    if (G.canPatch(save.car)) G.patch(save);
    G.repair(save);
    const order = CONFIG.carOrder, next = order[order.indexOf(save.car.cls) + 1];
    if (next && save.car.up.engine + save.car.up.tyres >= 4 && CONFIG.cars[next].price - G.carValue(save.car) + 600 < save.cash) G.buyCar(save, next);
    for (const k of ["engine", "tyres", "engine", "tyres", "armour"]) { const c = G.upgradeCost(save.car, k); if (c != null && c + 400 < save.cash) G.buyUpgrade(save, k); }
    if (res.champWon) won = day;
  }
  assert.ok(won, "the champion was beaten within 70 race days");
  assert.ok(won > 15, `not too easy: won on day ${won}`);
});
