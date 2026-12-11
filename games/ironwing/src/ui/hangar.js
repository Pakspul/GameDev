// The hangar: the shop between levels. One row per slot (front gun, secondary, both pods, generator, shield,
// hull, special); tap a row to see the part's numbers, upgrade it, sell it, or swap it for another. At the
// top, a picture of the ship and the energy budget: what the guns want against what the generator makes,
// the main trade-off of the game. The rules are in shop.js; this file only shows them.
import { PARTS, SLOTS, partsFor } from "../config.js";
import { MAX_LV, upPrice, spent, swapCost, canBuy, buy, sell, canSell, canUpgrade, upgrade, downgrade, energyBudget, shipPower, owns } from "../shop.js";
import { dps, energyPerSecond } from "../weapons.js";
import { Sprites } from "../render/sprites.js";
import { isWeapon } from "../armoury.js";

const _t = (k, v) => I18n.t(k, v);
const CR = '<svg viewBox="0 0 24 24" class="cr" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z" fill="currentColor"/><path d="M12 7l4 5-4 5-4-5z" fill="rgba(0,0,0,.35)"/></svg>';
const CHEV = '<svg viewBox="0 0 24 24" class="chev" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const LOCK = '<svg viewBox="0 0 24 24" class="lock" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';
const r1 = (n) => (Math.round(n * 10) / 10).toLocaleString(I18n.lang);
const fmt = (n) => Math.round(n).toLocaleString(I18n.lang);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

/** The numbers of a part at a level, as short phrases. */
export function partStats(id, lv) {
  const P = PARTS[id], i = lv - 1, out = [];
  if (P.rate && P.eff) { out.push(_t("stat.dps", { n: r1(dps(id, lv)) }), _t("stat.eps", { n: r1(energyPerSecond(id, lv)) })); }
  else if (P.slot === "gen") out.push(_t("stat.rate", { n: r1(P.rate[i]) }), _t("stat.cap", { n: fmt(P.cap[i]) }));
  else if (P.slot === "shield") out.push(_t("stat.shield", { n: fmt(P.cap[i]) }), _t("stat.regen", { n: r1(P.regen[i]) }));
  else if (P.slot === "hull") out.push(_t("stat.hull", { n: fmt(P.hull[i]) }));
  else if (P.slot === "special") {
    out.push(_t("stat.charge", { n: fmt(P.charge[i]) }));
    if (P.dmg && !P.n) out.push(_t("stat.hit", { n: fmt(P.dmg[i]) }));
    else if (P.dps) out.push(_t("stat.dps", { n: fmt(P.dps[i]) }));
    else if (P.n) out.push(`${P.n[i]} × ${fmt(P.dmg[i])}`);
  } else if (P.guard) out.push(_t("stat.block", { n: r1(P.cool[i]) }));
  return out;
}

export class Hangar {
  constructor(root, { onChange, sound, onTry = null }) {
    this.root = root; this.onChange = onChange; this.sound = sound;
    this.onTry = onTry; // a weapon's page in Intel, with its firing range
    this.open = "front";
    this.sprites = new Sprites();
  }
  /** st: { credits, ship } (changed in place); foot: { launch: {label, onClick}, map: onClick } */
  show(st, foot) { this.st = st; this.foot = foot; this.render(); }

  act(fn, ok, snd) {
    if (fn()) { this.sound.play({ type: snd }); this.onChange(); }
    else this.sound.play({ type: "nope" });
    this.render();
  }

  render() {
    const st = this.st, ship = st.ship, keep = this.root.querySelector(".hg-slots")?.scrollTop || 0;
    const B = energyBudget(ship), short = B.use > B.make + 0.01;
    const max = Math.max(B.use, B.make) * 1.1 || 1;
    this.root.innerHTML = `
      <div class="hg-head">
        <h2>${_t("hangar.title")}</h2>
        <span class="hg-credits" aria-label="${_t("hud.credits")}: ${fmt(st.credits)}">${CR}<b>${fmt(st.credits)}</b></span>
      </div>
      <div class="hg-top">
        <canvas class="hg-ship" width="120" height="120" aria-hidden="true"></canvas>
        <div class="hg-budget${short ? " short" : ""}">
          <span class="hg-label">${_t("hangar.budget")}</span>
          <div class="hg-bar"><i class="use" style="width:${(B.use / max) * 100}%"></i><i class="make" style="left:${(B.make / max) * 100}%"></i></div>
          <p><b>${_t("hangar.use", { n: r1(B.use) })}</b> · ${_t("hangar.make", { n: r1(B.make) })}</p>
          <p class="hg-note">${short ? _t("hangar.short") : _t("hangar.ok")}</p>
          <p class="hg-power"><strong>${_t("hangar.power", { n: r1(shipPower(ship)) })}</strong> <small>${_t("hangar.powerNote")}</small></p>
        </div>
      </div>
      <div class="hg-slots"></div>
      <div class="hg-foot"></div>`;
    const list = this.root.querySelector(".hg-slots");
    for (const slot of SLOTS) list.appendChild(this.slotEl(slot));
    list.scrollTop = keep;
    const foot = this.root.querySelector(".hg-foot");
    if (this.foot.map) { const b = button("secondary", esc(_t("map")), this.foot.map); foot.appendChild(b); }
    if (this.foot.launch) { const b = button("primary launch", `<span>${esc(this.foot.launch.label)}</span><small>${esc(this.foot.launch.sub || "")}</small>`, this.foot.launch.onClick); foot.appendChild(b); }
    this.drawShip(this.root.querySelector(".hg-ship"));
  }

  slotEl(slot) {
    const st = this.st, cur = st.ship[slot], open = this.open === slot;
    const sec = document.createElement("section");
    sec.className = "hg-slot" + (open ? " open" : "") + (cur ? "" : " empty");
    // Ten pips for the hand-tuned levels; past 10 they're all lit and the level shows as a number.
    const pips = cur ? `<span class="pips${cur.lv > 10 ? " past" : ""}" aria-label="${_t("hangar.lv", { n: cur.lv })}">${Array.from({ length: 10 }, (_, i) => `<i class="${i < cur.lv ? "on" : ""}"></i>`).join("")}${cur.lv > 10 ? `<em>${cur.lv}</em>` : ""}</span>` : "";
    const row = button("hg-row", `<span class="hg-slotname">${_t("slot." + slot)}</span><b>${cur ? _t("part." + cur.id) : _t("hangar.empty")}</b>${pips}${CHEV}`, () => {
      this.open = open ? null : slot; this.sound.play({ type: "tap" }); this.render();
    });
    row.setAttribute("aria-expanded", String(open));
    sec.appendChild(row);
    if (!open) return sec;

    const d = document.createElement("div");
    d.className = "hg-detail";
    if (cur) {
      const up = cur.lv < MAX_LV ? upPrice(cur.id, cur.lv) : 0;
      const now = partStats(cur.id, cur.lv), next = cur.lv < MAX_LV ? partStats(cur.id, cur.lv + 1) : null;
      d.innerHTML = `<p class="hg-what">${_t("part." + cur.id + ".what")}</p>
        <p class="hg-stats">${now.map((s, i) => `<span>${s}${next ? ` <em>→ ${next[i].replace(/^[^\d]*/, "").split(" ")[0]}</em>` : ""}</span>`).join("")}</p>`;
      const acts = document.createElement("div");
      acts.className = "hg-acts";
      const down = button("ghost", "−", () => this.act(() => downgrade(st, slot), true, "sell"));
      down.disabled = cur.lv <= 1; down.setAttribute("aria-label", _t("hangar.down"));
      const upB = button("primary small" + (cur.lv < MAX_LV && !canUpgrade(st, slot) ? " poor" : ""),
        cur.lv < MAX_LV ? `${_t("hangar.up")} <span class="price">${CR}${fmt(up)}</span>` : _t("hangar.max"),
        () => this.act(() => upgrade(st, slot), true, "buy"));
      upB.disabled = cur.lv >= MAX_LV;
      acts.append(down, upB);
      if (this.onTry && isWeapon(cur.id)) acts.appendChild(button("ghost try", _t("hangar.try"), () => this.onTry(cur.id)));
      if (canSell(st, slot)) acts.appendChild(button("ghost sell", _t("hangar.sellFor", { n: fmt(spent(cur.id, cur.lv)) }), () => this.act(() => sell(st, slot), true, "sell")));
      d.appendChild(acts);
    }
    // The other parts for this slot
    const others = partsFor(slot).filter((id) => !cur || id !== cur.id);
    if (others.length) {
      const ul = document.createElement("div");
      ul.className = "hg-parts";
      for (const id of others) {
        const cost = swapCost(st.ship, slot, id), can = canBuy(st, slot, id);
        const item = document.createElement("div");
        item.className = "hg-part";
        if (!owns(st, id)) {
          // A blueprint part you don't have yet: shown, locked, with where to find it.
          item.classList.add("locked");
          item.innerHTML = `<div><b>${_t("part." + id)}</b><small>${_t("part." + id + ".what")}</small><span class="hg-bp">${_t("hangar.bp", { region: _t("region." + PARTS[id].bp) })}</span></div>`;
          const b = button("primary small poor", `${LOCK}<span>${_t("hangar.bpLocked")}</span>`, () => this.sound.play({ type: "nope" }));
          b.setAttribute("aria-disabled", "true");
          b.setAttribute("aria-label", `${_t("part." + id)}: ${_t("hangar.bp", { region: _t("region." + PARTS[id].bp) })}`);
          item.appendChild(b);
          ul.appendChild(item);
          continue;
        }
        item.innerHTML = `<div><b>${_t("part." + id)}</b><small>${_t("part." + id + ".what")}</small><span class="hg-stats">${partStats(id, 1).map((s) => `<span>${s}</span>`).join("")}</span></div>`;
        const label = cur ? _t("hangar.swap") : _t("hangar.buy");
        const b = button("primary small" + (can ? "" : " poor"), `${label} <span class="price">${CR}${cost < 0 ? "+" + fmt(-cost) : fmt(cost)}</span>`, () => this.act(() => buy(st, slot, id), true, "buy"));
        b.setAttribute("aria-label", `${label} ${_t("part." + id)}: ${fmt(PARTS[id].price)}`);
        item.appendChild(b);
        ul.appendChild(item);
      }
      d.appendChild(ul);
      if (cur) { const n = document.createElement("p"); n.className = "hg-note"; n.textContent = _t("hangar.refund"); d.appendChild(n); }
    }
    sec.appendChild(d);
    return sec;
  }

  /** The ship from above, with what's fitted. */
  drawShip(cv) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), css = 120, s = 2.4;
    cv.width = css * dpr; cv.height = css * dpr;
    this.sprites.build(Math.round(s * dpr * 4) / 4);
    const c = cv.getContext("2d"), sp = this.sprites, ship = this.st.ship;
    c.setTransform(dpr * s, 0, 0, dpr * s, (css / 2) * dpr, (css / 2) * dpr);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 26);
    g.addColorStop(0, "rgba(120,200,255,.25)"); g.addColorStop(1, "rgba(120,200,255,0)");
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, 26, 0, Math.PI * 2); c.fill();
    const stamp = (name, x, y) => { const o = sp.get(name); if (o) c.drawImage(o.cv, x - o.w / 2, y - o.h / 2, o.w, o.h); };
    for (const [slot, x] of [["podL", -17], ["podR", 17]]) if (ship[slot]) stamp(ship[slot].id, x, 4);
    if (ship.second) { c.fillStyle = "#8ff0ff"; c.fillRect(-10, -4, 2, 6); c.fillRect(8, -4, 2, 6); } // under the wings
    stamp("ship0", 0, 0);
  }
}

function button(cls, html, onClick) {
  const b = document.createElement("button");
  b.type = "button"; b.className = cls; b.innerHTML = html;
  b.addEventListener("click", onClick);
  return b;
}
