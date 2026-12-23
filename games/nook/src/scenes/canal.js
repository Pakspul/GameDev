// "Canal corner": the first scene, by day. What stands there: town.js. What to find is hidden by hand; again and the
// round of the day use the spots in canal.hides.js (scripts/nook-hide.mjs).
import { town } from "./town.js";
import { SPOTS } from "./canal.hides.js";

const WANTS = { painter: { wants: "palette" }, gardener: { wants: "trowel" }, baker: { wants: "rollingpin" } };
const p = town();
for (const t of p.things) Object.assign(t, WANTS[t.o]);
Object.assign(p.things.find((t) => t.o === "girl" && t.x < 5), { wants: "teddy" });

// ---- To find: each where it blends in, most of them half behind something. `npm run nook:seek` tells how well. ----
const on = (o, x, y, key, opt) => p.hide(o, x, y, { key, lift: 0.001, ...opt });       // it stands on something, so no shadow
on("duck", 11.72, 13.93, 14.74);                    // among the yellow tulips
on("duck-back", 11.55, 18.78, 19.2);               // on the lemons
on("duck", 7.95, 16.55, 16.92, { flip: true });     // in a pot of yellow flowers
p.hide("duck", 6.25, 22.6);                          // in the canal, behind the boat
on("duck-back", 10.05, 24.8, 25.55);               // in the tulips on the quay
p.hide("cat", 9.2, 18.15, { flip: true });          // behind the pumpkins
on("cat-grey", 13.45, 3.5, 7.7);                   // on a slate roof
p.hide("cat-black", 6.55, 13.2);                     // in the shade of the cypress
on("cat", 7.22, 24.85, 25.68);                     // on the crate
p.hide("cat-grey", 18.95, 25.09, { flip: true });      // on the quay, in the corner
on("clog", 3.55, 18.3, 18.9);                      // on the bread
on("clog-red", 13.75, 19.35, 20.5);                // on the apples
p.hide("clog-up", 1.15, 10.98, { key: 11.3 });       // against the crates
p.hide("clog-red", 9.35, 8.75, { flip: true });      // behind the red bicycle
p.hide("clog", 8.4, 24.86, { key: 25.45 });         // between barrel and sack
on("letter-lean", 12.6, 9.3, 9.8);                 // behind the parcels
on("letter-kraft", 11.35, 7.95, 8.8);              // on the cartons
on("letter", 10.05, 19.2, 19.95);                  // on a white table
p.hide("letter-lean", 17.95, 22.9);                  // against the wall of the bridge
on("letter-kraft", 21.35, 10.1, 10.75, { flip: true });   // on the cartons
p.hide("key-iron", 9.55, 20.75);                     // behind the railing
p.hide("key-iron", 8.75, 10.15);                     // on the drain cover
on("key", 6.65, 17.12, 17.8);                      // on the bread
p.hide("key-up", 19.55, 15.15);                       // in the grass, by the yellow watering can
on("key", 17.05, 11.32, 11.85);                    // on the lemons
on("teapot", 7.42, 15.42, 15.7);                  // on the rack of Delft blue
p.hide("teapot-clay", 10.75, 13.6, { key: 13.42 });  // among the flower pots
on("teapot", 9.05, 15.3, 16.95);                   // on the fountain
p.hide("teapot-clay", 20.65, 18.15, { key: 18.2 });  // in the park, by the wheelbarrow

// in things that open
p.inside("duck", "van");                            // under the bonnet
p.inside("cat-black", "window1");
p.inside("cat", "table1", { dx: 0.02 });           // on the table, under the parasol
p.inside("clog-red", "barrel1");
p.inside("letter-kraft", "case2");
p.inside("duck-back", "basket1");
p.inside("teapot-clay", "carton2");
p.inside("letter", "post");                         // and in what needs a key
p.inside("cat-grey", "door1"); p.inside("teapot", "door2");
p.inside("clog", "chest1"); p.inside("teapot", "chest2");
// what people have lost
p.hide("teddy", 8.05, 18.35); p.hide("palette", 12.26, 19.68); on("rollingpin", 1.35, 8.12, 8.52); p.hide("trowel", 5.81, 15.23, { flip: true });
// the two who are always there
p.hide("nook", 2.8, 9.42, { flip: true }); on("cranny", 10.35, 20.25, 20.3);

/** rev: raise it when the things to find change; a half-played scene then starts again (stars stay). */
export const CANAL = {
  id: "canal", rev: 3, w: 22, h: 26, ground: "ground-canal", look: "day", amb: "water", kinds: ["duck", "clog", "letter", "key", "teapot", "cat"], things: p.things, spots: SPOTS,
  land: [[0.3, 7.9, 21.7, 12.7], [0.3, 12.9, 14.1, 20.7], [18.2, 13.2, 21.7, 20.4], [14.3, 12.7, 18.1, 20.6], [0.3, 24.75, 21.7, 25.7]], water: [[0.6, 22.0, 13.6, 23.9], [18.7, 22.0, 21.5, 23.8]],
};
