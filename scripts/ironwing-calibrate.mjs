#!/usr/bin/env node
// Ironwing: how often the autopilot wins a level of threat T with a ship of power P. Used to tune shop.js
// POWER and config.js THREAT so that power P handles threat P (docs/IRONWING.md, "Endless regions").
//
//   node scripts/ironwing-calibrate.mjs [runs per cell, default 6]
import { START_SHIP } from "../games/ironwing/src/config.js";
import { cloneShip, fullShip, shipPower } from "../games/ironwing/src/shop.js";
import { REGIONS } from "../games/ironwing/src/levels/index.js";
import { generateLevel } from "../games/ironwing/src/levels/generate.js";
import { World } from "../games/ironwing/src/engine.js";
import { autoplay } from "../games/ironwing/src/bot.js";

const RUNS = +process.argv[2] || 6;
const RATIOS = (process.argv[3] || "0.5,1,2,4,8").split(",").map(Number);
/** A player's ship: the starting parts at level L. */
const plain = (L) => { const s = cloneShip(START_SHIP); for (const k of ["front", "gen", "shield", "hull", "special"]) s[k].lv = L; return s; };
const ships = [
  ["start parts L1", plain(1)], ["start parts L3", plain(3)], ["start parts L6", plain(6)],
  ["full L4", fullShip(START_SHIP, 4)], ["full L8", fullShip(START_SHIP, 8)], ["full L12", fullShip(START_SHIP, 12)], ["full L18", fullShip(START_SHIP, 18)],
];
console.log("won% / destroyed% / hull left%");
console.log("ship".padEnd(16), "power", RATIOS.map((r) => ("T=P×" + r).padStart(12)).join(""));
for (const [name, ship] of ships) {
  const P = shipPower(ship);
  const cells = [];
  for (const ratio of RATIOS) {
    let won = 0, killed = 0, hull = 0;
    for (let k = 0; k < RUNS; k++) {
      const n = 6 + k * 3 + (k % 2); // a mix of ordinary and boss levels
      const L = generateLevel(REGIONS.sahara, n, P * ratio);
      const w = autoplay(new World({ level: L, ship, seed: 100 + k }), { limit: 400 });
      if (w.status === "won") won++;
      killed += w.destroyed; hull += Math.max(0, w.ship.hull) / w.ship.hullMax;
    }
    cells.push(`${Math.round((won / RUNS) * 100)}/${Math.round((killed / RUNS) * 100)}/${Math.round((hull / RUNS) * 100)}`);
  }
  console.log(name.padEnd(16), P.toFixed(2).padStart(5), cells.map((c) => c.padStart(12)).join(""));
}
