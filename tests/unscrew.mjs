#!/usr/bin/env node
// Checks the wiring of Unscrew's 3D models (games/unscrew/real/, see docs/UNSCREW-BLENDER.md) without a browser:
//   1. index.html loads three.js and GLTFLoader, then kit.js, real/real.js and game.js;
//   2. REAL_MODELS only ever grows at the end: the level shuffle depends on the position of each model;
//   3. every model has a name ("obj.<name>") in every language;
//   4. every model's .glb exists and follows the rules for parts (one mesh with one material, screws, closed proxies).
//
//   node tests/unscrew.mjs
import { readFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const GAME = join(dirname(fileURLToPath(import.meta.url)), "..", "games", "unscrew");
// The models as they stand. Appending to REAL_MODELS needs no change here; reordering it would reshuffle every level.
const FIXED = [
  "owl", "house", "corvette", "carrier", "room", "arcade", "shuttle", "harbourcrane", "mill", "watertower", "castle",
  "steamtrain", "cottage", "villa", "fireengine", "canalhouse", "camper", "kitchen", "windturbine", "pagoda", "cake",
  "robotdog", "robot", "giraffe", "burger", "rover", "lighthouse", "turtle", "airport", "pitstop", "funfair", "station", "livingroom",
];

let failures = 0;
const fail = (m) => { failures++; console.log(`✗ ${m}`); };

// 1. script order
const html = await readFile(join(GAME, "index.html"), "utf8");
const scripts = [...html.matchAll(/<script src="([^"]+)"/g)].map((m) => m[1]);
const at = (s) => scripts.indexOf(s);
const three = scripts.findIndex((s) => s.endsWith("three.min.js"));
const loader = scripts.findIndex((s) => s.endsWith("GLTFLoader.js"));
if (!(three >= 0 && three < loader && loader < at("kit.js") && at("kit.js") < at("real/real.js") && at("real/real.js") < at("game.js")))
  fail("index.html must load three.min.js, GLTFLoader.js, then kit.js, real/real.js and game.js");

// 2. append-only
const realSrc = await readFile(join(GAME, "real", "real.js"), "utf8");
const reals = [...realSrc.matchAll(/\{name:'(\w+)',cat:'(\w+)',file:'([^']+)'/g)].map(([, name, cat, file]) => ({ name, cat, file }));
if (FIXED.some((n, i) => reals[i]?.name !== n)) fail(`REAL_MODELS must start with ${FIXED.join(", ")}: add new models at the end, never reorder`);
for (const { name } of reals) if (reals.filter((r) => r.name === name).length > 1) fail(`"${name}" is in REAL_MODELS more than once`);

// 3. translations
const langs = {};
vm.runInNewContext(await readFile(join(GAME, "strings.js"), "utf8"), { I18n: { add: (o) => Object.assign(langs, o), apply() {} } });
for (const [lang, t] of Object.entries(langs)) for (const { name } of reals) if (!t[`obj.${name}`]) fail(`strings.js (${lang}) has no "obj.${name}"`);

// 4. the files
let realParts = 0;
for (const { name, file } of reals) {
  let buf;
  try { buf = await readFile(join(GAME, file)); } catch { fail(`real/real.js lists ${file} for "${name}", but there is no such file`); continue; }
  // A .glb: a 12-byte header, then a JSON chunk that describes the scene
  if (buf.readUInt32LE(0) !== 0x46546c67) { fail(`${file} isn't a binary glTF (.glb)`); continue; }
  const gl = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString("utf8"));
  const node = (i) => gl.nodes[i], label = (n) => n.name || "(unnamed)";
  for (const i of gl.scenes[gl.scene || 0].nodes) {
    const n = node(i), kids = (n.children || []).map(node), x = n.extras || {};
    realParts++;
    if (n.mesh === undefined) { fail(`${file}: top-level object "${label(n)}" isn't a mesh, so it can't be a part`); continue; }
    if (gl.meshes[n.mesh].primitives.length !== 1) fail(`${file}: part "${label(n)}" has ${gl.meshes[n.mesh].primitives.length} materials; a part has one (make the rest child objects)`);
    const screws = kids.filter((k) => /^screw/i.test(k.name || ""));
    if (!x.static && !screws.length) fail(`${file}: part "${label(n)}" has no screw empties, so it would never be in a level`);
    if (x.static && screws.length) fail(`${file}: static part "${label(n)}" has screw empties; static parts never get screws`);
    for (const k of screws) if (k.mesh !== undefined) fail(`${file}: "${label(k)}" on "${label(n)}" is a mesh; screws are empties`);
    // the shape screws and rays see: the "_proxy" child, else the part itself. It must be closed: every edge shared
    // by an even number of triangles (glTF splits vertices along seams, so corners are matched by position)
    const proxy = kids.find((k) => /_proxy$/.test(k.name || ""));
    if (proxy && proxy.mesh === undefined) { fail(`${file}: "${label(proxy)}" isn't a mesh`); continue; }
    const shape = proxy || n, p = gl.meshes[shape.mesh].primitives[0], bin = 20 + buf.readUInt32LE(12) + 8;
    const view = (a) => bin + (gl.bufferViews[a.bufferView].byteOffset || 0) + (a.byteOffset || 0);
    const acc = gl.accessors[p.indices], off = view(acc), pos = gl.accessors[p.attributes.POSITION], poff = view(pos);
    const read = acc.componentType === 5125 ? (j) => buf.readUInt32LE(off + 4 * j) : (j) => buf.readUInt16LE(off + 2 * j);
    const key = (j) => [0, 1, 2].map((c) => buf.readFloatLE(poff + 12 * j + 4 * c).toFixed(4)).join(",");
    const edges = new Map();
    for (let t = 0; t < acc.count; t += 3) for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) {
      const ka = key(read(t + a)), kb = key(read(t + b));
      if (ka !== kb) { const e = ka < kb ? ka + "|" + kb : kb + "|" + ka; edges.set(e, (edges.get(e) || 0) + 1); }
    }
    const open = [...edges.values()].filter((c) => c % 2).length;
    if (open) fail(`${file}: the collision shape of "${label(n)}" ${proxy ? `("${label(proxy)}") ` : ""}isn't closed (${open} open edges), so screws can't tell inside from outside`);
  }
}

console.log(failures ? `\n${failures} problem(s) in Unscrew's models.` : `✓ Unscrew: ${reals.length} models with ${realParts} parts, wired up and named in ${Object.keys(langs).join(" and ")}`);
process.exit(failures ? 1 : 0);
