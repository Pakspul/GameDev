// A scene made ready to play: its things in drawing order (what stands further down the picture is in front),
// and a map of what is visible where. Pure, no DOM (tests/nook/rules.test.mjs).
//
// The map is a grid of MASK_PX cells per unit. Every thing is stamped on it in drawing order with its own
// shape, so each cell ends up holding the thing you really see there. That answers both questions that
// matter: what did the finger touch, and how much of an item is left to see behind the rest.
import { FRAMES, PX, MASK_PX } from "../art/atlas.js";
import { DEPTH } from "./depth.js";

const masks = {};
/** An object's shape: { w, h, bit(x, y) } in map cells. */
export function maskOf(name) {
  if (masks[name]) return masks[name];
  const f = FRAMES[name], raw = atob(f.m), stride = Math.ceil(f.mw / 8);
  const on = new Uint8Array(f.mw * f.mh);
  let n = 0;
  for (let y = 0; y < f.mh; y++) for (let x = 0; x < f.mw; x++) {
    // numpy packs the whole array in one go, row after row, without padding the rows
    const i = y * f.mw + x;
    if (raw.charCodeAt(i >> 3) & (128 >> (i & 7))) { on[i] = 1; n++; }
  }
  return (masks[name] = { w: f.mw, h: f.mh, on, n, stride });
}

/** What an item counts as in the tray: "cat-grey" is a cat. */
export const kindOf = (name) => name.split("-")[0];

export class Scene {
  constructor(def) {
    this.def = def; this.id = def.id; this.w = def.w; this.h = def.h;
    this.kinds = def.kinds;
    this.things = def.things.map((t, i) => {
      const f = FRAMES[t.o];
      if (!f) throw new Error(`scene ${def.id}: no art for "${t.o}"`);
      return { ...t, i, f, kind: kindOf(t.o), item: -1, lift: t.lift || 0, key: t.key ?? t.y + (DEPTH[t.o] || 0) };
    });
    this.items = [];
    for (const t of this.things) if (t.find) { t.item = this.items.length; this.items.push(t); }
    this.order = [...this.things].sort((a, b) => a.key - b.key || a.i - b.i);
    this.gone = new Set();
    this.mapW = Math.ceil(def.w * MASK_PX); this.mapH = Math.ceil(def.h * MASK_PX);
    this.build();
  }
  /** Where a thing's picture sits, in units: [x, y, w, h]. */
  box(t) {
    const w = t.f.w / PX, h = t.f.h / PX, ax = t.f.ax / PX;
    return [t.x - (t.flip ? w - ax : ax), t.y - t.lift - t.f.ay / PX, w, h];
  }
  /** Stamp everything that's still there on the map. */
  build() {
    const map = this.map = new Uint16Array(this.mapW * this.mapH);
    for (const t of this.order) {
      if (this.gone.has(t.item)) continue;
      const m = maskOf(t.o), [bx, by] = this.box(t);
      const x0 = Math.round(bx * MASK_PX), y0 = Math.round(by * MASK_PX);
      for (let y = Math.max(0, -y0); y < m.h && y0 + y < this.mapH; y++) for (let x = Math.max(0, -x0); x < m.w && x0 + x < this.mapW; x++) {
        if (m.on[y * m.w + (t.flip ? m.w - 1 - x : x)]) map[(y0 + y) * this.mapW + x0 + x] = t.i + 1;
      }
    }
  }
  remove(items) { for (const n of items) this.gone.add(n); this.build(); }
  /** The part of item n that can be seen, 0..1, and the middle of that part. */
  seen(n) {
    const t = this.items[n], m = maskOf(t.o), [bx, by] = this.box(t);
    let k = 0, sx = 0, sy = 0;
    const x0 = Math.max(0, Math.round(bx * MASK_PX)), y0 = Math.max(0, Math.round(by * MASK_PX));
    for (let y = y0; y < Math.min(this.mapH, y0 + m.h + 1); y++) for (let x = x0; x < Math.min(this.mapW, x0 + m.w + 1); x++) {
      if (this.map[y * this.mapW + x] === t.i + 1) { k++; sx += x; sy += y; }
    }
    return { part: k / m.n, x: (sx / k + 0.5) / MASK_PX, y: (sy / k + 0.5) / MASK_PX };
  }
  /** The item at (x, y), or the nearest one that shows within `slack` units; -1 when there is none. */
  itemAt(x, y, slack = 0) {
    const r = Math.ceil(slack * MASK_PX), cx = Math.floor(x * MASK_PX), cy = Math.floor(y * MASK_PX);
    let best = -1, bd = r * r + 0.5;
    for (let j = Math.max(0, cy - r); j <= Math.min(this.mapH - 1, cy + r); j++) for (let i = Math.max(0, cx - r); i <= Math.min(this.mapW - 1, cx + r); i++) {
      const d = (i - cx) ** 2 + (j - cy) ** 2;
      if (d >= bd) continue;
      const v = this.map[j * this.mapW + i];
      if (v && this.things[v - 1].item >= 0) { best = this.things[v - 1].item; bd = d; }
    }
    return best;
  }
}
