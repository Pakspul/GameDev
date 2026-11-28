// The garage: repairs, upgrades, the ram plate, what you carry (ammo, mines, oil, turbos) and the car
// dealer. Pure functions on the save's money and car; every one checks the price first, so money can
// never go below zero. Nothing here is for sale for real money: cash is only won by racing.
//
// You can never get stuck: a car below half its hp is patched up to half for free, and every race
// starts with some free ammo (CONFIG.race.freeAmmo).
import { CONFIG } from "../config.js";
import { specOf } from "../sim/car.js";
import { clamp } from "../rng.js";

export const UPGRADES = ["engine", "tyres", "armour", "gun"];
export const STOCK = ["ammo", "mines", "oil", "turbo"];

/** A new car of a class, as stored in the save. */
export function newCar(cls = "tincan", stock = {}) {
  const cap = CONFIG.cars[cls];
  const s = { ammo: 40, mines: 1, oil: 0, turbo: 1, ...stock };
  for (const k of STOCK) s[k] = clamp(s[k] | 0, 0, cap[k]);
  return { cls, up: { engine: 0, tyres: 0, armour: 0, gun: 0 }, ram: false, hp: 1, stock: s, spent: 0 };
}

/** A stored car made safe (old or broken saves). */
export function cleanCar(c) {
  if (!c || !CONFIG.cars[c.cls]) return newCar();
  const out = newCar(c.cls, c.stock || {});
  for (const k of UPGRADES) out.up[k] = clamp((c.up && c.up[k]) | 0, 0, CONFIG.upgrades.max);
  out.ram = !!c.ram;
  out.hp = clamp(Number(c.hp) || 0, 0.05, 1);
  out.spent = Math.max(0, Math.round(Number(c.spent) || 0));
  return out;
}

export const spec = (car) => specOf(car.cls, car.up, car.ram);

export function upgradeCost(car, key) {
  const lv = car.up[key] | 0;
  if (lv >= CONFIG.upgrades.max) return null;
  return Math.round(CONFIG.cars[car.cls].up * CONFIG.upgrades.cost[lv] / 10) * 10;
}
export const ramCost = (car) => (car.ram ? null : Math.round(CONFIG.cars[car.cls].up * CONFIG.upgrades.ramPlate / 10) * 10);

/** What the dealer pays for your car: part of its price and part of what you spent on it. */
export function carValue(car) {
  const T = CONFIG.tradeIn;
  return Math.round((CONFIG.cars[car.cls].price * T.car + car.spent * T.upgrades) / 10) * 10;
}

/** hp a car is missing, and what fixing all of it costs. */
export function repairCost(car, to = 1) {
  const s = spec(car), missing = Math.max(0, to - car.hp) * s.hp;
  return Math.ceil(missing * CONFIG.cars[car.cls].repair / 5) * 5;
}

function pay(save, cost) {
  if (cost == null || cost > save.cash) return false;
  save.cash -= cost;
  return true;
}

export function buyUpgrade(save, key) {
  const cost = upgradeCost(save.car, key);
  if (!pay(save, cost)) return { ok: false, cost };
  // More armour makes the bar longer, not emptier: keep the same share of hp.
  save.car.up[key]++;
  save.car.spent += cost;
  return { ok: true, cost };
}

export function buyRam(save) {
  const cost = ramCost(save.car);
  if (!pay(save, cost)) return { ok: false, cost };
  save.car.ram = true;
  save.car.spent += cost;
  return { ok: true, cost };
}

/** Repair as far as the money goes, in steps of 5%, or all the way. */
export function repair(save) {
  const car = save.car, full = repairCost(car);
  if (full <= 0) return { ok: false, cost: 0 };
  if (pay(save, full)) { car.hp = 1; return { ok: true, cost: full }; }
  // Not enough for all of it: as much as can be paid.
  let to = car.hp;
  while (to < 1 && repairCost(car, Math.min(1, to + 0.05)) <= save.cash) to = Math.min(1, to + 0.05);
  const cost = repairCost(car, to);
  if (to <= car.hp || !pay(save, cost)) return { ok: false, cost: full };
  car.hp = to;
  return { ok: true, cost, partial: true };
}

/** The free patch-up: a car below half its hp is brought back to half. */
export function canPatch(car) { return car.hp < CONFIG.freeRepair; }
export function patch(save) {
  if (!canPatch(save.car)) return false;
  save.car.hp = CONFIG.freeRepair;
  return true;
}

export function stockCost(kind) { return CONFIG.stock[kind].price; }
export function stockRoom(car, kind) { return CONFIG.cars[car.cls][kind] - (car.stock[kind] | 0); }
export function buyStock(save, kind) {
  const S = CONFIG.stock[kind], room = stockRoom(save.car, kind);
  if (room <= 0) return { ok: false, full: true };
  if (!pay(save, S.price)) return { ok: false, cost: S.price };
  save.car.stock[kind] += Math.min(room, S.n);
  return { ok: true, cost: S.price };
}

/** Trade your car in for another class: you get its value back, and keep what you carry (up to the new car's room). */
export function buyCar(save, cls) {
  if (!CONFIG.cars[cls] || cls === save.car.cls) return { ok: false };
  const price = CONFIG.cars[cls].price, back = carValue(save.car);
  const net = price - back;
  if (net > save.cash) return { ok: false, cost: net };
  save.cash -= net;
  save.car = newCar(cls, save.car.stock);
  return { ok: true, cost: net };
}

/** What a car carries into a race: at least the free ammo. */
export function raceStock(car) {
  const s = { ...car.stock };
  s.ammo = Math.max(s.ammo, Math.min(CONFIG.race.freeAmmo, CONFIG.cars[car.cls].ammo));
  return s;
}
