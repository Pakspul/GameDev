// Wildpost's view, without a browser: the tilted camera (tapping, dragging, zooming) and the file with the models.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, statSync } from "node:fs";
import { Camera } from "../../games/wildpost/src/camera.js";
import { parse } from "../../games/wildpost/src/models.js";
import { makeMap } from "../../games/wildpost/src/map.js";
import { ANIMALS } from "../../games/wildpost/src/config.js";

const SCREENS = [[412, 508], [360, 250], [800, 400], [1200, 900]];
const near = (a, b, d, what) => assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < d, `${what}: ${a} and ${b}`);
function each(fn) {
  for (const [w, h] of SCREENS) for (const tiles of [3, 5, 10]) for (let seed = 1; seed < 5; seed++) { const c = new Camera(); c.setMap(makeMap(seed, tiles)); c.size(w, h); fn(c, w, h); }
}

test("the whole route fits on every screen, the lighthouse's top too", () => each((c, w, h) => {
  c.go(0, 0, 1, true);
  assert.ok(!c.zoomed);
  for (const p of c.P) { const [x, y] = c.screen(p); assert.ok(x > 0 && x < w && y > 0 && y < h, `${w}x${h}: ${x}, ${y}`); }
  assert.ok(c.project(...c.P[c.map.finish[0]], 3)[1] > 0, "the lighthouse sticks out");
}));

test("a tap on a spot finds that spot, near and far", () => each((c) => {
  for (const s of [1, c.near]) {
    c.go(...c.P[Math.floor(c.P.length / 2)], s, true);
    c.P.forEach((p, i) => assert.equal(c.hit(...c.screen(p)), i));
  }
}));

test("screen to map and back", () => each((c, w, h) => { for (const q of [[0, 0], [w, h], [w / 3, h / 4]]) near(c.project(...c.world(...q)), q, 1e-6, "there and back"); }));

test("dragging and pinching keep the map under your fingers", () => {
  const c = new Camera(); c.setMap(makeMap(3, 10)); c.size(412, 508);
  const mid = c.P[90];
  c.go(...mid, c.near, true);
  const at = [c.w / 2, c.h / 2], p = c.world(...at);
  c.hold(p, at[0] + 12, at[1] + 30, c.cam.s);
  near(c.project(...p), [at[0] + 12, at[1] + 30], 0.01, "dragged");
  c.hold(p, at[0], at[1], c.cam.s * 1.4);
  near(c.project(...p), at, 0.01, "pinched");
});

test("the model file has every tile, courier and animal, and stays small", () => {
  const file = new URL("../../games/wildpost/models/wild.glb", import.meta.url), raw = readFileSync(file), models = parse(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length));
  const want = ["m0", "m1", "m2", "m3", "x0", "x1", "x2", "water", "wave1", "wave2", "wave3", "ice0", "ice1", "hut", "start", "finish", "lighthouse", "beach", "trail", "steps", "parcel", "courier0", "courier1", "courier2", "courier3", ...Object.keys(ANIMALS)];
  for (const k of "wr") for (const n of "123") for (const v of "abc") want.push(k + n + v);
  for (const n of want) {
    const m = models[n];
    assert.ok(m, `no model for ${n}`);
    assert.equal(m.normal.length, m.position.length); assert.equal(m.tint.length, m.position.length); assert.equal(m.fx.length * 3, m.position.length);
    assert.ok(Math.max(...m.index) < m.fx.length && m.index.length % 3 === 0, `${n}: broken triangles`);
    assert.ok(m.index.length / 3 < 4000, `${n} has ${m.index.length / 3} triangles`);
  }
  assert.ok(statSync(file).size < 1.6e6, "more than 1.6 MB");
});
