// Scrap Circuit's cars made in Blender (games/scrap-circuit/cars/*.glb, from blender/scrap-circuit/): each file
// is read by the game's own reader (src/render/models.js) and follows the rules the game relies on: it faces +x
// with its tyres on the ground, it's about as wide as its class for its length, it has paint to take the
// driver's colour, lights at both ends, and it stays within its share of the triangle budget.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { CONFIG } from "../../games/scrap-circuit/src/config.js";
import { MODEL_FILES, KINDS, parseCarModel, modelGeometry } from "../../games/scrap-circuit/src/render/models.js";

const GAME = join(dirname(fileURLToPath(import.meta.url)), "../../games/scrap-circuit");
const MAX_TRIANGLES = 12000;     // four cars on screen, with the track, within the 150k budget

for (const [cls, file] of Object.entries(MODEL_FILES)) {
  test(`${cls}: ${file} follows the rules for a car made in Blender`, () => {
    assert.ok(CONFIG.cars[cls], `${cls} is a car class`);
    const buf = readFileSync(join(GAME, file));
    const m = parseCarModel(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
    const [x0, y0, z0] = m.min, [x1, y1, z1] = m.max, length = x1 - x0, k = CONFIG.cars[cls].length / length;
    assert.ok(Math.abs(y0) < 0.01, `the tyres stand on y = 0 (lowest point ${y0.toFixed(3)})`);
    assert.ok(Math.abs(x0 + x1) < 0.15 && Math.abs(z0 + z1) < 0.05, "the middle of the footprint is at the origin");
    assert.ok(length > 2.5 && length < 6, `real size in metres (${length.toFixed(2)} long)`);
    assert.ok((z1 - z0) * k < CONFIG.cars[cls].width * 1.15, `scaled to its class, no wider than the class allows (${((z1 - z0) * k).toFixed(2)} m)`);
    assert.ok(y1 < length * 0.5, "taller than half its length: it isn't lying on its side");
    // Facing +x: the head lights are ahead of the middle, the rear lights behind it.
    const mid = (kind) => {
      let s = 0, n = 0;
      for (const p of m.parts) if (p.kind === kind) for (let i = 0; i < p.position.length; i += 3) { s += p.position[i]; n++; }
      return n ? s / n : NaN;
    };
    assert.ok(mid("lamp") > 0.5, "head lights at the front (+x)");
    assert.ok(mid("tail") < -0.5, "rear lights at the back (-x)");
    assert.ok(m.parts.some((p) => p.paint), "has paint for the driver's colour");
    assert.ok(m.parts.some((p) => p.kind === "glass"), "has windows");
    const tris = m.parts.reduce((s, p) => s + p.index.length / 3, 0);
    assert.ok(tris <= MAX_TRIANGLES, `${tris} triangles, at most ${MAX_TRIANGLES}`);
    for (const p of m.parts) {
      assert.equal(p.position.length, p.normal.length, `${p.name}: a normal per vertex`);
      assert.ok(p.index.every((i) => i < p.position.length / 3), `${p.name}: every triangle's corners exist`);
    }
    // The geometry a car gets: the driver's colour on the paint, one group per kind, every triangle in one.
    const { geometry, scale } = modelGeometry(m, "#ff0000", CONFIG.cars[cls].length);
    assert.ok(Math.abs(scale - k) < 1e-9);
    assert.equal(geometry.groups.reduce((s, g) => s + g.count, 0), geometry.index.count);
    assert.deepEqual([...new Set(geometry.groups.map((g) => g.materialIndex))].sort(), [...new Set(m.parts.map((p) => KINDS.indexOf(p.kind)))].sort());
    const col = geometry.attributes.color.array, paint = m.parts.find((p) => p.paint);
    const i = (paint.from + 1) * 3;
    assert.ok(col[i] > 0.99 && col[i + 1] < 0.01 && col[i + 2] < 0.01, "the paint is the driver's colour");
  });
}
