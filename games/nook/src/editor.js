// The editor (?editor): move what stands in a scene with your finger, on the phone. Drag a thing; the buttons work on
// the one you touched last. Rings show what is hidden; a red ring means too little of it can be seen. What you did
// is kept on this phone, and "Copy" gives it as text: one line per change, for `edits` in the scene's file (or to
// paste in a chat). The lines are explained at applyEdits() in hide.js.
import { Scene } from "./scene.js";
import { applyEdits } from "./hide.js";
import { FRAMES } from "../art/atlas.js";
import { sprite } from "./render.js";

const _t = (k, v) => I18n.t("ed." + k, v), n2 = (v) => String(+v.toFixed(2)), KEY = (id) => "nook.edit." + id;
const extra = (t) => (t.key !== undefined ? ` key ${n2(t.key)}` : "") + (t.lift ? ` lift ${n2(t.lift)}` : "") + (t.flip ? " flip" : "");

export class Editor {
  /** host: { view, R, show(scene), toast(text), close(), play(def) } */
  constructor(host, def) {
    this.host = host; this.def = def; this.sel = null; this.undo = [];
    this.was = def.things; this.now = def.things.map((t, i) => ({ ...t, from: i }));
    try { const text = localStorage.getItem(KEY(def.id)); if (text) this.read(text); } catch (e) { /* storage blocked, or it no longer fits this scene */ }
    this.bar = document.createElement("div"); this.bar.id = "editor";
    this.bar.innerHTML = '<div class="ed-what"></div><div class="ed-list" hidden></div><div class="ed-row"></div>';
    const row = this.bar.querySelector(".ed-row"), b = (name, f) => { const q = document.createElement("button"); q.type = "button"; q.textContent = _t(name); q.dataset.do = name; q.onclick = f; row.append(q); };
    b("undo", () => { const t = this.undo.pop(); if (t) { this.now = t; this.sel = null; this.build(); } });
    b("behind", () => this.change((t) => { t.key = this.keyOf(t) - 0.25; })); b("front", () => this.change((t) => { t.key = this.keyOf(t) + 0.25; }));
    b("up", () => this.change((t) => { t.lift = (t.lift || 0) + 0.05; })); b("down", () => this.change((t) => { t.lift = Math.max(0, (t.lift || 0) - 0.05); }));
    b("flip", () => this.change((t) => { t.flip = !t.flip; }));
    b("double", () => { const t = this.now[this.sel]; if (!t) return; this.keep(); this.now.push({ ...t, x: t.x + 0.5, y: t.y + 0.3, from: -1, id: undefined, ...(t.key !== undefined && { key: t.key + 0.3 }) }); this.sel = this.now.length - 1; this.build(); });
    b("remove", () => { if (this.sel === null) return; this.keep(); this.now.splice(this.sel, 1); this.sel = null; this.build(); });
    b("add", () => this.list()); b("copy", () => this.copy());
    b("try", () => host.play({ ...def, rev: "edit", things: this.now }));
    b("reset", () => { this.keep(); this.now = this.was.map((t, i) => ({ ...t, from: i })); this.sel = null; this.build(); });
    b("close", () => host.close());
    document.body.append(this.bar);
    this.build();
  }
  keyOf(t) { const q = this.scene.things[this.now.indexOf(t)]; return q ? q.key : t.y; }
  keep() { this.undo.push(this.now.map((t) => ({ ...t }))); if (this.undo.length > 60) this.undo.shift(); }
  change(f) { const t = this.now[this.sel]; if (!t) return; this.keep(); f(t); this.build(); }
  build() {
    this.scene = new Scene({ ...this.def, rev: "edit" }, this.now);
    const s = this.scene.things[this.sel ?? -1];
    if (s) { const [x, y, w, h] = this.scene.box(s); this.host.R.box = [x + w / 2, y + h / 2, Math.hypot(w, h) / 2]; } else this.host.R.box = null;
    this.bar.querySelector(".ed-what").textContent = s ? `${s.o}  ${n2(s.x)}, ${n2(s.y)}${extra(this.now[this.sel])}` : _t("pick");
    try { const t = this.text(); t ? localStorage.setItem(KEY(this.def.id), t) : localStorage.removeItem(KEY(this.def.id)); } catch (e) { /* storage blocked */ }
    this.host.show(this.scene);
  }
  /** A finger comes down at a point of the scene: true when it holds something. */
  down(x, y) {
    const t = this.scene.thingAt(x, y) || this.scene.items[this.scene.itemAt(x, y, 0.4)];
    if (!t || t.in) { if (this.sel !== null) { this.sel = null; this.build(); } return false; }
    this.sel = t.i; this.keep();
    const q = this.now[t.i];
    this.hold = { dx: q.x - x, dy: q.y - y, key: q.key === undefined ? null : q.key - q.y, moved: false };
    this.build();
    return true;
  }
  move(x, y) {
    const h = this.hold, t = this.now[this.sel];
    if (!h || !t) return;
    h.moved = true;
    t.x = Math.round((x + h.dx) * 20) / 20; t.y = Math.round((y + h.dy) * 20) / 20;
    if (h.key !== null) t.key = t.y + h.key;
    this.build();
  }
  up() { if (this.hold && !this.hold.moved) this.undo.pop(); this.hold = null; }
  list() {
    const box = this.bar.querySelector(".ed-list");
    if (!box.hidden) { box.hidden = true; return; }
    if (!box.children.length) for (const n of Object.keys(FRAMES)) if (!/-open$|^(bubble|heart|padlock|parasol-shut)$/.test(n)) {
      const q = document.createElement("button"); q.type = "button"; q.title = n; q.dataset.add = n; q.append(sprite(n, 44, 1));
      q.onclick = () => {
        const { view } = this.host, find = this.def.kinds.includes(n.split("-")[0]) || ["nook", "cranny"].includes(n);
        this.keep(); this.now.push({ o: n, x: Math.round(view.cx * 20) / 20, y: Math.round(view.cy * 20) / 20, from: -1, ...(find && { find: true }) });
        this.sel = this.now.length - 1; box.hidden = true; this.build();
      };
      box.append(q);
    }
    box.hidden = false;
  }
  /** What was changed, one line each. */
  text() {
    const out = [], left = new Set(this.now.map((t) => t.from)), at = (t) => `${t.o} ${n2(t.x)} ${n2(t.y)}`;
    this.was.forEach((t, i) => { if (!left.has(i) && !t.in) out.push("- " + at(t)); });
    for (const t of this.now) {
      if (t.in) continue;
      if (t.from < 0) { out.push(`+ ${at(t)}${extra(t)}${t.find ? " find" : ""}`); continue; }
      const w = this.was[t.from];
      if (at(w) + extra(w) !== at(t) + extra(t)) out.push(`${at(w)} > ${n2(t.x)} ${n2(t.y)}${extra(t)}`);
    }
    return out.join("\n");
  }
  /** The other way round: a draft that was kept. */
  read(text) {
    const marked = this.was.map((t, i) => ({ ...t, from: i }));
    this.now = applyEdits(marked, text).map((t) => (t.from === undefined ? { ...t, from: -1 } : t));
  }
  async copy() {
    const text = this.text();
    if (!text) { this.host.toast(_t("nothing")); return; }
    try { await navigator.clipboard.writeText(text); this.host.toast(_t("copied", { n: text.split("\n").length })); }
    catch (e) { const a = document.createElement("textarea"); a.className = "ed-text"; a.value = text; a.onblur = () => a.remove(); document.body.append(a); a.select(); }
  }
  end() { this.bar.remove(); this.host.R.box = null; }
}
