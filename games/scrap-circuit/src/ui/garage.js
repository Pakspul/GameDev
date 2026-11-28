// The garage between races: your car with its damage and what it can do, and three tabs: upgrades,
// what you carry (ammo, mines, oil, turbos) and the car dealer. Every button says its price and is
// greyed out when you can't pay. The sums are in src/season/garage.js.
import { CONFIG } from "../config.js";
import * as G from "../season/garage.js";
import { specOf } from "../sim/car.js";
import { money, fmt } from "./season.js";

const _t = (k, v) => I18n.t(k, v);
const MAX = { top: 48, accel: 21, grip: 30, hp: 360 };   // the bars' full length (a juggernaut with everything)
const ICON = {
  engine: '<path d="M5 9h3l2-2h5l2 2h2v6h-2l-2 2h-5l-2-2H5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M2 11v2M22 10v4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
  tyres: '<circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="2.4"/><circle cx="12" cy="12" r="3" fill="currentColor"/>',
  armour: '<path d="M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>',
  gun: '<path d="M3 10h13l2-2h3v5h-5l-1 2h-3l-1 4H7l1-4H3z" fill="currentColor"/>',
  ram: '<path d="M4 6h5l3 6-3 6H4l3-6z M13 6h5l3 6-3 6h-5l3-6z" fill="currentColor"/>',
  ammo: '<path d="M7 4h3v3H7zM14 4h3v3h-3zM6 8h5v12H6zM13 8h5v12h-5z" fill="currentColor"/>',
  mines: '<circle cx="12" cy="13" r="6" fill="currentColor"/><path d="M12 3v4M5 6l2.5 2.5M19 6l-2.5 2.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
  oil: '<path d="M12 3c3 4.5 6 8 6 11a6 6 0 0 1-12 0c0-3 3-6.5 6-11z" fill="currentColor"/>',
  turbo: '<path d="M13 2L5 13h6l-1 9 8-11h-6z" fill="currentColor"/>',
  wrench: '<path d="M14.5 3.5a5 5 0 0 0-5.7 6.6L3 15.9 5.1 18l2.1 2.1 5.8-5.8a5 5 0 0 0 6.6-5.7l-3.1 3.1-2.8-.7-.7-2.8z" fill="currentColor"/>',
};
const ico = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[k]}</svg>`;

export class GarageUI {
  constructor(root, { onChange, sound }) {
    this.root = root; this.onChange = onChange; this.sound = sound;
    this.tab = "up";
  }

  show(save, { next, ranking }) {
    this.save = save; this.next = next; this.ranking = ranking;
    this.render();
  }

  did(r, kind = "buy") {
    if (r && r.ok) { this.sound.ui(kind); this.onChange(); } else this.sound.ui("nope");
    this.render();
  }

  render() {
    const save = this.save, car = save.car, sp = G.spec(car), cls = CONFIG.cars[car.cls];
    const root = this.root;
    root.replaceChildren();
    const head = document.createElement("header");
    head.className = "sheet-head";
    head.innerHTML = `<h2 id="garageTitle">${_t("garage")}</h2><span class="cash-chip">${money(save.cash)}</span>`;
    root.append(head);

    const body = document.createElement("div");
    body.className = "garage";
    // Left: the car.
    const left = document.createElement("section");
    left.className = "car-card";
    const bar = (label, v, max) => `<div class="stat"><span>${label}</span><i><b style="width:${Math.min(100, v / max * 100).toFixed(0)}%"></b></i></div>`;
    const hpPct = Math.round(car.hp * 100), repair = G.repairCost(car), patch = G.canPatch(car);
    left.innerHTML = `<h3>${_t("car." + car.cls)}<small>${_t("carNote." + car.cls)}</small></h3>` +
      bar(_t("stat.top"), sp.top, MAX.top) + bar(_t("stat.accel"), sp.accel, MAX.accel) + bar(_t("stat.grip"), sp.grip, MAX.grip) + bar(_t("stat.armour"), sp.hp, MAX.hp) +
      `<div class="hp ${hpPct < 50 ? "low" : ""}"><span>${_t("hp")}</span><i><b style="width:${hpPct}%"></b></i><em>${hpPct}%</em></div>`;
    const fix = document.createElement("div");
    fix.className = "fix";
    if (repair > 0) {
      const can = save.cash > 0;
      fix.append(this.button(`${ico("wrench")}<span>${_t(save.cash >= repair ? "repair" : "repairSome")}</span>${money(repair)}`, can, () => this.did(G.repair(save), "repair"), "repair"));
      if (patch) fix.append(this.button(`<span>${_t("patch")}</span><small>${_t("patchNote")}</small>`, true, () => { G.patch(save); this.did({ ok: true }, "repair"); }, "patch"));
    } else fix.append(Object.assign(document.createElement("p"), { className: "ok", textContent: _t("noDamage") }));
    left.append(fix);
    body.append(left);

    // Right: tabs.
    const right = document.createElement("section");
    right.className = "shop";
    const tabs = document.createElement("div");
    tabs.className = "tabs";
    tabs.setAttribute("role", "tablist");
    for (const [k, label] of [["up", _t("tab.up")], ["stock", _t("tab.stock")], ["cars", _t("tab.cars")]]) {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = label; b.setAttribute("role", "tab"); b.setAttribute("aria-selected", String(this.tab === k));
      b.addEventListener("click", () => { this.tab = k; this.sound.ui("tap"); this.render(); });
      tabs.append(b);
    }
    right.append(tabs);
    const list = document.createElement("div");
    list.className = "rows";
    if (this.tab === "up") {
      for (const k of G.UPGRADES) {
        const lv = car.up[k], cost = G.upgradeCost(car, k);
        const pips = Array.from({ length: CONFIG.upgrades.max }, (_, i) => `<i class="${i < lv ? "on" : ""}"></i>`).join("");
        list.append(this.row(ico(k), _t("up." + k), _t("upNote." + k), `<span class="pips">${pips}</span>`, cost == null ? null : cost, cost == null ? _t("maxed") : null, () => this.did(G.buyUpgrade(save, k))));
      }
      const rc = G.ramCost(car);
      list.append(this.row(ico("ram"), _t("up.ram"), _t("upNote.ram"), car.ram ? `<span class="have">${_t("fitted")}</span>` : "", rc, rc == null ? _t("fitted") : null, () => this.did(G.buyRam(save))));
    } else if (this.tab === "stock") {
      for (const k of G.STOCK) {
        const have = car.stock[k] | 0, cap = cls[k], S = CONFIG.stock[k];
        list.append(this.row(ico(k), _t("stock." + k, { n: S.n }), _t("stockNote." + k), `<span class="have">${have} / ${cap}</span>`, have >= cap ? null : S.price, have >= cap ? _t("stockFull") : null, () => this.did(G.buyStock(save, k))));
      }
      list.append(Object.assign(document.createElement("p"), { className: "note", textContent: _t("freeAmmo", { n: CONFIG.race.freeAmmo }) }));
    } else {
      const value = G.carValue(car);
      for (const id of CONFIG.carOrder) {
        const c = CONFIG.cars[id], s = specOf(id, {}), mine = id === car.cls, net = c.price - value;
        const stats = `<span class="mini">${_t("stat.top")} ${Math.round(s.top * 3.6)} · ${_t("stat.armour")} ${s.hp}</span>`;
        list.append(this.row(`<span class="cls">${CONFIG.carOrder.indexOf(id) + 1}</span>`, _t("car." + id), _t("carNote." + id), stats,
          mine ? null : Math.max(0, net), mine ? _t("yours") : null, () => this.did(G.buyCar(save, id)), net < 0 ? _t("tradeGain", { n: fmt(-net) }) : null));
      }
      list.append(Object.assign(document.createElement("p"), { className: "note", innerHTML: _t("tradeIn", { v: money(value) }) }));
    }
    right.append(list);
    body.append(right);
    root.append(body);

    const foot = document.createElement("footer");
    foot.className = "sheet-foot";
    foot.append(this.button(_t("ranking"), true, this.ranking, "secondary"));
    foot.append(this.button(_t("toRaces"), true, this.next, "primary"));
    root.append(foot);
  }

  button(html, enabled, onClick, cls = "") {
    const b = document.createElement("button");
    b.type = "button"; b.className = cls; b.innerHTML = html; b.disabled = !enabled;
    b.addEventListener("click", onClick);
    return b;
  }

  /** One thing to buy: icon, name, what it does, what you have, and a price button (or a word instead). */
  row(icon, name, note, have, price, instead, onBuy, sub) {
    const r = document.createElement("div");
    r.className = "row";
    r.innerHTML = `<span class="ic">${icon}</span><span class="what"><b>${name}</b><small>${note}</small></span><span class="state">${have}</span>`;
    if (instead) r.append(Object.assign(document.createElement("span"), { className: "tag", textContent: instead }));
    else {
      const b = this.button(money(price) + (sub ? `<small>${sub}</small>` : ""), price <= this.save.cash, onBuy, "buy");
      b.setAttribute("aria-label", `${name}: ${fmt(price)}`);
      r.append(b);
    }
    return r;
  }
}
