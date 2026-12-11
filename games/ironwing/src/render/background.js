// The ground under the level, in cached strips: the generic part. What the ground looks like is up to the
// level's region (regions/: the Sahara, Europe, …). Everything is a function of the map position (m: distance
// flown from the start, growing upwards) and the level's seed, so it is drawn the same on every device and joins
// up across strips. Strips of STRIP units are drawn once into their own canvas as they come into view and reused
// while they're on the screen.
import { W, H } from "../config.js";
import { groundPainter } from "./regions/index.js";
import { paintDecals, decalReach } from "./decals.js";
import { artVersion } from "./sprites.js";

export const STRIP = 256;
const KEEP = 5;

export class Terrain {
  constructor(level) {
    this.level = level;
    this.seed = level.seed || 1;
    this.features = (level.map && level.map.features) || [];
    this.ground = groundPainter(level.region, this.seed, this.features);
    this.decals = []; // wrecks and craters (render/decals.js), painted over the ground
    this.strips = new Map();
    this.pool = [];
    this.scale = 0;
    this.artV = artVersion();
  }
  setScale(s) {
    if (s === this.scale) return;
    this.scale = s;
    for (const cv of this.strips.values()) this.pool.push(cv);
    this.strips.clear();
  }
  /** Draw the ground for scroll position `scroll`. ctx is already in field units. */
  draw(ctx, scroll) {
    if (this.artV !== artVersion()) { // the Blender switch changed, or a picture came in late: paint again
      this.artV = artVersion();
      for (const cv of this.strips.values()) this.pool.push(cv);
      this.strips.clear();
    }
    const k0 = Math.floor(scroll / STRIP), k1 = Math.floor((scroll + H) / STRIP);
    for (let k = k0; k <= k1; k++) {
      const cv = this.strip(k);
      // Strip k covers m in [k·STRIP, (k+1)·STRIP); m is at screen y = H − (m − scroll).
      ctx.drawImage(cv, 0, H - ((k + 1) * STRIP - scroll), W, STRIP);
    }
    // Forget strips that went by.
    for (const k of this.strips.keys()) if (k < k0 - 1 || k > k1 + 2) { this.pool.push(this.strips.get(k)); this.strips.delete(k); }
    if (this.strips.size < KEEP && !this.strips.has(k1 + 1)) this.strip(k1 + 1); // the next one, ahead of time
  }
  strip(k) {
    let cv = this.strips.get(k);
    if (cv) return cv;
    cv = this.pool.pop() || document.createElement("canvas");
    const s = this.scale;
    cv.width = Math.ceil(W * s); cv.height = Math.ceil(STRIP * s);
    const c = cv.getContext("2d");
    // In the strip: x in field units, y = (k+1)·STRIP − m.
    c.setTransform(s, 0, 0, s, 0, 0);
    this.ground.paint(c, k * STRIP, (k + 1) * STRIP);
    paintDecals(c, this.decals, k * STRIP, (k + 1) * STRIP);
    this.strips.set(k, cv);
    return cv;
  }

  /** A wreck or crater: painted into the strips already drawn, and remembered for strips drawn later. */
  addDecal(d) {
    this.decals.push(d);
    const R = decalReach(d);
    for (const [k, cv] of this.strips) {
      if (d.m + R < k * STRIP || d.m - R > (k + 1) * STRIP) continue;
      const c = cv.getContext("2d");
      c.setTransform(this.scale, 0, 0, this.scale, 0, 0);
      paintDecals(c, [d], k * STRIP, (k + 1) * STRIP);
    }
  }
  /** A new world on the same level: forget the decals (and the strips they were painted into). */
  clearDecals() {
    if (!this.decals.length) return;
    this.decals = [];
    for (const cv of this.strips.values()) this.pool.push(cv);
    this.strips.clear();
  }
}
