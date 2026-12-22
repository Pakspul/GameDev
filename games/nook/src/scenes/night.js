// "Canal by night": the same corner after dark. Lamps, windows and strings of lights do the rest (src/render.js).
import { town } from "./town.js";
import { SPOTS, FIRST } from "./night.hides.js";
import { unpackAll } from "../hide.js";

const GONE = new Set(["postie", "girl", "boy", "painter", "easel", "gardener", "football", "greengrocer", "apples", "oranges", "lemons", "parasol", "signboard", "ladder"]);
const p = town((o, x, y) => (GONE.has(o) || (o === "lady" && x > 11) || (o === "gull" && y > 10 && y < 20) ? null : o === "flowerstall" ? "wafflecart" : o));
const { put } = p;

// ---- Strings of lights over the square, and people still about ----
put("lightstring", 3.6, 18.9, { key: 19.6 }); put("lightstring", 7.0, 18.9, { key: 19.6 }); put("lightstring", 10.4, 18.9, { key: 19.6 });
put("lightstring", 9.2, 12.75, { key: 13.0 }); put("lightstring", 5.8, 12.75, { key: 13.0 });
put("violinist", 7.35, 17.75, { wants: "violin" }); put("stargazer", 19.1, 15.4, { wants: "telescope", gift: "key" });
put("nightgirl", 2.6, 10.6, { wants: "bunny" }); put("keeper", 12.2, 10.5, { wants: "lantern", gift: "key" }); put("swimmer", 11.2, 15.1);
put("lady", 9.35, 10.7, { flip: true });
put("cafetable", 2.1, 19.9); put("cafetable", 7.5, 19.75); put("cafetable", 12.0, 18.6); put("bench", 12.0, 17.1);
put("barrel", 12.9, 17.3, { id: "barrel5" }); put("crate", 13.6, 18.2, { id: "crate2" }); put("basket", 8.75, 11.7, { id: "basket4" }); put("bush", 3.4, 12.2); put("planter", 11.6, 12.0);
put("pot-pink", 9.2, 18.6); put("sack", 10.9, 18.0); put("planter", 18.9, 11.6); put("bush2", 17.9, 11.9);

export const NIGHT = {
  id: "night", rev: 1, w: 22, h: 26, ground: "ground-canal", look: "night", drift: "fireflies", amb: "night", kinds: ["star", "owl", "candle", "letter", "cat", "key"],
  counts: { star: 8, owl: 7, candle: 7, letter: 7, cat: 7 }, things: [...p.things, ...unpackAll(FIRST)], spots: SPOTS,
  land: [[0.3, 7.9, 21.7, 12.7], [0.3, 12.9, 14.1, 20.7], [18.2, 13.2, 21.7, 20.4], [14.3, 12.7, 18.1, 20.6], [0.3, 24.75, 21.7, 25.7]], water: [],
};
