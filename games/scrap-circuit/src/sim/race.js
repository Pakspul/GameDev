// One race: four cars on a track, the countdown, laps and places, pickups, weapons and wrecks. Runs
// without the DOM, in fixed steps of DT, so Node tests can drive whole races. Same seed and inputs,
// same race.
//
// It ends when you finish (the others are placed by how far they got), when every car has finished or
// is wrecked, or (a safety net) when it runs far too long. If you are wrecked you can watch the rest, or
// runOut() races it to the end at once.
import { CONFIG, DT } from "../config.js";
import { Car } from "./car.js";
import { wall, pair } from "./collide.js";
import { Arms } from "./weapons.js";
import { aiInput, driver } from "./ai.js";
import { rng } from "../rng.js";

export const IDLE = { steer: 0, throttle: 0, brake: 0, handbrake: false, fire: false, mine: false, oil: false, turbo: false };

export class Race {
  /** { track (built), entrants: [{ id, name, color, cls, up, ram, hp, stock, player?, ai? }] in grid order, laps?, seed?, gentle?, tier? } */
  constructor({ track, entrants, laps, seed = 1, gentle = false, tier = "easy" }) {
    this.track = track; this.laps = laps || track.laps; this.tier = tier; this.gentle = gentle;
    this.rand = rng(seed);
    this.cars = entrants.map((e, k) => {
      const c = new Car(e, track.grid[k % track.grid.length]);
      // A driver from { skill, style, grudge }; the player's car gets one too (autopilot, and after the flag).
      const a = e.ai || { skill: 0.95, style: "clean" };
      c.ai = "pace" in a ? a : driver(a.skill, a.style, { grudge: a.grudge || null });
      c.surface = track.grip;
      return c;
    });
    this.player = this.cars.find((c) => c.player) || null;
    this.arms = new Arms(track, this.rand);
    this.pickups = track.pickups.map((p) => ({ ...p, t: 0 }));
    this.state = "countdown";
    this.clock = CONFIG.race.countdown;
    this.t = 0; this.steps = 0;
    this.events = [];
    this.finishers = 0;
    this.over = false;
    this.autopilot = false;
    for (const c of this.cars) {
      wall(c, track, [], 0);
      c.dist = c.s > track.length / 2 ? c.s - track.length : c.s;
      c.prevS = c.s;
    }
    this.order = this.standings();
  }

  /** One step of DT. input: the player's controls (ignored on autopilot). */
  step(input = IDLE) {
    if (this.over) return this.coast();
    const ev = this.events, tr = this.track;
    this.steps++;
    if (this.state === "countdown") {
      const before = Math.ceil(this.clock);
      this.clock -= DT;
      const after = Math.ceil(this.clock);
      if (after !== before && after > 0) ev.push({ type: "count", n: after });
      if (this.clock <= 0) { this.state = "race"; ev.push({ type: "go" }); }
      return;
    }
    this.t += DT;
    const t = this.t;
    for (const c of this.cars) {
      c.firing = false;
      const own = c.player && !this.autopilot && !c.finished;
      const inp = own ? input : aiInput(this, c, DT);
      c.step(DT, inp);
      if (c.wrecked) continue;
      if (inp.fire) this.arms.fire(c, ev);
      if (inp.mine) this.arms.drop(c, "mines", ev);
      if (inp.oil) this.arms.drop(c, "oil", ev);
      if (inp.turbo) this.arms.turbo(c, ev);
    }
    for (const c of this.cars) wall(c, tr, ev, t);
    const n = this.cars.length;
    for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) pair(this.cars[a], this.cars[b], ev, t);
    this.arms.step(DT, this.cars, ev, t);
    this.stepPickups(ev);

    // Distance, laps, the flag.
    const L = tr.length;
    for (const c of this.cars) {
      let ds = c.s - c.prevS;
      if (ds > L / 2) ds -= L; else if (ds < -L / 2) ds += L;
      c.dist += ds; c.prevS = c.s;
      const lap = Math.max(1, Math.floor(c.dist / L) + 1);
      if (lap > c.lap) {
        if (c.lap >= 1 && !c.finished) {
          const time = t - c.lapStart;
          if (!c.bestLap || time < c.bestLap) c.bestLap = time;
          c.lapStart = t;
          if (lap <= this.laps) ev.push({ type: "lap", car: c.id, lap, time });   // (crossing the line the last time is the flag)
        }
        c.lap = lap;
      }
      if (!c.finished && !c.wrecked && c.dist >= this.laps * L) {
        c.finished = true; c.finishT = t; c.place = ++this.finishers;
        ev.push({ type: "finish", car: c.id, place: c.place });
      }
      if (c.wrecked && !c.wreckNoted) {
        c.wreckNoted = true;
        const by = c.lastHitBy && t - c.lastHitT < 5 ? c.lastHitBy : null;
        const killer = by && this.cars.find((o) => o.id === by);
        if (killer) killer.wrecks.push(c.id);
        if (c.retired) continue;     // dropped out: parked, no explosion
        ev.push({ type: "wreck", car: c.id, by, x: c.x, y: c.y });
        this.arms.blast(c.x, c.y, 4, 6, 5, by, this.cars.filter((o) => o !== c), t);
      }
    }
    this.order = this.standings();

    const live = this.cars.filter((c) => !c.wrecked && !c.finished);
    const p = this.player;
    if ((p && p.finished) || !live.length || t > this.laps * CONFIG.race.lapLimit) this.end();
  }

  /** After the flag: everyone (you too) drives on by themselves for the view, and nothing counts any more. */
  coast() {
    this.t += DT;
    const ev = [];
    for (const c of this.cars) {
      const was = c.finished;
      c.finished = true;            // so the drivers ease off
      c.step(DT, aiInput(this, c, DT));
      c.finished = was;
    }
    for (const c of this.cars) wall(c, this.track, ev, this.t);
    const n = this.cars.length;
    for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) pair(this.cars[a], this.cars[b], ev, this.t);
  }

  stepPickups(ev) {
    const P = CONFIG.pickups;
    for (const p of this.pickups) {
      if (p.t > 0) { p.t -= DT; continue; }
      for (const c of this.cars) {
        if (c.wrecked || Math.hypot(c.x - p.x, c.y - p.y) > P.radius + c.r) continue;
        const cap = c.spec.cap;
        if (p.kind === "cash") c.cashPicks++;
        else if (p.kind === "repair") c.hp = Math.min(c.hpMax, c.hp + c.hpMax * P.repair);
        else if (p.kind === "ammo") c.stock.ammo = Math.min(cap.ammo, c.stock.ammo + P.ammo);
        else if (p.kind === "turbo") c.stock.turbo = Math.min(cap.turbo, c.stock.turbo + 1);
        p.t = P.respawn;
        ev.push({ type: "pick", kind: p.kind, car: c.id, x: p.x, y: p.y });
        break;
      }
    }
  }

  /** Places: finished cars by time, then cars still going by distance, then wrecks by how far they got. */
  standings() {
    return this.cars.slice().sort((a, b) => {
      if (a.finished !== b.finished) return a.finished ? -1 : 1;
      if (a.finished) return a.finishT - b.finishT;
      if (a.wrecked !== b.wrecked) return a.wrecked ? 1 : -1;
      return b.dist - a.dist;
    });
  }

  end() {
    if (this.over) return;
    this.over = true;
    this.state = "done";
    this.order = this.standings();
    this.order.forEach((c, k) => { c.place = k + 1; });
    this.final = this.results();      // as it stood at the flag (the cars roll on after it)
    this.events.push({ type: "over" });
  }

  /** You drop out: your car parks where it is and counts as out of the race (no prize, no points). */
  retire() {
    const p = this.player;
    if (!p || p.wrecked || p.finished) return;
    p.lastHitBy = null; p.retired = true; p.wrecked = true; p.wreckT = this.t;
  }

  /** Race the rest at once (you were wrecked and don't want to watch). */
  runOut() {
    let guard = 0;
    while (!this.over && guard++ < 120 * 60 * 15) {
      this.step(IDLE);
      this.events.length = 0;
      // Once you're wrecked only the others matter: stop when they're all done.
      if (this.player && this.player.wrecked && this.cars.every((c) => c.wrecked || c.finished)) this.end();
    }
    this.end();
  }

  /** What each car did, in finishing order. */
  results() {
    return this.order.map((c) => ({
      id: c.id, name: c.name, color: c.color, player: c.player, place: c.place,
      finished: c.finished, wrecked: c.wrecked, retired: !!c.retired, wrecks: c.wrecks.slice(), cash: c.cashPicks,
      time: c.finished ? c.finishT : 0, bestLap: c.bestLap, hp: c.hp / c.hpMax, stock: { ...c.stock },
    }));
  }
}
