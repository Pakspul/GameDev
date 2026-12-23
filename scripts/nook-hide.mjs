#!/usr/bin/env node
// Looks for good hiding places in a scene of Nook & Cranny, for the first time (FIRST, afterwards yours to change)
// and for every time after that (SPOTS), and writes them to games/nook/src/scenes/<id>.hides.js.
//
//   npm run nook:hide                     all scenes; FIRST is only made where it is empty
//   npm run nook:hide -- harbour mill     these
//   npm run nook:hide -- harbour --first  also pick a new FIRST (--seed 3: another one)
//   npm run nook:hide -- --surfaces       a sheet of where things can stand on things: test-results/nook-surfaces.png
//
// A good place: it stands on something real (the ground of an area, or a surface from the list below), a good part of
// it shows but not all, and what is around it has about its colours. Every place is judged with everything shut and
// with everything open, in the real picture. The games then only draws lots (src/hide.js).
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import { writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

/** Where something can stand on a thing: [from x, to x, how high on the screen]. Never on what opens. */
const SURFACES = {
  "crate-shut": [[-0.25, 0.25, 0.55]], carton: [[-0.2, 0.2, 0.36]], bench: [[-0.7, 0.7, 0.33]], hedge: [[-1, 1, 0.62]], bush: [[-0.5, 0.5, 0.72]], bush2: [[-0.35, 0.35, 0.5]], planter: [[-0.7, 0.7, 0.36]],
  bookcase: [[-0.35, 0.35, 1.45]], cafetable: [[-0.25, 0.25, 0.55]], sack: [[-0.1, 0.1, 0.55]], house: [[-1.35, -0.8, 1.72], [0.8, 1.35, 1.72], [-1.2, 1.2, 4.35]], warehouse: [[-1.9, -0.7, 3.0], [0.7, 1.9, 3.0]],
  bakery: [[-2.2, 2.2, 1.95]], flowerstall: [[-1.1, 1.1, 1.95], [-1.1, 1.1, 0.55]], greengrocer: [[-1.3, 1.3, 1.95], [-1.2, 1.2, 0.55]], fishstall: [[-1.3, 1.3, 1.95], [-1.2, 1.2, 0.6]], wafflecart: [[-0.8, 0.8, 1.75], [-0.75, 0.75, 0.72]],
  fountain: [[-1.0, 1.0, 0.18]], boat: [[-1.9, -1.0, 0.35], [-0.3, 1.0, 0.95]], rowboat: [[-0.7, 0.7, 0.1]], trawler: [[-2.0, -0.9, 0.62], [0.5, 1.7, 1.62], [2.1, 2.5, 0.62]], sailboat: [[-1.2, 1.2, 0.35]],
  fishcrate: [[-0.25, 0.25, 0.15]], lobsterpot: [[-0.3, 0.3, 0.34]], netpile: [[-0.4, 0.4, 0.26]], ropecoil: [[-0.12, 0.12, 0.2]], beachchair: [[-0.1, 0.25, 0.3]], beachhut: [[-0.5, 0.5, 1.72]], icecart: [[-0.6, 0.6, 1.75]], sandcastle: [[-0.05, 0.05, 0.3]],
  crane: [[-0.3, 0.3, 2.35]], haybale: [[-0.35, 0.35, 0.4]], barn: [[-1.7, -0.7, 3.2], [0.7, 1.7, 3.2]], well: [[-0.7, 0.7, 1.55]], beehive: [[-0.2, 0.2, 0.92]], tractor: [[-0.85, -0.3, 0.9], [0.3, 0.8, 1.45]], cheesecart: [[-0.8, 0.8, 1.6]], cheeses: [[-0.05, 0.05, 0.35]], picnic: [[-0.8, 0.8, 0.02]],
  tulipbed: [[-1.1, 1.1, 0.05]], apples: [[-0.3, 0.3, 0.14]], oranges: [[-0.3, 0.3, 0.14]], lemons: [[-0.3, 0.3, 0.14]], breadcrate: [[-0.3, 0.3, 0.16]], vases: [[-0.4, 0.4, 0.36]], pumpkins: [[-0.3, 0.3, 0.2]], parcels: [[-0.2, 0.2, 0.25]], wheelbarrow: [[-0.4, 0.2, 0.35]],
  koekstall: [[-1.4, 1.4, 1.72], [-1.1, 1.1, 0.55]], sled: [[-0.35, 0.4, 0.18]], "tulips-red": [[-0.05, 0.05, 0.45]], "tulips-yellow": [[-0.05, 0.05, 0.45]], "pot-pink": [[-0.05, 0.05, 0.45]], "pot-yellow": [[-0.05, 0.05, 0.45]], millbody: [[-1.75, -1.35, 0.72], [1.35, 1.75, 0.72]], churn: [[-0.02, 0.02, 0.62]], bucket: [[-0.03, 0.03, 0.24]],
};
/** In leaves and on tops: only for what flies, hangs or shines. */
const HIGH = { tree: [[-1, 1, 1.4], [-0.9, 0.9, 2.1], [-0.4, 0.4, 2.7]], tree2: [[-1, 1, 1.5], [-0.9, 0.9, 2.2], [-0.4, 0.4, 2.8]], appletree: [[-1, 1, 1.5], [-0.9, 0.9, 2.2]], cypress: [[-0.25, 0.25, 0.9], [-0.2, 0.2, 1.6]], xmastree: [[-0.6, 0.6, 0.5], [-0.4, 0.4, 1.2], [-0.25, 0.25, 1.7]], lamp: [[0, 0, 2.62]], sunflowers: [[-0.3, 0.3, 0.6]], signboard: [[0, 0, 0.72]] };
const FLIES = ["owl", "robin", "bauble", "star", "kite", "bell"], FLOATS = ["duck", "bottle", "toyboat", "fish"];

const args = process.argv.slice(2), val = (n, d) => (args.includes(n) ? +args[args.indexOf(n) + 1] : d);
const ids = args.filter((a, i) => !a.startsWith("--") && args[i - 1] !== "--seed");
const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const browser = await chromium.launch();
const url = `http://127.0.0.1:${server.address().port}/games/nook/`;
const fresh = async () => { const p = await browser.newPage({ viewport: { width: 400, height: 400 } }); p.on("pageerror", (e) => console.error(e.message)); await p.goto(url + "fonts/fonts.css"); await p.setContent("<canvas id=cv></canvas>"); return p; };

/** In the page: everything about one scene. */
async function look({ url, id, SURFACES, HIGH, FLIES, FLOATS, first, seed }) {
  const [{ sceneOf }, { Scene, maskOf }, { Renderer, sprite }, { View }, { VARIANTS, SECRETS, OPENS }, { FRAMES, PX, MASK_PX }, { CONFIG }, H] =
    await Promise.all(["src/scenes/index.js", "src/scene.js", "src/render.js", "src/view.js", "src/kit.js", "art/atlas.js", "src/config.js", "src/hide.js"].map((f) => import(url + f)));
  const def = sceneOf(id), room = def.things.filter((t) => !t.find), r = H.rng(seed + 100);
  const S = new Scene(def, room), shut = { map: S.map.slice() }, cv = document.getElementById("cv"), R = new Renderer(cv);
  // the picture, by day (after dark everything gets the same tint)
  const see = { ...def, look: def.look === "winter" ? "winter" : "day", drift: null }, U = MASK_PX; S.def = see;
  await R.prepare(see); R.live = false; Object.defineProperty(R, "dpr", { value: 1 });
  const v = new View(def.w, def.h); Object.assign(v, { left: 0, top: 0, w: def.w * U, h: def.h * U, s: U });
  R.draw(S, v, 0);
  const c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true }); c.width = S.mapW; c.height = S.mapH; g.drawImage(cv, 0, 0);
  const lin = (q) => ((q /= 255) <= 0.04045 ? q / 12.92 : ((q + 0.055) / 1.055) ** 2.4), f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const lab = (d) => { const o = new Float32Array((d.length / 4) * 3); for (let i = 0, j = 0; i < d.length; i += 4, j += 3) { const a = lin(d[i]), b = lin(d[i + 1]), e = lin(d[i + 2]), x = f((0.4124 * a + 0.3576 * b + 0.1805 * e) / 0.9505), y = f(0.2126 * a + 0.7152 * b + 0.0722 * e), z = f((0.0193 * a + 0.1192 * b + 0.9505 * e) / 1.089); o[j] = 116 * y - 16; o[j + 1] = 500 * (x - y); o[j + 2] = 200 * (y - z); } return o; };
  const pic = lab(g.getImageData(0, 0, S.mapW, S.mapH).data);
  S.def = def; S.openAll(); const open = { map: S.map.slice() };
  const own = {};
  const colours = (o) => (own[o] ||= (() => { const m = maskOf(o), q = document.createElement("canvas"), h = q.getContext("2d"); q.width = m.w; q.height = m.h; h.imageSmoothingQuality = "high"; h.drawImage(sprite(o, Math.max(FRAMES[o].w, FRAMES[o].h) / PX * U, 1), 0, 0, m.w, m.h); return lab(h.getImageData(0, 0, m.w, m.h).data); })());

  // of a carrot more must show: its leaves alone are just leaves
  const kindShows = { carrot: 0.78 };
  /** How it would be there: { shows, out }, or null. */
  const judge = (o, x, y, key, lift, flip) => {
    const m = maskOf(o), fr = FRAMES[o], ax = fr.ax / PX, w = fr.w / PX, x0 = Math.round((x - (flip ? w - ax : ax)) * U), y0 = Math.round((y - lift - fr.ay / PX) * U);
    let least = 1, seen = null, cx = 0, cy = 0;
    if (x0 < 5 || y0 < 5 || x0 + m.w > S.mapW - 5 || y0 + m.h > S.mapH - 5) return null;
    for (const { map } of [open, shut]) {
      let n = 0; const px = []; let sx = 0, sy = 0;
      for (let j = 0; j < m.h; j++) for (let i = 0; i < m.w; i++) {
        const k = j * m.w + (flip ? m.w - 1 - i : i);
        if (!m.on[k]) continue;
        const t = S.things[map[(y0 + j) * S.mapW + x0 + i] - 1];
        const bubble = t && S.asks(t) && (y0 + j) / U < t.y - t.lift - 1.3;
        if (t && (t.key > key || bubble)) continue;
        n++; px.push(k); sx += x0 + i; sy += y0 + j;
      }
      if (n / m.n < least) least = n / m.n;
      seen = px; cx = sx / n; cy = sy / n;
    }
    if (least < (kindShows[o] || 0.4)) return null;
    const mine = colours(o), near = [];
    for (let a = 0; a < 90; a++) { const d = (0.25 + 0.6 * ((a * 0.618) % 1)) * U, X = Math.round(cx + Math.cos(a * 2.4) * d * 1.15), Y = Math.round(cy + Math.sin(a * 2.4) * d); if (X >= 0 && Y >= 0 && X < S.mapW && Y < S.mapH) near.push((Y * S.mapW + X) * 3); }
    let out = 0, k = 0;
    for (let i = 0; i < seen.length; i += Math.max(1, seen.length >> 4)) {
      const a = seen[i] * 3, q = near.map((b) => Math.hypot(mine[a] - pic[b], mine[a + 1] - pic[b + 1], mine[a + 2] - pic[b + 2])).sort((p, z) => p - z);
      out += q[3]; k++;
    }
    return { shows: least, out: out / k, cx: cx / U, cy: cy / U };
  };
  const at = (list, x, y) => list.some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);
  const bare = (x, y) => { const t = S.things[shut.map[Math.floor(y * U) * S.mapW + Math.floor(x * U)] - 1]; return !t || t.key > y || /^(tuft|daisies|poppies)/.test(t.o); };
  const candidates = (o) => {
    const kind = o.split("-")[0], list = [], add = (x, y, key, lift) => { const flip = r() < 0.5, j = judge(o, x, y, key, lift, flip); if (j) list.push({ s: [o, +x.toFixed(2), +y.toFixed(2), +key.toFixed(2), lift, flip ? 1 : 0], ...j }); };
    const h = FRAMES[o].h / PX;
    for (const [areas, ok] of [[def.land, true], [def.water, FLOATS.includes(kind)]]) if (ok) for (const [x0, y0, x1, y1] of areas) for (let y = y0; y <= y1; y += 0.3) for (let x = x0; x <= x1; x += 0.3) {
      const X = x + (r() - 0.5) * 0.25, Y = y + (r() - 0.5) * 0.25;
      if (bare(X, Y) && bare(X, Y - 0.05)) add(X, Y, Y + 0.03, 0);
    }
    for (const t of S.things) {
      const shutCrate = t.o === "crate" && !t.opens;
      if (t.opens || (OPENS[t.o] && !shutCrate)) continue;
      const tops = [...(SURFACES[shutCrate ? "crate-shut" : t.o] || SURFACES[t.kind] || []), ...(FLIES.includes(kind) ? HIGH[t.o] || HIGH[t.kind] || [] : [])];
      for (const [a, b, up] of tops) for (let k = 0; k < Math.max(1, Math.round((b - a) / 0.25)); k++) {
        const dx = a + r() * (b - a), roof = up > 2.8 && !/tree/.test(t.o);
        // on what lies low in a box the rim is in front: a little lower
        add(t.x + (t.flip ? -dx : dx), t.y, t.key + 0.01, +(t.lift + up + (roof ? (r() - 0.5) * 0.7 : 0)).toFixed(2));
      }
    }
    for (const c of list) c.score = c.out + (c.shows > 0.9 ? 9 : c.shows < 0.5 ? 2 : 0) + r() * 4 + (c.s[4] ? -3 : 0) + (h < 0.35 && c.shows < 0.6 ? 5 : 0);
    return list.sort((a, b) => a.score - b.score);
  };
  const lost = room.filter((t) => t.wants).map((t) => t.wants), byName = {}, spots = [];
  const names = [...def.kinds.flatMap((k) => VARIANTS[k].map((o) => [o, Math.ceil(26 / VARIANTS[k].length) + 3])), ...lost.map((o) => [o, 10]), ...SECRETS.map((o) => [o, 10])];
  // colours are compared by daylight; after dark there is less difference left, so ask for more of it
  const least = def.look === "night" ? 10 : 0;
  for (const [o, n] of names) {
    const got = byName[o] = [];
    for (const q of candidates(o)) { if (got.length >= n) break; if (q.out >= least && q.out < 34 && got.every((p) => Math.hypot(p.cx - q.cx, p.cy - q.cy) > 1.8)) got.push(q); }
    spots.push(...got.map((q) => q.s));
  }
  let FIRST = null;
  if (first && def.counts) {
    // the first time: the best places, spread over the whole picture
    const taken = [], res = [], free = (q) => taken.every((p) => Math.hypot(p[0] - q.cx, p[1] - q.cy) > 1.25), take = (o) => { const q = (byName[o] || []).filter(free).map((q) => [q.score - Math.min(6, ...taken.map((p) => Math.hypot(p[0] - q.cx, p[1] - q.cy))) * 2.6, q]).sort((a, b) => a[0] - b[0])[0]?.[1]; if (!q) return false; taken.push([q.cx, q.cy]); res.push(q.s); return true; };
    const boxes = room.filter((t) => t.id && OPENS[t.o] && !t.shut && S.things.find((q) => q.id === t.id)?.opens), locked = boxes.filter((t) => OPENS[t.o].lock), loose = boxes.filter((t) => !OPENS[t.o].lock).sort(() => r() - 0.5), mid = (b) => ({ cx: b.x + OPENS[b.o].at[0], cy: b.y - (b.lift || 0) - OPENS[b.o].at[1] - 0.2 });
    const left = Object.entries(def.counts).flatMap(([k, n]) => Array.from({ length: n }, (_, i) => VARIANTS[k][i % VARIANTS[k].length])).sort(() => r() - 0.5);
    let more = 7;
    for (const b of [...locked, ...loose]) {
      const lock = locked.includes(b), box = S.things.find((q) => q.id === b.id), n = left.findIndex((o) => H.shows(S, o, box) > 0.5);
      if (n < 0 || (!lock && (!more || !free(mid(b))))) continue;
      if (!lock) more--;
      res.push([left.splice(n, 1)[0], b.id]); taken.push([mid(b).cx, mid(b).cy]);
    }
    for (const o of lost) if (!take(o)) throw new Error("no place for " + o);
    const keys = locked.length - room.filter((t) => t.gift === "key").length;
    for (let i = 0; i < keys; i++) if (!VARIANTS.key.slice(i % 3).concat(VARIANTS.key).some(take)) throw new Error("no place for a key");
    for (const o of SECRETS) if (!take(o)) throw new Error("no place for " + o);
    for (const o of left) if (!take(o) && !VARIANTS[o.split("-")[0]].some(take)) console.log("no place for " + o);
    FIRST = res;
  }
  return { spots, FIRST: FIRST || null, was: def.counts ? def.things.filter((t) => t.find).length : -1, stats: Object.fromEntries(Object.entries(byName).map(([o, l]) => [o, `${l.length}:${(l.reduce((n, q) => n + q.out, 0) / (l.length || 1)).toFixed(0)}`])), CONFIG: CONFIG.fair };
}

if (args.includes("--surfaces")) {
  const p = await fresh();
  const png = await p.evaluate(async ({ url, all }) => {
    const [{ FRAMES, PX }, { sprite, loadArt }] = await Promise.all([import(url + "art/atlas.js"), import(url + "src/render.js")]);
    await loadArt({ ground: "ground-canal" });
    const o = document.createElement("canvas"), g = o.getContext("2d"), N = 190, cols = 9, U = 34, list = Object.entries(all).map(([n, s]) => [FRAMES[n] ? n : n === "crate-shut" ? "crate" : Object.keys(FRAMES).find((f) => f.startsWith(n + "-")), s]);
    o.width = cols * N; o.height = Math.ceil(list.length / cols) * N; g.fillStyle = "#cdbb9d"; g.fillRect(0, 0, o.width, o.height);
    list.forEach(([n, s], i) => {
      const f = FRAMES[n], X = (i % cols) * N + N / 2, Y = Math.floor(i / cols) * N + N - 26, k = Math.min(U * 1.8, (N - 40) / (f.h / PX), (N - 10) / (f.w / PX));
      const put = (n, x, y) => { const f = FRAMES[n], c = sprite(n, (Math.max(f.w, f.h) / PX) * k, 2); g.drawImage(c, X + (x - f.ax / PX) * k, Y - 10 + (y - f.ay / PX) * k, (f.w / PX) * k, (f.h / PX) * k); };
      put(n, 0, 0);
      for (const [a, b, up] of s) { put("duck", a, -up); if (b > a + 0.3) put("cat", b, -up); }
      g.fillStyle = "#222"; g.font = "13px sans-serif"; g.fillText(n, X - N / 2 + 6, Y + 20);
    });
    return o.toDataURL("image/png").split(",")[1];
  }, { url, all: { ...SURFACES, ...HIGH } });
  mkdirSync(join(ROOT, "test-results"), { recursive: true });
  await writeFile(join(ROOT, "test-results", "nook-surfaces.png"), Buffer.from(png, "base64"));
} else {
  const { SCENES } = await import(join(ROOT, "games/nook/src/scenes/index.js"));
  const todo = SCENES.filter((s) => !ids.length || ids.includes(s.id));
  const one = async (s) => {
    const p = await fresh(), empty = !s.things.some((t) => t.find);
    p.on("console", (m) => { if (m.type() === "log") console.log(`  ${s.id}: ${m.text()}`); });
    const r = await p.evaluate(look, { url, id: s.id, SURFACES, HIGH, FLIES, FLOATS, first: empty || args.includes("--first"), seed: val("--seed", 1) });
    await p.close();
    const file = join(ROOT, "games/nook/src/scenes", s.id + ".hides.js"), was = (await import(file)).FIRST, lines = (list) => `[\n${list.map((l) => "  " + JSON.stringify(l) + ",").join("\n")}\n]`;
    const packed = (list) => { const by = {}; for (const [o, ...q] of list) (by[o] ||= []).push(q[4] ? q : q[3] ? q.slice(0, 4) : q.slice(0, 3)); return `Object.entries({\n${Object.entries(by).map(([o, l]) => `  ${JSON.stringify(o)}: ${JSON.stringify(l)},`).join("\n")}\n}).flatMap(([o, l]) => l.map((s) => [o, ...s]))`; };
    await writeFile(file, `// Hiding places, found by scripts/nook-hide.mjs (npm run nook:hide). FIRST: what lies where the first time, free to\n// change by hand: [what, x, y, drawing order, how high, flipped] or [what, "the id of what it is in"]. SPOTS: good places for every\n// time after that.\nexport const FIRST = ${s.counts ? lines(r.FIRST || was) : "[]"};\n\nexport const SPOTS = ${packed(r.spots)};\n`);
    console.log(`${s.id}: ${r.spots.length} places${r.FIRST ? `, first time ${r.FIRST.length} things` : ""}\n  ` + Object.entries(r.stats).map((e) => e.join(" ")).join(", "));
  };
  // four at a time: each has the whole picture in memory a few times over
  const work = async () => { for (let s; (s = todo.shift());) await one(s).catch((e) => { console.error(`${s.id}: ${e.message}`); process.exitCode = 1; }); };
  await Promise.all([1, 2, 3, 4].map(work));
}
await browser.close();
server.close();
