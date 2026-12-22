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
  assert.deepEqual([...new Set(s.items.map((t) => t.o))].sort(), [...CANAL.kinds].sort());
  for (const t of s.things) if (t.item < 0) assert.ok(!CANAL.kinds.includes(t.o), `${t.o} is there but can't be found`);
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
    const at = p.scene.seen(i), before = p.left(p.scene.items[i].o), got = p.tap(at.x, at.y, 0.3);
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
  assert.equal(p.scene.items[p.hint("cat").n].o, "cat");
  assert.equal(p.stars, 2);
  const at = p.scene.seen(3); p.tap(at.x, at.y, 0);
  const q = new Play(new Scene(CANAL), JSON.parse(JSON.stringify(p)));
  assert.deepEqual([...q.found], [...p.found]);
  assert.equal(q.hints, 1);
  assert.ok(q.scene.gone.has([...p.found][0]));
  assert.deepEqual([0, 1, 2, 3, 9].map(starsFor), [3, 2, 1, 1, 1]);
  assert.equal(new Play(new Scene(CANAL), { found: [0, 999, -2] }).found.size, 1); // a save from another version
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
