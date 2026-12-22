// Nook & Cranny's scene and rules: every item can really be found (visible enough, big enough, not next to
// another), the visible map, tapping, hints, stars and saving; and the view's zoom and pan maths.
import test from "node:test";
import assert from "node:assert/strict";
import { CONFIG, starsFor } from "../../games/nook/src/config.js";
import { Scene } from "../../games/nook/src/scene.js";
import { Play } from "../../games/nook/src/play.js";
import { View } from "../../games/nook/src/view.js";
import { CANAL } from "../../games/nook/src/scenes/canal.js";
import { FRAMES, PX } from "../../games/nook/art/atlas.js";

const phone = (dpr = 2.625, w = 412, h = 650) => { const v = new View(CANAL.w, CANAL.h); v.resize(0, 60, w, h, dpr, PX); return v; };

test("the art is the full render, not a draft", () => assert.equal(PX, 160));

test("every item can be seen well enough, inside the picture", () => {
  const s = new Scene(CANAL);
  assert.ok(s.items.length >= 15);
  for (const t of s.items) {
    const p = s.seen(t.item), what = `${t.o} at ${t.x}, ${t.y}`;
    assert.ok(p.part >= CONFIG.fair.visible, `${what}: only ${Math.round(p.part * 100)}% shows`);
    assert.ok(p.x > 0.3 && p.y > 0.3 && p.x < CANAL.w - 0.3 && p.y < CANAL.h - 0.3, `${what}: on the edge`);
  }
});

test("every item is big enough to tap at the closest zoom, on phones and tablets", () => {
  const s = new Scene(CANAL);
  for (const v of [phone(), phone(3, 360, 560), phone(2, 800, 1100)]) for (const t of s.items)
    assert.ok(Math.max(...s.box(t).slice(2)) * v.max >= CONFIG.fair.size, `${t.o} is small at ${v.max.toFixed(0)} px per unit`);
});

test("items lie apart, so a tap always means one of them", () => {
  const s = new Scene(CANAL), at = s.items.map((t) => s.seen(t.item));
  for (let i = 0; i < at.length; i++) for (let j = 0; j < i; j++)
    assert.ok(Math.hypot(at[i].x - at[j].x, at[i].y - at[j].y) >= CONFIG.fair.apart, `${s.items[i].o} and ${s.items[j].o} are too close`);
});

test("the tray's kinds are exactly the kinds in the scene, and none of them is scenery too", () => {
  const s = new Scene(CANAL);
  assert.deepEqual([...new Set(s.items.map((t) => t.kind))].sort(), [...CANAL.kinds].sort());
  for (const t of s.things) if (t.item < 0) assert.ok(!CANAL.kinds.includes(t.kind), `${t.o} is there but can't be found`);
});

test("everything placed is drawn with art that exists, back to front", () => {
  const s = new Scene(CANAL);
  for (const t of s.things) assert.ok(FRAMES[t.o]);
  for (let i = 1; i < s.order.length; i++) assert.ok(s.order[i].key >= s.order[i - 1].key);
});

test("tapping the visible middle of each item finds all of them, in any order, once", () => {
  const p = new Play(new Scene(CANAL)), n = p.total;
  for (let k = 0; k < n; k++) {
    const i = (k * 7) % n === 0 && k ? [...Array(n).keys()].find((q) => !p.found.has(q)) : [...Array(n).keys()].filter((q) => !p.found.has(q))[(k * 5) % (n - k)];
    const at = p.scene.seen(i), before = p.left(p.scene.items[i].kind), got = p.tap(at.x, at.y, 0.3);
    assert.ok(got, `nothing at ${p.scene.items[i].o} ${i}`);
    assert.equal(got.left, p.left(got.kind));
    assert.ok(got.n !== i || got.left === before - 1);
    assert.equal(got.done, k === n - 1);
  }
  assert.ok(p.done);
  assert.equal(p.tap(5, 5, 9), null);
});

test("a tap on an item hidden behind something else doesn't count, one beside it does within the slack", () => {
  const def = { id: "t", w: 6, h: 6, kinds: ["duck"], things: [{ o: "duck", x: 3, y: 3, find: true }, { o: "bakery", x: 3, y: 4 }] };
  assert.equal(new Scene(def).itemAt(3, 2.9, 0.3), -1);
  const open = new Scene({ ...def, things: [def.things[0]] }), [bx, by, bw, bh] = open.box(open.items[0]);
  assert.equal(open.itemAt(3, 2.8), 0);
  assert.equal(open.itemAt(bx + bw + 0.2, by + bh / 2, 0.45), 0);
  assert.equal(open.itemAt(bx + bw + 0.2, by + bh / 2, 0.05), -1);
});

test("hints: the chosen kind first, one star each, never the last star; saved with what is found", () => {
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
  assert.equal(new Play(new Scene(CANAL), { found: [0, 1, 2], hints: 2 }).found.size, 0);   // saved before the hiding places changed: start again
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

test("the scene is no giveaway: things are hidden in more than one colour, and part of them behind something", () => {
  const s = new Scene(CANAL);
  assert.ok(new Set(s.items.map((t) => t.o)).size >= CANAL.kinds.length * 1.5);
  assert.ok(s.items.filter((t) => s.seen(t.item).part < 0.8).length >= s.items.length / 4);
});
