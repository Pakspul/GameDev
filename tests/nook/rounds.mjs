// Every puzzle of Nook & Cranny is fair: in the first round, some later ones and rounds of the day, every item can
// really be found (visible enough, big enough, not next to another), the keys fit, and it can be played to the end.
// That is a lot of rounds, so rounds-1 to rounds-4.test.mjs each take a quarter of the puzzles, at the same time.
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG } from "../../games/nook/src/config.js";
import { Scene } from "../../games/nook/src/scene.js";
import { Play } from "../../games/nook/src/play.js";
import { View } from "../../games/nook/src/view.js";
import { roundOf } from "../../games/nook/src/hide.js";
import { SECRETS } from "../../games/nook/src/kit.js";
import { SCENES as ALL } from "../../games/nook/src/scenes/index.js";
import { PX } from "../../games/nook/art/atlas.js";

const phone = (dpr = 2.625, w = 412, h = 650) => { const v = new View(22, 26); v.resize(0, 60, w, h, dpr, PX); return v; };

export function rounds(quarter) {
const SCENES = ALL.filter((_, i) => i % 4 === quarter);
/** Every round worth checking: the first time in every scene, a handful of others, and rounds of the day. */
const ROUNDS = SCENES.flatMap((def) => [0, 1, 2, 3, 4, 5, 6].map((seed) => [def, seed, 0]).concat([[def, 20800, 12], [def, 20801, 12]]));
const named = (def, seed, few) => `${def.id}, ${few ? "today " : "round "}${seed}`;
const made = new Map();
const sceneFor = (def, seed = 0, few = 0) => { const k = named(def, seed, few); if (!made.has(k)) made.set(k, roundOf(def, seed, few)); return new Scene(def, made.get(k)); };

test("in every round every item can be seen well enough, with things open and shut, inside the picture", () => {
  for (const [def, seed, few] of ROUNDS) {
    const s = sceneFor(def, seed, few), fair = (t) => {
      const p = s.seen(t.item), what = `${named(def, seed, few)}: ${t.o} at ${t.x}, ${t.y}`;
      assert.ok(p.part >= CONFIG.fair.visible, `${what}: only ${Math.round(p.part * 100)}% shows`);
      assert.ok(p.x > 0.3 && p.y > 0.3 && p.x < def.w - 0.3 && p.y < def.h - 0.3, `${what}: on the edge`);
    };
    for (const t of s.items) if (!s.hiddenBy(t.item)) fair(t);
    s.openAll();
    for (const t of s.items) fair(t);
  }
});

test("every item is big enough to tap at the closest zoom, on phones and tablets", () => {
  for (const def of SCENES) { const s = sceneFor(def); for (const v of [phone(), phone(3, 360, 560), phone(2, 800, 1100)]) for (const t of s.items)
    assert.ok(Math.max(...s.box(t).slice(2)) * v.max >= CONFIG.fair.size, `${t.o} is small at ${v.max.toFixed(0)} px per unit`); }
});

test("items lie apart, so a tap always means one of them", () => {
  for (const [def, seed, few] of ROUNDS) {
    const s = sceneFor(def, seed, few).openAll(), at = s.items.map((t) => s.seen(t.item));
    for (let i = 0; i < at.length; i++) for (let j = 0; j < i; j++)
      assert.ok(Math.hypot(at[i].x - at[j].x, at[i].y - at[j].y) >= CONFIG.fair.apart, `${named(def, seed, few)}: ${s.items[i].o} and ${s.items[j].o} are too close (${at[i].x.toFixed(1)}, ${at[i].y.toFixed(1)})`);
  }
});

test("the tray's kinds are exactly the kinds in the scene, and none of them is scenery too", () => {
  for (const [def, seed, few] of ROUNDS) {
    const s = sceneFor(def, seed, few), kinds = new Set(s.items.filter((t) => !t.lost && !t.secret).map((t) => t.kind));
    assert.deepEqual([...kinds].sort(), def.kinds.filter((k) => !few || k !== "key").sort(), named(def, seed, few));
    for (const t of s.things) if (t.item < 0) assert.ok(!def.kinds.includes(t.kind) && !SECRETS.includes(t.kind), `${def.id}: ${t.o} is there but can't be found`);
  }
});

test("a whole place has some forty things, with as many keys as locks; today's round has twelve and no locks to pick", () => {
  for (const [def, seed, few] of ROUNDS) {
    const s = sceneFor(def, seed, few), p = new Play(s), what = named(def, seed, few);
    if (few) { assert.equal(p.total, 12, what); assert.equal(s.people.length, 0); continue; }
    assert.ok(p.total >= 38 && p.total <= 52, `${what}: ${p.total}`);
    assert.equal(p.count("key") + s.people.filter((t) => t.gift === "key").length, s.things.filter((t) => t.opens?.lock).length, `${what}: keys and locks`);
    for (const k of SECRETS) assert.equal(s.items.filter((t) => t.kind === k).length, 1, `${what}: ${k}`);
    assert.ok(s.people.length >= 3);
    for (const who of s.people) assert.equal(s.items.filter((t) => t.o === who.wants).length, 1, `${what}: ${who.o} misses ${who.wants}`);
    assert.ok(s.items.filter((t) => t.box_?.opens.lock).every((t) => t.kind !== "key" && !t.lost), `${what}: a key behind a lock`);
  }
});

/** Play a scene with nothing but taps: open what opens, take what shows, until nothing moves any more. */
function playOut(p) {
  const s = p.scene;
  for (let go = true; go && !p.done;) {
    go = false;
    for (const t of s.things) if (t.opens && !t.open && !(t.opens.lock && p.keys < 1)) {
      // a place where the thing itself shows, and no item
      const [bx, by, bw, bh] = s.box(t); let r = null;
      for (let y = by; y < by + bh && !r?.t; y += 0.05) for (let x = bx; x < bx + bw; x += 0.05) if (s.thingAt(x, y) === t && !(s.asks(t))) { r = p.tap(x, y, 0); break; }
      assert.ok(r && ["open", "unlock"].includes(r.type) && r.t === t, `${s.id}: ${t.o} at ${t.x}, ${t.y} can't be tapped open`);
      go = true;
    }
    for (const t of s.items) if (!p.found.has(t.item) && !(t.box_ && !t.box_.open)) {
      const at = s.seen(t.item), r = p.tap(at.x, at.y, 0.3);
      if (r?.type === "find") go = true;
    }
  }
}

test("every round can be played to the end with taps alone: no key is ever missing", () => {
  for (const [def, seed, few] of ROUNDS) {
    const p = new Play(sceneFor(def, seed, few));
    playOut(p);
    assert.ok(p.done, `${named(def, seed, few)}: ${p.got} of ${p.total}`);
    assert.equal(p.keys, 0); assert.ok(p.scene.people.every((t) => t.helped)); assert.equal(p.stars, 3);
  }
});

test("hidden again is somewhere else, and the same seed is the same round", () => {
  for (const def of SCENES) {
    const key = (seed) => roundOf(def, seed).filter((t) => t.find).map((t) => `${t.o} ${t.in || t.x + "," + t.y}`);
    assert.deepEqual(key(3), key(3));
    const a = new Set(key(3)); assert.ok(key(4).filter((k) => a.has(k)).length < a.size / 2, def.id + ": too much in the same place");
  }
});
}
