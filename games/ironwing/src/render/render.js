// Draws a World onto the canvas. The field is 360 × 640 units, scaled to fit the space below the HUD and
// centred; on wider or taller screens the rest is the hangar frame, never more playfield, so everyone sees
// the same field. Order, bottom to top: ground (with wrecks and craters painted in), ground enemies, missile
// smoke and launch dust, shadows, the boss, air enemies, pickups, the
// ship's shots, the ship, clouds, the region's weather (snow), sparks, enemy bullets (always on top, always
// readable), the hit dot.
import { W, H, PARTS, CONFIG } from "../config.js";
import { Sprites } from "./sprites.js";
import { Terrain } from "./background.js";
import { weatherOf } from "./regions/index.js";

const TAU = Math.PI * 2;
/** What a bullet with a `look` (a unit's `shot` in config.js: its real weapon) is drawn as. A missile or rocket: its
 *  sprite (nose up), how big its glow and flame are, and where its nozzle is (units behind its middle). A tracer: one
 *  glowing sprite by calibre (sprites.js), its bright head `head` units above the sprite's middle, on the bullet;
 *  `hide`: the first units of its flight aren't drawn, while the round is still inside the barrel (a turret's gun
 *  is longer than the distance from the vehicle's middle, where the bullet starts). */
const LOOKS = {
  pl10: { sprite: "pl10", scale: 1, tail: 5.1 },     // the J-20's PL-10 missile
  hydra: { sprite: "hydra", scale: 0.7, tail: 3.7 },  // the helicopters' Hydra 70 rocket
  s8: { sprite: "s8", scale: 0.75, tail: 4.3 },       // the Mi-26's S-8 80 mm rocket
  gau22: { sprite: "tracer", tracer: true, head: 4.2 }, // the F-35A's 25 mm cannon round
  gau23: { sprite: "tracer", tracer: true, head: 4.2 }, // the AC-130's 30 mm cannon round
  gsh30: { sprite: "tracer", tracer: true, head: 4.2 }, // the Su-57's 30 mm GSh-30-1
  gsh23: { sprite: "tracer", tracer: true, head: 4.2 }, // the Mi-26's 23 mm gun pods
  zu23: { sprite: "tracer", tracer: true, head: 4.2, hide: 9 },   // the train's ZU-23-2
  zu23n: { sprite: "tracer", tracer: true, head: 4.2, hide: 14 }, // the gun nest's ZU-23-2, drawn larger
  "2a42": { sprite: "tracer", tracer: true, head: 4.2, hide: 13 }, // the BMP-2 turret's 30 mm on the train
  m2: { sprite: "tracerS", tracer: true, head: 3.2, hide: 4 },    // the Griffon's 12.7 mm machine gun
  pkm: { sprite: "tracerS", tracer: true, head: 3.2 },            // the gondola's machine gun, the zeppelin's
  l70: { sprite: "tracerM", tracer: true, head: 5.5 },            // the zeppelin's broadsides, 40 mm
  kpvt: { sprite: "tracerS", tracer: true, head: 3.2, hide: 12 }, // the bunker's BTR-80 turret, 14.5 mm
  d56t: { sprite: "tracerM", tracer: true, head: 5.5, hide: 6 },  // the Shmel's PT-76 turret, 76 mm
  ak176: { sprite: "tracerM", tracer: true, head: 5.5 },          // the icebreaker's 76 mm guns
  m256: { sprite: "tracerL", tracer: true, head: 9, hide: 18 },   // the Abrams' 120 mm
  rh120: { sprite: "tracerL", tracer: true, head: 9, hide: 18 },  // the Leopard 2's 120 mm
};
/** Muzzle flashes: where a vehicle's gun ends (units from its turret ring, as measured on the Blender turrets) and
 *  how big its flash is. A flash shows for FLASH seconds after a volley (patterns.js `g.shot`). */
const MUZZLES = {
  tank: [19.5, 1.25], tunneltank: [19.5, 1.25], hover: [5.4, 0.45], loco: [11, 0.7], gunwagon: [14.5, 0.75],
  gunboat: [7.6, 0.9], icebreaker: [8.7, 0.9],
  turret: [16.5, 0.8], bunker: [14.4, 0.6], // the gun nest's ZU-23-2 and the bunker's KPVT (Blender, and their code drawings)
  gondola: [11.2, 0.45], // the game's barrel sprite
  dart: [2.6, 10, 0.5], jet: [-3.2, 8, 0.5], // aircraft: [x, y] on the sprite (nose down), size
  zeppelin: [0, 62.5, 0.4], // the machine gun on its nose; its broadsides flash at the ports (drawAir)
};
const FLASH = 0.07;
/** Your own shots that aren't plain rounds: a missile or rocket from Blender with its flame and smoke trail, as the
 *  enemy's but without the red-pink glow. scale: of the sprite; tail: where its nozzle is (units behind its middle). */
const SHOTS = {
  missile: { sprite: "missile", scale: 1, tail: 6.6 },
  swarm: { sprite: "missile", scale: 0.7, tail: 4.6 },
  rocket: { sprite: "rocket", scale: 1, tail: 5 },
};
/** A helicopter's main rotor sprite: "rotor" (four blades), "rotor5", "rotor8". */
/** Vehicles whose gun turns on a turret of its own: [its sprite, where its ring is: units ahead of the hull's
 *  middle along its heading (two for the icebreaker's two guns)]. The places match the Blender models. */
const TURRETS = {
  tank: ["tankT", -1], tunneltank: ["ttankT", -3.5], samtruck: ["samtruckR", 0], hover: ["hoverT", 2.35],
  loco: ["locoT", 7.2], gunwagon: ["gunwagonT", 0], gunboat: ["gunboatT", 13.6], icebreaker: ["icebreakerT", 22.3, -8.7],
  turret: ["turretT", 0], bunker: ["bunkerT", 0], // buildings: the gun nest's ZU-23-2, the bunker's BTR-80 turret
};
const rotorOf = (D) => (D.blades && D.blades !== 4 ? "rotor" + D.blades : "rotor");
const SPARK = ["255,236,170", "120,110,100", "", "140,235,255", "255,120,190", "210,210,215"];
/** The dust a SAM launch kicks up, in the colour of the region's ground. */
const DUST = { sahara: "236,212,160", europe: "152,122,90", mountains: "176,170,162", northpole: "238,242,248" };

export class Renderer {
  constructor(canvas) {
    this.cv = canvas;
    this.ctx = canvas.getContext("2d");
    this.sprites = new Sprites();
    this.terrain = null; this.level = null; this.now = 0;
    this.top = 0; this.bottom = 0;           // css px kept free above and below the field
    this.field = { x: 0, y: 0, w: 0, h: 0, s: 1 };
    this.dpr = 1;
    this.frame = null;
    this.reduceMotion = false;
    this.shake = 0; this.flash = 0; this.warn = []; this.banner = null;
    this.clouds = Array.from({ length: 7 }, (_, i) => ({ x: (i * 137) % W, y: (i * 251) % (H + 300) - 150, r: 50 + ((i * 53) % 60), a: 0.12 + ((i * 7) % 5) * 0.03 }));
    this.cloudCv = null;
    this.puffs = new Map(); this.puffPx = 0; // soft round puffs for smoke and dust, one per colour
    // Snowflakes: fixed places, sizes and speeds; where they are is a function of the world's time.
    this.flakes = Array.from({ length: 64 }, (_, i) => ({
      x: (i * 97.3) % W, y: (i * 151.7) % H, v: 34 + ((i * 37) % 30), sway: 4 + ((i * 13) % 10), f: 0.6 + ((i * 7) % 9) * 0.12, r: 0.9 + ((i * 29) % 13) * 0.11, a: 0.45 + ((i * 17) % 7) * 0.05,
    }));
  }

  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cw = window.innerWidth, ch = window.innerHeight;
    this.dpr = dpr;
    this.cv.width = Math.round(cw * dpr); this.cv.height = Math.round(ch * dpr);
    const availH = Math.max(100, ch - this.top - this.bottom);
    const s = Math.min(cw / W, availH / H);
    const fw = W * s, fh = H * s;
    this.field = { x: Math.round((cw - fw) / 2), y: Math.round(this.top + (availH - fh) / 2), w: fw, h: fh, s };
    const px = Math.round(s * dpr * 4) / 4; // sprites are rebuilt only when this changes
    this.sprites.build(px);
    if (this.terrain) this.terrain.setScale(px);
    this.buildFrame();
    this.buildCloud(px);
  }
  setLevel(level) {
    if (this.level === level && this.terrain) return;
    this.level = level;
    this.terrain = new Terrain(level);
    this.terrain.setScale(this.sprites.scale);
  }
  /** A page point → field units. */
  toField(cx, cy) { const f = this.field; return { x: (cx - f.x) / f.s, y: (cy - f.y) / f.s }; }
  toPage(x, y) { const f = this.field; return { x: f.x + x * f.s, y: f.y + y * f.s }; }

  /** The hangar frame around the field, drawn once per size. */
  buildFrame() {
    const cv = this.frame || document.createElement("canvas");
    this.frame = cv;
    cv.width = this.cv.width; cv.height = this.cv.height;
    const c = cv.getContext("2d"), d = this.dpr, f = this.field;
    const g = c.createLinearGradient(0, 0, cv.width, cv.height);
    g.addColorStop(0, "#2a3140"); g.addColorStop(1, "#11151d");
    c.fillStyle = g; c.fillRect(0, 0, cv.width, cv.height);
    // Panels and rivets
    c.strokeStyle = "rgba(255,255,255,.05)"; c.lineWidth = d;
    for (let x = 0; x < cv.width; x += 64 * d) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, cv.height); c.stroke(); }
    for (let y = 0; y < cv.height; y += 96 * d) { c.beginPath(); c.moveTo(0, y); c.lineTo(cv.width, y); c.stroke(); }
    c.fillStyle = "rgba(255,255,255,.08)";
    for (let x = 8 * d; x < cv.width; x += 64 * d) for (let y = 8 * d; y < cv.height; y += 96 * d) { c.beginPath(); c.arc(x, y, 1.6 * d, 0, TAU); c.fill(); }
    // The window onto the field: a bevelled edge, then cut out.
    const fx = f.x * d, fy = f.y * d, fw = f.w * d, fh = f.h * d;
    c.fillStyle = "#0b0e14"; c.fillRect(fx - 4 * d, fy - 4 * d, fw + 8 * d, fh + 8 * d);
    c.fillStyle = "#e2b83a";
    if (f.x > 8) for (let y = fy; y < fy + fh; y += 24 * d) { c.fillRect(fx - 4 * d, y, 2 * d, 12 * d); c.fillRect(fx + fw + 2 * d, y, 2 * d, 12 * d); }
    c.clearRect(fx, fy, fw, fh);
  }
  buildCloud(px) {
    const r = 64, cv = this.cloudCv || document.createElement("canvas");
    this.cloudCv = cv;
    cv.width = cv.height = Math.ceil(r * 2 * px);
    const c = cv.getContext("2d");
    c.setTransform(px, 0, 0, px, r * px, r * px);
    for (const [x, y, rr] of [[0, 0, 40], [-26, 8, 28], [24, 10, 30], [8, -18, 26], [-12, -12, 24]]) {
      const g = c.createRadialGradient(x, y, 0, x, y, rr);
      g.addColorStop(0, "rgba(255,255,255,.9)"); g.addColorStop(0.6, "rgba(255,255,255,.45)"); g.addColorStop(1, "rgba(255,255,255,0)");
      c.fillStyle = g; c.beginPath(); c.arc(x, y, rr, 0, TAU); c.fill();
    }
  }

  /** Things the world told us about this step. */
  onEvents(events) {
    for (const e of events) {
      if (e.type === "boom") this.shake = Math.max(this.shake, Math.min(10, e.size / 5));
      else if (e.type === "bossDown") { this.shake = 14; this.flash = 0.6; }
      else if (e.type === "lost") this.shake = 10;
      else if (e.type === "special") this.flash = Math.max(this.flash, 0.25);
      else if (e.type === "warn") this.warn.push({ x: e.x, t: 1.3 });
      else if (e.type === "launch") this.shake = Math.max(this.shake, 1.5);
      else if (e.type === "surface") this.shake = Math.max(this.shake, 9);
    }
  }
  /** A banner across the field (level name, warning): { title, sub, t, dur }. */
  showBanner(title, sub, dur = 2.4, kind = "") { this.banner = { title, sub, t: dur, dur, kind }; }

  draw(w, dt, opts = {}) {
    const c = this.ctx, d = this.dpr, f = this.field, S = this.sprites, P = f.s * d; // exact; sprites may be a little sharper or softer
    c.setTransform(1, 0, 0, 1, 0, 0);
    // Shake (off with reduce motion)
    let sx = 0, sy = 0;
    if (this.shake > 0) {
      if (!this.reduceMotion) { sx = (Math.random() - 0.5) * this.shake; sy = (Math.random() - 0.5) * this.shake; }
      this.shake = Math.max(0, this.shake - dt * 30);
    }
    c.save();
    c.beginPath(); c.rect(f.x * d, f.y * d, f.w * d, f.h * d); c.clip();
    c.setTransform(P, 0, 0, P, (f.x + sx) * d, (f.y + sy) * d);
    if (!w) { // behind the menus: the ground of the first level, and its clouds
      if (this.terrain) this.terrain.draw(c, opts.scroll || 900); else { c.fillStyle = "#c9a86a"; c.fillRect(-10, -10, W + 20, H + 20); }
      c.fillStyle = "rgba(8,10,16,.35)"; c.fillRect(-10, -10, W + 20, H + 20);
      c.restore(); this.drawFrame(); return;
    }
    const t = w.t;
    this.now = t; // the world's time, for muzzle flashes

    // What destroyed ground enemies left behind, painted into the ground once.
    if (this.decalWorld !== w) { this.decalWorld = w; this.decalN = 0; this.terrain.clearDecals(); }
    while (this.decalN < w.decals.length) this.terrain.addDecal(w.decals[this.decalN++]);
    this.terrain.draw(c, w.scroll);

    // Ground enemies
    const E = w.enemies;
    for (let i = 0; i < E.n; i++) {
      const e = E.items[i];
      if (e.ground) this.drawGround(e, t);
    }
    this.drawRadarLinks(w, t);
    this.drawSmoke(w);
    // Shadows of everything in the air
    const B = w.boss;
    if (B && !B.dead && !B.def.surface && !B.def.ground) this.shadow(B.def.shape, B.x + 18, B.y + 26, 0);
    for (let i = 0; i < E.n; i++) if (!E.items[i].ground) this.airShadow(E.items[i]);
    const s = w.ship;
    if (s.alive) this.shadow("ship" + Math.round(s.bank * 2), s.x + 11, s.y + 16, 0);

    // The boss (one that surfaces shows first as a dark shape under the ice, then rises out of the water)
    if (B && B.under) this.underIce(B, t);
    else if (B && !B.dead) {
      const rise = B.def.surface ? Math.min(1, (B.t / CONFIG.bossEnter - B.def.surface) / (1 - B.def.surface)) : 1;
      if (rise < 1) c.globalAlpha = 0.55 + 0.45 * rise;
      this.stamp(B.def.shape, B.x, B.y, 0);
      for (const p of B.parts) {
        if (!p.alive) { this.scorch(p.x, p.y, p.r); continue; }
        if (p.core) {
          const open = B.armorLeft === 0, pulse = 0.5 + 0.5 * Math.sin(t * (open ? 9 : 3));
          this.stamp("core", p.x, p.y, 0);
          c.globalCompositeOperation = "lighter";
          const g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * (open ? 1.2 : 0.8));
          g.addColorStop(0, open ? "rgba(255,240,180,1)" : "rgba(255,140,80,.6)");
          g.addColorStop(0.5, open ? `rgba(255,90,40,${0.6 + pulse * 0.4})` : "rgba(160,40,20,.4)");
          g.addColorStop(1, "rgba(0,0,0,0)");
          c.fillStyle = g; c.beginPath(); c.arc(p.x, p.y, p.r * 1.2, 0, TAU); c.fill();
          c.globalCompositeOperation = "source-over";
        } else {
          this.stamp(p.shape, p.x, p.y, 0);
          if (p.guns.length) this.stamp("bbarrel", p.x + Math.cos(p.ang) * 10, p.y + Math.sin(p.ang) * 10, p.ang);
          if (p.warn) this.warnRing(p.x, p.y, p.r, t);
        }
        if (p.flash > 0) this.flashAt(p.x, p.y, p.r);
      }
      c.globalAlpha = 1;
    }
    // Air enemies
    for (let i = 0; i < E.n; i++) if (!E.items[i].ground) this.drawAir(E.items[i], t);
    // Pickups
    const Pk = w.pickups;
    for (let i = 0; i < Pk.n; i++) {
      const p = Pk.items[i];
      const name = p.kind === "credit" ? (p.value > 5 ? "creditBig" : "credit") : p.kind;
      const bob = p.kind === "credit" ? Math.sin(t * 8 + i) * 0.25 : 0;
      this.stamp(name, p.x, p.y, bob, 1);
    }
    // The ship's shots
    c.globalCompositeOperation = "lighter";
    c.globalAlpha = 0.85;
    const Sh = w.shots;
    for (let i = 0; i < Sh.n; i++) {
      const o = Sh.items[i];
      if (SHOTS[o.kind]) continue;
      this.stamp(o.kind === "hunter" ? "hunterShot" : o.kind, o.x, o.y, Math.atan2(o.vy, o.vx) + Math.PI / 2);
    }
    c.globalAlpha = 1;
    c.globalCompositeOperation = "source-over";
    for (let i = 0; i < Sh.n; i++) { const o = Sh.items[i], L = SHOTS[o.kind]; if (L) this.drawOwnRocket(o, L, t); }

    // The ship, its pods and engine flames
    if (s.alive) this.drawShip(w, s, t);

    // Clouds, a bit faster than the ground
    if (this.cloudCv) {
      for (const cl of this.clouds) {
        const y = ((cl.y + w.scroll * 1.6) % (H + 300)) - 150;
        c.globalAlpha = cl.a;
        c.drawImage(this.cloudCv, cl.x - cl.r, y - cl.r, cl.r * 2, cl.r * 2);
      }
      c.globalAlpha = 1;
    }
    if (weatherOf(w.level.region) === "snow") this.snow(w, t);
    this.drawFx(w, t);
    // Enemy bullets, on top of everything
    const Bl = w.bullets;
    const orb = S.get("orb"), big = S.get("big"), dart = S.get("dartb");
    for (let i = 0; i < Bl.n; i++) {
      const b = Bl.items[i];
      if (b.look) { const L = LOOKS[b.look]; if (L.tracer) this.drawTracer(b, L); else this.drawRocket(b, L, t); }
      else if (b.kind === "dart") { c.save(); c.translate(b.x, b.y); c.rotate(Math.atan2(b.vy, b.vx)); c.drawImage(dart.cv, -dart.w / 2, -dart.h / 2, dart.w, dart.h); c.restore(); }
      else { const sp = b.kind === "big" ? big : orb; c.drawImage(sp.cv, b.x - sp.w / 2, b.y - sp.h / 2, sp.w, sp.h); }
    }
    // The hit dot: where you really are
    if (s.alive) {
      c.beginPath(); c.arc(s.x, s.y, s.hit + 1.3, 0, TAU); c.fillStyle = "rgba(10,14,24,.9)"; c.fill();
      c.beginPath(); c.arc(s.x, s.y, s.hit, 0, TAU); c.fillStyle = "#ffffff"; c.fill();
    }
    this.drawOverlays(w, dt, t, opts);
    c.restore();
    if (this.flash > 0) {
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.fillStyle = `rgba(255,250,235,${Math.min(0.7, this.flash) * (this.reduceMotion ? 0.3 : 1)})`;
      c.fillRect(f.x * d, f.y * d, f.w * d, f.h * d);
      this.flash = Math.max(0, this.flash - dt * 2);
    }
    this.drawFrame();
  }
  drawFrame() {
    const c = this.ctx;
    c.setTransform(1, 0, 0, 1, 0, 0);
    if (this.frame) c.drawImage(this.frame, 0, 0);
  }

  /** One enemy on the ground (also used by Intel's picture, render/specimen.js). */
  drawGround(e, t) {
    if (e.def.launcher) this.drawSam(e, t);
    else if (e.def.base) this.drawBasePart(e, t);
    else if (e.lead) this.drawBreaker(e, t);
    else if (e.def.hover) { this.vehicle("hover", e); this.turret(e); }
    else if (e.def.rail || e.def.sea) {
      // A train car follows the line; a gunboat sails up the coast with its wake behind it.
      if (e.def.sea) this.wake(e, t);
      this.vehicle(e.type, e);
      if (e.guns.length) this.turret(e);
    }
    else if (e.type === "radarpost") { this.stamp("radarpost", e.x, e.y, 0); this.stamp("radardish", e.x, e.y, t * 1.6 + e.id); }
    else if (e.type === "gondola") { this.shadow("gondola", e.x + 12, e.y + 26, 0); this.stamp("gondola", e.x, e.y + 9, 0); this.stamp("barrel", e.x + Math.cos(e.gun) * 4, e.y + 18 + Math.sin(e.gun) * 4, e.gun, 0.45); this.muzzle(e, e.x, e.y + 18, e.gun); } // hangs below the cable
    else if (e.type === "tunneltank" || e.type === "tank") { this.vehicle(e.def.shape, e); this.turret(e); }
    else if (TURRETS[e.type]) { this.stamp(e.type, e.x, e.y, 0); this.turret(e); } // a gun nest, a bunker
    else {
      this.stamp(e.type, e.x, e.y, 0);
      this.stamp("barrel", e.x + Math.cos(e.gun) * 9, e.y + Math.sin(e.gun) * 9, e.gun, 0.6);
      this.muzzle(e, e.x, e.y, e.gun);
    }
    if (e.flash > 0) this.flashAt(e.x, e.y, e.r);
  }
  /** The shadow of one enemy in the air. */
  airShadow(e) {
    const k = e.def.takeoff ? e.lift : 1; // a plane or helicopter just off the ground: its shadow still close by
    this.shadow(e.def.shape, e.x + 2 + 7 * k, e.y + 3 + 10 * k, e.ang - Math.PI / 2);
  }
  /** One enemy in the air. `bar`: show the health bar of a big one. */
  drawAir(e, t, bar = true) {
    const D = e.def, rot = D.facing === "down" ? 0 : e.ang - Math.PI / 2;
    if (D.missile) this.flame(e, t);
    this.stamp(D.shape, e.x, e.y, rot, D.takeoff ? 0.9 + 0.1 * e.lift : 1);
    // A main rotor turns on top, a big one slower; propellers (seen edge on) flicker where they are on the sprite.
    if (D.rotor) this.stamp(rotorOf(D), e.x, e.y, (t * 31) / D.rotor + e.id, D.rotor);
    if (D.props) {
      const c = this.ctx, cs = Math.cos(rot), sn = Math.sin(rot);
      c.globalAlpha = 0.65 + 0.35 * Math.sin(t * 83 + e.id);
      for (const [px, py, k] of D.props) this.stamp("prop", e.x + px * cs - py * sn, e.y + px * sn + py * cs, rot, k);
      c.globalAlpha = 1;
    }
    const M = MUZZLES[e.type];
    if (M && M.length > 2 && e.guns.length) { // an aircraft's gun: on its sprite, firing along its nose
      const cs = Math.cos(rot), sn = Math.sin(rot), k = e.guns.findIndex((g) => g.P && g.P.type !== "broadside");
      if (k >= 0) this.muzzle(e, e.x + M[0] * cs - M[1] * sn, e.y + M[0] * sn + M[1] * cs, rot + Math.PI / 2, k);
    }
    for (const g of e.guns) if (g.P && g.P.type === "broadside") this.broadside(e, g);
    if (e.flash > 0) {
      if (!e.long) this.flashAt(e.x, e.y, e.r);
      else { // a long one lights up along its hull, fainter (a whole white capsule would be a glare)
        const c = this.ctx, w = e.r * 0.8;
        c.globalCompositeOperation = "lighter"; c.fillStyle = "rgba(255,255,255,.3)";
        c.beginPath(); c.roundRect(e.x - w, e.y - e.long - w, 2 * w, 2 * (e.long + w), w); c.fill();
        c.globalCompositeOperation = "source-over";
      }
    }
    if (bar && (e.def.mini || e.long || e.type === "brute")) this.healthBar(e.x, e.y - e.r - (e.long || 0) - 6, e.r * 1.4, e.hp / e.max);
  }
  /** A broadside's muzzle flashes: at the port that fired last, out of both flanks (the zeppelin always faces down). */
  broadside(e, g) {
    const age = this.now - g.shot;
    if (age < 0 || age > FLASH) return;
    const P = g.P, y = e.y + P.ports[g.at], a = P.tilt + g.spin * P.sway, c = this.ctx;
    c.globalCompositeOperation = "lighter";
    c.globalAlpha = 1 - age / FLASH;
    const z = 0.6 * (1 + (age / FLASH) * 0.3);
    this.stamp("muzzle", e.x + P.side + Math.cos(a) * 7 * z, y + Math.sin(a) * 7 * z, a, z);
    this.stamp("muzzle", e.x - P.side - Math.cos(a) * 7 * z, y + Math.sin(a) * 7 * z, Math.PI - a, z);
    c.globalAlpha = 1;
    c.globalCompositeOperation = "source-over";
  }

  /** A cannon round (a bullet with a tracer `look`, see LOOKS): its glowing streak along its flight, the bright head
   *  on the bullet. */
  drawTracer(b, L) {
    if (L.hide && b.t * Math.hypot(b.vx, b.vy) < L.hide) return; // still in the barrel
    const sp = this.sprites.get(L.sprite), c = this.ctx;
    c.save(); c.translate(b.x, b.y); c.rotate(Math.atan2(b.vy, b.vx) + Math.PI / 2);
    c.drawImage(sp.cv, -sp.w / 2, -sp.h / 2 + L.head, sp.w, sp.h);
    c.restore();
  }
  /** A missile or rocket (a bullet with a `look`, see LOOKS): a red-pink glow under it (an enemy bullet, on any
   *  ground), its flame and smoke behind it (longer as it gets going, flickering), then the body, turned along its
   *  flight. Its hit box is still its bullet's, round its middle. */
  drawRocket(b, L, t) {
    const S = this.sprites, sp = S.get(L.sprite), fire = S.get("rocketfire"), halo = S.get("rocketglow");
    const c = this.ctx, k = Math.min(1, 0.35 + b.t * 1.6) * (0.9 + 0.1 * Math.sin(t * 47 + b.x)), z = L.scale;
    c.save(); c.translate(b.x, b.y); c.rotate(Math.atan2(b.vy, b.vx) + Math.PI / 2);
    c.drawImage(halo.cv, (-halo.w / 2) * z, (-halo.h / 2 + 1) * z, halo.w * z, halo.h * z);
    c.drawImage(fire.cv, (-fire.w / 2) * z, L.tail, fire.w * z, fire.h * k * z);
    c.drawImage(sp.cv, -sp.w / 2, -sp.h / 2, sp.w, sp.h);
    c.restore();
  }

  /** One of your missiles or rockets (SHOTS): its flame and smoke trail (longer as it gets going), then the body,
   *  turned along its flight. No glow: only enemy fire glows red-pink. */
  drawOwnRocket(o, L, t) {
    const S = this.sprites, sp = S.get(L.sprite), fire = S.get("rocketfire"), c = this.ctx, z = L.scale;
    const v = Math.hypot(o.vx, o.vy), k = Math.min(1.25, 0.45 + v / (o.vmax || v || 1)) * (0.9 + 0.1 * Math.sin(t * 47 + o.x));
    c.save(); c.translate(o.x, o.y); c.rotate(Math.atan2(o.vy, o.vx) + Math.PI / 2);
    c.globalCompositeOperation = "lighter"; c.globalAlpha = 0.8;
    c.drawImage(fire.cv, (-fire.w / 2) * z, L.tail, fire.w * z, fire.h * k * z * 1.2);
    c.globalCompositeOperation = "source-over"; c.globalAlpha = 1;
    c.drawImage(sp.cv, (-sp.w / 2) * z, (-sp.h / 2) * z, sp.w * z, sp.h * z);
    c.restore();
  }

  stamp(name, x, y, rot, scale = 1) {
    const sp = this.sprites.get(name);
    if (!sp) return;
    const c = this.ctx, w = sp.w * scale, h = sp.h * scale;
    if (!rot) { c.drawImage(sp.cv, x - w / 2, y - h / 2, w, h); return; }
    c.save(); c.translate(x, y); c.rotate(rot); c.drawImage(sp.cv, -w / 2, -h / 2, w, h); c.restore();
  }
  /** A vehicle's hull along its heading, on a shadow of its own just below and to the right (the light comes from
   *  the top left). */
  vehicle(name, e) {
    this.drop(name, e.x, e.y, e.ang, 1.1);
    this.stamp(name, e.x, e.y, e.ang);
  }
  /** A vehicle's turret (TURRETS): its own sprite on its ring, turned to the gun, with a small shadow on the hull.
   *  An icebreaker has two. */
  turret(e) {
    const T = TURRETS[e.type];
    if (!T) return;
    const [name, ...at] = T, ca = Math.cos(e.ang), sa = Math.sin(e.ang);
    at.forEach((d, k) => {
      const x = e.x + ca * d, y = e.y + sa * d;
      this.drop(name, x, y, e.gun, 0.8);
      this.stamp(name, x, y, e.gun);
      this.muzzle(e, x, y, e.gun, k);
    });
  }
  /** A gun's muzzle flash, for a few frames after its gun `k` fired: at its muzzle, `MUZZLES` units from (x, y) along
   *  `ang`. */
  muzzle(e, x, y, ang, k = 0) {
    const M = MUZZLES[e.type], g = e.guns[k] || e.guns[0];
    if (!M || !g) return;
    const age = this.now - g.shot;
    if (age < 0 || age > FLASH) return;
    const d = M.length > 2 ? 0 : M[0], z = M[M.length - 1], c = this.ctx;
    c.globalCompositeOperation = "lighter";
    c.globalAlpha = 1 - age / FLASH;
    this.stamp("muzzle", x + Math.cos(ang) * (d + 7 * z), y + Math.sin(ang) * (d + 7 * z), ang, z * (1 + (age / FLASH) * 0.3));
    c.globalAlpha = 1;
    c.globalCompositeOperation = "source-over";
  }
  /** A sprite's shadow close by (something on the ground, or a turret on its hull), `k` units down and right. */
  drop(name, x, y, rot, k) {
    const sp = this.sprites.get(name);
    if (!sp || !sp.shadow) return;
    const c = this.ctx, sh = sp.shadow;
    c.save(); c.translate(x + k, y + k * 1.3); if (rot) c.rotate(rot);
    c.drawImage(sh.cv, -sh.w / 2, -sh.h / 2, sh.w, sh.h);
    c.restore();
  }
  shadow(name, x, y, rot) {
    const sp = this.sprites.get(name);
    if (!sp || !sp.shadow) return;
    const c = this.ctx, sh = sp.shadow;
    c.save(); c.translate(x, y); if (rot) c.rotate(rot); c.scale(0.82, 0.82);
    c.drawImage(sh.cv, -sh.w / 2, -sh.h / 2, sh.w, sh.h);
    c.restore();
  }
  /** A SAM site: its pad (or truck), the rack turned towards the ship, and while it warns a blinking red light
   *  and a ring around it, so a launch never comes out of nowhere. */
  drawSam(e, t) {
    const c = this.ctx, two = e.def.launcher.n > 1;
    const full = e.fired > 1.3 ? "" : "E";
    if (e.type === "samtruck") { // its own launcher, turned on its ring (TURRETS)
      this.vehicle("samtruck", e);
      const d = TURRETS.samtruck[1], x = e.x + Math.cos(e.ang) * d, y = e.y + Math.sin(e.ang) * d;
      this.drop("samtruckR" + full, x, y, e.gun, 0.8);
      this.stamp("samtruckR" + full, x, y, e.gun);
    } else {
      this.stamp(e.type, e.x, e.y, 0);
      this.stamp((two ? "samrack2" : "samrack") + full, e.x + Math.cos(e.gun) * 3, e.y + Math.sin(e.gun) * 3, e.gun);
    }
    if (!e.warn) return;
    const on = Math.floor(t * 9) % 2 === 0, lx = e.x - Math.cos(e.gun) * 7, ly = e.y - Math.sin(e.gun) * 7;
    c.beginPath(); c.arc(e.x, e.y, e.r + 5 + (on ? 1.5 : 0), 0, TAU);
    c.strokeStyle = on ? "rgba(255,50,70,.95)" : "rgba(255,50,70,.45)"; c.lineWidth = 1.6; c.stroke();
    if (on) {
      c.globalCompositeOperation = "lighter";
      const g = c.createRadialGradient(lx, ly, 0, lx, ly, 6);
      g.addColorStop(0, "rgba(255,240,240,1)"); g.addColorStop(0.35, "rgba(255,40,60,.9)"); g.addColorStop(1, "rgba(255,0,30,0)");
      c.fillStyle = g; c.beginPath(); c.arc(lx, ly, 6, 0, TAU); c.fill();
      c.globalCompositeOperation = "source-over";
    }
  }
  /** What stands on an army base: fuel tanks, the radar (its dish turning), hangars, and planes and helicopters
   *  still on the ground (a helicopter's rotor spinning up as it lifts, a plane a little smaller until it flies). */
  drawBasePart(e, t) {
    const rot = e.ang - Math.PI / 2;
    switch (e.type) {
      case "radar": this.stamp("radar", e.x, e.y, 0); this.stamp("dish", e.x, e.y, t * 1.8 + e.id); break;
      case "hangar": this.stamp("hangar", e.x, e.y, rot); break;
      case "heli":
        this.stamp("heli", e.x, e.y, rot, 0.9 + 0.1 * e.lift);
        this.stamp(rotorOf(e.def), e.x, e.y, e.ph ? t * (12 + 20 * e.lift) + e.id : 0.6 + e.id, e.def.rotor * (e.ph ? 1 : 0.95));
        break;
      case "jet": case "parked": this.stamp("jet", e.x, e.y, rot, 0.9); break;
      default: this.stamp(e.def.shape, e.x, e.y, 0);
    }
  }
  /** A base's radar guides its SAM sites: a faint dashed line from the dish to each one while the radar stands,
   *  so shooting the radar first is a choice you can see. */
  drawRadarLinks(w, t) {
    const E = w.enemies, c = this.ctx;
    let any = false;
    for (let i = 0; i < E.n; i++) {
      const e = E.items[i];
      if (!e.alive || !e.def.launcher || !e.bid) continue;
      const R = w.radarOf(e.bid);
      if (!R) continue;
      if (!any) { any = true; c.save(); c.setLineDash([3, 4]); c.lineDashOffset = -t * 14; c.lineWidth = 1; c.strokeStyle = "rgba(120,225,255,.42)"; c.beginPath(); }
      c.moveTo(R.x, R.y); c.lineTo(e.x, e.y);
    }
    if (any) { c.stroke(); c.restore(); }
  }
  /** A boss's missile hatch about to fire: the same blinking red ring as a SAM site. */
  warnRing(x, y, r, t) {
    const c = this.ctx, on = Math.floor(t * 9) % 2 === 0;
    c.beginPath(); c.arc(x, y, r + 5 + (on ? 1.5 : 0), 0, TAU);
    c.strokeStyle = on ? "rgba(255,50,70,.95)" : "rgba(255,50,70,.45)"; c.lineWidth = 1.8; c.stroke();
  }
  /** An icebreaker: its wake in the lead behind it, the hull along its heading, two guns turned to the ship. */
  drawBreaker(e, t) {
    const c = this.ctx, a = e.ang, ca = Math.cos(a), sa = Math.sin(a);
    c.strokeStyle = "rgba(225,238,246,.5)"; c.lineWidth = 1.2;
    for (const s of [-1, 1]) {
      c.beginPath(); c.moveTo(e.x - ca * 30 - sa * s * 6, e.y - sa * 30 + ca * s * 6);
      c.lineTo(e.x - ca * 58 - sa * s * 15, e.y - sa * 58 + ca * s * 15); c.stroke();
    }
    this.vehicle("icebreaker", e);
    this.turret(e);
  }
  /** A boss still under the ice: a dark shape growing clearer, and the ice cracking above it. */
  underIce(B, t) {
    const c = this.ctx, sp = this.sprites.get(B.def.shape);
    if (!sp || !sp.shadow) return;
    const k = Math.min(1, B.t / (CONFIG.bossEnter * B.def.surface)), sh = sp.shadow;
    c.globalAlpha = 0.25 + 0.6 * k;
    c.drawImage(sh.cv, B.x - sh.w / 2, B.y - sh.h / 2, sh.w, sh.h);
    c.globalAlpha = 1;
    c.strokeStyle = `rgba(40,62,86,${0.2 + 0.5 * k})`; c.lineWidth = 1;
    c.beginPath();
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * TAU + 0.3, r0 = 10, r1 = 30 + k * (60 + (i % 3) * 30);
      c.moveTo(B.x + Math.cos(a) * r0, B.y + Math.sin(a) * r0 * 1.6);
      c.lineTo(B.x + Math.cos(a + 0.15) * r1 * 0.5, B.y + Math.sin(a + 0.15) * r1 * 0.8);
      c.lineTo(B.x + Math.cos(a) * r1, B.y + Math.sin(a) * r1 * 1.4);
    }
    c.stroke();
  }
  /** Snow falling over the field: small soft flakes, drifting, a little faster than the ice moves. Fewer and
   *  slower with reduce motion. Drawn below the sparks and the enemy bullets, so it never hides a bullet. */
  snow(w, t) {
    const c = this.ctx, img = this.puff("245,248,252"), slow = this.reduceMotion ? 0.4 : 1, n = this.reduceMotion ? 28 : this.flakes.length;
    for (let i = 0; i < n; i++) {
      const f = this.flakes[i];
      const y = (((f.y + t * f.v * slow + w.scroll * 0.35) % (H + 20)) + H + 20) % (H + 20) - 10;
      const x = (((f.x + Math.sin(t * f.f + i) * f.sway - t * 9 * slow) % (W + 20)) + W + 20) % (W + 20) - 10;
      const r = f.r * 2.2;
      c.globalAlpha = f.a;
      c.drawImage(img, x - r, y - r, r * 2, r * 2);
    }
    c.globalAlpha = 1;
  }
  /** A gunboat's wake: two pale lines spreading out behind it, and foam at its bow. */
  wake(e, t) {
    const c = this.ctx, a = e.ang, bx = Math.cos(a), by = Math.sin(a), nx = -by, ny = bx;
    const sp = this.sprites.get(e.type), L = sp ? sp.w / 2 : 17; // half the boat's length: the wake fits its size
    c.strokeStyle = "rgba(235,245,240,.5)"; c.lineWidth = 1.2;
    c.beginPath();
    for (const s of [-1, 1]) { c.moveTo(e.x - bx * L * 0.6 + nx * s * 4, e.y - by * L * 0.6 + ny * s * 4); c.lineTo(e.x - bx * (L * 0.6 + 36) + nx * s * 15, e.y - by * (L * 0.6 + 36) + ny * s * 15); }
    c.stroke();
    c.fillStyle = `rgba(235,245,240,${0.35 + 0.15 * Math.sin(t * 6 + e.id)})`;
    c.beginPath(); c.arc(e.x + bx * L * 0.88, e.y + by * L * 0.88, 3, 0, TAU); c.fill();
  }
  /** A missile's flame, behind it. */
  flame(e, t) {
    const c = this.ctx, a = e.ang, len = 6 + Math.sin(t * 50 + e.id) * 1.6;
    const tx = e.x - Math.cos(a) * 9, ty = e.y - Math.sin(a) * 9;
    c.globalCompositeOperation = "lighter";
    c.save(); c.translate(tx, ty); c.rotate(a);
    const g = c.createLinearGradient(0, 0, -len, 0);
    g.addColorStop(0, "rgba(255,255,230,1)"); g.addColorStop(0.35, "rgba(255,190,70,.9)"); g.addColorStop(1, "rgba(255,80,20,0)");
    c.fillStyle = g; c.beginPath(); c.moveTo(1, -2); c.lineTo(1, 2); c.lineTo(-len, 0); c.closePath(); c.fill();
    c.restore();
    c.globalCompositeOperation = "source-over";
  }
  /** Missile smoke (soft grey, white when fresh) and launch dust (the ground's colour), below everything in the
   *  air and far softer than any bullet. */
  drawSmoke(w) {
    const Sm = w.smoke;
    if (!Sm.n) return;
    const c = this.ctx, dust = this.puff(DUST[w.level.region] || DUST.sahara), smoke = this.puff("226,226,230");
    for (let i = 0; i < Sm.n; i++) {
      const p = Sm.items[i], k = p.life / p.max, r = p.size * 1.7;
      c.globalAlpha = p.dust ? k * 0.75 : k * 0.6;
      c.drawImage(p.dust ? dust : smoke, p.x - r, p.y - r, r * 2, r * 2);
    }
    c.globalAlpha = 1;
  }
  /** A soft round puff in one colour (an "r,g,b" string), made once per screen size. */
  puff(rgb) {
    const px = this.sprites.scale;
    if (px !== this.puffPx) { this.puffs.clear(); this.puffPx = px; }
    let cv = this.puffs.get(rgb);
    if (cv) return cv;
    cv = document.createElement("canvas");
    const n = Math.max(8, Math.ceil(24 * px));
    cv.width = cv.height = n;
    const c = cv.getContext("2d"), g = c.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2);
    g.addColorStop(0, `rgba(${rgb},1)`); g.addColorStop(0.45, `rgba(${rgb},.7)`); g.addColorStop(1, `rgba(${rgb},0)`);
    c.fillStyle = g; c.fillRect(0, 0, n, n);
    this.puffs.set(rgb, cv);
    return cv;
  }
  flashAt(x, y, r) {
    const c = this.ctx;
    c.globalCompositeOperation = "lighter";
    c.fillStyle = "rgba(255,255,255,.55)";
    c.beginPath(); c.arc(x, y, r * 0.9, 0, TAU); c.fill();
    c.globalCompositeOperation = "source-over";
  }
  scorch(x, y, r) {
    const c = this.ctx;
    c.fillStyle = "rgba(20,12,8,.55)";
    c.beginPath(); c.arc(x, y, r * 0.8, 0, TAU); c.fill();
  }
  healthBar(x, y, w, f) {
    const c = this.ctx;
    c.fillStyle = "rgba(10,10,14,.7)"; c.fillRect(x - w / 2 - 1, y - 1, w + 2, 4);
    c.fillStyle = f > 0.5 ? "#ffd23f" : "#ff6a3c"; c.fillRect(x - w / 2, y, w * Math.max(0, f), 2);
  }

  drawShip(w, s, t) {
    const c = this.ctx;
    // Engine flames, flickering
    c.globalCompositeOperation = "lighter";
    for (const x of [-4, 4]) {
      const len = 7 + Math.sin(t * 40 + x) * 1.8 + (s.y > 500 ? 0 : 1);
      const g = c.createLinearGradient(0, s.y + 15, 0, s.y + 15 + len);
      g.addColorStop(0, "rgba(255,255,255,.95)"); g.addColorStop(0.3, "rgba(120,220,255,.9)"); g.addColorStop(1, "rgba(40,80,255,0)");
      c.fillStyle = g;
      c.beginPath(); c.moveTo(s.x + x - 1.8, s.y + 15); c.lineTo(s.x + x + 1.8, s.y + 15); c.lineTo(s.x + x, s.y + 15 + len); c.closePath(); c.fill();
    }
    c.globalCompositeOperation = "source-over";
    // Pods
    const st = w.stats;
    for (const [slot, pod] of [["podL", s.podL], ["podR", s.podR]]) {
      const p = st[slot];
      if (!p) continue;
      if (p.id === "guard") {
        const ready = pod.cool <= 0, r = PARTS.guard.guard[p.lv - 1];
        c.beginPath(); c.arc(pod.x, pod.y, r, 0, TAU);
        c.strokeStyle = ready ? "rgba(120,230,255,.75)" : "rgba(120,230,255,.2)"; c.lineWidth = 1.4; c.stroke();
        c.globalAlpha = ready ? 1 : 0.5;
        this.stamp("guard", pod.x, pod.y, t * 2);
        c.globalAlpha = 1;
      } else this.stamp(p.id, pod.x, pod.y, 0);
    }
    const blink = s.invuln > 0 && Math.floor(t * 30) % 2;
    if (!blink) this.stamp("ship" + Math.round(s.bank * 2), s.x, s.y + 1, 0);
    // A hit: the shield lights up around the ship, or the hull flashes red.
    if (s.hurtT > 0) {
      const k = s.hurtT / 0.25;
      if (s.shield > 0.5) {
        c.beginPath(); c.arc(s.x, s.y, 20, 0, TAU);
        c.strokeStyle = `rgba(120,220,255,${0.8 * k})`; c.lineWidth = 2; c.stroke();
        c.fillStyle = `rgba(120,220,255,${0.18 * k})`; c.fill();
      } else {
        c.globalCompositeOperation = "lighter";
        c.fillStyle = `rgba(255,70,40,${0.5 * k})`; c.beginPath(); c.arc(s.x, s.y, 16, 0, TAU); c.fill();
        c.globalCompositeOperation = "source-over";
      }
    }
    // The beam special
    if (w.beam) {
      const bm = w.beam, k = Math.min(1, bm.t / 0.25, (bm.dur - bm.t) / 0.1 + 0.3), half = (bm.width / 2) * (0.85 + Math.sin(t * 50) * 0.15);
      c.globalCompositeOperation = "lighter";
      const g = c.createLinearGradient(s.x - half, 0, s.x + half, 0);
      g.addColorStop(0, "rgba(80,160,255,0)"); g.addColorStop(0.3, `rgba(120,220,255,${0.7 * k})`); g.addColorStop(0.5, `rgba(255,255,255,${k})`);
      g.addColorStop(0.7, `rgba(120,220,255,${0.7 * k})`); g.addColorStop(1, "rgba(80,160,255,0)");
      c.fillStyle = g; c.fillRect(s.x - half, -10, half * 2, s.y - 4);
      c.globalCompositeOperation = "source-over";
    }
  }

  drawFx(w, t) {
    const c = this.ctx, F = w.fx, puff = this.sprites.get("puff");
    c.globalCompositeOperation = "lighter";
    for (let i = 0; i < F.n; i++) {
      const p = F.items[i], k = p.life / p.max;
      if (p.kind === 2) { // a ring
        c.beginPath(); c.arc(p.x, p.y, p.size * (1 - k) + 2, 0, TAU);
        c.strokeStyle = p.c === 3 ? `rgba(140,235,255,${k * 0.8})` : p.c === 1 ? `rgba(255,220,150,${k * 0.7})` : `rgba(255,230,160,${k * 0.9})`;
        c.lineWidth = 1 + 3 * k; c.stroke();
        if (p.c === 0) { c.fillStyle = `rgba(255,200,120,${k * k * 0.5})`; c.fill(); }
      } else if (p.kind === 3) { // a fireball (a flak burst): white-hot, then orange, growing a little as it fades
        const r = p.size * (1.3 - k * 0.5), g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
        g.addColorStop(0, `rgba(255,250,225,${k})`); g.addColorStop(0.45, `rgba(255,170,60,${k * 0.85})`); g.addColorStop(1, "rgba(200,60,10,0)");
        c.fillStyle = g; c.beginPath(); c.arc(p.x, p.y, r, 0, TAU); c.fill();
      } else if (p.c === 1) { // smoke: not additive, a soft puff that grows as it fades
        c.globalCompositeOperation = "source-over";
        c.globalAlpha = k * 0.6;
        const r = p.size * (1.6 - k * 0.6) * 1.35;
        c.drawImage(puff.cv, p.x - r, p.y - r, r * 2, r * 2);
        c.globalAlpha = 1;
        c.globalCompositeOperation = "lighter";
      } else {
        c.fillStyle = `rgba(${SPARK[p.c] || SPARK[0]},${k})`;
        c.fillRect(p.x - p.size / 2, p.y - p.size / 2, p.size, p.size);
      }
    }
    // The arc gun's bolts
    const A = w.arcs;
    for (let i = 0; i < A.n; i++) {
      const a = A.items[i];
      for (const [col, lw] of [["rgba(120,200,255,.5)", 4], ["rgba(240,250,255,.95)", 1.4]]) {
        c.beginPath();
        c.moveTo(a.pts[0], a.pts[1]);
        for (let k = 1; k < a.n; k++) {
          const x0 = a.pts[k * 2 - 2], y0 = a.pts[k * 2 - 1], x1 = a.pts[k * 2], y1 = a.pts[k * 2 + 1];
          for (let j = 1; j <= 4; j++) {
            const f = j / 4, jit = j < 4 ? (Math.sin(t * 90 + k * 7 + j * 3) * 6) : 0;
            c.lineTo(x0 + (x1 - x0) * f + jit, y0 + (y1 - y0) * f - jit * 0.5);
          }
        }
        c.strokeStyle = col; c.lineWidth = lw; c.stroke();
      }
    }
    c.globalCompositeOperation = "source-over";
  }

  drawOverlays(w, dt, t, opts) {
    const c = this.ctx;
    // Warnings at the bottom: something is coming from behind.
    for (let i = this.warn.length - 1; i >= 0; i--) {
      const wn = this.warn[i];
      wn.t -= dt;
      if (wn.t <= 0) { this.warn.splice(i, 1); continue; }
      const a = Math.floor(wn.t * 6) % 2 ? 1 : 0.4;
      c.fillStyle = `rgba(255,80,120,${a})`;
      c.beginPath(); c.moveTo(wn.x, H - 26); c.lineTo(wn.x - 11, H - 8); c.lineTo(wn.x + 11, H - 8); c.closePath(); c.fill();
      c.strokeStyle = "rgba(20,4,10,.9)"; c.lineWidth = 1.5; c.stroke();
    }
    // The boss's health
    const B = w.boss;
    if (B && !B.dead && B.t > 0.5) {
      const f = w.bossHealth, x = 40, y = 14, bw = W - 80;
      c.fillStyle = "rgba(8,10,16,.75)"; c.fillRect(x - 2, y - 2, bw + 4, 9);
      const g = c.createLinearGradient(x, 0, x + bw, 0);
      g.addColorStop(0, "#ff3d6e"); g.addColorStop(1, "#ffb347");
      c.fillStyle = g; c.fillRect(x, y, bw * f, 5);
      if (opts.bossName) {
        c.font = "800 9px system-ui, sans-serif"; c.textAlign = "center"; c.textBaseline = "top";
        c.fillStyle = "rgba(255,240,230,.9)"; c.fillText(opts.bossName, W / 2, y + 9);
      }
    }
    // Banner: the level's name, a warning
    const bn = this.banner;
    if (bn) {
      bn.t -= dt;
      if (bn.t <= 0) this.banner = null;
      else {
        const k = Math.min(1, (bn.dur - bn.t) / 0.3, bn.t / 0.4);
        c.globalAlpha = k;
        c.fillStyle = bn.kind === "warn" ? "rgba(90,0,20,.55)" : "rgba(8,10,20,.5)";
        c.fillRect(0, H * 0.36, W, 66);
        c.fillStyle = bn.kind === "warn" ? "#ff5d7e" : "#e2b83a";
        c.fillRect(0, H * 0.36, W, 2); c.fillRect(0, H * 0.36 + 64, W, 2);
        c.textAlign = "center"; c.textBaseline = "middle";
        c.font = "italic 900 26px system-ui, sans-serif";
        c.fillStyle = "#ffffff"; c.fillText(bn.title, W / 2, H * 0.36 + 26);
        if (bn.sub) { c.font = "700 11px system-ui, sans-serif"; c.fillStyle = "rgba(255,255,255,.8)"; c.fillText(bn.sub, W / 2, H * 0.36 + 50); }
        c.globalAlpha = 1;
      }
    }
  }
}
