// Intel's picture of one unit (src/intel.js): moving, with the game's own drawing code (Renderer.drawGround and
// drawAir), so what Intel shows is what the game shows, code drawings and Blender sprites alike. Two views:
//   close  large, on a blueprint grid, with the hit circle dashed (art may stick out a little, not a lot)
//   real   exactly as many pixels per unit as the game uses on this screen, on a region's ground, with your ship
//          next to it for scale
// Guns follow a target that swings to and fro below the unit, a SAM site warns and fires in its own rhythm,
// rotors and dishes turn. Also small still pictures for the list (thumb). Runs its own frame loop only while a
// page is shown; free() lets go of every canvas.
import { Renderer } from "./render.js";
import { Terrain } from "./background.js";
import { Sprites } from "./sprites.js";
import { ENEMIES, W, H } from "../config.js";
import { railAt, railX, coastAt, seaWidth } from "../track.js";
import { waterX } from "../levels/ice.js";

const TAU = Math.PI * 2;
/** Sprites bigger than this (the bosses) aren't built here; the zeppelin (146 units long) is. */
const BIG = 150;
/** Where the unit stands on the screen in the real-size view (field units; the ground is scrolled to fit). */
const REAL = { x: 170, y: 300 };
/** Ground a unit on land keeps clear of. */
const WET = ["river", "lake", "coast", "lead", "dam"];
/** A place on a ground level where unit `id` belongs: { m (map position), x }. A train on the railway, a gunboat
 *  on open sea, an icebreaker on a lead of open water, anything else on dry land. Where the ground has no such
 *  place (a train over the desert), somewhere on land. */
function spot(level, id) {
  const F = level.map.features, seed = level.seed || 1, D = ENEMIES[id];
  const land = (m) => !F.some((f) => WET.includes(f.type) && f.from - 90 < m && f.to + 90 > m);
  for (let m = 500; m < 30000; m += 40) {
    if (D.rail) { const f = railAt(F, m); if (f && m > f.from + 200 && m < f.to - 200) return { m, x: railX(seed, f, m) }; }
    else if (D.sea) { const f = coastAt(seed, F, m), w = f ? seaWidth(seed, f, m) : 0; if (w > 60) return { m, x: f.side === "left" ? w * 0.55 : W - w * 0.55 }; }
    else if (D.water) { const x = waterX(F, seed, m); if (x != null) return { m, x }; }
    else if (land(m)) return { m, x: REAL.x };
  }
  for (let m = 500; m < 30000; m += 40) if (land(m)) return { m, x: REAL.x };
  return { m: 900, x: REAL.x };
}

/** Does a unit draw as an aircraft (a plane or helicopter of an army base flies once it's up). */
const flies = (id) => !ENEMIES[id].ground || !!ENEMIES[id].takeoff;
/** Which way a unit faces on the page: aircraft nose down, at you (as in the game); trains down the line; boats
 *  up the water; anything else that drives to the right; buildings as they stand. */
function heading(id) {
  const D = ENEMIES[id];
  if (flies(id) || D.rail) return Math.PI / 2;
  if (D.sea || D.water) return -Math.PI / 2;
  return D.speed || D.drive || D.hover ? 0 : Math.PI / 2;
}
/** The fields the renderer reads from an enemy, for one that only poses. */
function pretend(id) {
  const D = ENEMIES[id];
  return {
    id: 7, type: id, def: D, x: 0, y: 0, r: D.r, long: D.long || 0, ang: heading(id), gun: Math.PI / 2, guns: D.fire ? [1] : [],
    warn: false, fired: 9, lift: 1, ph: 1, flash: 0, ground: !flies(id), lead: D.water ? {} : null, hp: 1, max: 1,
  };
}
/** A gondola hangs below its cable: drawn 9 units lower than where it is. */
const DROP = { gondola: 9 };

export class Specimen extends Renderer {
  constructor(canvas) {
    super(canvas);
    this.small = new Sprites(); // for the list's still pictures
    this.page = null; this.raf = 0;
    this.groundLevel = null; this.e = null;
  }

  /** Show unit `id`. o: { view: "close" | "real", ground (a level whose ground the real view shows), scale (the
   *  game's css px per field unit), dark (not met yet: a dark shape only) }. */
  show(id, o) {
    this.page = { id, ...o };
    this.e = pretend(id);
    if (o.view === "real" && o.ground && this.groundLevel !== o.ground) {
      this.groundLevel = o.ground;
      this.terrain = new Terrain(o.ground);
    }
    if (o.view === "real" && o.ground) this.at = spot(o.ground, id);
    this.fit();
    if (!this.raf) this.raf = requestAnimationFrame((ts) => this.tick(ts));
  }
  /** Stop the frame loop (back to the list). */
  stop() {
    if (this.raf) cancelAnimationFrame(this.raf);
    this.raf = 0; this.page = null;
  }
  /** Stop, and let go of every canvas (Intel closes). */
  free() {
    this.stop();
    this.sprites.free(); this.small.free();
    this.terrain = null; this.groundLevel = null;
  }
  /** Size the canvas to its box and build the sprites for the view. */
  fit() {
    const cv = this.cv, p = this.page, dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cw = Math.max(1, cv.clientWidth), ch = Math.max(1, cv.clientHeight);
    this.dpr = dpr; this.cw = cw; this.ch = ch;
    if (cv.width !== Math.round(cw * dpr) || cv.height !== Math.round(ch * dpr)) { cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr); }
    if (p.view === "real") {
      this.z = p.scale;
      this.sprites.build(Math.round(p.scale * dpr * 4) / 4, BIG);
      if (this.terrain) this.terrain.setScale(this.sprites.scale);
    } else {
      // Large enough to fill most of the box, sprites drawn at that size (so they stay sharp).
      if (!this.sprites.scale) this.sprites.build(4, BIG);
      const ext = this.extent(this.sprites);
      this.z = Math.min((cw * 0.4) / ext.w, (ch * 0.4) / ext.h, 9);
      this.sprites.build(Math.min(18, Math.round(this.z * dpr * 2) / 2), BIG);
    }
  }
  /** Half the size of what a unit draws, in units (its body, a rotor, a gondola's drop). */
  extent(S) {
    const id = this.page.id, D = ENEMIES[id], sp = S.get(D.shape);
    let w = sp ? sp.w / 2 : D.r, h = sp ? sp.h / 2 : D.r;
    if (D.rotor) { const R = 17 * D.rotor; w = Math.max(w, R); h = Math.max(h, R); }
    const turned = Math.abs(Math.sin(heading(id))) > 0.5 && !flies(id) && (D.rail || D.sea || D.water);
    if (turned) [w, h] = [h, w];
    return { w: Math.max(w, D.r), h: Math.max(h, D.r + (D.long || 0)) + (DROP[id] || 0) };
  }

  tick(ts) {
    this.raf = 0;
    if (!this.page || !this.cv.isConnected) return;
    if (this.cv.clientWidth !== this.cw || this.cv.clientHeight !== this.ch) this.fit();
    this.paint(ts / 1000);
    this.raf = requestAnimationFrame((t) => this.tick(t));
  }

  /** What the unit does at time t: its gun follows a target swinging below it; a SAM site warns, then fires. */
  pose(e, t, x, y) {
    const D = e.def;
    e.x = x; e.y = y - (DROP[e.type] || 0);
    const tx = x + Math.cos(t * 0.7) * 70, ty = y + 90 + Math.sin(t * 1.1) * 15;
    e.gun = Math.atan2(ty - y, tx - x);
    if (D.launcher) {
      const T = D.launcher.every, ph = t % T;
      e.warn = ph > T - D.launcher.warn; e.fired = ph;
    }
  }
  drawUnit(e, t) {
    if (e.ground) this.drawGround(e, t);
    else { this.airShadow(e); this.drawAir(e, t, false); }
  }

  paint(t) {
    const p = this.page, c = this.ctx, d = this.dpr, cw = this.cw * d, ch = this.ch * d, e = this.e;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, cw, ch);
    if (p.view === "real") {
      const P = this.z * d, at = this.at || { m: 900, x: REAL.x }, x = at.x;
      // Centred on the unit, but never past the field's edge (a boat close to the side).
      const half = cw / P / 2, cx = half >= W / 2 ? W / 2 : Math.max(half, Math.min(W - half, x));
      c.fillStyle = "#0b0e14"; c.fillRect(0, 0, cw, ch);
      c.setTransform(P, 0, 0, P, cw / 2 - cx * P, ch / 2 - REAL.y * P);
      // The ground scrolled so that map position at.m is at REAL.y on the screen.
      if (this.terrain) { c.save(); c.beginPath(); c.rect(0, -1000, W, 3000); c.clip(); this.terrain.draw(c, at.m - (H - REAL.y)); c.restore(); }
      this.pose(e, t, x, REAL.y);
      if (p.dark) this.dark(() => this.drawUnit(e, t)); else this.drawUnit(e, t);
      // Your ship, for scale: to the side and below, where you'd be.
      const sx = x + (x < W / 2 ? 78 : -78), sy = REAL.y + 62;
      this.shadow("ship0", sx + 11, sy + 16, 0);
      this.stamp("ship0", sx, sy, 0);
      return;
    }
    // Close up: the unit first (on a clear canvas, so a dark shape stays a shape), then the blueprint behind it.
    const P = this.z * d;
    c.setTransform(P, 0, 0, P, cw / 2, ch / 2);
    this.pose(e, t, 0, 0);
    if (p.dark) this.dark(() => this.drawUnit(e, t)); else this.drawUnit(e, t);
    // The hit circle over it, then the blueprint behind everything.
    c.setLineDash([4 / this.z, 4 / this.z]); c.lineWidth = 1.5 / this.z; c.strokeStyle = "rgba(95,225,255,.75)";
    const L = e.long, y0 = -(DROP[e.type] || 0); // a long one's hit box is a capsule
    c.beginPath(); c.arc(0, y0 - L, e.r, Math.PI, TAU); c.arc(0, y0 + L, e.r, 0, Math.PI); c.closePath(); c.stroke();
    c.setLineDash([]);
    c.globalCompositeOperation = "destination-over";
    c.setTransform(1, 0, 0, 1, 0, 0);
    this.grid(c, cw, ch, P);
    c.globalCompositeOperation = "source-over";
  }
  /** The blueprint: lines every 10 units from the middle, every 50 a little brighter, on deep blue. */
  grid(c, cw, ch, P) {
    for (const [step, a] of [[10, 0.07], [50, 0.16]]) {
      c.strokeStyle = `rgba(150,200,255,${a})`; c.lineWidth = 1;
      c.beginPath();
      const s = step * P, ox = (cw / 2) % s, oy = (ch / 2) % s;
      for (let x = ox; x < cw; x += s) { c.moveTo(Math.round(x) + 0.5, 0); c.lineTo(Math.round(x) + 0.5, ch); }
      for (let y = oy; y < ch; y += s) { c.moveTo(0, Math.round(y) + 0.5); c.lineTo(cw, Math.round(y) + 0.5); }
      c.stroke();
    }
    const g = c.createRadialGradient(cw / 2, ch / 2, 0, cw / 2, ch / 2, Math.max(cw, ch) * 0.7);
    g.addColorStop(0, "#173150"); g.addColorStop(1, "#0a1424");
    c.fillStyle = g; c.fillRect(0, 0, cw, ch);
  }
  /** Draw, then turn what was drawn into a dark shape (a unit not met yet). Only on its own layer. */
  dark(fn) {
    const c = this.ctx, cv = document.createElement("canvas");
    cv.width = this.cv.width; cv.height = this.cv.height;
    const was = this.ctx, m = c.getTransform();
    this.ctx = cv.getContext("2d"); this.ctx.setTransform(m);
    fn();
    this.ctx.setTransform(1, 0, 0, 1, 0, 0);
    this.ctx.globalCompositeOperation = "source-in";
    this.ctx.fillStyle = "rgba(6,10,18,.92)"; this.ctx.fillRect(0, 0, cv.width, cv.height);
    this.ctx = was;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(cv, 0, 0); c.restore();
  }

  /** A still picture of unit `id` in a small canvas (the list), fitted to its box. */
  thumb(id, canvas, dark = false) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), cw = canvas.clientWidth || 52, ch = canvas.clientHeight || 52;
    canvas.width = Math.round(cw * dpr); canvas.height = Math.round(ch * dpr);
    this.small.build(4 * dpr, BIG);
    const was = { ctx: this.ctx, sprites: this.sprites, page: this.page, cv: this.cv };
    this.ctx = canvas.getContext("2d"); this.sprites = this.small; this.page = { id }; this.cv = canvas;
    const ext = this.extent(this.small), z = Math.min((cw * 0.44) / ext.w, (ch * 0.44) / ext.h, 3.2), P = z * dpr;
    const e = pretend(id);
    this.ctx.setTransform(P, 0, 0, P, canvas.width / 2, canvas.height / 2);
    this.pose(e, 0.6, 0, 0);
    if (dark) this.dark(() => this.drawUnit(e, 0.6)); else this.drawUnit(e, 0.6);
    Object.assign(this, was);
  }
}
