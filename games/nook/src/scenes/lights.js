// "Harbour after dark": the same harbour, and the lighthouse at work.
import { port, AREAS } from "./port.js";
import { SPOTS, FIRST } from "./lights.hides.js";
import { unpackAll } from "../hide.js";

const { put, things } = port(true);
put("sailor", 6.3, 14.75, { wants: "accordion", gift: "key" }); put("nightgirl", 17.1, 17.2, { wants: "book" }); put("keeper", 9.9, 25.5, { wants: "lantern", gift: "key" }); put("captain", 5.2, 12.9);
put("firepit", 19.3, 16.6); put("violinist", 18.3, 16.9); put("fisher", 20.3, 16.5, { flip: true }); put("wafflecart", 14.6, 9.6); put("lightstring", 7.3, 9.1, { key: 9.3 }); put("lightstring", 3.9, 9.1, { key: 9.3 }); put("lightstring", 17.4, 12.0, { key: 12.4 }); put("lightstring", 6.1, 19.7, { key: 20 });
put("stargazer", 3.95, 21.2);

export const LIGHTS = {
  id: "lights", rev: 1, w: 22, h: 26, ground: "ground-harbour", look: "night", amb: "sea", kinds: ["crab", "bottle", "starfish", "owl", "candle", "key"],
  counts: { crab: 7, bottle: 8, starfish: 8, owl: 7, candle: 8 }, things: [...things, ...unpackAll(FIRST)], spots: SPOTS, ...AREAS,
};
