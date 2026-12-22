// The rules: what is found, what opens, keys, what people want back, hints and stars. Pure, no DOM
// (tests/nook/rules.test.mjs).
import { starsFor } from "./config.js";

export class Play {
  /** scene: a Scene; saved: what toJSON() gave. */
  constructor(scene, saved) {
    this.scene = scene;
    if (saved && saved.rev !== scene.def.rev) saved = null;       // the scene was changed since: its numbers mean other things now
    this.found = new Set((saved?.found || []).filter((n) => n >= 0 && n < scene.items.length));
    this.hints = saved?.hints || 0;
    for (const i of saved?.open || []) if (scene.things[i]?.opens) scene.things[i].open = true;
    for (const n of this.found) this.giveBack(scene.items[n]);
    if (saved) scene.remove(this.found);
  }
  get listed() { return this.scene.items.filter((t) => !t.secret); }
  get total() { return this.listed.length; }
  /** How many of the things in the tray are found. */
  get got() { return this.listed.filter((t) => this.found.has(t.item)).length; }
  get done() { return this.got === this.total; }
  get stars() { return starsFor(this.hints); }
  has(secret) { return this.scene.items.some((t) => t.secret && t.kind === secret && this.found.has(t.item)); }
  count(kind) { return this.scene.items.filter((t) => t.kind === kind).length; }
  left(kind) { return this.scene.items.filter((t) => t.kind === kind && !this.found.has(t.item)).length; }
  /** Keys in your hand: found or given, and not used yet. */
  get keys() {
    const found = this.scene.items.filter((t) => t.kind === "key" && this.found.has(t.item)).length;
    return found + this.scene.people.filter((t) => t.helped && t.gift === "key").length - this.scene.things.filter((t) => t.opens?.lock && t.open).length;
  }
  giveBack(t) {
    const who = t.lost ? this.scene.people.find((p) => p.wants === t.o && !p.helped) : null;
    if (who) who.helped = true;
    return who;
  }
  /**
   * A tap. What it did: null (bare ground), or { type } with
   *   find   { n, t, kind, left, done, who, gift }   picked up; who: the one who missed it, gift: what they give for it
   *   open / close { t }, locked { t }, unlock { t }
   *   wish   { t }     someone tells what they miss
   *   poke   { t }     nothing to find, but it's something
   */
  tap(x, y, slack = 0) {
    const s = this.scene, on = s.thingAt(x, y);
    let n = on && on.item >= 0 ? on.item : -1;
    if (n < 0) n = s.itemAt(x, y, on && (on.opens || s.asks(on)) ? slack * 0.4 : slack);
    if (n >= 0) return this.take(n);
    if (!on) return null;
    if (s.asks(on)) return { type: "wish", t: on };
    if (on.opens) {
      if (on.open) {
        if (on.opens.lock) return { type: "poke", t: on };         // what a key opened stays open
        s.setOpen(on, false);
        return { type: "close", t: on };
      }
      if (on.opens.lock && this.keys < 1) return { type: "locked", t: on };
      s.setOpen(on, true);
      return { type: on.opens.lock ? "unlock" : "open", t: on };
    }
    return { type: "poke", t: on };
  }
  take(n) {
    const s = this.scene, t = s.items[n];
    this.found.add(n);
    const who = this.giveBack(t);
    s.remove([n]);
    return { type: "find", n, t, kind: t.kind, left: this.left(t.kind), done: this.done && !t.secret, who, gift: who?.gift || null };
  }
  /**
   * Show the way to one item, of this kind if there is one left: { n, t, x, y, why }. Costs a star. When it is in
   * something shut, that is what the ring is round (why: "inside"); when that is locked, where to get a key (why: "key").
   */
  hint(kind) {
    const s = this.scene, open = this.listed.filter((t) => !this.found.has(t.item));
    // what you can see comes first, then what is in something you can open
    const rank = (t) => { const b = s.hiddenBy(t.item); return !b ? 0 : b.opens.lock && this.keys < 1 ? 2 : 1; };
    const best = (list) => list.map((t) => [rank(t), t]).sort((a, b) => a[0] - b[0] || a[1].item - b[1].item)[0]?.[1];
    let t = best(open.filter((q) => q.kind === kind)) || best(open), why = null;
    if (!t) return null;
    this.hints++;
    let box = s.hiddenBy(t.item);
    if (box?.opens.lock && this.keys < 1) {
      why = "key";
      const gives = s.people.filter((p) => !p.helped && p.gift === "key").map((p) => p.wants);
      t = best(open.filter((q) => q.kind === "key")) || best(open.filter((q) => gives.includes(q.o))) || t;
      box = s.hiddenBy(t.item);
    }
    if (box) {
      const [x, y, w, h] = s.box(box);
      return { n: t.item, t: box, x: x + w / 2, y: y + h / 2, why: why || "inside" };
    }
    const { x, y } = s.seen(t.item);
    return { n: t.item, t, x, y, why };
  }
  toJSON() { return { rev: this.scene.def.rev, found: [...this.found], hints: this.hints, open: this.scene.things.filter((t) => t.open).map((t) => t.i) }; }
}
