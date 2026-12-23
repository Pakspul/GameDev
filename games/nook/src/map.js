// The map in the menu: the whole neighbourhood, 22 x 34 units (ground: groundmap() in blender/nook/places.py). It is
// a pencil drawing at first. A place gets its colours with what you find there; once everything is found it comes to
// life, with people and animals about.
import { pencil } from "./hide.js";

/** Per place: its pin, and the circle that gets its colour [x, y, how far]. */
export const PLACES = [
  { id: "canal", x: 5.6, y: 16.2, spot: [5, 15.6, 7.6] },
  { id: "harbour", x: 6.2, y: 25.6, spot: [5.5, 27, 8.6] },
  { id: "night", x: 17.4, y: 16.2, spot: [18, 15.6, 7] },
  { id: "mill", x: 10.2, y: 8.2, spot: [10.2, 4.8, 7] },
  { id: "lights", x: 17.0, y: 30.6, spot: [17.6, 29.8, 7.4] },
  { id: "winter", x: 17, y: 6.4, spot: [18, 5, 6.4] },
  { id: "millnight", x: 3.2, y: 8.6, spot: [2.6, 6.2, 7.2] },
];

function draw(done) {
  const { put, row, scatter, things } = pencil(3), when = (id, f) => { if (done.has(id)) f(); };
  // ---- The mill and its fields ----
  row(["tree", "cypress", "tree2"], [0.4, 2, 9.4, 11, 12.8, 14.6, 16.4, 18.2, 20, 21.6], 1.4);
  ["red", "yellow", "pink", "purple", "white"].forEach((c, j) => put("tulipbed-" + c, 1.3, 2.7 + j * 1.05));
  put("millbody", 11.3, 7.0); put("sails", 11.3, 7.0, { lift: 2.85, key: 9.2 }); put("barn", 3.2, 10.4); put("haybale", 6.0, 10.9); put("haybale", 0.6, 11.3); put("fence", 9.0, 3.2); put("bush", 13.6, 8.0); put("sack", 9.2, 8.1);
  scatter(["tuft", "daisies", "poppies"], 14, 3.2, 3, 5, 7.5, 0.9); scatter(["tuft", "daisies"], 10, 8.6, 3.5, 13, 9.4, 0.9);
  when("mill", () => { put("cow", 9.8, 4.6); put("sheep", 4.4, 6.9); put("farmer", 6.4, 8.2, { flip: true }); put("goose", 7.9, 9.6); put("tractor", 7.3, 11.6); put("sheep", 12.6, 4.2, { flip: true }); });
  when("millnight", () => { put("firepit", 5.4, 9.4); put("violinist", 6.6, 9.5); put("stargazer", 1.0, 8.9); put("nightgirl", 4.2, 9.2, { flip: true }); });
  // ---- The pond ----
  put("koekstall", 19.4, 3.7); put("xmastree", 14.6, 4.4); put("cypress", 21.2, 6.4); put("tree2", 21.2, 9.3); put("sled", 14.6, 7.5); put("bush2", 20.2, 8.4);
  when("winter", () => { put("snowman-nose", 20.3, 5.2); put("skater", 16.3, 5.5); put("skater-girl", 18.1, 6.2, { flip: true }); put("boy", 17.5, 4.9); put("cook", 17.2, 3.6); put("firepit", 15.4, 7.9); });
  // ---- The town on the canal ----
  put("house-green", 1.7, 13.3); put("house-red", 5.3, 13.3); put("house-blue", 8.8, 13.3); put("house-cream", 14.8, 13.3); put("house-red", 18.4, 13.3); put("house-blue", 22, 13.3);
  row("lamp", [0.6, 9.7, 14.2, 20.4], 15.6); put("fountain", 3.6, 16.2); put("bench", 7.9, 14.9); put("pot-pink", 6.6, 14.6); put("bicycle", 8.6, 15.8); put("tulips-red", 1.2, 15.6); put("wafflecart", 16.4, 15.5); put("cafetable", 19.0, 16.0); put("van", 12.0, 16.2);
  put("boat", 5.6, 18.6); put("rowboat", 16.4, 18.5); put("rowboat", 20.2, 18.7, { flip: true });
  when("canal", () => { put("baker", 5.6, 15.2); put("girl", 7.0, 16.1); put("gardener", 1.9, 16.4); put("swan", 1.6, 18.5); put("swan", 8.8, 18.7, { flip: true }); put("postie", 9.0, 14.8); put("gull", 6.4, 16.6); });
  when("night", () => { put("lightstring", 16.4, 16.6, { key: 16.9 }); put("lightstring", 20.0, 16.6, { key: 16.9 }); put("violinist", 14.9, 15.8); put("stargazer", 21.3, 15.4); put("lady", 17.7, 15.2); });
  // ---- Between town and harbour ----
  put("tree", 1.4, 22.2); put("bush", 3.6, 21.0); put("tree2", 14.6, 22.0); put("bush2", 16.6, 21.2); put("cypress", 20.6, 21.6); put("tree", 18.6, 22.6); put("cypress", 9.2, 21.6); put("hedge", 8.0, 20.6); put("hedge", 15.0, 20.5);
  scatter(["tuft", "daisies", "poppies"], 22, 0.6, 20.3, 9.6, 23.4, 1); scatter(["tuft", "daisies", "poppies"], 18, 13.6, 20.3, 21.6, 23.6, 1);
  // ---- The harbour ----
  put("warehouse", 3.0, 23.7); put("warehouse-blue", 8.3, 23.7); put("fishstall", 14.8, 25.6); put("crane", 10.4, 26.0); put("crate", 1.0, 25.5); put("barrel", 1.8, 25.7); put("netpile", 7.6, 25.9); put("lobsterpot", 12.8, 25.7); put("fishcrate", 18.0, 25.4); put("anchorbig", 20.6, 26.2); put("buoybig", 3.2, 28.6); put("ropecoil", 5.6, 27.6);
  put("trawler", 10.6, 29.4); put("sailboat", 1.8, 31.4); put("rowboat", 8.4, 32.3);
  when("harbour", () => { put("captain", 5.7, 26.2); put("fishwife", 13.0, 24.9); put("sailor", 5.9, 29.6); put("gull", 2.7, 26.0); put("gull", 6.2, 30.6); put("fisher", 9.2, 25.4); put("sailboat-blue", 5.0, 33.4, { flip: true }); });
  // ---- The island ----
  put("lighthouse", 17.4, 31.3); put("beachhut", 14.9, 31.6); put("beachchair", 19.4, 31.4); put("sailboat-blue", 20.6, 28.6); put("buoybig-green", 13.4, 33.2);
  when("lights", () => { put("keeper", 18.9, 32.4); put("seal", 16.0, 32.5); put("firepit", 19.9, 31.9); put("sailor", 15.9, 31.2); });
  return things;
}
/** The map as a scene of its own, with life in the places that are done (their ids). */
export const mapOf = (done = new Set()) => ({ id: "map", rev: 1, w: 22, h: 34, ground: "ground-map", look: "map", kinds: [], things: draw(done) });
export const MAP = mapOf(new Set(PLACES.map((p) => p.id)));
/** Which places have how much colour: [x, y, how far, 0..1]. part(id): how much is found there, 0..1. */
export const spotsOf = (part) => PLACES.map((p) => { const k = part(p.id); return [...p.spot, k >= 1 ? 1 : k > 0 ? 0.2 + 0.5 * k : 0]; });
