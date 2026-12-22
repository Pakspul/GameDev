// A scene made ready to play: its things in drawing order (what stands further down the picture is in front),
// what is open and what is shut, and a map of what is visible where. Pure, no DOM (tests/nook/rules.test.mjs).
//
// The map is a grid of MASK_PX cells per unit. Every thing is stamped on it in drawing order with its own
// shape, so each cell ends up holding the thing you really see there. That answers both questions that
// matter: what did the finger touch, and how much of an item is left to see behind the rest.
import { FRAMES, PX, MASK_PX } from "../art/atlas.js";
import { DEPTH } from "./depth.js";
import { OPENS, SECRETS } from "./kit.js";

const masks = {};
/** An object's shape: { w, h, bit(x, y) } in map cells. */
export function maskOf(name) {
  if (masks[name]) return masks[name];
  const f = FRAMES[name], raw = atob(f.m);
  const on = new Uint8Array(f.mw * f.mh);
  let n = 0;
  for (let i = 0; i < on.length; i++) if (raw.charCodeAt(i >> 3) & (128 >> (i & 7))) { on[i] = 1; n++; }     // numpy packs row after row, without padding
  return (masks[name] = { w: f.mw, h: f.mh, on, n });
}

/** What an item counts as in the tray: "cat-grey" is a cat. */
export const kindOf = (name) => name.split("-")[0];
/** Where a speech bubble's tail points, above someone's feet. */
export const BUBBLE_UP = 1.42;

/** Is there something on its lid? Then a box stays shut. */
export const loaded = (t, things) => !OPENS[t.o].lock && OPENS[t.o].at[1] > 0.15 && !/^(parasol|shutters|van)/.test(t.o)
  && things.some((q) => q !== t && q.lift > 0.2 && !q.in && !q.find && !q.o.startsWith("shutters") && Math.abs(q.x - t.x) < 0.65 && Math.abs(q.y - t.y) < 0.6 && Math.abs(q.lift - OPENS[t.o].at[1]) < 0.3);

export class Scene {
  /** things: the scenery and the things to find together (hide.js makes them for one round). */
  constructor(def, things = def.things) {
    this.def = def; this.id = def.id; this.w = def.w; this.h = def.h;
    this.kinds = def.kinds;
    this.gone = new Set(); this.version = 0;
    const byId = {};
    this.things = things.map((t, i) => {
      if (!FRAMES[t.o]) throw new Error(`scene ${def.id}: no art for "${t.o}"`);
      const kind = kindOf(t.o), opens = t.shut ? null : OPENS[t.o] || null;
      const q = { ...t, i, kind, item: -1, lift: t.lift || 0, key: t.key ?? t.y + (DEPTH[t.o] || 0), opens, open: false, helped: false };
      if (t.id) byId[t.id] = q;
      return q;
    });
    for (const t of this.things) if (t.opens && loaded(t, this.things)) t.opens = null;
    this.items = [];
    for (const t of this.things) {
      if (t.in) {                                       // it lies in something: there it goes when that opens
        const p = t.box_ = byId[t.in];
        if (!p?.opens) throw new Error(`scene ${def.id}: "${t.o}" is in "${t.in}", which doesn't open`);
        const [dx, up] = p.opens.at;
        t.x = p.x + dx + (t.dx || 0); t.y = p.y; t.lift = p.lift + up + (t.up || 0); t.key = p.key + 0.02;
      }
      if (t.find) {
        t.item = this.items.length; this.items.push(t);
        t.secret = SECRETS.includes(t.kind);
        t.lost = !t.secret && !def.kinds.includes(t.kind);
        if (t.lost) { t.what = t.kind; t.kind = "lost"; }
      }
    }
    this.people = this.things.filter((t) => t.wants);
    this.order = [...this.things].sort((a, b) => a.key - b.key || a.i - b.i);
    this.mapW = Math.ceil(def.w * MASK_PX); this.mapH = Math.ceil(def.h * MASK_PX);
    this.build();
  }
  name(t) { return t.open ? t.opens.to : t.o; }
  frame(t) { return FRAMES[this.name(t)]; }
  /** Is it there to be drawn: not picked up, and not inside something shut? */
  there(t) { return !this.gone.has(t.item) && (!t.box_ || t.box_.open); }
  /** Where a thing's picture sits, in units: [x, y, w, h]. */
  box(t, f = this.frame(t)) {
    const w = f.w / PX, h = f.h / PX, ax = f.ax / PX;
    return [t.x - (t.flip ? w - ax : ax), t.y - t.lift - f.ay / PX, w, h];
  }
  /** Whoever still misses something has a speech bubble over their head. */
  asks(t) { return !!t.wants && !t.helped; }
  bubble(t) { const f = FRAMES.bubble; return [t.x + 0.12 - f.ax / PX, t.y - t.lift - BUBBLE_UP - f.ay / PX, f.w / PX, f.h / PX]; }
  /** Stamp everything that's there on the map. */
  build() {
    this.version++;
    const map = this.map = new Uint16Array(this.mapW * this.mapH);
    const stamp = (name, bx, by, flip, v) => {
      const m = maskOf(name), x0 = Math.round(bx * MASK_PX), y0 = Math.round(by * MASK_PX);
      for (let y = Math.max(0, -y0); y < m.h && y0 + y < this.mapH; y++) for (let x = Math.max(0, -x0); x < m.w && x0 + x < this.mapW; x++) {
        if (m.on[y * m.w + (flip ? m.w - 1 - x : x)]) map[(y0 + y) * this.mapW + x0 + x] = v;
      }
    };
    for (const t of this.order) if (this.there(t)) { const [x, y] = this.box(t); stamp(this.name(t), x, y, t.flip, t.i + 1); }
    for (const t of this.people) if (this.asks(t)) { const [x, y] = this.bubble(t); stamp("bubble", x, y, false, t.i + 1); }
  }
  remove(items) { for (const n of items) this.gone.add(n); this.build(); }
  setOpen(t, open) { t.open = open; this.build(); }
  /** What a cell of the map shows: a thing, or null for bare ground. */
  thingAt(x, y) {
    const i = Math.floor(x * MASK_PX), j = Math.floor(y * MASK_PX);
    if (i < 0 || j < 0 || i >= this.mapW || j >= this.mapH) return null;
    return this.things[this.map[j * this.mapW + i] - 1] || null;
  }
  /** The part of item n that can be seen, 0..1, and the middle of that part. */
  seen(n) {
    const t = this.items[n], m = maskOf(this.name(t)), [bx, by] = this.box(t);
    let k = 0, sx = 0, sy = 0;
    const x0 = Math.max(0, Math.round(bx * MASK_PX)), y0 = Math.max(0, Math.round(by * MASK_PX));
    for (let y = y0; y < Math.min(this.mapH, y0 + m.h + 1); y++) for (let x = x0; x < Math.min(this.mapW, x0 + m.w + 1); x++) {
      if (this.map[y * this.mapW + x] === t.i + 1) { k++; sx += x; sy += y; }
    }
    if (!k) return { part: 0, x: bx + m.w / MASK_PX / 2, y: by + m.h / MASK_PX / 2 };
    return { part: k / m.n, x: (sx / k + 0.5) / MASK_PX, y: (sy / k + 0.5) / MASK_PX };
  }
  /** The shut thing an item is in, or behind (a cat on the table under a parasol); null when it's in plain sight. */
  hiddenBy(n) {
    const t = this.items[n];
    if (t.box_ && !t.box_.open) return t.box_;
    if (this.seen(n).part > 0.25) return null;
    const m = maskOf(t.o), [bx, by] = this.box(t), count = new Map();
    for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) {
      const q = this.thingAt(bx + (x + 0.5) / MASK_PX, by + (y + 0.5) / MASK_PX);
      if (q?.opens && !q.open) count.set(q, (count.get(q) || 0) + 1);
    }
    return [...count].sort((a, b) => b[1] - a[1])[0]?.[0] || null;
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
  /** Everything that opens, open: how the tests and the tools look at a scene. */
  openAll() { for (const t of this.things) if (t.opens) t.open = true; this.build(); return this; }
}
