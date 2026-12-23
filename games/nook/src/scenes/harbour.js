// "The harbour", by day. What stands there: port.js.
import { port, AREAS } from "./port.js";
import { SPOTS, FIRST } from "./harbour.hides.js";
import { unpackAll } from "../hide.js";

const { put, things } = port();
put("captain", 6.3, 14.75, { wants: "compass", gift: "key" }); put("fishwife", 5.25, 11.0, { wants: "fish" }); put("kiteboy", 17.1, 17.2, { wants: "toyboat", gift: "key" }); put("fisher", 7.9, 20.6);
put("sailor", 9.4, 13.55); put("swimmer", 20.0, 15.8); put("lady", 14.5, 8.9); put("picnicker", 16.9, 13.4, { flip: true }); put("boy", 18.2, 9.2); put("miller", 3.9, 9.3);

export const HARBOUR = {
  id: "harbour", rev: 1, w: 22, h: 26, ground: "ground-harbour", look: "day", amb: "sea", kinds: ["starfish", "bottle", "crab", "anchor", "cat", "key"],
  counts: { starfish: 8, bottle: 8, crab: 7, anchor: 7, cat: 7 }, things: [...things, ...unpackAll(FIRST)], spots: SPOTS, ...AREAS,
};
