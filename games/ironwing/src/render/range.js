// The armoury's firing range (src/armoury.js): one weapon tried in the real engine and drawn by the game's own
// renderer, in a canvas on its Intel page. The ship carries only that weapon, can't be hit, and flies itself into
// reach of the nearest target while rounds of targets come from every side; drag in the picture to fly it yourself. A special
// fires every few seconds instead of waiting for its charge. Changing the level or the targets' armour keeps the
// flight going (the guns change on the spot), so an upgrade shows as it happens; the energy and enemy-fire
// options start a new flight. It also measures the damage actually dealt, against the weapon's sums.
// Runs its own frame loop only while the page is shown; free() lets go of the canvas's sprites.
import { Renderer } from "./render.js";
import { World, DT } from "../engine.js";
import { W, H, CONFIG } from "../config.js";
import { rangeShip, rangeLevelFor, armourFor, rangeAim, rangeEase, asRange } from "../armoury.js";

/** Seconds between a special going off in the range. */
export const SPECIAL_EVERY = 4;
/** Seconds the measured damage is averaged over. */
const WINDOW = 5;
/** Seconds the range runs before it's shown, so the first targets are already there. */
const PRE = 2.2;
/** How long after a drag the ship takes the wheel again. */
const HANDS_OFF = 1.5;

export class FiringRange extends Renderer {
  constructor(canvas) {
    super(canvas);
    this.raf = 0; this.o = null; this.world = null;
    this.drag = null; this.handsOff = 0; this.cw = 0; this.ch = 0;
    this.buckets = new Float64Array(WINDOW + 1); this.sec = -1; this.dealt = 0; this.onMeasure = null;
    canvas.addEventListener("pointerdown", (e) => { canvas.setPointerCapture?.(e.pointerId); this.point(e); });
    canvas.addEventListener("pointermove", (e) => { if (this.drag) this.point(e); });
    const up = () => { if (this.drag) { this.drag = null; this.handsOff = HANDS_OFF; } };
    canvas.addEventListener("pointerup", up);
    canvas.addEventListener("pointercancel", up);
  }
  /** The finger, in field units; the ship flies a little above it so the finger never covers it. */
  point(e) {
    const r = this.cv.getBoundingClientRect(), p = this.toField(e.clientX - r.left, e.clientY - r.top);
    this.drag = { x: p.x, y: p.y - 34 };
  }

  /** Show weapon o.id at level o.lv. o: { id, lv, ground (a level whose ground it flies over), fire (targets fire
   *  back), armour ("fixed" | "level"), energy ("free": as much as it wants | "own": the ship `own`'s generator),
   *  own (the player's ship) }. A new weapon, ground, energy or fire starts a new flight; the level and the armour
   *  change the flight that's going. */
  show(o) {
    const was = this.o;
    this.o = { ...o };
    const fresh = !this.world || !was || was.id !== o.id || was.ground !== o.ground || was.fire !== o.fire || was.energy !== o.energy;
    if (fresh) this.fly();
    else if (was.lv !== o.lv || was.armour !== o.armour) this.retune();
    this.fit();
    if (!this.raf) { this.last = performance.now() / 1000; this.raf = requestAnimationFrame((ts) => this.tick(ts)); }
  }
  /** A new flight. */
  fly() {
    const o = this.o;
    const level = rangeLevelFor(o.ground, o.id, { fire: o.fire, armour: armourFor(o.armour, o.lv) });
    const w = new World({ level, ship: rangeShip(o.id, o.lv, o.energy === "own" ? o.own : null), god: true, seed: 7 });
    asRange(w, o.energy === "own");
    // Count the damage that lands: what each hit takes off a target's hit points (not what's left over).
    const hurt = w.damage;
    w.damage = (t, dmg) => {
      const before = t.alive ? Math.max(0, t.hp) : 0, r = hurt.call(w, t, dmg);
      this.dealt += before - (t.alive ? Math.max(0, t.hp) : 0);
      return r;
    };
    this.world = w;
    this.special = PRE + 1; // the first one a second after the range shows
    // No fly-in: the ship is in place, and the first targets are already on the screen.
    w.status = "play"; w.ship.y = CONFIG.ship.startY; this.aim = null;
    for (let k = 0; k < PRE * 60; k++) this.step(true);
    this.buckets.fill(0); this.sec = -1; this.dealt = 0; this.blocks = 0; this.kills0 = w.kills;
    this.setLevel(o.ground);
    this.acc = 0;
  }
  /** The same flight with the weapon at another level, or the targets' armour changed (for targets yet to come). */
  retune() {
    const o = this.o, w = this.world, L = o.lv;
    for (const m of w.mounts) m.base = L;
    if (w.stats.special) w.stats.special.lv = L;
    if (w.guard.L) w.guard.L = L;
    if (w.guard.R) w.guard.R = L;
    for (const k of ["front", "second", "podL", "podR"]) if (w.stats[k]) w.stats[k].lv = L;
    w.level.hp = +armourFor(o.armour, L).toFixed(3);
    this.buckets.fill(0); this.sec = -1;
  }
  /** Damage per second that landed over the last few seconds, and how many targets went down. */
  get measured() {
    const w = this.world;
    if (!w) return { dps: 0, kills: 0, blocks: 0, t: 0 };
    const now = Math.floor(w.t);
    let sum = 0, n = 0;
    for (let k = 1; k <= WINDOW; k++) { const s = now - k; if (s < 0 || s < this.since) break; sum += this.buckets[s % (WINDOW + 1)]; n++; }
    return { dps: n ? sum / n : 0, kills: w.kills - this.kills0, blocks: this.blocks, t: n };
  }

  stop() {
    if (this.raf) cancelAnimationFrame(this.raf);
    this.raf = 0;
  }
  free() {
    this.stop();
    this.world = null; this.o = null;
    this.sprites.free(); this.terrain = null; this.level = null;
  }
  /** Size the field to the canvas's box (not the window's, as the game does). */
  fit() {
    const cw = Math.max(1, this.cv.clientWidth), ch = Math.max(1, this.cv.clientHeight);
    if (cw === this.cw && ch === this.ch && this.sprites.scale) return;
    this.cw = cw; this.ch = ch;
    this.resize();
  }
  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), cw = Math.max(1, this.cv.clientWidth), ch = Math.max(1, this.cv.clientHeight);
    this.dpr = dpr;
    this.cv.width = Math.round(cw * dpr); this.cv.height = Math.round(ch * dpr);
    const s = Math.min(cw / W, ch / H), fw = W * s, fh = H * s;
    this.field = { x: Math.round((cw - fw) / 2), y: Math.round((ch - fh) / 2), w: fw, h: fh, s };
    const px = Math.round(s * dpr * 4) / 4;
    this.sprites.build(px);
    if (this.terrain) this.terrain.setScale(px);
    this.buildFrame();
    this.buildCloud(px);
  }

  /** The input of one step: the finger, or the ship on its own (aimAt, eased). A special goes off every few
   *  seconds. */
  input() {
    const w = this.world;
    if (this.handsOff > 0) this.handsOff -= DT;
    let p = this.drag;
    if (p) this.aim = { x: w.ship.x, y: w.ship.y };
    else if (this.handsOff > 0) p = { x: w.ship.x, y: w.ship.y };
    else {
      const want = rangeAim(w, this.o.id), a = this.aim || (this.aim = { x: w.ship.x, y: w.ship.y }), k = Math.min(1, DT * rangeEase(this.o.id));
      a.x += (want.x - a.x) * k; a.y += (want.y - a.y) * k;
      p = a;
    }
    let special = false;
    if (w.stats.special && w.status === "play") {
      this.special -= DT;
      if (this.special <= 0) { this.special = SPECIAL_EVERY; w.ship.charge = 1; special = true; }
    }
    return { tx: Math.max(0, Math.min(W, p.x)), ty: Math.max(0, Math.min(H, p.y)), dx: 0, dy: 0, special };
  }
  /** One 1/60 s step. quiet: before the range is shown (nothing measured, no events for the picture). */
  step(quiet = false) {
    const w = this.world, s = Math.floor(w.t);
    if (quiet) { w.step(this.input()); w.events.length = 0; return; }
    if (s !== this.sec) {
      if (this.sec < 0) this.since = s + 1; // a second already under way doesn't count
      for (let k = this.sec + 1; k <= s; k++) if (k >= 0) this.buckets[k % (WINDOW + 1)] = 0;
      this.sec = s;
    }
    this.dealt = 0;
    w.step(this.input());
    this.buckets[s % (WINDOW + 1)] += this.dealt;
    for (const e of w.events) if (e.type === "block") this.blocks++;
    this.onEvents(w.events);
    w.events.length = 0;
    // The end of the ground (about 18 minutes): round again.
    if (w.over || w.status === "won" || w.scroll > w.level.length - 300) this.fly();
  }
  tick(ts) {
    this.raf = 0;
    if (!this.o || !this.cv.isConnected) return;
    if (this.cv.clientWidth !== this.cw || this.cv.clientHeight !== this.ch) this.fit();
    const now = ts / 1000, dt = Math.min(0.1, Math.max(0, now - (this.last || now)));
    this.last = now;
    this.acc += dt;
    let n = 0;
    while (this.acc >= DT && n < 6) { this.step(); this.acc -= DT; n++; }
    if (n >= 6) this.acc = 0;
    this.draw(this.world, dt, {});
    if (this.onMeasure) this.onMeasure(this.measured);
    this.raf = requestAnimationFrame((t) => this.tick(t));
  }
}
