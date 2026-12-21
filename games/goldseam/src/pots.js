// Which pot is on the bench: 36 pots with a story in six parcels, then parcels without end, and one a day.
// Pure data and seeded choices; the texts are in strings.js ("pot.<id>" and "story.<id>").
import { hash32, rng } from "./rng.js";
import { CONFIG } from "./config.js";

const pot = (id, form, paint, clay) => ({ id, form, paint, clay });
export const PARCELS = [
  { id: "kyoto", pots: [pot("plum", "chawan", "plum", "stone"), pot("waves", "bowl", "seigaiha", "white"), pot("hemp", "deepbowl", "asanoha", "dark"), pot("moon", "waterjar", "moon", "dark"), pot("maple", "tokkuri", "maple", "stone"), pot("enso", "chawan", "enso", "dark")] },
  { id: "delft", pots: [pot("mill", "plate", "windmill", "buff"), pot("tulips", "ginger", "tulips", "buff"), pot("tiles", "cookie", "tiles", "buff"), pot("ship", "albarello", "ship", "buff"), pot("herring", "saucer", "herring", "buff"), pot("lace", "tulipvase", "lace", "buff")] },
  { id: "aegean", pots: [pot("octopus", "stamnos", "octopus", "red"), pot("olive", "jug", "olive", "red"), pot("dolphins", "krater", "dolphins", "buff"), pot("owl", "deepbowl", "owl", "red"), pot("labyrinth", "plate", "labyrinth", "red"), pot("runners", "amphora", "meander", "red")] },
  { id: "jingdezhen", pots: [pot("peach", "bowl", "peach", "white"), pot("koi", "charger", "koi", "white"), pot("cranes", "ginger", "cranes", "white"), pot("lotus", "meiping", "lotus", "white"), pot("celadon", "mallow", "celadon", "white"), pot("oxblood", "gourd", "oxblood", "white")] },
  { id: "fez", pots: [pot("stars", "deepbowl", "stars", "red"), pot("arches", "albarello", "arches", "red"), pot("rosette", "plate", "rosette", "red"), pot("weave", "jug", "weave", "red"), pot("zellige", "tagine", "zellige", "red"), pot("scales", "cookie", "scales", "red")] },
  { id: "home", pots: [pot("polka", "cookie", "polka", "white"), pot("stripes", "mug", "stripes", "white"), pot("garden", "flowerpot", "garden", "red"), pot("cherries", "bowl", "cherries", "white"), pot("child", "mug", "child", "white"), pot("cat", "saucer", "cat", "white")] },
];
export const STORIES = PARCELS.flatMap((p) => p.pots.map((x) => ({ ...x, parcel: p.id })));

const DISHES = ["windmill", "herring", "labyrinth", "koi", "rosette", "cat"];
const DISH_FORMS = ["plate", "saucer", "charger"];
const POT_FORMS = ["chawan", "bowl", "deepbowl", "mallow", "tokkuri", "waterjar", "ginger", "baluster", "albarello", "tulipvase", "amphora", "krater", "stamnos", "meiping", "gourd", "tagine", "mug", "cookie", "jug", "flowerpot"];

export function band(n) { let b = CONFIG.bands[0]; for (const x of CONFIG.bands) if (n >= x.from) b = x; return b; }

/** Everything about one break: { key, id, form, paint, pal, clay, parcel, shards, guide, turned, lost, borrowed, seed, donor } */
function make(key, base, b, seed) {
  const R = rng(seed), shards = R.range(...b.shards);
  // Borrowed shards come from a pot of the same kind (a plate gives to a plate) with another painting.
  let donor = null;
  if (b.borrowed) {
    const dish = DISHES.includes(base.paint);
    const from = STORIES.filter((s) => DISHES.includes(s.paint) === dish && s.paint !== base.paint && s.parcel !== base.parcel);
    donor = R.pick(from.length ? from : STORIES.filter((s) => s.paint !== base.paint)).paint;
  }
  return { key, ...base, pal: base.pal || 0, shards, guide: !!b.guide, turned: !!b.turned, lost: b.lost || 0, borrowed: b.borrowed || 0, donor, seed };
}
/** A pot from the parcels that keep coming: any painting on any shape it can go on, in other colours. */
function anyPot(R) {
  const s = R.pick(STORIES), form = R.pick(DISHES.includes(s.paint) ? DISH_FORMS : POT_FORMS);
  return { id: s.id, form, paint: s.paint, clay: s.clay, parcel: s.parcel, pal: R.int(3), later: true };
}
export function levelPot(n) {
  const seed = hash32("goldseam.level", n);
  const base = n <= STORIES.length ? STORIES[n - 1] : anyPot(rng(hash32("goldseam.later", n)));
  return make("L" + n, base, band(n), seed);
}
export function dailyPot(date) {
  const seed = hash32("goldseam.daily", date);
  return make("D" + date, anyPot(rng(hash32("goldseam.dailypot", date))), CONFIG.daily, seed);
}
