// Nook & Cranny's scene and rules: every item can really be found (visible enough, big enough, not next to
// another), the visible map, tapping, hints, stars and saving; and the view's zoom and pan maths.
import test from "node:test";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import assert from "node:assert/strict";
import { CONFIG, starsFor } from "../../games/nook/src/config.js";
import { Scene } from "../../games/nook/src/scene.js";
import { Play } from "../../games/nook/src/play.js";
import { View } from "../../games/nook/src/view.js";
import { roundOf, daily, applyEdits } from "../../games/nook/src/hide.js";
import { SECRETS, VARIANTS } from "../../games/nook/src/kit.js";
import { MAP, mapOf, PLACES, spotsOf } from "../../games/nook/src/map.js";
import { SCENES } from "../../games/nook/src/scenes/index.js";
import { CANAL } from "../../games/nook/src/scenes/canal.js";
import { FRAMES, PX } from "../../games/nook/art/atlas.js";

const phone = (dpr = 2.625, w = 412, h = 650) => { const v = new View(CANAL.w, CANAL.h); v.resize(0, 60, w, h, dpr, PX); return v; };

test("the art is the full render, not a draft", () => assert.equal(PX, 160));

/** Every round worth checking: the first time in every scene, a handful of others, and rounds of the day. */
const ROUNDS = SCENES.flatMap((def) => [0, 1, 2, 3, 4, 5, 6].map((seed) => [def, seed, 0]).concat([[def, 20800, 12], [def, 20801, 12]]));
const named = (def, seed, few) => `${def.id}, ${few ? "today " : "round "}${seed}`;
const sceneFor = (def, seed = 0, few = 0) => new Scene(def, roundOf(def, seed, few));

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

test("everything placed is drawn with art that exists, back to front, and what opens has its open picture", () => {
  for (const def of [...SCENES, mapOf(new Set()), MAP]) {
    const s = new Scene(def);
    for (const t of s.things) { assert.ok(FRAMES[t.o], t.o); if (t.opens) assert.ok(FRAMES[t.opens.to], t.opens.to); if (t.wants) assert.ok(FRAMES[t.wants]); }
    for (let i = 1; i < s.order.length; i++) assert.ok(s.order[i].key >= s.order[i - 1].key);
  }
  for (const list of Object.values(VARIANTS)) for (const o of list) assert.ok(FRAMES[o], o);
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

const box = (more = [], kinds = ["duck", "key"]) => ({ id: "t", rev: 1, w: 9, h: 6, kinds, things: [{ o: "chest", x: 2, y: 3, id: "a" }, { o: "barrel", x: 4, y: 3, id: "b" }, { o: "duck", in: "a", find: true }, { o: "duck", in: "b", find: true }, ...more] });
test("what is in a box is only there when it's open; a lock needs a key, and each key opens one", () => {
  const p = new Play(new Scene(box([{ o: "key", x: 6, y: 3, find: true }, { o: "chest", x: 7.5, y: 3 }])));
  assert.equal(p.scene.itemAt(4, 2.1, 0.2), -1);
  assert.equal(p.tap(4, 2.6).type, "open");
  assert.equal(p.tap(4, 2.6).type, "close");
  assert.equal(p.tap(4, 2.6).type, "open");
  assert.equal(p.tap(2, 2.8).type, "locked");
  const k = p.scene.seen(2); assert.equal(p.tap(k.x, k.y).kind, "key"); assert.equal(p.keys, 1);
  assert.equal(p.tap(2, 2.8).type, "unlock"); assert.equal(p.keys, 0);
  assert.equal(p.tap(7.5, 2.8).type, "locked");
  assert.equal(p.tap(2, 2.95).type, "poke");                         // and what a key opened stays open
  const q = new Play(new Scene(box([{ o: "key", x: 6, y: 3, find: true }, { o: "chest", x: 7.5, y: 3 }])), JSON.parse(JSON.stringify(p)));
  assert.equal(q.keys, 0); assert.ok(q.scene.things[0].open && q.scene.things[1].open);
  assert.equal(p.tap(0.3, 5.5), null);
});
test("someone who misses something gets it back wherever it's found, and may give a key for it", () => {
  const def = box([{ o: "girl", x: 6, y: 4.5, wants: "teddy", gift: "key" }, { o: "teddy", x: 8, y: 3, find: true }]), p = new Play(new Scene(def)), girl = p.scene.people[0];
  assert.equal(p.tap(6, 4.2).type, "wish"); assert.equal(p.left("lost"), 1);
  const at = p.scene.seen(2), r = p.tap(at.x, at.y);
  assert.equal(r.who, girl); assert.equal(r.gift, "key"); assert.equal(p.keys, 1); assert.equal(p.left("lost"), 0);
  assert.equal(p.tap(6, 4.2).type, "poke");
  const q = new Play(new Scene(def), JSON.parse(JSON.stringify(p))); assert.equal(q.keys, 1); assert.ok(q.scene.people[0].helped);
});
test("hints: what shows first, then what's in a box (the ring is round the box), then a key for a lock", () => {
  const p = new Play(new Scene(box([{ o: "duck-back", x: 6, y: 3, find: true }, { o: "girl", x: 7, y: 5, wants: "teddy", gift: "key" }, { o: "teddy", x: 8, y: 3, find: true }])));
  let h = p.hint("duck"); assert.equal(h.why, null); assert.equal(h.t.o, "duck-back"); p.take(h.n);
  h = p.hint("duck"); assert.equal(h.why, "inside"); assert.equal(h.t.o, "barrel"); p.scene.setOpen(h.t, true); p.take(h.n);
  h = p.hint("duck"); assert.equal(h.why, "key"); assert.equal(h.t.o, "teddy"); p.take(h.n);
  h = p.hint("duck"); assert.equal(h.why, "inside"); assert.equal(h.t.o, "chest");
  assert.equal(p.stars, 1);
});

test("a tap on an item hidden behind something else doesn't count, one beside it does within the slack", () => {
  const def = { id: "t", w: 6, h: 6, kinds: ["duck"], things: [{ o: "duck", x: 3, y: 3, find: true }, { o: "bakery", x: 3, y: 4 }] };
  assert.equal(new Scene(def).itemAt(3, 2.9, 0.3), -1);
  const open = new Scene({ ...def, things: [def.things[0]] }), [bx, by, bw, bh] = open.box(open.items[0]);
  assert.equal(open.itemAt(3, 2.8), 0);
  assert.equal(open.itemAt(bx + bw + 0.2, by + bh / 2, 0.45), 0);
  assert.equal(open.itemAt(bx + bw + 0.2, by + bh / 2, 0.05), -1);
});

test("saved with what is found and open; a scene that changed since starts again", () => {
  const p = new Play(new Scene(CANAL));
  assert.equal(p.scene.items[p.hint("cat").n].kind, "cat");
  assert.equal(p.stars, 2);
  const at = p.scene.seen(3); p.tap(at.x, at.y, 0);
  const q = new Play(new Scene(CANAL), JSON.parse(JSON.stringify(p)));
  assert.deepEqual([...q.found], [...p.found]);
  assert.equal(q.hints, 1);
  assert.ok(q.scene.gone.has([...p.found][0]));
  assert.deepEqual([0, 1, 2, 3, 9].map(starsFor), [3, 2, 1, 1, 1]);
  assert.equal(new Play(new Scene(CANAL), { rev: CANAL.rev, found: [0, 999, -2] }).found.size, 1);
  assert.equal(new Play(new Scene(CANAL), { rev: 2, found: [0, 1, 2], hints: 2 }).found.size, 0);
});

test("hidden again is somewhere else, and the same seed is the same round; today is the same all day", () => {
  for (const def of SCENES) {
    const key = (seed) => roundOf(def, seed).filter((t) => t.find).map((t) => `${t.o} ${t.in || t.x + "," + t.y}`);
    assert.deepEqual(key(3), key(3));
    const a = new Set(key(3)); assert.ok(key(4).filter((k) => a.has(k)).length < a.size / 2, def.id + ": too much in the same place");
  }
  const ids = SCENES.map((s) => s.id), m = daily(new Date(2026, 11, 22, 0, 5), ids), e = daily(new Date(2026, 11, 22, 23, 55), ids), n = daily(new Date(2026, 11, 23, 0, 5), ids);
  assert.deepEqual(m, e); assert.notEqual(m.day, n.day); assert.notEqual(m.id, n.id);
});

test("the editor's lines change a scene: move, take away, add; and a line that fits nothing says so", () => {
  const things = [{ o: "barrel", x: 3.9, y: 9.95, key: 10 }, { o: "gull", x: 5.6, y: 8.95 }];
  assert.deepEqual(applyEdits(things, "# from the phone\nbarrel 3.9 9.95 > 4.2 10.1 lift 0.3 flip\n- gull 5.6 8.95\n+ pot-pink 4 5.2 key 6\n+ duck 1 2 find"),
    [{ o: "barrel", x: 4.2, y: 10.1, lift: 0.3, flip: true }, { o: "pot-pink", x: 4, y: 5.2, key: 6 }, { o: "duck", x: 1, y: 2, find: true }]);
  assert.equal(things[0].x, 3.9);
  assert.throws(() => applyEdits(things, "- gull 1 1"), /no gull/);
});

test("every kind, wish, place and name has its text, in English and in Dutch", () => {
  const texts = {}; runInNewContext(readFileSync(new URL("../../games/nook/strings.js", import.meta.url), "utf8"), { I18n: { add: (t) => Object.assign(texts, t), apply() {} } });
  const need = [...SCENES.flatMap((s) => ["scene." + s.id, "about." + s.id, ...s.kinds.map((k) => "it." + k), ...s.things.filter((t) => t.wants).map((t) => "wish." + t.wants)]), "it.lost", ...SECRETS, ...SECRETS.map((k) => k + "Is")];
  for (const lang of ["en", "nl"]) for (const k of need) assert.ok(texts[lang][k], `${lang}: ${k}`);
  assert.deepEqual(Object.keys(texts.en), Object.keys(texts.nl));
});
test("the map has a pin for every scene, and a place gets its colours as things are found", () => {
  assert.deepEqual(PLACES.map((p) => p.id).sort(), SCENES.map((s) => s.id).sort());
  assert.deepEqual(spotsOf((id) => ({ canal: 1, harbour: 0.5 })[id] || 0).map((s) => s[3]), [1, 0.45, 0, 0, 0, 0]);
  assert.ok(MAP.things.length > mapOf().things.length + 20);
});

test("the view: always filled with picture, zooms around the finger, there and back", () => {
  const v = phone();
  const inside = () => { const [x0, y0] = v.toScene(v.left, v.top), [x1, y1] = v.toScene(v.left + v.w, v.top + v.h); return x0 > -1e-6 && y0 > -1e-6 && x1 < CANAL.w + 1e-6 && y1 < CANAL.h + 1e-6; };
  assert.ok(inside());
  const [x, y] = v.toScene(200, 300);
  v.zoomAt(200, 300, 2.5);
  const [x2, y2] = v.toScene(200, 300);
  assert.ok(Math.hypot(x - x2, y - y2) < 1e-9);
  const [px, py] = v.toPage(x2, y2);
  assert.ok(Math.hypot(px - 200, py - 300) < 1e-6);
  for (const [dx, dy] of [[9999, 0], [-9999, 9999], [0, -9999]]) { v.pan(dx, dy); assert.ok(inside()); }
  v.zoomAt(10, 100, 100); assert.equal(v.s, v.max); assert.ok(inside());
  v.zoomAt(400, 600, 0.001); assert.equal(v.s, v.min); assert.ok(inside());
});

test("a pinch: what the fingers hold stays under them, however they move, and there and back is exactly back", () => {
  const v = phone(); v.zoomAt(206, 385, 2); const was = [v.s, v.cx, v.cy];
  const a = [[150, 350], [250, 420]], b = [[120, 300], [290, 500]];
  const hold = v.toScene(200, 385);
  v.grab(a);
  for (let i = 1; i <= 30; i++) v.follow(a.map((p, k) => p.map((q, j) => q + (b[k][j] - q) * (i / 30))));
  const now = v.toScene(205, 400);
  assert.ok(Math.hypot(now[0] - hold[0], now[1] - hold[1]) < 1e-6);
  v.follow(a);
  assert.ok([v.s, v.cx, v.cy].every((q, i) => Math.abs(q - was[i]) < 1e-6));
  // one finger lets go: nothing moves
  v.follow(b); const s = [v.s, v.cx, v.cy];
  v.grab([b[0]]); v.follow([b[0]]);
  assert.ok([v.s, v.cx, v.cy].every((q, i) => Math.abs(q - s[i]) < 1e-9));
});

test("past the closest and the widest zoom it gives way, without a jolt, and settles on the limit", () => {
  for (const [from, to, end] of [[60, 1200, "max"], [600, 12, "min"]]) {
    const v = phone(); if (end === "min") v.zoomAt(206, 385, 1.5);
    const pair = (d) => [[206 - d / 2, 385], [206 + d / 2, 385]];
    v.grab(pair(from));
    let last = v.s;
    for (let i = 1; i <= 200; i++) { v.follow(pair(from * (to / from) ** (i / 200))); assert.ok(Math.abs(Math.log(v.s / last)) < 0.03, "a jump"); last = v.s; }
    assert.ok(end === "max" ? v.s > v.max && v.s < v.max * 2.2 : v.s < v.min && v.s > v.min / 3);
    const r = v.rest(206, 385);
    assert.equal(r.s, v[end]);
    v.between({ cx: v.cx, cy: v.cy, s: v.s }, r, 1);
    assert.ok(Math.abs(v.s - v[end]) < 1e-9); assert.equal(v.rest(206, 385), null);
  }
});

test("gliding closer goes in a straight line: the tapped place never swerves", () => {
  const v = phone(), a = { cx: v.cx, cy: v.cy, s: v.s }, [x, y] = v.toScene(120, 500);
  const b = Object.assign(new View(CANAL.w, CANAL.h), v); b.zoomAt(120, 500, 2.4);
  for (let e = 0; e <= 1; e += 0.05) { v.between(a, b, e); const [px, py] = v.toPage(x, y); assert.ok(Math.hypot(px - 120, py - 500) < 1e-6); }
});

test("no scene is a giveaway: more than one colour of everything, part of it behind something, and part of it shut away", () => {
  for (const def of SCENES) {
    const s = new Scene(def);
    assert.ok(new Set(s.items.map((t) => t.o)).size >= def.kinds.length * 1.5);
    assert.ok(s.items.filter((t) => s.seen(t.item).part < 0.8).length >= s.items.length / 4, def.id);
    assert.ok(s.items.filter((t) => t.box_).length >= 9, def.id);
  }
});
