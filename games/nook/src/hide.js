// Where things are hidden. The first time in a scene they lie where they were put by hand (or picked by hand from
// the tool's list); every time after that somewhere else, drawn from a seed. Pure, no DOM.
//
// Somewhere else is never just anywhere: scripts/nook-hide.mjs looks for good spots beforehand (standing on
// something, partly behind something, near its own colours) and writes them down per scene (scenes/*.hides.js).
import { OPENS, SECRETS, VARIANTS } from "./kit.js";
import { kindOf, loaded, maskOf, Scene } from "./scene.js";
import { MASK_PX } from "../art/atlas.js";
import { DEPTH } from "./depth.js";
import { CONFIG } from "./config.js";

export const rng = (seed) => {
  let a = (seed * 2654435761) >>> 0;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};
const shuffled = (list, r) => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/** One line of a scene's list: [sprite, x, y, key, lift, flipped]. */
export const unpack = ([o, x, y, key, lift, flip]) => ({ o, x, y, key, lift: lift || 0, ...(flip ? { flip: true } : {}), find: true });
/** What to find the first time: such lines, and [sprite, "id of what it is in", where in it]. */
export const unpackAll = (list) => list.map((l) => (typeof l[1] === "string" ? { o: l[0], in: l[1], dx: l[2] || 0, find: true } : unpack(l)));

/**
 * What isn't fair in a round, in words: something of which too little shows, or two things a finger can't tell apart.
 * With everything shut and with everything open.
 */
export function unfair(def, things) {
  const s = new Scene(def, things), out = [], look = (skip) => s.items.map((t) => (skip && s.hiddenBy(t.item) ? null : s.seen(t.item)));
  const check = (at) => at.forEach((p, i) => { const t = s.items[i];
    if (p && (p.part < CONFIG.fair.visible || p.x < 0.35 || p.y < 0.35 || p.x > def.w - 0.35 || p.y > def.h - 0.35)) out.push(`${t.o} ${t.in || `${t.x} ${t.y}`}: ${Math.round(p.part * 100)}% shows`); });
  check(look(true)); s.openAll();
  const at = look(false); check(at);
  at.forEach((p, i) => { for (let j = 0; j < i; j++) if (Math.hypot(p.x - at[j].x, p.y - at[j].y) < CONFIG.fair.apart) out.push(`${s.items[i].o} ${s.items[i].in || ""} is right by ${s.items[j].o} ${s.items[j].in || ""}`); });
  return out;
}

/**
 * The things of one round. seed 0: the first time. few: a short round of about that many (the daily one), without
 * locks and without people asking. Drawn again until it's a fair one; the same seed always ends up the same.
 */
const RETRY = 40;
export function roundOf(def, seed = 0, few = 0) {
  if (!seed) return def.things;
  let why = "";
  for (let k = 0; k < RETRY; k++) {
    let things;
    try { things = draw(def, seed + k * 100003, few); } catch (e) { why = e.message; continue; }
    const bad = unfair(def, things);
    if (!bad.length) return things;
    why = bad[0];
  }
  throw new Error(`scene ${def.id}, round ${seed}: ${why}`);
}
function draw(def, seed, few) {
  const r = rng(seed), room = def.things.filter((t) => !t.find).map((t) => (few && t.wants ? { ...t, wants: undefined, gift: undefined } : t));
  const first = def.things.filter((t) => t.find), out = [], taken = [];
  const boxes = shuffled(room.filter((t) => t.id && OPENS[t.o] && !t.shut && !loaded(t, room)), r);
  const locked = boxes.filter((t) => OPENS[t.o].lock), loose = boxes.filter((t) => !OPENS[t.o].lock);
  const all = new Scene(def, room).openAll();
  const gifts = room.filter((t) => t.gift === "key").length;
  // what there is to find: as many of each kind as the first time
  const kinds = def.kinds.filter((k) => k !== "key");
  let want = kinds.flatMap((k) => Array(def.counts?.[k] ?? first.filter((t) => kindOf(t.o) === k).length).fill(k));
  if (few) want = shuffled(kinds.flatMap((k) => Array(Math.ceil(few / kinds.length)).fill(k)), r).slice(0, few);
  const pick = (k) => { const v = VARIANTS[k]; return v[Math.floor(r() * v.length)]; };
  const free = (x, y, d = 1.15) => taken.every((p) => Math.hypot(p[0] - x, p[1] - y) >= d);
  const spots = shuffled(def.spots || [], r);
  const spot = (o) => {
    const i = spots.findIndex((s) => s && s[0] === o && free(s[1], s[2] - (s[4] || 0)));
    if (i < 0) return null;
    const s = spots[i]; spots[i] = null;
    taken.push([s[1], s[2] - (s[4] || 0)]);
    return unpack(s);
  };
  const place = (k) => {                              // any colour of it that still has a place to go
    for (const o of [pick(k), ...shuffled(VARIANTS[k], r)]) { const s = spot(o); if (s) { out.push(s); return true; } }
    return false;
  };
  // in things first: one in everything locked, and in some of what just opens
  want = shuffled(want, r);
  const inside = few ? loose.slice(0, 2) : [...locked, ...loose.slice(0, Math.min(loose.length, 6))];
  for (const b of inside) {
    const k = want.at(-1), [dx, up] = OPENS[b.o].at, box = all.things.find((t) => t.id === b.id), o = k && [pick(k), ...VARIANTS[k]].find((o) => shows(all, o, box) > 0.45);
    if (!k) break;
    if (!o && OPENS[b.o].lock) throw new Error(`nothing shows in ${b.id}`);
    if (!o || (!OPENS[b.o].lock && !free(b.x + dx, b.y - (b.lift || 0) - up))) continue;
    want.pop(); out.push({ o, in: b.id, find: true });
    taken.push([b.x, b.y - (b.lift || 0) - OPENS[b.o].at[1]]);
  }
  if (!few) {
    for (const t of room) if (t.wants) { const s = spot(t.wants); if (s) out.push(s); else throw new Error(`scene ${def.id}: no spot for ${t.wants}`); }
    for (let i = gifts; i < locked.length; i++) if (!place("key")) throw new Error(`scene ${def.id}: no spot for a key`);
    for (const k of SECRETS) { const s = spot(k); if (s) out.push(s); }
  }
  for (const k of want) place(k);
  return [...room, ...out];
}

/** How much of o would show in the open box b. */
export function shows(s, o, b, [dx, up] = OPENS[b.o].at) {
  const m = maskOf(o), [bx, by] = s.box({ x: b.x + dx, y: b.y, lift: b.lift + up, flip: false }, s.frame({ o })), x0 = Math.round(bx * MASK_PX), y0 = Math.round(by * MASK_PX);
  let n = 0;
  for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) if (m.on[y * m.w + x]) { const q = s.things[s.map[(y0 + y) * s.mapW + x0 + x] - 1]; if (!q || q.key <= b.key + 0.02) n++; }
  return n / m.n;
}

/** The day's own seed, and which of the open scenes it is about. */
export function daily(date, ids) {
  const day = Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 864e5);
  return { day, seed: day, id: ids[day % ids.length] };
}

// ---- Scenes are written with these -----------------------------------------------------------------------------
/** The pencil for a scene file: put() for what stands there, hide() for what to find. */
export function pencil(seed = 7) {
  const things = [];
  let s = seed;
  const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  const put = (o, x, y, opt = {}) => things.push({ o, x, y, ...opt });
  const hide = (o, x, y, opt = {}) => things.push({ o, x, y, find: true, ...opt });
  const inside = (o, id, opt = {}) => things.push({ o, in: id, find: true, ...opt });
  const row = (o, xs, y, opt) => xs.forEach((x, i) => put(Array.isArray(o) ? o[i % o.length] : o, x, y, opt));
  /** Small things in the grass by themselves, always the same. */
  const scatter = (kinds, n, x0, y0, x1, y1, apart = 0.65) => {
    const at = [];
    for (let k = 0; at.length < n && k < n * 20; k++) {
      const x = x0 + rnd() * (x1 - x0), y = y0 + rnd() * (y1 - y0);
      if (at.every((p) => Math.hypot(p[0] - x, p[1] - y) > apart)) { at.push([x, y]); put(kinds[Math.floor(rnd() * kinds.length)], x, y); }
    }
  };
  /** Clutter: fill a stretch with things from a list, clear of everything that already stands there. */
  const strew = (kinds, n, x0, y0, x1, y1, apart = 0.9) => {
    for (let k = 0, got = 0; got < n && k < n * 40; k++) {
      const x = +(x0 + rnd() * (x1 - x0)).toFixed(2), y = +(y0 + rnd() * (y1 - y0)).toFixed(2), o = kinds[Math.floor(rnd() * kinds.length)];
      const clear = things.every((t) => t.x === undefined || t.lift || Math.hypot((t.x - x) / 1.15, (t.y - y) * 1.5) > apart + (DEPTH[t.o] || 0) * 0.6);
      if (clear) { put(o, x, y, rnd() < 0.4 ? { flip: true } : {}); got++; }
    }
  };
  return { things, put, hide, inside, row, scatter, strew, rnd };
}

/**
 * What the editor on the phone (?editor) gives back: one line per change, easy to paste and to read.
 *   barrel 3.9 9.95 > 4.2 10.1            moved       (also: … > 4.2 10.1 key 10.4 lift 0.3 flip)
 *   - gull 5.6 8.95                       taken away
 *   + pot-pink 4 5.2 key 6 lift 0.3       added       (find: it is something to find)
 */
export function applyEdits(things, text) {
  const out = things.map((t) => ({ ...t }));
  const at = (o, x, y) => {
    const t = out.find((q) => q.o === o && Math.abs(q.x - x) < 0.006 && Math.abs(q.y - y) < 0.006);
    if (!t) throw new Error(`no ${o} at ${x} ${y}`);
    return t;
  };
  const extra = (words) => { const e = {}; for (let i = 0; i < words.length; i++) { const w = words[i]; if (w === "key" || w === "lift") e[w] = +words[++i]; else if (w === "flip" || w === "find") e[w] = true; else throw new Error(`what is "${w}"?`); } return e; };
  for (const line of text.split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("#"))) {
    const w = line.split(/\s+/);
    if (w[0] === "-") out.splice(out.indexOf(at(w[1], +w[2], +w[3])), 1);
    else if (w[0] === "+") out.push({ o: w[1], x: +w[2], y: +w[3], ...extra(w.slice(4)) });
    else {
      const t = at(w[0], +w[1], +w[2]);
      if (w[3] !== ">") throw new Error(`can't read "${line}"`);
      for (const k of ["key", "lift", "flip"]) delete t[k];
      Object.assign(t, { x: +w[4], y: +w[5] }, extra(w.slice(6)));
    }
  }
  return out;
}
