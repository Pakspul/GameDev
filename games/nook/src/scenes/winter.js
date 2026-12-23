// "Canal in winter": the same corner under snow, with everyone out on the ice.
import { town } from "./town.js";
import { SPOTS, FIRST } from "./winter.hides.js";
import { unpackAll } from "../hide.js";

const GONE = new Set(["tulips-red", "tulips-yellow", "pot-pink", "pot-yellow", "daisies", "poppies", "parasol", "swan", "boat", "rowboat", "gardener", "painter", "easel", "football", "flowerstall", "vases", "wheelbarrow", "can", "gull", "planter", "lemons"]);
const p = town((o, x, y) => (GONE.has(o) || (o === "boy" && (x > 15 || y > 17)) || (o === "bench" && x > 20) ? null : o === "fountain" ? "xmastree" : o === "greengrocer" ? "koekstall" : o === "tree" && x > 20 && y < 16 ? "xmastree" : o));
const { put } = p;

// ---- The park and the square ----
put("snowman", 19.1, 15.6, { wants: "carrot" }); put("snowman-nose", 6.9, 16.3); put("snowman-nose", 12.3, 14.9, { flip: true });
put("firepit", 8.3, 18.9); put("sled", 11.5, 11.9); put("sled", 21.0, 16.9, { flip: true }); put("sled", 4.3, 14.6);
put("cook", 14.0, 15.8, { wants: "mug", gift: "key" }); put("skater-girl", 7.2, 18.3); put("skater", 9.7, 18.2, { flip: true }); put("violinist", 8.3, 17.4);
put("bush", 11.4, 14.0); put("cypress", 13.3, 13.9); put("hedge", 8.2, 12.95); put("bush2", 10.6, 13.3); put("sack", 9.9, 19.9); put("crate", 3.1, 19.8, { id: "crate2" }); put("barrel", 1.6, 19.7, { id: "barrel5" });
put("crate", 6.6, 20.3, { id: "crate3" }); put("basket", 12.0, 10.0, { id: "basket4" }); put("xmastree", 4.9, 8.45); put("bush2", 17.5, 8.3); put("barrel", 16.2, 8.3); put("bush", 18.6, 18.9); put("cafetable", 10.7, 19.9);
put("firepit", 18.2, 11.6); put("lady", 17.1, 11.3); put("crate", 19.5, 11.7, { id: "crate4" });

// ---- On the ice ----
put("goalsign", 6.4, 23.1); put("skater", 5.6, 23.6); put("skater-girl", 9.1, 23.3, { wants: "skate" }); put("boy", 11.6, 22.9, { flip: true }); put("girl", 2.3, 23.2); put("sled", 1.0, 23.75); put("skater", 20.3, 23.2, { flip: true }); put("sled", 13.1, 23.7, { flip: true });
put("barrel", 12.9, 22.5, { id: "barrel6" }); put("hedge", 13.3, 25.9); put("bush2", 9.5, 25.6); put("snowman-nose", 20.4, 25.4); put("crate", 2.4, 25.3, { id: "crate5" });

export const WINTER = {
  id: "winter", rev: 1, w: 22, h: 26, ground: "ground-winter", look: "winter", drift: "snow", amb: "wind", kinds: ["bell", "mitten", "ginger", "bauble", "robin", "key"],
  counts: { bell: 8, mitten: 9, ginger: 8, bauble: 9, robin: 8 }, things: [...p.things, ...unpackAll(FIRST)], spots: SPOTS,
  land: [[0.3, 7.9, 21.7, 12.7], [0.3, 12.9, 14.1, 20.7], [18.2, 13.2, 21.7, 20.4], [14.3, 12.7, 18.1, 20.6], [0.3, 24.75, 21.7, 25.7], [0.6, 22.2, 13.6, 24.0], [18.7, 22.2, 21.5, 24.0]], water: [],
};
