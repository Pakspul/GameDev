// "The windmill", 22 x 26 units (ground: groundmill() in blender/nook/places.py). A meadow, the mill and the barn on
// a sandy road, a ditch with a little bridge, tulip fields on the left and an orchard on the right.
import { pencil } from "../hide.js";
import { SPOTS, FIRST } from "./mill.hides.js";
import { unpackAll } from "../hide.js";

const p = pencil(5), { put, row, scatter, strew, things } = p;

// ---- The meadow ----
row(["tree", "cypress", "tree2", "bush"], [0.5, 2.0, 9.6, 11.0, 12.6, 14.0, 18.8, 20.4, 21.8], 2.6);
row("fence", [1.0, 3.0, 9.4, 11.4, 13.4], 3.6);
put("cow", 10.2, 5.2); put("cow-brown", 12.4, 6.7, { flip: true }); put("cow", 1.4, 6.0, { flip: true }); put("sheep", 11.6, 8.3); put("sheep", 9.4, 7.2, { flip: true }); put("sheep", 13.1, 4.9);
put("haybale", 10.6, 9.3); put("haybale", 11.5, 9.5); put("haybale", 11.05, 9.4, { lift: 0.41, key: 9.95 }); put("bush2", 8.6, 5.0); put("sunflowers", 13.9, 8.3); put("beehive", 9.0, 9.6); put("beehive", 2.1, 8.3);
scatter(["tuft", "daisies", "tuft", "poppies"], 26, 0.5, 4.2, 13.6, 9.6, 0.9);

// ---- The mill ----
put("millbody", 5.5, 9.0); put("sails", 5.5, 9.0, { lift: 2.85, key: 11.2 });
put("sack", 3.4, 9.9); put("sack", 3.0, 10.2); put("sack", 7.5, 10.1); put("barrel", 7.95, 10.35, { id: "barrel1" }); put("ladder", 7.4, 9.3); put("cheeses", 4.35, 10.5); put("crate", 2.2, 10.3, { id: "crate1" }); put("chest", 1.1, 9.9, { id: "chest1" });
put("pot-yellow", 6.55, 10.3); put("bucket", 6.9, 10.6);

// ---- The barn and its yard ----
put("barn", 17.4, 7.8); put("shutters", 19.05, 8.88, { key: 8.83, lift: 0.7, id: "window1" });
put("tractor", 20.6, 10.5); put("haybale", 14.4, 9.5); put("haybale", 14.1, 10.2); put("well", 13.4, 11.0, { key: 10.95 }); put("wheelbarrow", 19.0, 10.1); put("churn", 15.5, 9.4); put("churn", 15.95, 9.6); put("goose", 16.5, 10.5); put("goose", 17.5, 10.3, { flip: true }); put("goose", 18.0, 10.7);
put("barrel", 15.2, 9.9, { id: "barrel2" }); put("basket", 18.4, 9.6, { id: "basket1" }); put("sack", 21.6, 9.1); put("ladder", 20.4, 9.0); put("postbox-locked", 8.9, 10.8, { id: "post" });
things.splice(things.findIndex((t) => t.o === "well"), 1);

// ---- The road ----
put("cheesecart", 4.2, 12.6); put("bicycle", 1.6, 12.5); put("bicycle-red", 14.6, 12.2); put("signboard", 13.3, 12.8); put("suitcase", 6.7, 12.6, { id: "case1" }); put("lady", 7.4, 11.7); put("postie", 16.7, 11.9);
put("van", 19.4, 13.2, { id: "van" }); put("cheeses", 5.8, 13.0); put("well", 8.6, 13.9);

// ---- The bank of the ditch ----
row("fence", [1.0, 3.0, 5.0, 7.0], 14.9); row("fence", [15.4, 17.4, 19.4, 21.4], 14.9);
put("bush", 0.7, 13.9); put("bush2", 6.4, 14.3); put("tuft", 3.3, 13.9); put("basket", 2.6, 14.1, { id: "basket2" }); put("bush", 14.5, 14.2); put("bench", 16.0, 13.7); put("tulips-yellow", 17.2, 13.9);
put("swan", 6.0, 16.3); put("rowboat", 2.0, 16.4); put("swan", 16.8, 16.2, { flip: true }); put("rowboat", 20.6, 16.5, { flip: true });
scatter(["tuft", "daisies", "poppies"], 14, 0.4, 13.0, 9.6, 14.6, 0.9); scatter(["tuft", "daisies", "poppies"], 14, 13.2, 13.0, 21.6, 14.6, 0.9);

// ---- The tulip fields ----
["red", "yellow", "pink", "purple", "white", "red", "yellow"].forEach((c, j) => { for (let i = 0; i < 4; i++) if (!(j === 2 && i === 2) && !(j === 5 && i === 1)) put("tulipbed-" + c, 1.2 + i * 2.4, 18.5 + j * 1.05); });
put("wheelbarrow", 6.2, 20.8); put("scarecrow", 3.7, 23.9); put("crate", 10.35, 18.4, { id: "crate2" }); put("bucket", 10.3, 20.5); put("tulips-red", 10.3, 22.6); put("tulips-yellow", 10.35, 23.9);

// ---- The orchard ----
put("appletree", 14.6, 19.7); put("appletree", 20.4, 19.4); put("appletree", 17.6, 18.6); put("appletree", 21.0, 24.2); put("picnic", 16.6, 21.7); put("basket", 17.9, 20.9, { id: "basket3" }); put("apples", 14.3, 20.5); put("apples", 21.4, 20.3); put("ladder", 19.6, 19.6); put("bench", 19.4, 22.2);
put("chest", 13.4, 22.6, { id: "chest2" }); put("bush", 13.7, 24.6); put("bush2", 15.8, 24.2); put("beehive", 18.2, 24.6); put("sunflowers", 14.8, 23.6); put("sunflowers", 21.6, 22.0); put("barrel", 19.5, 24.9, { id: "barrel3" }); put("hedge", 17.0, 25.9); put("sheep", 19.8, 20.9); put("hedge", 20.2, 25.9); put("pumpkins", 15.9, 25.2);
put("crate", 12.9, 18.9, { id: "crate3" }); put("tree", 13.4, 27.3);
scatter(["tuft", "daisies", "tuft", "poppies"], 30, 13.2, 17.8, 21.7, 25.4, 0.95);

// ---- People ----
put("farmer", 13.2, 9.9, { wants: "lamb", gift: "key" }); put("miller", 5.5, 11.45); put("kiteboy", 11.5, 18.3, { wants: "kite" }); put("picnicker", 18.2, 22.2, { wants: "cheese", gift: "key" }); put("girl", 15.3, 21.4); put("gardener", 8.3, 21.0); put("boy", 11.4, 15.8); put("lady", 11.6, 23.0, { flip: true });

export const MILL = {
  id: "mill", rev: 1, w: 22, h: 26, ground: "ground-mill", look: "day", amb: "field", kinds: ["hen", "egg", "clog", "mushroom", "duck", "key"],
  counts: { hen: 9, egg: 9, clog: 8, mushroom: 8, duck: 6 }, things: [...things, ...unpackAll(FIRST)], spots: SPOTS,
  land: [[0.4, 4.4, 14, 10.5], [14, 9.4, 21.7, 10.6], [0.4, 10.6, 21.7, 14.9], [10.3, 14.9, 12.6, 25.7], [0.3, 17.9, 10.2, 25.4], [13.1, 17.4, 21.7, 25.6]], water: [[0.5, 15.9, 9.6, 16.7], [13.4, 15.9, 21.5, 16.7]],
};
