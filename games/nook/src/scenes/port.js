// The harbour, 22 x 26 units (ground: groundharbour() in blender/nook/places.py), by day (harbour.js) and after dark
// (lights.js). From top to bottom: warehouses and houses, a pavement, the quay with a crane and the fish market, the
// pier; on the right the beach with its huts; at the bottom a breakwater with the lighthouse.
import { pencil } from "../hide.js";

export function port(night = false) {
  const p = pencil(11), { put, row, scatter, strew } = p, day = !night;

  // ---- Behind ----
  row(["cypress", "tree", "bush", "tree2"], [0.4, 2.4, 4.4, 6.2, 8.6, 10.4, 12.0, 13.4, 15.2, 17.4, 19.2, 21.4], 2.6);
  scatter(["tuft", "daisies"], 7, 10.7, 4.2, 11.6, 6);
  put("warehouse", 2.6, 6.73); put("warehouse-blue", 7.9, 6.73);
  put("house-cream", 13.1, 6.73); put("house-red", 16.8, 6.73); put("house-green", 20.5, 6.73);
  put("bush2", 5.25, 7.3); put("hedge", 10.95, 6.3); put("ladder", 11.05, 7.6);
  put("door", 17.85, 7.45, { key: 7.63, lift: 0.001, id: "door1" }); put("door-blue", 14.15, 7.45, { key: 7.63, lift: 0.001, id: "door2" });
  put("shutters", 20.5, 7.6, { key: 7.62, lift: 2.04, id: "window1" }); put("shutters-red", 13.1, 7.6, { key: 7.62, lift: 2.04, id: "window2" });

  // ---- The pavement ----
  row("lamp", [5.25, 11.7, 18.9], 8.75);
  put("bench", 15.6, 8.35); put("bicycle", 20.1, 8.4); put("bicycle-red", 9.9, 8.3); put("pot-pink", 12.2, 8.05); put("planter", 19.4, 7.95); put("postbox-locked", 16.6, 8.45, { id: "post" }); put("barrel", 0.6, 8.2, { id: "barrel1" });
  put("sack", 4.5, 8.3); put("sack", 4.95, 8.55); put("churn", 10.95, 8.4); put("signboard", 13.0, 8.7); put("suitcase", 21.4, 8.7, { id: "case1" });

  // ---- The quay ----
  put("fishstall", 3.4, 11.3); put("crane", 11.6, 13.2); put("anchorbig", 0.95, 12.5);
  put("fishcrate", 1.1, 10.2); put("fishcrate-red", 1.9, 10.55); put("fishcrate", 1.5, 10.35, { lift: 0.3, key: 10.9 }); put("fishcrate-red", 5.7, 11.4); put("fishcrate", 5.95, 12.05); put("fishcrate-red", 7.7, 9.75); put("fishcrate", 8.6, 10.0); put("fishcrate", 8.15, 9.85, { lift: 0.3, key: 10.35 });
  put("netpile", 7.6, 12.4); put("netpile", 10.0, 11.0, { flip: true }); put("lobsterpot", 8.9, 12.7); put("lobsterpot", 9.75, 12.85); put("lobsterpot", 9.3, 12.75, { lift: 0.4, key: 13.2 }); put("lobsterpot", 12.6, 9.6);
  put("crate", 6.4, 9.6, { id: "crate1" }); put("crate", 12.6, 11.6, { id: "crate2" }); put("barrel", 10.95, 9.7, { id: "barrel2" }); put("barrel", 4.15, 13.2, { id: "barrel3" }); put("chest", 8.7, 11.35, { id: "chest1" }); put("basket", 6.0, 10.7, { id: "basket1" }); put("basket", 2.6, 12.9, { id: "basket2" });
  put("ropecoil", 1.95, 13.3); put("ropecoil-blue", 11.95, 10.55); put("ropecoil", 6.75, 10.9, { flip: true }); put("bucket", 5.45, 10.4); put("bucket", 9.5, 9.6); put("buoybig", 13.0, 13.4); put("sack", 7.1, 10.0);
  row("bollard", [0.9, 3.2, 8.3, 10.6, 12.5], 14.0);
  if (day) { put("gull", 6.6, 12.9); put("gull", 2.4, 9.6, { flip: true }); put("gull", 11.2, 12.2); }

  // ---- The pier ----
  put("trawler", 10.75, 17.4); put("sailboat", 1.9, 17.6); put("rowboat", 1.2, 21.5); put("sailboat-blue", 12.0, 21.8); put("rowboat", 10.2, 23.4, { flip: true });
  put("buoybig-green", 3.6, 15.4); put("buoybig", 14.4, 22.6); put("buoypost", 0.5, 23.6);
  put("ropecoil", 7.0, 15.1); put("lobsterpot", 5.2, 16.3); put("fishcrate", 7.0, 17.1); put("bucket", 5.15, 18.6); put("barrel", 3.4, 20.2, { id: "barrel4" }); put("crate", 8.75, 20.3, { id: "crate3" }); put("bench", 6.1, 20.3); put("suitcase", 4.5, 21.9, { id: "case2" });
  put("netpile", 8.4, 21.6); put("lobsterpot", 3.3, 21.5); put("ropecoil-blue", 6.9, 21.9);
  if (day) { put("gull", 5.4, 14.9); put("gull", 9.0, 22.2, { flip: true }); }

  // ---- The beach ----
  put("beachhut", 15.3, 10.6); put("beachhut-yellow", 17.5, 10.6); put("beachhut", 19.7, 10.6, { flip: true }); put("beachhut-yellow", 21.6, 10.6);
  put("icecart", 15.6, 13.1); put("parasol", 18.6, 13.5, { id: "table1" }); put("parasol", 20.5, 17.4, { id: "table2" });
  put("beachchair", 17.2, 15.4); put("beachchair-blue", 18.4, 15.6); put("beachchair-blue", 20.6, 13.3, { flip: true }); put("beachchair", 21.4, 14.6); put("beachchair", 18.0, 18.8, { flip: true }); put("beachchair-blue", 16.9, 19.1);
  put("sandcastle", 16.0, 17.3); put("sandcastle", 20.3, 20.4, { flip: true }); put("beachball", 19.2, 16.7); put("beachball", 16.7, 20.8); put("seal", 18.3, 21.8); put("rowboat", 21.1, 21.6); put("basket", 19.4, 14.7, { id: "basket3" }); put("chest", 19.2, 19.1, { id: "chest2" });
  put("suitcase", 15.2, 14.9, { id: "case3" }); put("bucket", 15.1, 16.1); put("barrel", 21.4, 11.7, { id: "barrel5" }); put("tuft", 21.6, 12.7); put("tuft", 14.6, 11.6);
  scatter(["tuft"], 9, 15.5, 12.2, 21.8, 22.5, 1.6);

  // ---- The breakwater ----
  put("lighthouse", 11.7, 25.3); put("crate", 0.8, 25.6, { id: "crate4" }); put("barrel", 1.7, 25.7, { id: "barrel6" }); put("lobsterpot", 2.8, 25.6); put("fishcrate-red", 3.9, 25.6); put("ropecoil", 5.0, 25.5); put("bench", 6.6, 25.6); put("buoybig", 8.3, 25.6); put("netpile", 9.3, 25.8); put("bucket", 7.6, 25.3); put("anchorbig", 13.6, 26.0);
  // clutter, where there is still room
  strew(["fishcrate", "fishcrate-red", "lobsterpot", "ropecoil", "bucket", "sack", "barrel", "crate"], 7, 0.6, 9.3, 12.8, 13.4, 0.85);
  return p;
}
export const AREAS = {
  land: [[0.3, 7.9, 21.7, 13.6], [4.8, 14.2, 7.4, 19.3], [2.9, 19.6, 9.3, 22.1], [15.0, 11.4, 21.7, 20.6], [17.4, 20.5, 21.7, 22.4], [0.3, 25.0, 13.4, 25.7]],
  water: [[0.4, 14.9, 4.2, 23.8], [8.1, 15.2, 13.0, 23.9]],
};
