// The hangar's rules: buying, selling and upgrading parts, and turning a ship (parts and levels) into the
// numbers the engine flies with. Pure functions on { credits, ship }; the shell saves the result.
//
// Selling (or swapping a part for another) gives back everything spent on it: its price and every upgrade.
// So a wrong choice is never permanent, and the credits always add up (tests/ironwing/rules.test.mjs).
import { PARTS, SLOTS, START_SHIP, slotKind, partsFor } from "./config.js";
import { energyPerSecond } from "./weapons.js";

export const MAX_LV = 10;
/** What going from level lv to lv + 1 costs. */
export const upPrice = (id, lv) => PARTS[id].up * lv;
/** Everything spent on a part at level lv. */
export const spent = (id, lv) => PARTS[id].price + (PARTS[id].up * lv * (lv - 1)) / 2;
/** Slots that are never empty: selling puts the free starting part back. */
export const REQUIRED = { front: "needle", gen: "cell", shield: "film", hull: "frame", special: "pulse" };

export function cloneShip(ship) {
  const s = {};
  for (const k of SLOTS) s[k] = ship[k] ? { id: ship[k].id, lv: ship[k].lv } : null;
  return s;
}
/** A saved ship, checked: unknown parts or levels fall back to the start. */
export function cleanShip(raw) {
  const s = cloneShip(START_SHIP);
  if (!raw || typeof raw !== "object") return s;
  for (const k of SLOTS) {
    const p = raw[k];
    if (p === null && !REQUIRED[k]) s[k] = null;
    else if (p && PARTS[p.id] && slotKind(k) === PARTS[p.id].slot) s[k] = { id: p.id, lv: Math.max(1, Math.min(MAX_LV, p.lv | 0)) };
  }
  return s;
}
/** The best parts for slots the "full ship" fills itself (generator and shield always; the rest when empty). */
const BEST = { rear: "flak", podL: "hunter", podR: "hunter", gen: "sun", shield: "bastion" };
/** The level selector's "full ship": every slot filled and at the top level, keeping your own guns. */
export function fullShip(ship) {
  const s = cloneShip(ship);
  for (const k of SLOTS) {
    const id = k === "gen" || k === "shield" || !s[k] ? BEST[k] : s[k].id;
    s[k] = { id, lv: MAX_LV };
  }
  return s;
}
export const shipValue =(ship) => SLOTS.reduce((sum, k) => sum + (ship[k] ? spent(ship[k].id, ship[k].lv) : 0), 0);

/** What buying `id` into `slot` would cost after the old part's refund (negative: you get credits back). */
export function swapCost(ship, slot, id) {
  const cur = ship[slot];
  return PARTS[id].price - (cur ? spent(cur.id, cur.lv) : 0);
}
export function canBuy(st, slot, id) {
  const cur = st.ship[slot];
  if (!PARTS[id] || slotKind(slot) !== PARTS[id].slot || (cur && cur.id === id)) return false;
  return st.credits >= swapCost(st.ship, slot, id);
}
/** Put `id` in `slot` at level 1; the old part is sold. */
export function buy(st, slot, id) {
  if (!canBuy(st, slot, id)) return false;
  st.credits -= swapCost(st.ship, slot, id);
  st.ship[slot] = { id, lv: 1 };
  return true;
}
export function canSell(st, slot) {
  const cur = st.ship[slot];
  return !!cur && !(REQUIRED[slot] === cur.id && cur.lv === 1);
}
/** Sell what's in a slot. Required slots get their free part back. */
export function sell(st, slot) {
  if (!canSell(st, slot)) return false;
  const cur = st.ship[slot];
  st.credits += spent(cur.id, cur.lv);
  st.ship[slot] = REQUIRED[slot] ? { id: REQUIRED[slot], lv: 1 } : null;
  return true;
}
export function canUpgrade(st, slot) {
  const cur = st.ship[slot];
  return !!cur && cur.lv < MAX_LV && st.credits >= upPrice(cur.id, cur.lv);
}
export function upgrade(st, slot) {
  if (!canUpgrade(st, slot)) return false;
  const cur = st.ship[slot];
  st.credits -= upPrice(cur.id, cur.lv);
  cur.lv++;
  return true;
}
/** One level down, with that upgrade's price back. */
export function downgrade(st, slot) {
  const cur = st.ship[slot];
  if (!cur || cur.lv <= 1) return false;
  cur.lv--;
  st.credits += upPrice(cur.id, cur.lv);
  return true;
}

/** The energy the guns want per second against what the generator makes: the hangar's main trade-off. */
export function energyBudget(ship) {
  let use = 0;
  for (const k of ["front", "rear", "podL", "podR"]) if (ship[k]) use += energyPerSecond(ship[k].id, ship[k].lv);
  const g = PARTS[ship.gen.id];
  return { use, make: g.rate[ship.gen.lv - 1], store: g.cap[ship.gen.lv - 1] };
}

/** The numbers the engine flies with. */
export function shipStats(ship) {
  const g = PARTS[ship.gen.id], sh = PARTS[ship.shield.id], hu = PARTS[ship.hull.id];
  const gi = ship.gen.lv - 1, si = ship.shield.lv - 1;
  const part = (k) => (ship[k] ? { id: ship[k].id, lv: ship[k].lv } : null);
  return {
    front: part("front"), rear: part("rear"), podL: part("podL"), podR: part("podR"), special: part("special"),
    genRate: g.rate[gi], genCap: g.cap[gi],
    shieldCap: sh.cap[si], shieldRegen: sh.regen[si], shieldDelay: sh.delay,
    hull: hu.hull[ship.hull.lv - 1],
  };
}

export { partsFor };
