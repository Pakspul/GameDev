// TBD's dev mode: for the developer, also on the phone (it ships in release builds, switched off).
//
// Switch it on with ?dev in the address (?dev=0 switches it off), or tap the logo on the start screen five times.
// It stays on (localStorage "tbd.dev"). A DEV button then appears above the map button, with:
//   scenarios   jump to how the game looks after 20 minutes, an hour or two hours of play (src/scenarios.js)
//   teleport    to the pod, each of your bases, the nearest thing of each kind, or the edge of each ring
//   toggles     lights on (no darkness), fast (5× speed), rings (on the ground and on the map)
//   reveal      mark the map as seen around you
//   cheats      fill the battery and hull, put 30 of everything in the pack, finish the current research
// English only, like Unscrew's model inspector: it is a tool, not part of the game.
import { RING, DEEP, CELL, SQ } from "./config.js";
import { ringOf, zoneLevel, RADIUS } from "./world.js";
import { SCENARIOS, buildScenario } from "./scenarios.js";

const STORE = "tbd.dev";
const KINDS = [["cell", "Solar cell"], ["iron", "Iron vein"], ["copper", "Copper vein"], ["vent", "Vent"], ["wreck", "Wreck"], ["probe", "Probe"], ["crystal", "Crystals"], ["ruin", "Ruin"], ["camp", "Nest"], ["machine", "Machine"], ["cave", "Cave"]];

export class Dev {
  constructor(game) {
    this.game = game;
    let s = {};
    try { s = JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { /* none yet */ }
    const q = new URLSearchParams(location.search);
    if (q.has("dev")) s.on = q.get("dev") !== "0";
    this.on = !!s.on;
    this.opt = { lights: !!s.lights && this.on, fast: !!s.fast && this.on, rings: !!s.rings && this.on };
    this.taps = [];
    this.build();
    this.store();
  }

  store() { try { localStorage.setItem(STORE, JSON.stringify({ on: this.on, ...this.opt })); } catch (e) { /* blocked: fine */ } }

  /** Five taps on the logo within three seconds switch dev mode on or off. */
  tap() {
    const now = performance.now();
    this.taps = this.taps.filter((t) => now - t < 3000).concat(now);
    if (this.taps.length < 5) return;
    this.taps = [];
    this.setOn(!this.on);
    this.game.toast(this.on ? "Dev mode on" : "Dev mode off");
  }

  setOn(on) {
    this.on = on;
    if (!on) this.opt = { lights: false, fast: false, rings: false };
    this.btn.hidden = !on;
    this.close();
    this.store();
  }

  build() {
    const btn = (this.btn = document.createElement("button"));
    btn.type = "button"; btn.id = "devBtn"; btn.className = "round"; btn.textContent = "DEV"; btn.hidden = !this.on;
    btn.setAttribute("aria-label", "Dev mode");
    btn.addEventListener("click", () => this.open());
    document.body.append(btn);

    const p = (this.panel = document.createElement("section"));
    p.id = "dev"; p.className = "overlay"; p.hidden = true; p.setAttribute("role", "dialog"); p.setAttribute("aria-label", "Dev mode");
    p.innerHTML = `<div class="devcard">
      <div class="maphead"><h2>Dev mode</h2><span id="devWhere"></span><button type="button" class="pill btn" data-a="close">Close</button></div>
      <h3>Scenarios</h3><div class="devgrid" id="devScen"></div>
      <h3>Teleport</h3><div class="devgrid" id="devTp"></div>
      <h3>Show</h3><div class="devgrid" id="devOpt"></div>
      <h3>Map and pack</h3><div class="devgrid"><button type="button" data-a="reveal"><strong>Reveal 3000 wu around</strong></button><button type="button" data-a="fill"><strong>Fill battery and hull</strong></button><button type="button" data-a="give"><strong>Give 30 of everything</strong><small>ore, bars, plates, wire; 10 circuits, 5 frames, 5 cores, 2 drones</small></button><button type="button" data-a="research"><strong>Finish research</strong><small>the one the research center is on</small></button></div>
      <p class="small"><button type="button" class="linkish" data-a="off">Switch dev mode off</button></p>
    </div>`;
    document.body.append(p);
    const b = (label, fn, note) => {
      const e = document.createElement("button");
      e.type = "button"; e.innerHTML = `<strong></strong>${note ? "<small></small>" : ""}`;
      e.querySelector("strong").textContent = label;
      if (note) e.querySelector("small").textContent = note;
      e.addEventListener("click", fn);
      return e;
    };
    p.querySelector("#devScen").append(...SCENARIOS.map((s) => b(s.name, () => this.scenario(s.id), s.note)));
    p.querySelector("#devTp").append(
      b("Pod", () => this.go(60, 60)),
      b("Next base", () => this.base()),
      ...KINDS.map(([k, name]) => b(name, () => this.nearest(k))),
      b("Vein ring", () => this.ring(RING.crash + 40)),
      b("Outer ring", () => this.ring(RING.veins + 40)),
      b("Deep Dark", () => this.ring(DEEP + 60)),
    );
    this.optBtns = ["lights", "fast", "rings"].map((k) => {
      const e = b({ lights: "Lights on", fast: "Fast (5×)", rings: "Rings" }[k], () => { this.opt[k] = !this.opt[k]; this.store(); this.sync(); this.game.redrawMap(); });
      e.dataset.k = k; e.setAttribute("role", "switch");
      return e;
    });
    p.querySelector("#devOpt").append(...this.optBtns);
    p.addEventListener("click", (e) => {
      const a = e.target.closest("[data-a]") && e.target.closest("[data-a]").dataset.a;
      if (a === "close" || e.target === p) this.close();
      else if (a === "reveal") this.reveal(3000);
      else if (a === "fill") { this.game.fill(); this.game.toast("Battery and hull full"); this.close(); }
      else if (a === "research") { this.game.toast(this.game.finishResearch() ? "Research done" : "Nothing being researched"); this.close(); }
      else if (a === "give") { this.game.give(); this.game.toast("30 of everything"); this.close(); }
      else if (a === "off") { this.setOn(false); this.game.toast("Dev mode off"); }
    });
    this.sync();
  }

  sync() { for (const e of this.optBtns) e.setAttribute("aria-checked", String(this.opt[e.dataset.k])); }
  open() { this.panel.hidden = false; this.tick(); }
  close() { this.panel.hidden = true; }

  /** Where you are, while the panel is open. */
  tick() {
    if (this.panel.hidden) return;
    const { hero, save } = this.game, d = Math.hypot(hero.x, hero.y);
    const text = `seed ${save.seed} · ${Math.round(hero.x)}, ${Math.round(hero.y)} · ${Math.round(d)} wu from the pod · ${ringOf(d)} ring · Lv ${zoneLevel(d)}`;
    const el = this.panel.querySelector("#devWhere");
    if (el.textContent !== text) el.textContent = text;
  }

  go(x, y) { this.game.teleport(x, y); this.close(); }
  /** Your bases in turn: next to the dock of each. */
  base() {
    const docks = this.game.buildings().filter((b) => b.type === "dock");
    if (!docks.length) return this.game.toast("No base yet");
    this.baseAt = ((this.baseAt ?? -1) + 1) % docks.length;
    const d = docks[this.baseAt];
    this.go((d.i + 1) * SQ + 40, (d.j + 3) * SQ);
  }
  ring(d) {
    const { hero } = this.game, a = Math.hypot(hero.x, hero.y) > 1 ? Math.atan2(hero.y, hero.x) : 0.6;
    this.go(Math.cos(a) * d, Math.sin(a) * d);
  }
  /** The nearest thing of a kind, looking further out until there is one. Stops just next to it. */
  nearest(kind) {
    const { hero, world } = this.game;
    for (const r of [2500, 5000, 9000]) {
      const all = world.thingsNear(hero.x, hero.y, r).filter((t) => t.kind === kind)
        .map((t) => ({ t, d: Math.hypot(t.x - hero.x, t.y - hero.y) })).sort((a, b) => a.d - b.d);
      if (!all.length) continue;
      const t = all[0].t, gap = (RADIUS[kind] || 0) + 45;
      return this.go(t.x - gap * 0.7, t.y + gap * 0.7);
    }
    const at = world.starterAt(kind);
    if (at) return this.go(at.x + 50, at.y + 50);
    this.game.toast("None within 9000 wu");
  }

  scenario(id) {
    const { save, world } = this.game;
    this.game.scenario(buildScenario(id, save.seed, world));
    this.close();
    this.game.toast(SCENARIOS.find((s) => s.id === id).name);
  }

  reveal(r) {
    const { hero, seen } = this.game, n = Math.ceil(r / CELL), ci = Math.floor(hero.x / CELL), cj = Math.floor(hero.y / CELL);
    for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) if (i * i + j * j <= n * n) seen.add(ci + i + "," + (cj + j));
    this.game.persist();
    this.game.toast("Map revealed");
    this.close();
  }
}
