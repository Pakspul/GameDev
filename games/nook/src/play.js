// The rules: what is found, what is left, hints and stars. Pure, no DOM (tests/nook/rules.test.mjs).
import { starsFor } from "./config.js";

export class Play {
  /** scene: a Scene; saved: { found: [item numbers], hints } */
  constructor(scene, saved) {
    this.scene = scene;
    if (saved && saved.rev !== scene.def.rev) saved = null;       // the scene was changed since: its numbers mean other things now
    this.found = new Set((saved?.found || []).filter((n) => n >= 0 && n < scene.items.length));
    this.hints = saved?.hints || 0;
    if (this.found.size) scene.remove(this.found);
  }
  get total() { return this.scene.items.length; }
  get done() { return this.found.size === this.total; }
  get stars() { return starsFor(this.hints); }
  count(kind) { return this.scene.items.filter((t) => t.kind === kind).length; }
  left(kind) { return this.scene.items.filter((t) => t.kind === kind && !this.found.has(t.item)).length; }
  /** A tap: null (nothing there), or { n, kind, left, done } */
  tap(x, y, slack) {
    const n = this.scene.itemAt(x, y, slack);
    if (n < 0) return null;
    this.found.add(n);
    this.scene.remove([n]);
    const kind = this.scene.items[n].kind;
    return { n, kind, left: this.left(kind), done: this.done };
  }
  /** Show one item, of this kind if there is one left: { n, x, y }. Costs a star. */
  hint(kind) {
    const open = this.scene.items.filter((t) => !this.found.has(t.item));
    const t = open.find((q) => q.kind === kind) || open[0];
    if (!t) return null;
    this.hints++;
    const { x, y } = this.scene.seen(t.item);
    return { n: t.item, x, y };
  }
  toJSON() { return { rev: this.scene.def.rev, found: [...this.found], hints: this.hints }; }
}
