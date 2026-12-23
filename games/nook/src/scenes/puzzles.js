// The second and third puzzle of every place: the same picture, but other things to find, other people who miss
// something (and they stand somewhere else), and some clutter that goes with it. The first puzzle is the place's own
// file. How to add one: docs/HIDDEN-OBJECTS.md, "A new puzzle".
//
//   kinds   what to find, and how many of each. All of them must be things that don't stand there as scenery.
//   asks    who misses what; with a * they give a key for it. Their words: "wish.<what>.<who>" in strings.js, or
//           "wish.<what>" when that fits whoever says it.
//   more    clutter: what, how many, and in which of the place's stretches of land (def.land)
import { CANAL } from "./canal.js";
import { HARBOUR } from "./harbour.js";
import { NIGHT } from "./night.js";
import { MILL } from "./mill.js";
import { LIGHTS } from "./lights.js";
import { WINTER } from "./winter.js";
import { MILLNIGHT } from "./millnight.js";
import { isPerson } from "../kit.js";
import { pencil, unpackAll } from "../hide.js";
import * as canal2 from "./canal-2.hides.js";
import * as canal3 from "./canal-3.hides.js";
import * as harbour2 from "./harbour-2.hides.js";
import * as harbour3 from "./harbour-3.hides.js";
import * as night2 from "./night-2.hides.js";
import * as night3 from "./night-3.hides.js";
import * as mill2 from "./mill-2.hides.js";
import * as mill3 from "./mill-3.hides.js";
import * as lights2 from "./lights-2.hides.js";
import * as lights3 from "./lights-3.hides.js";
import * as winter2 from "./winter-2.hides.js";
import * as winter3 from "./winter-3.hides.js";
import * as millnight2 from "./millnight-2.hides.js";
import * as millnight3 from "./millnight-3.hides.js";

/** These stay where they are: they belong on the ice, in front of an easel, by the water. */
const STAY = new Set(["painter", "skater", "skater-girl", "swimmer"]);

function puzzle(base, no, hides, { rev = 1, kinds, asks, more: [what, n, stretch] }) {
  const id = `${base.id}-${no}`, p = pencil(100 * no + base.id.length);
  let room = base.things.filter((t) => !t.find).map(({ wants, gift, ...t }) => t);
  // everybody takes the place of someone further on
  const who = room.filter((t) => isPerson(t.o) && !STAY.has(t.o)), names = who.map((t) => t.o), step = no === 2 ? 1 : Math.ceil(names.length / 2);
  who.forEach((t, i) => { t.o = names[(i + step) % names.length]; });
  for (const [name, item] of Object.entries(asks)) {
    const t = room.find((q) => q.o === name);
    if (!t) throw new Error(`${id}: no ${name} here`);
    t.wants = item.replace("*", ""); if (item.endsWith("*")) t.gift = "key";
  }
  room = room.map((t) => (t.o === "snowman" && !t.wants ? { ...t, o: "snowman-nose" } : t));     // nobody brings this one a nose
  p.things.push(...room);
  p.strew(what, n, ...base.land[stretch]);
  return { ...base, id, place: base.id, no, rev, kinds: [...Object.keys(kinds), "key"], counts: kinds, things: [...p.things, ...unpackAll(hides.FIRST)], spots: hides.SPOTS };
}

export const PUZZLES = [
  // ---- The second ----
  puzzle(CANAL, 2, canal2, { kinds: { hen: 8, egg: 8, mushroom: 8, robin: 8, book: 6 }, asks: { postie: "letter*", gardener: "carrot*", lady: "teapot", boy: "kite" }, more: [["haybale", "churn", "breadcrate"], 6, 0] }),
  puzzle(HARBOUR, 2, harbour2, { kinds: { duck: 8, clog: 8, teapot: 7, letter: 8, hen: 7 }, asks: { captain: "telescope*", sailor: "accordion", swimmer: "mitten", picnicker: "cheese*" }, more: [["parcels", "vases", "breadcrate", "lemons"], 7, 0] }),
  puzzle(NIGHT, 2, night2, { kinds: { teapot: 8, mug: 7, ginger: 8, clog: 8, duck: 7 }, asks: { stargazer: "star*", keeper: "owl", violinist: "book", nightgirl: "teddy*" }, more: [["cafetable", "vases", "breadcrate"], 6, 1] }),
  puzzle(MILL, 2, mill2, { kinds: { cat: 8, carrot: 7, robin: 8, bell: 8, letter: 8 }, asks: { miller: "mug", gardener: "trowel", picnicker: "teapot*", girl: "bunny*" }, more: [["pumpkins", "parcels", "bucket"], 7, 2] }),
  puzzle(LIGHTS, 2, lights2, { kinds: { star: 8, letter: 8, cat: 8, duck: 8, mug: 6 }, asks: { captain: "compass*", violinist: "violin", fisher: "lantern", sailor: "anchor*" }, more: [["parcels", "netpile", "bucket"], 5, 3] }),
  puzzle(WINTER, 2, winter2, { kinds: { owl: 8, candle: 8, cat: 8, letter: 8, mug: 6 }, asks: { cook: "ginger*", skater: "mitten*", girl: "teddy", lady: "bauble" }, more: [["parcels", "breadcrate", "xmastree"], 6, 0] }),
  puzzle(MILLNIGHT, 2, millnight2, { kinds: { hen: 8, bell: 8, letter: 8, duck: 8, mug: 6 }, asks: { miller: "cheese*", stargazer: "star*", farmer: "cat", nightgirl: "teddy" }, more: [["haybale", "churn", "sack"], 6, 2] }),
  // ---- The third ----
  puzzle(CANAL, 3, canal3, { kinds: { crab: 8, starfish: 9, bottle: 8, bell: 7, fish: 6 }, asks: { baker: "mug", painter: "book", girl: "bunny*", lady: "hen*" }, more: [["fishcrate", "fishcrate-red", "lobsterpot", "ropecoil"], 8, 0] }),
  puzzle(HARBOUR, 3, harbour3, { kinds: { book: 7, mug: 7, mitten: 8, bell: 8, robin: 8 }, asks: { miller: "clog", fisher: "fish*", boy: "kite", lady: "letter*" }, more: [["beachball", "bucket", "parcels"], 7, 3] }),
  puzzle(NIGHT, 3, night3, { kinds: { bauble: 9, bell: 8, bottle: 7, mitten: 8, mushroom: 7 }, asks: { baker: "candle*", stargazer: "mug", lady: "cat*", swimmer: "duck" }, more: [["parcels", "pumpkins", "cafetable"], 7, 0] }),
  puzzle(MILL, 3, mill3, { kinds: { teapot: 8, can: 7, football: 7, bottle: 8, anchor: 8 }, asks: { farmer: "hen*", postie: "letter*", kiteboy: "toyboat", miller: "cat" }, more: [["bucket", "tulips-red", "tulips-yellow", "vases"], 7, 5] }),
  puzzle(LIGHTS, 3, lights3, { kinds: { fish: 6, anchor: 8, bell: 8, clog: 8, teapot: 8 }, asks: { keeper: "book*", nightgirl: "star*", stargazer: "telescope", captain: "mug" }, more: [["beachball", "ropecoil", "lobsterpot"], 6, 3] }),
  puzzle(WINTER, 3, winter3, { kinds: { duck: 8, hen: 8, egg: 8, mushroom: 7, clog: 8 }, asks: { boy: "skate*", cook: "rollingpin", lady: "candle*", violinist: "violin" }, more: [["pot-pink", "pot-yellow", "tulips-red", "tulips-yellow"], 9, 1] }),
  puzzle(MILLNIGHT, 3, millnight3, { kinds: { egg: 9, clog: 8, teapot: 8, book: 6, carrot: 7 }, asks: { farmer: "hen*", keeper: "owl", violinist: "violin", stargazer: "telescope*" }, more: [["pumpkins", "sunflowers", "bucket"], 6, 5] }),
];
