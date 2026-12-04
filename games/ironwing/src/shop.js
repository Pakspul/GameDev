// The hangar's rules: buying, selling and upgrading parts, and turning a ship (parts and levels) into the
// numbers the engine flies with. Pure functions on { credits, ship }; the shell saves the result.
//
// Selling (or swapping a part for another) gives back everything spent on it: its price and every upgrade.
// So a wrong choice is never permanent, and the credits always add up (tests/ironwing/rules.test.mjs).
//
// Blueprints: a part with `bp: "<region>"` (config.js) can only be bought once you own its blueprint
// (st.bp: a list of part ids). Bosses in that region hand them out one by one, in the order the parts are listed
// in PARTS (levels/index.js earnedBlueprints).
import { PARTS, SLOTS, START_SHIP, MAX_LV, PRICE_STEP, slotKind, partsFor } from "./config.js";
import { dps, energyPerSecond } from "./weapons.js";

export { MAX_LV };
/** What going from level lv to lv + 1 costs: `up` × lv, and past level 9 × PRICE_STEP for every level more, so
 *  the price keeps pace with a part that grows a curve step a level. */
export const upPrice = (id, lv) => Math.round(PARTS[id].up * lv * Math.pow(PRICE_STEP, Math.max(0, lv - 9)));
/** Everything spent on a part at level lv. */
export function spent(id, lv) {
  let sum = PARTS[id].price;
  for (let l = 1; l < lv; l++) sum += upPrice(id, l);
  return sum;
}
/** Slots that are never empty: selling puts the free starting part back. */
export const REQUIRED = { front: "needle", gen: "cell", shield: "film", hull: "frame", special: "pulse" };

export function cloneShip(ship) {
  const s = {};
  for (const k of SLOTS) s[k] = ship[k] ? { id: ship[k].id, lv: ship[k].lv } : null;
  return s;
}
/** Saves from before 2026-12-04 had a rear gun: it became the secondary slot, its guns turned to fire ahead
 *  (same prices, so the ship keeps its worth). */
const OLD_SECOND = { tail: "wings", sweep: "rockets", flak: "flak" };
/** A saved ship, checked: unknown parts or levels fall back to the start. */
export function cleanShip(raw) {
  const s = cloneShip(START_SHIP);
  if (!raw || typeof raw !== "object") return s;
  if (raw.second == null && raw.rear && OLD_SECOND[raw.rear.id]) raw = { ...raw, second: { id: OLD_SECOND[raw.rear.id], lv: raw.rear.lv } };
  for (const k of SLOTS) {
    const p = raw[k];
    if (p === null && !REQUIRED[k]) s[k] = null;
    else if (p && PARTS[p.id] && slotKind(k) === PARTS[p.id].slot) s[k] = { id: p.id, lv: Math.max(1, Math.min(MAX_LV, p.lv | 0)) };
  }
  return s;
}
/** The best parts for slots the "full ship" fills itself (generator and shield always; the rest when empty). */
const BEST = { second: "flak", podL: "hunter", podR: "hunter", gen: "sun", shield: "bastion" };
/** The level selector's "full ship": every slot filled and at level `lv` (10, the last hand-tuned level, unless
 *  asked for more), keeping your own guns. */
export function fullShip(ship, lv = 10) {
  const s = cloneShip(ship);
  for (const k of SLOTS) {
    const id = k === "gen" || k === "shield" || !s[k] ? BEST[k] : s[k].id;
    s[k] = { id, lv: Math.max(1, Math.min(MAX_LV, lv)) };
  }
  return s;
}
/** The lowest level (at least 10) at which the full ship has `power` or more: the selector's full ship for a
 *  deep level. */
export function fullShipFor(ship, power) {
  for (let lv = 10; lv < MAX_LV; lv++) if (shipPower(fullShip(ship, lv)) >= power) return fullShip(ship, lv);
  return fullShip(ship, MAX_LV);
}
export const shipValue =(ship) => SLOTS.reduce((sum, k) => sum + (ship[k] ? spent(ship[k].id, ship[k].lv) : 0), 0);

/** What buying `id` into `slot` would cost after the old part's refund (negative: you get credits back). */
export function swapCost(ship, slot, id) {
  const cur = ship[slot];
  return PARTS[id].price - (cur ? spent(cur.id, cur.lv) : 0);
}
/** A region's blueprint parts, in the order its bosses hand them out. */
export const blueprintsOf = (region) => Object.keys(PARTS).filter((id) => PARTS[id].bp === region);
/** Can `id` be bought: not a blueprint part, or its blueprint is owned. */
export const owns = (st, id) => !PARTS[id].bp || (Array.isArray(st.bp) && st.bp.includes(id));
/** A saved list of blueprints, checked: known blueprint parts only, each once; plus any blueprint part already
 *  fitted to the ship (so a part on the ship is never locked). */
export function cleanBp(raw, ship) {
  const out = [];
  for (const id of Array.isArray(raw) ? raw : []) if (PARTS[id] && PARTS[id].bp && !out.includes(id)) out.push(id);
  if (ship) for (const k of SLOTS) if (ship[k] && PARTS[ship[k].id].bp && !out.includes(ship[k].id)) out.push(ship[k].id);
  return out;
}
export function canBuy(st, slot, id) {
  const cur = st.ship[slot];
  if (!PARTS[id] || slotKind(slot) !== PARTS[id].slot || (cur && cur.id === id) || !owns(st, id)) return false;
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
  for (const k of ["front", "second", "podL", "podR"]) if (ship[k]) use += energyPerSecond(ship[k].id, ship[k].lv);
  const g = PARTS[ship.gen.id];
  return { use, make: g.rate[ship.gen.lv - 1], store: g.cap[ship.gen.lv - 1] };
}

/** The numbers the engine flies with. */
export function shipStats(ship) {
  const g = PARTS[ship.gen.id], sh = PARTS[ship.shield.id], hu = PARTS[ship.hull.id];
  const gi = ship.gen.lv - 1, si = ship.shield.lv - 1;
  const part = (k) => (ship[k] ? { id: ship[k].id, lv: ship[k].lv } : null);
  return {
    front: part("front"), second: part("second"), podL: part("podL"), podR: part("podR"), special: part("special"),
    genRate: g.rate[gi], genCap: g.cap[gi],
    shieldCap: sh.cap[si], shieldRegen: sh.regen[si], shieldDelay: sh.delay,
    hull: hu.hull[ship.hull.lv - 1],
  };
}

export { partsFor };

// ---- Power ----------------------------------------------------------------------------------------------------
// One number for how strong a ship is, in the same units as a level's threat (config.js THREAT): a ship of
// power P handles a level of threat P, and the starting ship is power 1. It is the geometric mean of
//   attack:  damage per second of every gun (all streams hitting; × its `splash` for a gun whose hit hurts a
//            group, such as flak) plus the special's damage over its charge time, slowed by the generator when
//            the guns want more energy than it makes
//   defence: hull + shield, plus a bit for the shield's recharge and for guard pods
// each as a multiple of the starting ship's. Threat multiplies enemy health (attack answers that) and, past the
// bullet cap, the damage of every hit (defence answers that), so both halves count the same.
// POWER.k scales the result so the autopilot (bot.js) wins about as often at threat = power as it does with the
// starting ship on level 1; tests/ironwing/generate.test.mjs checks the calibration.
export const POWER = { k: 1, regen: 4, guard: 0.6 };
function attack(ship) {
  let want = 0, use = 0;
  for (const k of ["front", "second", "podL", "podR"]) {
    const p = ship[k];
    if (!p || !PARTS[p.id].rate) continue;
    want += dps(p.id, p.lv) * (PARTS[p.id].splash || 1); use += energyPerSecond(p.id, p.lv);
  }
  const make = PARTS[ship.gen.id].rate[ship.gen.lv - 1];
  const fed = use > make ? make / use : 1;
  const sp = PARTS[ship.special.id], i = ship.special.lv - 1;
  const special = sp.dps ? (sp.dps[i] * sp.dur) / sp.charge[i] : sp.n ? (sp.n[i] * sp.dmg[i]) / sp.charge[i] : sp.dmg[i] / sp.charge[i];
  return want * fed + special;
}
function defence(ship) {
  const sh = PARTS[ship.shield.id], si = ship.shield.lv - 1;
  let d = PARTS[ship.hull.id].hull[ship.hull.lv - 1] + sh.cap[si] + sh.regen[si] * POWER.regen;
  for (const k of ["podL", "podR"]) if (ship[k] && ship[k].id === "guard") d += PARTS.guard.guard[ship[k].lv - 1] * POWER.guard * 10 / PARTS.guard.cool[ship[k].lv - 1];
  return d;
}
const A0 = attack(START_SHIP), D0 = defence(START_SHIP);
/** The ship's power: 1 for the starting ship. */
export function shipPower(ship) {
  return POWER.k * Math.sqrt((attack(ship) / A0) * (defence(ship) / D0));
}
