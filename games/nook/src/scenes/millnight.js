// "The windmill by night": the same meadow after dark. The picnic is packed, the cheese is sold, there's a fire by the mill.
import { MILL } from "./mill.js";
import { SPOTS, FIRST } from "./millnight.hides.js";
import { pencil, unpackAll } from "../hide.js";

const GONE = new Set(["picnic", "picnicker", "cheesecart", "cheeses", "postie", "girl", "boy", "gardener", "kiteboy", "lady", "signboard"]);
const { put, things } = pencil(13);
things.push(...MILL.things.filter((t) => !t.find && !GONE.has(t.o)).map((t) => ({ ...t, wants: undefined, gift: undefined })));
Object.assign(things.find((t) => t.o === "farmer"), { wants: "lamb", gift: "key" });

// ---- Lights, and who is still up ----
put("lamp", 9.9, 11.0); put("lamp", 13.2, 12.6); put("lamp", 10.2, 17.6); put("lamp", 12.9, 21.6); put("lamp", 18.6, 23.4);
put("lightstring", 16.4, 20.9, { key: 21.6 }); put("lightstring", 19.8, 20.9, { key: 21.6 }); put("lightstring", 3.6, 12.3, { key: 12.8 });
put("firepit", 4.5, 12.9); put("violinist", 5.7, 12.7); put("nightgirl", 3.3, 12.8, { wants: "book" }); put("cafetable", 16.7, 22.0);
put("stargazer", 11.6, 23.0, { wants: "compass" }); put("keeper", 11.5, 18.4, { wants: "lantern", gift: "key" }); put("lady", 18.0, 22.4, { flip: true });

export const MILLNIGHT = {
  ...MILL, id: "millnight", rev: 1, look: "night", drift: "fireflies", amb: "night", kinds: ["owl", "star", "candle", "mushroom", "cat", "key"],
  counts: { owl: 8, star: 8, candle: 7, mushroom: 8, cat: 7 }, things: [...things, ...unpackAll(FIRST)], spots: SPOTS,
};
