// The world of one level, stepped at a fixed 60 Hz: the ship and its energy, shield and guns, the scrolling
// map's wave script, enemies in the air and on the ground, enemy bullets, pickups, the boss, and the sparks
// the renderer draws. No DOM and no clock: the shell (game.js) calls step() and reads the pools; the tests
// and the autopilot (bot.js) run it in Node.
//
// Every moving thing lives in a fixed-size pool (no new objects per frame). Hits are circles against circles;
// the ship's shots look up enemies in a uniform grid, the enemy bullets only check the ship's hit dot.
import { CONFIG, W, H, ENEMIES, BOSSES, PARTS, TRAIN, BOATS } from "./config.js";
import { railAt, railX, coastAt, shoreX, seaWidth } from "./track.js";
import { compile, at } from "./paths.js";
import { newGun, tickGun } from "./patterns.js";
import { fireGun, fireSpecial, volleyEnergy } from "./weapons.js";
import { shipStats } from "./shop.js";
import { rng } from "./rng.js";
import { leadAt, leadX } from "./levels/ice.js";

export const DT = 1 / CONFIG.hz;
const NOEV = {}; // a spawn with no level event (a launched missile)
const C = CONFIG;

/** The squared distance from (x, y) to what can be hit of `e`: its middle, or for a long one (the zeppelin, `long`)
 *  the line along its length, `long` units either side of its middle (it always faces down the screen). */
export function dist2(e, x, y) {
  const L = e.long || 0, dy = L ? Math.max(0, Math.abs(y - e.y) - L) : y - e.y;
  return (x - e.x) ** 2 + dy * dy;
}

/** A dense pool: items[0..n) are alive. kill(i) swaps the last one in, so loop backwards when killing. */
class Pool {
  constructor(cap, make) { this.items = Array.from({ length: cap }, make); this.n = 0; }
  add() { return this.n < this.items.length ? this.items[this.n++] : null; }
  kill(i) { const it = this.items, t = it[i]; it[i] = it[this.n - 1]; it[this.n - 1] = t; this.n--; }
  clear() { this.n = 0; }
}

export class World {
  /** level: a level file's data; ship: { front: {id, lv}, ... } (config.js START_SHIP).
   *  god: nothing hurts the ship (test flights from the level selector). */
  constructor({ level, ship, difficulty = "normal", assist = false, seed = 1, god = false }) {
    this.level = level;
    this.god = !!god;
    this.stats = shipStats(ship);
    this.diff = C.difficulty[difficulty] || C.difficulty.normal;
    this.assist = !!assist;
    this.bspeed = this.diff.speed * (assist ? C.assist.speed : 1);
    this.fireRate = level.fire || 1;
    this.hitDmg = level.dmg || 1; // past the bullet cap, deep levels make every hit hurt more (config.js THREAT)
    this.rand = rng(seed);
    const S = this.stats;
    this.ship = {
      x: W / 2, y: H + 40, px: W / 2, vx: 0, bank: 0, alive: true,
      hull: S.hull, hullMax: S.hull, shield: S.shieldCap, shieldMax: S.shieldCap,
      energy: S.genCap, energyMax: S.genCap, wait: 0, invuln: 0, hurtT: 0,
      hit: assist ? C.ship.assistHit : C.ship.hit, charge: C.specialStart,
      podL: { x: W / 2 - 22, y: H + 44, cool: 0 }, podR: { x: W / 2 + 22, y: H + 44, cool: 0 },
    };
    // The guns, in the order they get energy: front first, then the secondary, then the pods.
    this.mounts = [];
    for (const slot of ["front", "second", "podL", "podR"]) {
      const p = S[slot];
      if (p && PARTS[p.id].rate) this.mounts.push({ slot, id: p.id, base: p.lv, cd: 0.2 + this.mounts.length * 0.05 });
    }
    this.guard = { L: S.podL && S.podL.id === "guard" ? S.podL.lv : 0, R: S.podR && S.podR.id === "guard" ? S.podR.lv : 0 };

    const P = C.pools;
    this.shots = new Pool(P.shots, () => ({ kind: "", x: 0, y: 0, vx: 0, vy: 0, dmg: 0, r: 0, pierce: false, hits: new Int32Array(8), hn: 0, home: 0, accel: 0, vmax: 0, tid: 0, tref: null, fuse: 0, blast: 0 }));
    this.bullets = new Pool(P.bullets, () => ({ x: 0, y: 0, vx: 0, vy: 0, r: 0, dmg: 0, kind: "", look: "", t: 0 }));
    this.enemies = new Pool(P.enemies, () => ({ id: 0, type: "", def: null, x: 0, y: 0, hp: 0, max: 0, r: 0, ground: false, path: null, pt: 0, vx: 0, ang: 0, guns: [], form: null, credit: 0, drop: null, flash: 0, alive: false, behind: false, t: 0, gun: 0, vy: 0, fuel: 0, puff: 0, lt: 0, warn: false, fired: 9, bid: 0, ph: 0, lift: 0, guided: false, hy: 0, lead: null, lm: 0, long: 0 }));
    this.pickups = new Pool(P.pickups, () => ({ x: 0, y: 0, vx: 0, vy: 0, kind: "", value: 0, mag: false, t: 0 }));
    this.fx = new Pool(P.fx, () => ({ x: 0, y: 0, vx: 0, vy: 0, life: 0, max: 0, size: 0, c: 0, kind: 0 }));
    this.arcs = new Pool(P.arcs, () => ({ pts: new Float32Array(16), n: 0, life: 0 }));
    // Missile smoke and launch dust (dust: true), drawn between the ground and the air. Their own pool, so a
    // smoky sky never takes sparks from explosions.
    this.smoke = new Pool(P.smoke, () => ({ x: 0, y: 0, vx: 0, vy: 0, life: 0, max: 0, size: 0, grow: 0, dust: false }));
    // What destroyed ground enemies leave behind, for the rest of the level: { x, m (map position), r, kind,
    // ang, seed }. Only ever grows (a few dozen per level); the renderer paints them into the ground.
    this.decals = [];
    // Army bases (levels/bases.js): fuel-tank blasts waiting to go off ({ x, y, t, r, dmg }), each base's radar
    // (bid → { e, id }), and the secrets (hangars, parked planes) found of those that came by.
    this.blasts = []; this.radars = {}; this.secretsFound = 0; this.secretTotal = 0;
    // The hit grid: one cell of margin on every side, for things just off the screen.
    this.gc = Math.ceil(W / C.cell) + 2; this.gr = Math.ceil(H / C.cell) + 2;
    this.cells = Array.from({ length: this.gc * this.gr }, () => []);
    this._ids = new Int32Array(8);
    this._pos = { x: 0, y: 0 };

    this.t = 0; this.scroll = 0; this.status = "flyin"; this.next = 0; this.forms = [];
    this.credits = 0; this.kills = 0; this.spawned = 0; this.power = 0;
    this.boss = null; this.beam = null; this.events = []; this.endT = 0; this.over = false; this.mapEnd = -1; this.short = false;
    this.uid = 1; this.firedFront = false; this.hitCount = 0; this.seekFlip = false; this.rocketFlip = false;
    this.met = new Set(); // the enemy types that came into play (Intel's "seen", saved by the shell)
    this.script = level.script;
  }

  // ---- Spawning -------------------------------------------------------------------------------------------
  addShot(kind, x, y, vx, vy, dmg, r) {
    const s = this.shots.add();
    if (!s) return null;
    s.kind = kind; s.x = x; s.y = y; s.vx = vx; s.vy = vy; s.dmg = dmg; s.r = r;
    s.pierce = false; s.hn = 0; s.home = 0; s.accel = 0; s.vmax = 0; s.tid = 0; s.tref = null; s.fuse = 0; s.blast = 0;
    return s;
  }
  /** An enemy bullet: its size and damage from `kind` (CONFIG.bullet); `look`, if any, only how it's drawn. */
  addBullet(x, y, vx, vy, kind, look = "") {
    const b = this.bullets.add();
    if (!b) return null;
    const K = C.bullet[kind];
    b.x = x; b.y = y; b.vx = vx; b.vy = vy; b.kind = kind; b.look = look || ""; b.r = K.r; b.dmg = K.dmg * this.hitDmg; b.t = 0;
    return b;
  }
  addFx(x, y, vx, vy, life, size, c, kind = 0) {
    const f = this.fx.add();
    if (!f) return;
    f.x = x; f.y = y; f.vx = vx; f.vy = vy; f.life = f.max = life; f.size = size; f.c = c; f.kind = kind;
  }
  addSmoke(x, y, vx, vy, life, size, grow, dust = false) {
    const p = this.smoke.add();
    if (!p) return;
    p.x = x; p.y = y; p.vx = vx; p.vy = vy; p.life = p.max = life; p.size = size; p.grow = grow; p.dust = dust;
  }
  sparks(x, y, n, c, speed, life = 0.35, size = 2) {
    for (let i = 0; i < n; i++) {
      const a = this.rand() * Math.PI * 2, v = speed * (0.3 + this.rand() * 0.7);
      this.addFx(x, y, Math.cos(a) * v, Math.sin(a) * v, life * (0.6 + this.rand() * 0.6), size * (0.7 + this.rand() * 0.6), c);
    }
  }
  explode(x, y, size) {
    this.addFx(x, y, 0, 0, 0.32 + size * 0.006, size * 1.5, 0, 2);         // the flash ring
    this.sparks(x, y, Math.min(18, 5 + size / 2), 0, 60 + size * 4, 0.45, 2.2);
    this.sparks(x, y, Math.min(8, 2 + size / 5), 1, 25 + size, 0.9, size * 0.35);  // smoke
    this.events.push({ type: "boom", x, y, size });
  }

  spawnEnemy(type, x, y, ev, form) {
    const D = ENEMIES[type], e = this.enemies.add();
    if (!e) return null;
    e.id = this.uid++; e.type = type; e.def = D; e.x = x; e.y = y; e.r = D.r; e.long = D.long || 0;
    this.met.add(type);
    e.max = e.hp = D.missile ? D.hp : D.hp * (ev.hp || 1) * (this.level.hp || 1);
    e.ground = !!D.ground; e.behind = !!D.behind; e.path = null; e.pt = 0; e.vx = 0; e.ang = Math.PI / 2;
    e.form = form; e.credit = Math.round(D.credit * (this.level.pay || 1)); e.gun = Math.PI / 2; e.drop = ev.drop && !form ? ev.drop : null; e.flash = 0; e.alive = true; e.t = 0;
    e.vy = 0; e.fuel = 0; e.puff = 0; e.warn = false; e.fired = 9;
    e.bid = ev.bid || 0; e.ph = 0; e.lift = 0; e.guided = false; e.hy = 0;
    if (ev.ang != null) e.ang = ev.ang;
    if (D.radar && e.bid) this.radars[e.bid] = { e, id: e.id };
    if (D.secret) this.secretTotal++;
    e.lead = null; e.lm = 0;
    e.m = 0; e.along = 0; e.rail = null; e.off = 0;
    e.lt = D.launcher ? D.launcher.first + this.rand() * 0.6 : D.call ? D.call.first : 0;
    e.calls = 0;
    const fire = ev.fire !== undefined ? ev.fire : D.fire;
    e.guns.length = 0;
    // A unit's `shot` is the look of its bullets: one for all its guns, or one per gun (the Mi-26's gun pods and rockets).
    if (fire) (Array.isArray(fire) ? fire : [fire]).forEach((f, k) => e.guns.push(newGun(f, 0.3 + this.rand() * 0.7, Array.isArray(D.shot) ? D.shot[k] : D.shot)));
    if (!D.missile && !D.secret) this.spawned++;
    return e;
  }

  runScript() {
    while (this.next < this.script.length && this.script[this.next].at <= this.scroll) {
      const ev = this.script[this.next++];
      if (ev.say) this.events.push({ type: "say", key: ev.say });
      else if (ev.ground && ENEMIES[ev.ground].rail) this.spawnTrain(ev);
      else if (ev.ground && ENEMIES[ev.ground].sea) this.spawnBoat(ev);
      else if (ev.ground) {
        const D = ENEMIES[ev.ground];
        // A ship sails a lead of open water (levels/ice.js): no lead here, no ship. Anything else comes into view at
        // the top, or where the level puts it (`y`: a tunnel mouth, a cable, a summit).
        const m = this.scroll + H + D.r + 6, lead = D.water ? leadAt(this.level.map.features, m) : null;
        if (D.water && !lead) continue;
        const e = this.spawnEnemy(ev.ground, lead ? leadX(this.level.seed || 1, lead, m) : ev.x, ev.y != null ? ev.y : -D.r - 6, ev, null);
        if (e && lead) { e.lead = lead; e.lm = m; }
        if (e && D.speed) e.vx = (ev.dir || (ev.x < W / 2 ? 1 : -1)) * D.speed;
        if (e && D.cable) { e.vx = (ev.dir || (ev.x < W / 2 ? 1 : -1)) * D.cable; e.vy = -(ev.slope || 0) * e.vx; }
        if (e && D.drive) { e.vy = D.drive; this.dust(e.x, e.y + 6, 8); }
      } else if (ev.wave) {
        this.forms.push({ ev, n: ev.n || 1, k: 0, t: 0, gone: 0, killed: 0, lx: 0, ly: 0 });
        if (ENEMIES[ev.wave].behind) this.events.push({ type: "warn", x: ev.x == null ? W / 2 : ev.x });
      }
    }
    // Formations come in one member at a time.
    for (const f of this.forms) {
      if (f.k >= f.n) continue;
      f.t -= DT;
      while (f.t <= 0 && f.k < f.n) {
        const ev = f.ev, x0 = (ev.x == null ? W / 2 : ev.x) + f.k * (ev.dx || 0);
        const e = this.spawnEnemy(ev.wave, x0, -40, ev, f);
        if (e) {
          e.path = compile(ev.path, x0, !!ev.flip);
          if (e.behind) e.pt = -0.9; // a moment of warning before it comes up from behind
          at(e.path, 0, e);
        } else f.gone++; // the pool is full: count it as gone so the formation still finishes
        f.k++;
        f.t += ev.gap || 0.3;
      }
    }
  }

  // ---- Europe: the armoured train and gunboats --------------------------------------------------------------
  /** A train comes in at the top of the screen on the railway that runs there: the locomotive first, its cars
   *  behind it (higher up the map), all driving down the line towards you. No railway there: no train. */
  spawnTrain(ev) {
    const top = this.scroll + H + 20, f = railAt(this.level.map.features, top);
    if (!f) return;
    const types = [ev.ground, ...TRAIN.cars.slice(0, ev.cars == null ? 3 : ev.cars)];
    types.forEach((type, k) => {
      const e = this.spawnEnemy(type, W / 2, -40, k ? NOEV : ev, null);
      if (!e) return;
      e.rail = f; e.m = top + k * TRAIN.gap; e.along = -TRAIN.speed * (ev.speed || 1);
      this.placeOnRail(e);
    });
  }
  placeOnRail(e) {
    const seed = this.level.seed || 1, f = e.rail;
    e.x = railX(seed, f, e.m); e.y = H - (e.m - this.scroll);
    const slope = (railX(seed, f, e.m + 2) - railX(seed, f, e.m - 2)) / 4;
    e.ang = e.along < 0 ? Math.atan2(1, -slope) : Math.atan2(-1, slope); // the way it drives, on the screen
  }
  /** A gunboat comes in at the top of the screen on the open sea of the coast there, `BOATS.shore` or more off
   *  the shore. Not enough sea: no boat. */
  spawnBoat(ev) {
    const seed = this.level.seed || 1, top = this.scroll + H + 20, f = coastAt(seed, this.level.map.features, top);
    const sea = f ? seaWidth(seed, f, top) : 0;
    if (sea < 34) return;
    const e = this.spawnEnemy(ev.ground, W / 2, -40, ev, null);
    if (!e) return;
    e.rail = f; e.m = top; e.along = BOATS.speed; e.off = Math.max(BOATS.shore, Math.min(sea - BOATS.shore, sea * 0.45));
    this.placeAtSea(e);
  }
  placeAtSea(e) {
    const seed = this.level.seed || 1, f = e.rail, side = f.side === "left" ? -1 : 1;
    e.x = shoreX(seed, f, e.m) + side * e.off; e.y = H - (e.m - this.scroll);
    const slope = (shoreX(seed, f, e.m + 2) - shoreX(seed, f, e.m - 2)) / 4;
    e.ang = Math.atan2(-1, slope); // sailing up the coast
  }

  spawnBoss(name) {
    const D = BOSSES[name], hp = this.level.hp || 1;
    const parts = D.parts.map((p) => ({
      part: true, pid: p.id, rx: p.x, ry: p.y, r: p.r, id: this.uid++, x: W / 2, y: -D.h, max: p.hp * hp, hp: p.hp * hp,
      alive: true, armor: !!p.armor, core: !!p.core, shape: p.shape, flash: 0, ang: Math.PI / 2,
      guns: p.fire ? [newGun(p.fire, 1.4 + this.rand())] : [],
      launch: p.launch || 0, lt: (p.launch || 0) * 0.6 + this.rand(), warn: false,
    }));
    // A boss that surfaces (the submarine) starts in place, under the ice, where it can't be hit; a boss on the
    // ground (the dam) comes into view with the ground instead of flying in.
    const y = D.surface ? D.y : D.ground ? -D.h / 2 : -D.h;
    if (D.ground) for (const p of parts) p.y = y + p.ry;
    this.boss = { name, def: D, x: W / 2, y, t: 0, parts, core: parts.find((p) => p.core), armorLeft: parts.filter((p) => p.armor).length, phase: -1, guns: [], dead: false, under: !!D.surface, landed: !D.ground };
    this.spawned++;
    this.status = "boss";
    this.events.push({ type: "bossIn", name });
  }

  // ---- Damage ---------------------------------------------------------------------------------------------
  /** Damage an enemy or a boss part. Returns false if it can't be hurt (an armoured core). */
  damage(t, dmg) {
    if (!t.alive) return false;
    if (t.part) {
      if (t.core && this.boss.armorLeft > 0) return false;
      t.hp -= dmg; t.flash = 0.06;
      if (t.hp <= 0) this.partDown(t);
      return true;
    }
    t.hp -= dmg; t.flash = 0.06;
    if (t.hp <= 0) this.killEnemy(t);
    return true;
  }
  killEnemy(e) {
    e.alive = false;
    const D = e.def;
    if (!D.missile && !D.secret) this.kills++;
    if (D.secret) { this.secretsFound++; this.events.push({ type: "secret", x: e.x, y: e.y, n: this.secretsFound, of: this.secretTotal }); }
    if (D.blast) this.blasts.push({ x: e.x, y: e.y, t: D.blast.delay, r: D.blast.r, dmg: D.blast.dmg * (this.level.hp || 1) });
    if (D.radar) this.events.push({ type: "radarDown", x: e.x, y: e.y });
    if (e.ground && !D.sea) this.decals.push({ x: e.x, m: this.scroll + (H - e.y), r: e.r, kind: e.type, ang: e.ang, seed: e.id });
    if (e.long) for (let k = -2; k <= 2; k++) this.explode(e.x + (this.rand() - 0.5) * e.r, e.y + (k / 2) * e.long, e.r * 1.7); // a long one burns end to end
    else this.explode(e.x, e.y, e.r * (e.def.mini ? 2.4 : 1));
    this.coins(e.x, e.y, e.credit);
    if (e.drop) this.addPickup(e.x, e.y, e.drop, 0);
    else if (!e.form && e.ground && this.rand() < 0.08) this.addPickup(e.x, e.y, "shield", 0);
    const f = e.form;
    if (f) { f.killed++; f.lx = e.x; f.ly = e.y; this.formGone(f); }
  }
  escape(e) { e.alive = false; if (e.form) this.formGone(e.form); }

  // ---- Army bases (levels/bases.js) -------------------------------------------------------------------------
  /** The radar of base `bid` if it still stands, else null. */
  radarOf(bid) { const r = bid && this.radars[bid]; return r && r.e.alive && r.e.id === r.id ? r.e : null; }
  /** Fuel-tank blasts: a moment after a tank goes up, it hurts every ground thing near it (more tanks: a chain). */
  runBlasts(dt) {
    if (!this.blasts.length) return;
    const sc = this.status === "play" || this.status === "flyin" ? C.scroll * dt : 0, E = this.enemies;
    for (let k = this.blasts.length - 1; k >= 0; k--) {
      const b = this.blasts[k];
      b.y += sc; b.t -= dt;
      if (b.t > 0) continue;
      this.blasts.splice(k, 1);
      this.addFx(b.x, b.y, 0, 0, 0.45, b.r * 1.3, 0, 2);
      this.sparks(b.x, b.y, 10, 1, 40, 1.1, 6);
      this.events.push({ type: "blast", x: b.x, y: b.y });
      for (let i = 0; i < E.n; i++) {
        const e = E.items[i];
        if (e.alive && e.ground && (e.x - b.x) ** 2 + (e.y - b.y) ** 2 < (b.r + e.r) ** 2) this.damage(e, b.dmg);
      }
    }
  }
  /** A plane or a helicopter on a base: parked (moves with the ground) until the base comes near, then it takes
   *  off and fights in the air. Returns false when it's gone off the field. */
  moveFlyer(e, dt, live, scroll) {
    const s = this.ship, B = C.base;
    if (e.def.takeoff === "jet") {
      const J = B.jet;
      if (e.ph === 0) { e.y += scroll; if (live && e.y > J.go) { e.ph = 1; e.vy = 0; this.events.push({ type: "takeoff", x: e.x, y: e.y }); } }
      else if (e.ph === 1) {                       // rolling down the runway, faster and faster
        e.vy = Math.min(J.lift, e.vy + J.accel * dt);
        e.y += scroll + e.vy * dt;
        if (e.vy >= J.lift) { e.ph = 2; e.ground = false; e.vy = J.speed; }
      } else {                                     // in the air: towards the ship's side of the screen, then away
        e.lift = Math.min(1, e.lift + dt * 2);
        const want = Math.max(-J.steer, Math.min(J.steer, (s.x - e.x) * 1.2));
        e.vx += (want - e.vx) * Math.min(1, dt * 2);
        e.x += e.vx * dt; e.y += e.vy * dt;
        e.ang = Math.atan2(e.vy, e.vx);
      }
    } else {
      const Hc = B.heli;
      if (e.ph === 0) { e.y += scroll; if (live && e.y > Hc.go) { e.ph = 1; e.fuel = Hc.rise; this.events.push({ type: "takeoff", x: e.x, y: e.y, heli: true }); } }
      else if (e.ph === 1) {                       // rising off its pad
        e.y += scroll; e.fuel -= dt; e.lift = Math.min(1, 1 - e.fuel / Hc.rise);
        if (e.fuel <= 0) { e.ph = 2; e.ground = false; e.lift = 1; e.fuel = Hc.hover; e.hy = Hc.hy + (this.rand() - 0.5) * 80; }
      } else if (e.ph === 2) {                     // hovering, facing the ship, drifting after it
        const dy = e.hy - e.y;
        e.y += Math.max(-Hc.approach * dt, Math.min(Hc.approach * dt, dy));
        e.x += Math.max(-Hc.follow * dt, Math.min(Hc.follow * dt, s.x - e.x));
        e.ang = Math.atan2(s.y - e.y, s.x - e.x);
        e.fuel -= dt;
        if (e.fuel <= 0 || !live) { e.ph = 3; e.vx = (e.x < W / 2 ? -1 : 1) * Hc.leave; }
      } else { e.x += e.vx * dt; e.y -= 12 * dt; e.ang = Math.atan2(-0.1, e.vx); }
    }
    return !(e.y > H + 40 || e.y < -80 || e.x < -50 || e.x > W + 50);
  }
  // ---- The North Pole: hovercraft and icebreakers ------------------------------------------------------------
  /** A hovercraft slides across ice and water alike: it turns back at the field's edges instead of leaving,
   *  drifts slowly up the map against the scroll, and throws up a spray of snow behind it. */
  hover(e, dt) {
    const D = e.def;
    if ((e.x < 18 && e.vx < 0) || (e.x > W - 18 && e.vx > 0)) e.vx = -e.vx;
    e.y -= D.drift * dt;
    e.puff -= dt;
    if (e.puff <= 0 && e.y > -10) {
      e.puff = 0.07;
      const back = e.vx > 0 ? -1 : 1;
      this.addSmoke(e.x + back * 10, e.y + (this.rand() - 0.5) * 8, back * (20 + this.rand() * 20), (this.rand() - 0.5) * 16, 0.5 + this.rand() * 0.3, 2.4, 6, true);
    }
  }
  /** An icebreaker sails up its lead (map position e.lm grows), so it drifts down the screen slower than the ice;
   *  near the lead's end it's stuck and moves with the ice. Its x and heading follow the lead's middle. */
  sail(e, dt) {
    const f = e.lead, seed = this.level.seed || 1, end = f.to - 90;
    e.lm = Math.min(end, e.lm + e.def.sail * dt);
    e.y = H - (e.lm - this.scroll);
    const nx = leadX(seed, f, e.lm), ahead = leadX(seed, f, e.lm + 20);
    e.x = nx;
    e.ang = Math.atan2(-20, ahead - nx); // up the map is up the screen (−y)
    e.vx = 0;
  }

  // ---- SAM sites and their missiles ---------------------------------------------------------------------------
  /** A SAM site's launcher: counts down while the site is on the screen and in front of the ship; for the last
   *  `warn` seconds it warns (aimed at the ship, a light blinking), then fires. */
  runLauncher(e, dt, live) {
    const L = e.def.launcher, s = this.ship, guided = !!this.radarOf(e.bid);
    e.fired += dt;
    const can = live && s.alive && e.y > 10 && e.y < H * 0.8 && e.x > 4 && e.x < W - 4 && e.y < s.y - 40;
    if (!can) { if (e.warn) e.lt = Math.max(e.lt, L.warn); e.warn = false; return; }
    e.lt -= dt;
    if (!e.warn && e.lt <= L.warn) { e.warn = true; this.events.push({ type: "lock", x: e.x, y: e.y }); }
    if (e.lt > 0) return;
    for (let k = 0; k < L.n; k++) {
      const side = L.n > 1 ? (k ? 1 : -1) : 0;
      const nx = -Math.sin(e.gun), ny = Math.cos(e.gun);
      const m = this.launch(e.x + Math.cos(e.gun) * 10 + nx * side * 5, e.y + Math.sin(e.gun) * 10 + ny * side * 5, e.gun + side * 0.35);
      if (m) m.guided = guided;
    }
    // The launch: a flash, and dust kicked up around the base.
    this.addFx(e.x, e.y, 0, 0, 0.3, 16, 1, 2);
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + this.rand() * 0.4, v = 26 + this.rand() * 26;
      this.addSmoke(e.x + Math.cos(a) * 8, e.y + Math.sin(a) * 8, Math.cos(a) * v, Math.sin(a) * v, 0.9 + this.rand() * 0.5, 3.5 + this.rand() * 2, 9, true);
    }
    this.events.push({ type: "launch", x: e.x, y: e.y, n: L.n });
    // A standing radar on its base: the site fires sooner (the warning before each launch stays the same).
    e.lt = Math.max(L.warn + 0.4, L.every * this.diff.every * (guided ? C.base.radarEvery : 1)); e.warn = false; e.fired = 0;
  }
  /** A puff of dust on the ground around (x, y) (a tank driving out of a tunnel). */
  dust(x, y, n) {
    for (let i = 0; i < n; i++) {
      const a = Math.PI * (0.1 + 0.8 * this.rand()), v = 14 + this.rand() * 22;
      this.addSmoke(x + Math.cos(a) * 6, y + Math.sin(a) * 4, Math.cos(a) * v, Math.sin(a) * v, 0.8 + this.rand() * 0.5, 3 + this.rand() * 2, 8, true);
    }
  }
  /** A radar post calls drones down on where the ship is: every `call.every` seconds while it's on the screen
   *  and in front of the ship, at most `call.max` times. */
  runCall(e, dt, live) {
    const K = e.def.call, s = this.ship;
    if (!live || !s.alive || e.calls >= K.max || e.y < 10 || e.y > H * 0.75 || e.y > s.y - 40) return;
    e.lt -= dt;
    if (e.lt > 0) return;
    e.calls++; e.lt = K.every * this.diff.every;
    const x = Math.max(30, Math.min(W - 30, s.x));
    this.forms.push({ ev: { wave: K.wave, path: K.path, x, n: K.n, gap: K.gap }, n: K.n, k: 0, t: 0.6, gone: 0, killed: 0, lx: 0, ly: 0 });
    this.addFx(e.x, e.y, 0, 0, 0.6, 30, 3, 2);
    this.events.push({ type: "radarcall", x: e.x, y: e.y, tx: x });
  }

  /** A missile leaves a launcher at (x, y) heading `ang`. */
  launch(x, y, ang) {
    const M = C.missile, e = this.spawnEnemy("missile", x, y, NOEV, null);
    if (!e) return null;
    const v = M.speed * this.bspeed;
    e.vx = Math.cos(ang) * v; e.vy = Math.sin(ang) * v; e.ang = ang;
    e.fuel = M.fuel; e.puff = 0;
    return e;
  }
  /** Steer, speed up, smoke, burn fuel. Returns false when the missile is gone (popped or off the field). */
  moveMissile(e, dt) {
    const M = C.missile, s = this.ship, k = this.bspeed;
    let a = Math.atan2(e.vy, e.vx);
    if (s.alive) {
      let d = Math.atan2(s.y - e.y, s.x - e.x) - a;
      d = Math.atan2(Math.sin(d), Math.cos(d));
      const turn = M.turn * k * (e.guided ? C.base.radarTurn : 1) * dt;
      a += Math.max(-turn, Math.min(turn, d));
    }
    const v = Math.min(M.vmax * k, Math.hypot(e.vx, e.vy) + M.accel * k * dt);
    e.vx = Math.cos(a) * v; e.vy = Math.sin(a) * v; e.ang = a;
    e.x += e.vx * dt; e.y += e.vy * dt;
    e.puff -= dt;
    if (e.puff <= 0) {
      e.puff += M.puff;
      const tx = e.x - Math.cos(a) * 8, ty = e.y - Math.sin(a) * 8;
      this.addSmoke(tx + (this.rand() - 0.5) * 2, ty + (this.rand() - 0.5) * 2, (this.rand() - 0.5) * 10, (this.rand() - 0.5) * 10, 0.8 + this.rand() * 0.4, 2.2, 7);
    }
    e.fuel -= dt;
    if (e.fuel <= 0) { this.pop(e); return false; }
    return !(e.y < -60 || e.y > H + 40 || e.x < -50 || e.x > W + 50);
  }
  /** A missile out of fuel, or one that hit the ship: a small burst, no credit. */
  pop(e) {
    e.alive = false;
    this.addFx(e.x, e.y, 0, 0, 0.22, 10, 1, 2);
    this.sparks(e.x, e.y, 6, 0, 70, 0.3);
    this.sparks(e.x, e.y, 3, 1, 20, 0.7, 3);
    this.events.push({ type: "pop", x: e.x, y: e.y });
  }
  formGone(f) {
    f.gone++;
    if (f.gone < f.n || f.killed < f.n) return;
    // A whole formation shot down: its reward.
    if (f.ev.drop) this.addPickup(f.lx, f.ly, f.ev.drop, 0);
    else if (f.n >= 4) this.addPickup(f.lx, f.ly, "credit", C.credit.big);
    this.events.push({ type: "formation", x: f.lx, y: f.ly });
  }
  partDown(p) {
    p.alive = false;
    const B = this.boss;
    if (p.armor) B.armorLeft--;
    this.explode(p.x, p.y, p.r * 1.6);
    if (!p.core) { this.coins(p.x, p.y, 20); this.events.push({ type: "bossPart", x: p.x, y: p.y }); return; }
    // The core: the boss goes down with every part left.
    B.dead = true;
    for (const q of B.parts) if (q.alive) { q.alive = false; this.explode(q.x, q.y, q.r * 1.4); }
    for (let i = 0; i < 6; i++) this.explode(B.x + (this.rand() - 0.5) * B.def.w * 0.8, B.y + (this.rand() - 0.5) * B.def.h * 0.7, 26);
    this.coins(B.x, B.y, Math.round(B.def.credit * (this.level.pay || 1)));
    this.kills++;
    this.clearBullets();
    this.events.push({ type: "bossDown", x: B.x, y: B.y });
    this.win();
  }
  /** The end of the level with the ship still flying. A generated level (an endless region) also needs one star,
   *  half its enemies destroyed, to count as cleared: so only a ship strong enough for its threat goes deeper. */
  win() {
    this.endT = C.winDelay;
    if (this.level.gen && this.destroyed < C.stars[0]) { this.status = "lost"; this.short = true; this.events.push({ type: "short" }); return; }
    this.status = "won";
  }
  coins(x, y, value) {
    let big = Math.floor(value / C.credit.big), small = Math.round((value - big * C.credit.big) / C.credit.small);
    let bigVal = C.credit.big;
    if (big > 10) { bigVal = Math.round(value / 10); big = 10; small = 0; }
    for (let i = 0; i < big; i++) this.addPickup(x, y, "credit", bigVal);
    for (let i = 0; i < small; i++) this.addPickup(x, y, "credit", C.credit.small);
  }
  addPickup(x, y, kind, value) {
    const p = this.pickups.add();
    if (!p) { if (kind === "credit") this.credits += value; return; } // full: count it anyway
    const a = this.rand() * Math.PI * 2, v = kind === "credit" ? 30 + this.rand() * 60 : 10;
    p.x = x; p.y = y; p.vx = Math.cos(a) * v; p.vy = Math.sin(a) * v - 20; p.kind = kind; p.value = value; p.mag = false; p.t = 0;
  }
  clearBullets() {
    const B = this.bullets;
    for (let i = 0; i < B.n; i += 3) this.addFx(B.items[i].x, B.items[i].y, 0, 0, 0.25, 3, 4);
    B.clear();
  }
  hurt(dmg) {
    const s = this.ship;
    if (s.invuln > 0 || !s.alive || this.status === "won" || this.god) return;
    s.invuln = C.ship.invuln; s.wait = this.stats.shieldDelay; s.hurtT = 0.25;
    const onShield = Math.min(s.shield, dmg);
    s.shield -= onShield;
    s.hull -= dmg - onShield;
    this.events.push({ type: "hurt", shield: dmg - onShield <= 0 });
    this.sparks(s.x, s.y, 6, onShield > 0 ? 3 : 0, 90);
    if (s.hull <= 0) {
      s.hull = 0; s.alive = false;
      this.explode(s.x, s.y, 30);
      this.events.push({ type: "lost" });
      this.status = "lost"; this.endT = C.loseDelay;
    }
  }

  // ---- What the guns aim at --------------------------------------------------------------------------------
  targets(fn) {
    const E = this.enemies;
    for (let i = 0; i < E.n; i++) { const e = E.items[i]; if (e.alive && e.y + e.long > -12 && e.y - e.long < H + 12) fn(e); }
    const B = this.boss;
    if (B && !B.dead && !B.under) for (const p of B.parts) if (p.alive && !(p.core && B.armorLeft > 0)) fn(p);
  }
  /** The closest target within range; `ahead`: only things above (y less than) y + 60. */
  nearest(x, y, range, ahead = false, skip = null, nskip = 0) {
    let best = null, bd = range * range;
    this.targets((e) => {
      if (ahead && e.y > y + 60) return;
      for (let k = 0; k < nskip; k++) if (skip[k] === e.id) return;
      const d = (e.x - x) ** 2 + (e.y - y) ** 2;
      if (d < bd) { bd = d; best = e; }
    });
    return best;
  }
  /** The arc gun: a bolt that jumps from enemy to enemy. */
  arc(x, y, n, dmg, range, jump, falloff) {
    let t = this.nearest(x, y, range, true);
    if (!t) return false;
    const a = this.arcs.add(), ids = this._ids;
    let k = 0, f = 1, px = x, py = y;
    if (a) { a.pts[0] = x; a.pts[1] = y; a.n = 1; a.life = 0.1; }
    while (t && k < n && k < 7) {
      ids[k++] = t.id;
      const tx = t.x, ty = t.y;
      if (a) { a.pts[a.n * 2] = tx; a.pts[a.n * 2 + 1] = ty; a.n++; }
      this.damage(t, dmg * f);
      this.addFx(tx, ty, 0, 0, 0.12, 6, 3, 2);
      f *= falloff; px = tx; py = ty;
      t = this.nearest(px, py, jump, false, ids, k);
    }
    this.hitCount++;
    return true;
  }
  /** The pulse special: clears the enemy bullets and hurts everything on the screen. */
  pulse(dmg) {
    this.clearBullets();
    this.addFx(this.ship.x, this.ship.y, 0, 0, 0.6, 420, 3, 2);
    this.targets((e) => this.damage(e, e.part ? dmg * 0.5 : dmg));
  }

  // ---- The step ------------------------------------------------------------------------------------------
  /** One 1/60 s step. input: { tx, ty } (where the finger wants the ship, or null), { dx, dy } (keys, -1..1),
   *  special (true once; the world clears it). */
  step(input) {
    const s = this.ship, dt = DT;
    this.t += dt;
    this.firedFront = false; this.hitCount = 0;
    const live = this.status === "play" || this.status === "boss";

    // Status
    if (this.status === "flyin") {
      const k = Math.min(1, this.t / C.flyIn), e = 1 - (1 - k) ** 3;
      s.y = H + 40 + (C.ship.startY - H - 40) * e;
      if (k >= 1) this.status = "play";
    } else if (this.status === "won" || this.status === "lost") {
      this.endT -= dt;
      if (this.endT <= 0) this.over = true;
    }
    if (this.status === "boss" && !this.boss.landed) this.scroll += C.scroll * dt; // a boss on the ground comes with it
    if (this.status === "play" || this.status === "flyin") {
      this.scroll += C.scroll * dt;
      this.runScript();
      if (this.scroll >= this.level.length && this.status === "play") {
        if (this.mapEnd < 0) this.mapEnd = this.t;
        let air = 0;
        for (let i = 0; i < this.enemies.n; i++) if (!this.enemies.items[i].ground) air++;
        const waited = this.t - this.mapEnd;
        if ((air === 0 && waited > C.bossDelay) || waited > 12) {
          if (this.level.boss) this.spawnBoss(this.level.boss);
          else { this.win(); if (this.status === "won") this.events.push({ type: "won" }); }
        }
      }
    }

    // The ship
    s.px = s.x;
    if (s.alive && this.status !== "flyin") {
      if (input.tx != null) {
        const dx = input.tx - s.x, dy = input.ty - s.y, d = Math.hypot(dx, dy), m = C.ship.follow * dt;
        if (d > m) { s.x += (dx / d) * m; s.y += (dy / d) * m; } else { s.x = input.tx; s.y = input.ty; }
      } else if (input.dx || input.dy) {
        const d = Math.hypot(input.dx, input.dy), m = (C.ship.keySpeed * dt) / Math.max(1, d);
        s.x += input.dx * m; s.y += input.dy * m;
      }
      s.x = Math.max(C.ship.margin, Math.min(W - C.ship.margin, s.x));
      s.y = Math.max(48, Math.min(H - 22, s.y));
    }
    s.vx = (s.x - s.px) / dt;
    s.bank += (Math.max(-1, Math.min(1, s.vx / 260)) - s.bank) * Math.min(1, dt * 10);
    for (const [p, side] of [[s.podL, -1], [s.podR, 1]]) {
      p.x += (s.x + side * 22 - p.x) * Math.min(1, dt * 14);
      p.y += (s.y + 6 - p.y) * Math.min(1, dt * 14);
      if (p.cool > 0) p.cool -= dt;
    }
    if (s.invuln > 0) s.invuln -= dt;
    if (s.hurtT > 0) s.hurtT -= dt;

    // Energy: the generator fills the store, the guns take from it first, the shield gets what's left.
    s.energy = Math.min(s.energyMax, s.energy + this.stats.genRate * dt);
    if (s.alive && live) {
      for (const m of this.mounts) {
        m.cd -= dt;
        if (m.cd > 0) continue;
        const lv = m.slot === "front" ? Math.min(C.powerMax, m.base + this.power) : m.base;
        const P = PARTS[m.id], cost = volleyEnergy(m.id, lv);
        if (s.energy < cost) { m.cd = Math.max(m.cd, -0.5 / P.rate[lv - 1]); continue; } // waits for energy
        const o = m.slot === "podL" ? s.podL : m.slot === "podR" ? s.podR : s;
        if (fireGun(this, m.id, lv, o.x, o.y, m.slot === "podL" ? -1 : 1)) {
          s.energy -= cost; m.cd += 1 / P.rate[lv - 1];
          if (m.slot === "front") this.firedFront = m.id;
        } else m.cd = 0.06;
      }
    }
    if (s.wait > 0) s.wait -= dt;
    else if (s.shield < s.shieldMax) {
      const floor = C.shieldFloor * s.energyMax;
      if (s.energy > floor) {
        const add = Math.min(this.stats.shieldRegen * dt, s.shieldMax - s.shield, (s.energy - floor) / C.shieldEnergy);
        s.shield += add; s.energy -= add * C.shieldEnergy;
      }
    }
    // The special
    const sp = this.stats.special;
    if (sp) {
      s.charge = Math.min(1, s.charge + dt / PARTS[sp.id].charge[sp.lv - 1]);
      if (input.special && s.charge >= 1 && s.alive && live) {
        s.charge = 0;
        fireSpecial(this, sp.id, sp.lv);
        this.events.push({ type: "special", id: sp.id });
      }
    }
    input.special = false;

    this.moveShots(dt);
    this.moveEnemies(dt, live);
    this.runBlasts(dt);
    if (this.boss) this.moveBoss(dt);
    this.collideShots();
    this.moveBullets(dt);
    this.contact();
    this.movePickups(dt);
    if (this.beam) this.runBeam(dt);
    this.moveFx(dt);
  }

  moveShots(dt) {
    const S = this.shots;
    for (let i = S.n - 1; i >= 0; i--) {
      const o = S.items[i];
      if (o.home) {
        if (!o.tref || o.tref.id !== o.tid || !o.tref.alive) {
          o.tref = this.nearest(o.x, o.y, 520, o.kind !== "swarm");
          o.tid = o.tref ? o.tref.id : 0;
        }
        let a = Math.atan2(o.vy, o.vx), v = Math.hypot(o.vx, o.vy);
        if (o.tref) {
          const want = Math.atan2(o.tref.y - o.y, o.tref.x - o.x);
          let d = want - a;
          d = Math.atan2(Math.sin(d), Math.cos(d));
          a += Math.max(-o.home * dt, Math.min(o.home * dt, d));
        }
        v = Math.min(o.vmax, v + o.accel * dt);
        o.vx = Math.cos(a) * v; o.vy = Math.sin(a) * v;
      } else if (o.accel) { // a rocket: speeds up along its line
        const v = Math.hypot(o.vx, o.vy), k = Math.min(o.vmax, v + o.accel * dt) / v;
        o.vx *= k; o.vy *= k;
      }
      o.x += o.vx * dt; o.y += o.vy * dt;
      if (o.fuse) {
        o.fuse -= dt;
        if (o.fuse <= 0) { this.flakBurst(o); S.kill(i); continue; }
      }
      if (o.y < -30 || o.y > H + 30 || o.x < -30 || o.x > W + 30) S.kill(i);
    }
  }
  flakBurst(o) {
    const r = o.blast;
    this.addFx(o.x, o.y, 0, 0, 0.25, r, 1, 2);
    this.sparks(o.x, o.y, 5, 0, 80, 0.25);
    // A real flak burst: a short fireball, then a black puff that hangs a moment. Placed without the world's dice
    // (this.rand), so a level plays out the same as before the look changed.
    this.addFx(o.x, o.y, 0, 0, 0.2, r * 0.5, 0, 3);
    const a0 = (o.x * 7.3 + o.y * 3.1) % 6.283;
    for (let k = 0; k < 3; k++) {
      const a = a0 + k * 2.094, d = r * 0.18;
      this.addFx(o.x + Math.cos(a) * d, o.y + Math.sin(a) * d, Math.cos(a) * 14, Math.sin(a) * 14 + 22, 1.1 - k * 0.15, r * (0.26 - k * 0.04), 1);
    }
    this.targets((e) => { if (dist2(e, o.x, o.y) < (r + e.r) ** 2) this.damage(e, o.dmg); });
    this.events.push({ type: "flak" });
  }

  moveEnemies(dt, live) {
    const E = this.enemies, s = this.ship, scroll = this.rolling ? C.scroll * dt : 0;
    const pos = this._pos;
    for (let i = E.n - 1; i >= 0; i--) {
      const e = E.items[i];
      if (!e.alive) { E.kill(i); continue; }
      e.t += dt;
      if (e.flash > 0) e.flash -= dt;
      if (e.def.takeoff) {
        if (!this.moveFlyer(e, dt, live, scroll)) { this.escape(e); E.kill(i); continue; }
      } else if (e.ground && e.rail) {
        // On the railway (to its end, then it stands) or at sea along the coast.
        if (e.def.rail) { if (e.m + e.along * dt > e.rail.from + 10) e.m += e.along * dt; this.placeOnRail(e); }
        else { e.m += e.along * dt; this.placeAtSea(e); }
        // Off the field, or a boat whose sea runs out (the coast ends): gone.
        const dry = e.def.sea && seaWidth(this.level.seed || 1, e.rail, e.m) < e.off + 2;
        if (dry || e.y > H + 40 || e.x < -40 || e.x > W + 40) { this.escape(e); E.kill(i); continue; }
      } else if (e.ground) {
        e.y += scroll + e.vy * dt;
        if (e.lead) this.sail(e, dt);
        else {
          e.x += e.vx * dt;
          if (e.vx) e.ang = e.vx > 0 ? 0 : Math.PI;
          if (e.def.hover) this.hover(e, dt);
        }
        if (e.y > H + 30 || e.x < -40 || e.x > W + 40) { this.escape(e); E.kill(i); continue; }
        if (e.def.launcher) this.runLauncher(e, dt, live);
        else if (e.def.call) this.runCall(e, dt, live);
      } else if (e.def.missile) {
        if (!this.moveMissile(e, dt)) { if (e.alive) this.escape(e); E.kill(i); continue; }
      } else {
        e.pt += dt;
        const px = e.x, py = e.y;
        const going = at(e.path, Math.max(0, e.pt), pos);
        e.x = pos.x; e.y = pos.y;
        if (e.x !== px || e.y !== py) e.ang = Math.atan2(e.y - py, e.x - px);
        if (!going) { this.escape(e); E.kill(i); continue; }
      }
      // Fire while on the screen and in front of the ship (never from behind it).
      if (live && s.alive && e.guns.length && !(e.def.takeoff && e.ground) && e.y > 4 && e.y < H * 0.86 && e.x > 4 && e.x < W - 4 && e.y < s.y - 30) {
        const F = e.def.from;
        for (let k = 0; k < e.guns.length; k++) {
          const o = F && F[k];
          if (!o) { tickGun(this, e.guns[k], e.x, e.y, dt); continue; }
          // A gun somewhere on the sprite (nose down), turned with the unit unless it always faces down.
          const rot = e.def.facing === "down" ? 0 : e.ang - Math.PI / 2, cs = Math.cos(rot), sn = Math.sin(rot);
          tickGun(this, e.guns[k], e.x + o[0] * cs - o[1] * sn, e.y + o[0] * sn + o[1] * cs, dt);
        }
      }
      if ((e.def.fire || e.def.launcher) && (e.ground || e.type === "brute")) e.gun = Math.atan2(s.y - e.y, s.x - e.x);
    }
  }

  moveBoss(dt) {
    const B = this.boss, D = B.def;
    if (B.dead) return;
    B.t += dt;
    const enter = C.bossEnter;
    if (!B.landed) {
      // On the ground: it moves with the ground (which keeps scrolling, see rolling()) until it's in place.
      B.y += C.scroll * dt; B.t = 0;
      if (B.y >= D.y) { B.y = D.y; B.landed = true; B.t = enter; }
    } else if (B.t < enter) {
      const k = B.t / enter, e = 1 - (1 - k) ** 3;
      if (!D.surface) B.y = -D.h + (D.y + D.h) * e;
      else if (B.under && k >= D.surface) this.breakIce(B);
    } else B.x = W / 2 + Math.sin(((B.t - enter) / D.sway[1]) * Math.PI * 2) * D.sway[0];
    const s = this.ship;
    for (const p of B.parts) {
      p.x = B.x + p.rx; p.y = B.y + p.ry;
      if (p.flash > 0) p.flash -= dt;
      if (!p.alive) continue;
      p.ang = Math.atan2(s.y - p.y, s.x - p.x);
      if (B.t > enter && s.alive) for (const g of p.guns) tickGun(this, g, p.x, p.y, dt);
      if (p.launch && B.t > enter && s.alive) this.hatch(p, dt);
    }
    const core = B.core, frac = core.hp / core.max;
    let ph = 0;
    D.phases.forEach((q, i) => { if (frac <= q.at) ph = i; });
    if (ph !== B.phase) {
      B.phase = ph;
      B.guns = D.phases[ph].fire.map((n, i) => newGun(n, 0.8 + i * 0.6));
      if (ph > 0) this.events.push({ type: "phase" });
    }
    if (B.t > enter && s.alive && core.alive) for (const g of B.guns) tickGun(this, g, core.x, core.y + core.r * 0.5, dt);
  }

  /** The submarine breaks up through the ice: shards and spray fly, a hole of open water stays around it. */
  breakIce(B) {
    const D = B.def;
    B.under = false;
    for (let i = 0; i < 26; i++) {
      const a = this.rand() * Math.PI * 2, rx = Math.cos(a) * (D.w * 0.45 + this.rand() * 30), ry = Math.sin(a) * (D.h * 0.42 + this.rand() * 20);
      this.addFx(B.x + rx, B.y + ry, Math.cos(a) * (60 + this.rand() * 90), Math.sin(a) * (60 + this.rand() * 90), 0.6 + this.rand() * 0.5, 2.2 + this.rand() * 2.4, 5);
    }
    for (let i = 0; i < 18; i++) {
      const a = (i / 18) * Math.PI * 2, v = 30 + this.rand() * 30;
      this.addSmoke(B.x + Math.cos(a) * D.w * 0.4, B.y + Math.sin(a) * D.h * 0.4, Math.cos(a) * v, Math.sin(a) * v, 1 + this.rand() * 0.6, 5 + this.rand() * 3, 10, true);
    }
    this.decals.push({ x: B.x, m: this.scroll + (H - B.y), r: ((D.h / 2 + 16) * 1.35) / 1.9, kind: "icehole", ang: 0, seed: B.core.id, w: D.w / 2 + D.sway[0] + 16, h: D.h / 2 + 16 });
    this.events.push({ type: "surface", x: B.x, y: B.y });
  }
  /** A boss's missile hatch: like a SAM site, it warns for 0.8 s (a blinking ring), then fires one missile. */
  hatch(p, dt) {
    p.lt -= dt;
    if (!p.warn && p.lt <= 0.8) { p.warn = true; this.events.push({ type: "lock", x: p.x, y: p.y }); }
    if (p.lt > 0) return;
    this.launch(p.x + Math.cos(p.ang) * 8, p.y + Math.sin(p.ang) * 8, p.ang);
    for (let i = 0; i < 6; i++) {
      const a = this.rand() * Math.PI * 2, v = 20 + this.rand() * 20;
      this.addSmoke(p.x, p.y, Math.cos(a) * v, Math.sin(a) * v, 0.7 + this.rand() * 0.4, 3, 8, true);
    }
    this.events.push({ type: "launch", x: p.x, y: p.y, n: 1 });
    p.lt = p.launch * this.diff.every; p.warn = false;
  }

  collideShots() {
    // Fill the grid with the enemies.
    const E = this.enemies, cells = this.cells, cs = C.cell, gc = this.gc, gr = this.gr;
    for (const c of cells) c.length = 0;
    for (let i = 0; i < E.n; i++) {
      const e = E.items[i];
      if (!e.alive) continue;
      const pad = e.r + 6, padY = pad + e.long;
      const x0 = Math.max(0, Math.floor((e.x - pad) / cs) + 1), x1 = Math.min(gc - 1, Math.floor((e.x + pad) / cs) + 1);
      const y0 = Math.max(0, Math.floor((e.y - padY) / cs) + 1), y1 = Math.min(gr - 1, Math.floor((e.y + padY) / cs) + 1);
      for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) cells[cy * gc + cx].push(e);
    }
    const S = this.shots, B = this.boss && !this.boss.dead && !this.boss.under ? this.boss : null;
    for (let i = S.n - 1; i >= 0; i--) {
      const o = S.items[i];
      const cx = Math.floor(o.x / cs) + 1, cy = Math.floor(o.y / cs) + 1;
      let gone = false;
      if (cx >= 0 && cx < gc && cy >= 0 && cy < gr) {
        const list = cells[cy * gc + cx];
        for (let k = 0; k < list.length && !gone; k++) {
          const e = list[k];
          if (!e.alive || !this.touch(o, e)) continue;
          gone = this.hitWith(o, e);
        }
      }
      if (!gone && B && Math.abs(o.x - B.x) < B.def.w / 2 + 20 && Math.abs(o.y - B.y) < B.def.h / 2 + 30) {
        for (const p of B.parts) {
          if (gone) break;
          if (!p.alive || !this.touch(o, p)) continue;
          gone = this.hitWith(o, p);
        }
      }
      if (gone) S.kill(i);
    }
  }
  touch(o, e) {
    const r = o.r + e.r;
    return dist2(e, o.x, o.y) < r * r;
  }
  /** A shot touches a target. Returns true if the shot is used up. */
  hitWith(o, e) {
    if (o.pierce) {
      for (let k = 0; k < o.hn; k++) if (o.hits[k] === e.id) return false;
      if (o.hn < 8) o.hits[o.hn++] = e.id;
    }
    if (o.fuse) { this.flakBurst(o); return true; }
    const hurt = this.damage(e, o.dmg);
    this.hitCount++;
    this.addFx(o.x, o.y - 4, (this.rand() - 0.5) * 60, -40 - this.rand() * 40, 0.14, 2, hurt ? 0 : 5);
    return !o.pierce || !hurt;
  }

  moveBullets(dt) {
    const Bl = this.bullets, s = this.ship, hr = s.hit;
    const gL = this.guard.L, gR = this.guard.R, GP = PARTS.guard;
    for (let i = Bl.n - 1; i >= 0; i--) {
      const b = Bl.items[i];
      b.x += b.vx * dt; b.y += b.vy * dt; b.t += dt;
      if (b.y < -20 || b.y > H + 20 || b.x < -20 || b.x > W + 20) { Bl.kill(i); continue; }
      if (!s.alive) continue;
      if (gL && s.podL.cool <= 0 && (b.x - s.podL.x) ** 2 + (b.y - s.podL.y) ** 2 < (GP.guard[gL - 1] + b.r) ** 2) {
        s.podL.cool = GP.cool[gL - 1]; this.sparks(b.x, b.y, 4, 3, 70, 0.2); Bl.kill(i); this.events.push({ type: "block" }); continue;
      }
      if (gR && s.podR.cool <= 0 && (b.x - s.podR.x) ** 2 + (b.y - s.podR.y) ** 2 < (GP.guard[gR - 1] + b.r) ** 2) {
        s.podR.cool = GP.cool[gR - 1]; this.sparks(b.x, b.y, 4, 3, 70, 0.2); Bl.kill(i); this.events.push({ type: "block" }); continue;
      }
      const r = b.r + hr;
      if ((b.x - s.x) ** 2 + (b.y - s.y) ** 2 < r * r) {
        const dmg = b.dmg;
        Bl.kill(i);
        this.hurt(dmg);
      }
    }
  }
  contact() {
    const s = this.ship;
    if (!s.alive) return;
    const E = this.enemies;
    for (let i = 0; i < E.n; i++) {
      const e = E.items[i];
      if (!e.alive || e.ground) continue;
      const r = e.r * 0.8 + C.ship.body;
      if (dist2(e, s.x, s.y) < r * r) {
        if (e.def.missile) { this.hurt(C.missile.dmg * this.hitDmg); this.pop(e); continue; }
        this.hurt(C.contact.player * this.hitDmg);
        this.damage(e, C.contact.enemy);
      }
    }
  }
  movePickups(dt) {
    const P = this.pickups, s = this.ship, all = this.status === "won";
    for (let i = P.n - 1; i >= 0; i--) {
      const p = P.items[i];
      p.t += dt;
      const dx = s.x - p.x, dy = s.y - p.y, d = Math.hypot(dx, dy);
      if (s.alive && (all || d < C.ship.magnet || p.mag) && p.t > 0.25) {
        p.mag = true;
        const v = C.ship.magnetSpeed * (all ? 1.4 : 1);
        p.vx += ((dx / (d || 1)) * v - p.vx) * Math.min(1, dt * 8);
        p.vy += ((dy / (d || 1)) * v - p.vy) * Math.min(1, dt * 8);
      } else {
        p.vx *= 1 - dt * 2;
        p.vy += (46 - p.vy) * Math.min(1, dt * 2);
      }
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (s.alive && d < C.ship.pickup) { this.collect(p); P.kill(i); continue; }
      if (p.y > H + 20) P.kill(i);
    }
  }
  collect(p) {
    const s = this.ship;
    switch (p.kind) {
      case "credit": this.credits += p.value; break;
      case "power": {
        const m = this.mounts.find((q) => q.slot === "front");
        if (m && m.base + this.power < C.powerMax) this.power++;
        else this.credits += C.credit.big;
        break;
      }
      case "shield": {
        const add = C.repair.shield, room = s.shieldMax - s.shield;
        s.shield += Math.min(add, room);
        if (add > room) s.hull = Math.min(s.hullMax, s.hull + (add - room) / 2);
        break;
      }
      case "hull": s.hull = Math.min(s.hullMax, s.hull + C.repair.hull); break;
    }
    this.events.push({ type: "pick", kind: p.kind, value: p.value });
  }
  runBeam(dt) {
    const bm = this.beam, s = this.ship;
    bm.t -= dt;
    if (bm.t <= 0 || !s.alive) { this.beam = null; return; }
    const half = bm.width / 2;
    this.targets((e) => { if (Math.abs(e.x - s.x) < half + e.r && e.y < s.y) this.damage(e, bm.dps * dt); });
    const Bl = this.bullets;
    for (let i = Bl.n - 1; i >= 0; i--) {
      const b = Bl.items[i];
      if (Math.abs(b.x - s.x) < half + b.r && b.y < s.y) { this.addFx(b.x, b.y, 0, -60, 0.2, 2.5, 3); Bl.kill(i); }
    }
  }
  moveFx(dt) {
    const F = this.fx;
    for (let i = F.n - 1; i >= 0; i--) {
      const f = F.items[i];
      f.life -= dt;
      if (f.life <= 0) { F.kill(i); continue; }
      f.x += f.vx * dt; f.y += f.vy * dt;
      f.vx *= 1 - dt * 3; f.vy *= 1 - dt * 3;
    }
    const A = this.arcs;
    for (let i = A.n - 1; i >= 0; i--) { A.items[i].life -= dt; if (A.items[i].life <= 0) A.kill(i); }
    // Smoke drifts and spreads; dust sits on the ground and moves with it.
    const Sm = this.smoke, scroll = this.rolling ? C.scroll : 0;
    for (let i = Sm.n - 1; i >= 0; i--) {
      const p = Sm.items[i];
      p.life -= dt;
      if (p.life <= 0) { Sm.kill(i); continue; }
      p.x += p.vx * dt; p.y += (p.vy + (p.dust ? scroll : scroll * 0.5)) * dt;
      p.vx *= 1 - dt * 2.5; p.vy *= 1 - dt * 2.5;
      p.size += p.grow * dt;
    }
  }

  // ---- For the shell --------------------------------------------------------------------------------------
  /** Share of enemies destroyed, 0..1. */
  get destroyed() { return this.spawned ? this.kills / this.spawned : 0; }
  get stars() { const d = this.destroyed; return C.stars.filter((s) => d >= s).length; }
  get frontLevel() { const m = this.mounts.find((q) => q.slot === "front"); return m ? Math.min(C.powerMax, m.base + this.power) : 0; }
  /** Does the ground move: while the level runs, and while a boss on the ground comes into view. */
  get rolling() { return this.status === "play" || this.status === "flyin" || (this.status === "boss" && !!this.boss && !this.boss.landed); }
  get progress() { return Math.min(1, this.scroll / this.level.length); }
  get bossHealth() {
    const B = this.boss;
    if (!B) return 0;
    let hp = 0, max = 0;
    for (const p of B.parts) { max += p.max; hp += p.alive ? Math.max(0, p.hp) : 0; }
    return hp / max;
  }
}
