// "Canal corner": the first scene, 22 x 26 units (the ground is drawn to the same numbers: ground() in
// blender/nook/objects.py). From top to bottom: a row of canal houses, the pavement, a brick street, a square with
// a bakery and a fountain on the left and a park on the right, the canal with a bridge, and the near quay.
//
// put(object, x, y, options): x, y = where its middle stands. Options: lift (it stands on something this high, in
// units on the screen), key (its place in the drawing order, when it stands on or against another thing), flip.
// hide() is the same for the things to find. scatter() strews small things in the grass by itself, always the same.
const things = [];
const put = (o, x, y, opt = {}) => things.push({ o, x, y, ...opt });
const hide = (o, x, y, opt = {}) => things.push({ o, x, y, find: true, ...opt });
const row = (o, xs, y, opt) => xs.forEach((x, i) => put(Array.isArray(o) ? o[i % o.length] : o, x, y, opt));
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
function scatter(kinds, n, x0, y0, x1, y1) {
  const at = [];
  for (let k = 0; at.length < n && k < n * 20; k++) {
    const x = x0 + rnd() * (x1 - x0), y = y0 + rnd() * (y1 - y0);
    if (at.every((p) => Math.hypot(p[0] - x, p[1] - y) > 0.65)) { at.push([x, y]); put(kinds[Math.floor(rnd() * kinds.length)], x, y); }
  }
}

// ---- Behind the houses ----
row(["tree", "cypress", "tree2", "tree", "cypress", "tree2"], [0.6, 2.5, 4.3, 6.6, 8.4, 10.2, 12.2, 14, 16, 17.9, 19.6, 21.6], 2.5);
row(["cypress", "tree2"], [11.2, 12.9], 4.4);
scatter(["tuft", "daisies", "tuft"], 5, 10.9, 4.6, 12.8, 5.8);

// ---- The row of houses ----
put("house-green", -1.5, 6.73); put("house-red", 2, 6.73); put("house-blue", 5.5, 6.73); put("house-cream", 9, 6.73);
put("house-green", 14.6, 6.73); put("house-red", 18.1, 6.73); put("house-cream", 21.6, 6.73);
put("hedge", 11.85, 6.2); put("bush2", 11.3, 7.0); put("pot-yellow", 12.55, 7.0); put("wheelbarrow", 11.9, 7.35);

// ---- On the pavement ----
row("lamp", [0.3, 7.25, 12.9, 19.9], 8.85);
put("bench", 1.4, 8.3); put("planter", 4.9, 7.95); put("bicycle", 8.9, 8.35); put("bicycle-red", 9.7, 8.8);
put("carton", 11.2, 8.25); put("carton", 12.0, 8.45); put("carton", 11.6, 8.3, { lift: 0.38, key: 8.75 });
put("postbox", 14.0, 8.3); put("planter", 17.4, 7.95); put("bookcase", 21.2, 8.2); put("pot-pink", 16.35, 8.0); put("barrel", 20.5, 8.5);
put("sack", 6.6, 8.2); put("churn", 3.2, 8.35); put("churn", 3.65, 8.6); put("ladder", 8.0, 7.95); put("pot-yellow", 10.55, 7.9);
put("cafetable", 15.4, 8.5); put("suitcase", 13.4, 8.75); put("suitcase", 18.6, 8.75, { flip: true }); put("pot-pink", 19.25, 8.05); put("bucket", 7.7, 8.55);
row("bollard", [2.4, 4.8, 8.4, 11.0, 15.1, 17.6], 9.05); put("gull", 5.6, 8.95); put("signboard", 16.6, 8.95);

// ---- In the street ----
put("postie", 13.6, 10.4); put("bicycle", 5.0, 11.1); put("girl", 2.6, 10.6); put("lady", 11.5, 10.8, { flip: true }); put("boy", 9.6, 10.6);
put("crate", 0.7, 10.5); put("crate", 1.5, 10.95); put("crate", 0.95, 10.75, { lift: 0.53, key: 11.23 }); put("apples", 0.6, 11.55); put("oranges", 1.6, 11.8);
put("football", 8.6, 11.6); put("gull", 12.2, 11.3, { flip: true }); put("gull", 12.7, 11.75); put("painter", 19.3, 11.4); put("easel", 18.2, 11.3);
put("carton", 20.8, 10.2); put("carton", 21.6, 10.5); put("sack", 21.2, 11.1); put("bicycle-red", 15.9, 10.5); put("barrel", 3.9, 9.95); put("churn", 21.7, 11.6);
put("van", 16.7, 17.0); put("girl", 15.4, 13.6, { flip: true }); put("gull", 15.2, 19.1);

// ---- The square ----
put("bakery", 2.95, 16.4); put("signboard", 5.85, 17.7); put("baker", 4.5, 18.2);
put("cypress", 0.4, 13.4); put("bush", 2.0, 13.3); put("tree2", 5.2, 13.9); put("hedge", 3.4, 12.95); put("cypress", 6.3, 13.1);
put("fountain", 9.6, 15.9);
put("flowerstall", 12.4, 13.7); put("gardener", 13.75, 15.0); put("tulips-red", 11.05, 14.4); put("tulips-yellow", 11.55, 14.75); put("bucket", 12.3, 14.75); put("tulips-red", 12.85, 14.7);
put("bench", 7.2, 14.1); put("lamp", 8.4, 13.3); put("planter", 6.6, 16.5); put("bush2", 9.6, 13.2); put("pot-pink", 10.4, 13.4); put("sack", 13.9, 13.7);
put("parasol", 2.1, 19.9); put("parasol", 7.5, 19.6); put("cafetable", 10.0, 19.7);
put("greengrocer", 12.3, 17.9); put("lady", 10.1, 18.0); put("lamp", 14.05, 16.6); put("lamp", 4.75, 20.5); put("boy", 8.75, 17.5, { flip: true });
put("apples", 12.3, 19.0); put("oranges", 13.4, 18.95); put("crate", 13.8, 19.9); put("barrel", 13.0, 20.1); put("sack", 12.4, 20.3); put("apples", 13.8, 19.9, { lift: 0.53, key: 20.3 });
put("carton", 0.4, 18.2); put("sack", 0.95, 18.55); put("churn", 0.2, 18.9); put("sack", 5.3, 19.2); put("gull", 7.3, 17.7); put("gull", 8.1, 17.95, { flip: true }); put("suitcase", 5.9, 19.6);
row("bollard", [14.2], 12.9); put("pot-yellow", 7.9, 16.9); put("pot-pink", 5.75, 20.4); put("bicycle", 9.3, 20.55); put("buoypost", 11.6, 20.65);
row("railing", [0.6, 2.6, 6.6, 8.6, 10.6, 12.6], 20.92);

// ---- The park ----
row("hedge", [19.4, 21.8], 12.9);
scatter(["tuft", "daisies", "tuft", "poppies"], 16, 18.3, 13.4, 21.9, 15.3);
scatter(["tuft", "daisies", "tuft", "poppies"], 20, 18.3, 17.2, 21.9, 20.2);
put("tree", 20.4, 14.9); put("bush", 18.8, 14.4); put("bench", 21.2, 15.6); put("lamp", 18.5, 16.0);
put("tree2", 19.4, 19.0); put("cypress", 21.6, 18.4); put("bush2", 20.7, 19.5); put("bush", 21.4, 20.5); put("tulips-yellow", 18.4, 17.7);
put("boy", 20.2, 16.7); put("football", 19.5, 16.8); put("bucket", 18.9, 17.4); put("hedge", 19.5, 20.6); put("wheelbarrow", 20.8, 17.9, { flip: true }); put("gull", 21.4, 17.0);

// ---- On the water ----
put("boat", 8.6, 23.5); put("rowboat", 12.7, 22.9); put("swan", 3.0, 22.7); put("swan", 4.4, 23.5, { flip: true }); put("rowboat", 20.4, 23.5); put("rowboat", 1.0, 23.9, { flip: true }); put("swan", 18.9, 22.8);

// ---- The near quay ----
row("hedge", [1.2, 3.6], 26.0); put("lamp", 5.3, 25.4); put("crate", 7.0, 25.4); put("barrel", 7.75, 25.5); put("sack", 8.45, 25.6); put("tulips-red", 9.4, 25.4); put("tulips-yellow", 9.95, 25.6); put("bench", 11.8, 25.7);
put("bush", 13.6, 26.0); put("bicycle", 3.0, 25.15); put("tree", 0.2, 27.4); put("bush", 19.3, 25.8); put("tree2", 21.6, 27.2); put("planter", 20.2, 25.2); put("gull", 10.7, 25.2); put("suitcase", 4.4, 25.3);
put("postie", 16.1, 24.0, { flip: true }); put("churn", 6.3, 25.3); put("pot-pink", 13.0, 25.2); put("buoypost", 18.5, 25.1);

// ---- Lookalikes: things in the colours and shapes of what's hidden, so nothing gives itself away ----
put("pumpkins", 9.05, 18.45); put("pumpkins", 20.1, 25.3); put("pumpkins", 14.0, 19.65);
put("vases", 7.0, 15.35); put("vases", 18.95, 8.5); put("parcels", 12.75, 9.75); put("parcels", 4.35, 9.95); put("parcels", 19.9, 11.7);
put("breadcrate", 3.4, 18.55); put("breadcrate", 6.65, 17.45); put("lemons", 11.4, 19.05, { key: 19.02 }); put("lemons", 17.1, 11.6); put("lemons", 9.95, 25.05);
put("can", 10.35, 14.45); put("can", 6.1, 8.5); put("can", 19.0, 14.9, { flip: true }); put("can", 7.55, 25.05);
put("pot-yellow", 0.75, 8.55); put("tulips-yellow", 14.75, 8.1); put("tulips-yellow", 5.95, 14.85); put("sack", 1.7, 10.35); put("churn", 14.15, 18.4);

// ---- To find: each where it blends in, most of them half behind something. `npm run nook:seek` tells how well. ----
const on = (o, x, y, key, opt) => hide(o, x, y, { key, lift: 0.001, ...opt });       // it stands on something, so no shadow
on("duck", 11.72, 13.93, 14.74);                    // among the yellow tulips
on("duck-back", 11.55, 18.78, 19.2);               // on the lemons
on("duck", 16.3, 17.42, 18.4);                      // on the yellow van
on("duck", 7.95, 16.55, 16.92, { flip: true });     // in a pot of yellow flowers
hide("duck", 6.25, 22.6);                          // in the canal, behind the boat
on("duck-back", 10.05, 24.8, 25.55);               // in the tulips on the quay
hide("cat", 9.2, 18.15, { flip: true });          // behind the pumpkins
on("cat-grey", 13.45, 3.5, 7.7);                   // on a slate roof
hide("cat-black", 6.55, 13.2);                     // in the shade of the cypress
on("cat", 7.22, 24.85, 25.68);                     // on the crate
hide("cat-grey", 2.8, 8.28);                        // behind the milk churns
on("clog", 3.55, 18.3, 18.9);                      // on the bread
on("clog-red", 13.75, 19.35, 20.5);                // on the apples
hide("clog-up", 1.15, 10.98, { key: 11.3 });       // against the crates
hide("clog-red", 9.35, 8.75, { flip: true });      // behind the red bicycle
hide("clog", 8.4, 24.86, { key: 25.45 });         // between barrel and sack
on("letter-lean", 12.6, 9.3, 9.8);                 // behind the parcels
on("letter-kraft", 11.35, 7.95, 8.8);              // on the cartons
on("letter", 10.05, 19.2, 19.95);                  // on a white table
hide("letter-lean", 17.95, 22.9);                  // against the wall of the bridge
on("letter-kraft", 21.35, 10.1, 10.75, { flip: true });   // on the cartons
hide("key-iron", 9.55, 20.75);                     // behind the railing
hide("key-iron", 8.75, 10.15);                     // on the drain cover
on("key", 6.65, 17.12, 17.8);                      // on the bread
hide("key-up", 19.55, 15.15);                       // in the grass, by the yellow watering can
on("key", 17.05, 11.32, 11.85);                    // on the lemons
on("teapot", 7.42, 15.42, 15.7);                  // on the rack of Delft blue
hide("teapot-clay", 10.75, 13.6, { key: 13.42 });  // among the flower pots
on("teapot", 9.05, 15.3, 16.95);                   // on the fountain
hide("teapot-clay", 20.65, 18.15, { key: 18.2 });  // in the park, by the wheelbarrow

/** rev: raise it when the things to find change; a half-played scene then starts again (stars stay). */
export const CANAL = { id: "canal", rev: 2, w: 22, h: 26, kinds: ["duck", "clog", "letter", "key", "teapot", "cat"], things };
