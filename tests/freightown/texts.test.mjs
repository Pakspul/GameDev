// Freightown's texts: English and Dutch have the same ones, and every text the code asks for is there, also those whose name
// is put together (t.street, goal.road.how, …).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import { CONFIG as C, GOODS } from "../../games/freightown/src/config.js";
import { LOTS, RECIPES } from "../../games/freightown/src/town.js";
import { MONEY, GROWS, DIGS } from "../../games/freightown/src/city.js";

const G = new URL("../../games/freightown/", import.meta.url), read = (f) => readFileSync(new URL(f, G), "utf8"), T = {}; vm.runInNewContext(read("strings.js"), { I18n: { add(o) { for (const l in o) Object.assign(T[l] ||= {}, o[l]); }, apply() {} } });
const code = read("game.js") + read("src/perf.js"), tools = [...code.match(/const ALL = \{(.*?)\};/s)[1].matchAll(/"(\w+)"/g)].map((m) => m[1]);

test("English and Dutch have the same texts, none empty", () => { assert.deepEqual(Object.keys(T.en).filter((k) => !(k in T.nl)).concat(Object.keys(T.nl).filter((k) => !(k in T.en))), []); for (const l of ["en", "nl"]) for (const k in T[l]) assert.ok(typeof T[l][k] === "function" || T[l][k].length, `${l} ${k}`); });

test("every text the code asks for is there", () => {
  const want = new Set(); for (const m of read("index.html").matchAll(/data-i18n(?:-attr)?="(?:[\w-]+:)?([\w.]+)"/g)) want.add(m[1]);
  // What stands in _t(…): its first argument, with all the texts it chooses between.
  for (let i = code.indexOf("_t("); i >= 0; i = code.indexOf("_t(", i + 3)) { let d = 0, j = i + 2, q = null; for (; j < code.length; j++) { const c = code[j]; if (q) { if (c === q) q = null; continue; } if (c === '"' || c === "`") q = c; else if ("([{".includes(c)) d++; else if (")]}".includes(c)) { if (--d === 0) break; } else if (c === "," && d === 1) break; } const arg = code.slice(i + 3, j); if (/\+\s*[\w("[]|["\w)\]]\s*\+/.test(arg)) continue; for (const m of arg.replace(/(===|!==)\s*"[^"]*"/g, "").matchAll(/"([\w.]+)"/g)) want.add(m[1]); }
  for (const t of tools) want.add("t." + t); for (const g of ["road", "zone", "land", "rail", "civic", "clear", "cargo"]) want.add("g." + g); for (const g of GOODS) want.add("good." + g); for (const k of [...Object.keys(LOTS), ...Object.values(RECIPES).map((r) => r.kind)]) want.add("kind." + k); for (const g of C.goals) { want.add("goal." + g.id); want.add(`goal.${g.id}.how`); } for (const m of MONEY) want.add("money." + m); C.titles.forEach((_, k) => want.add("title." + k));
  for (const s of Object.keys(C.ground)) { want.add("soil." + s); want.add("ground." + s); } for (const a of Object.keys(GROWS)) want.add("noLand." + a); assert.ok(Object.keys(DIGS).length === 4); for (const f of Object.keys(C.family)) want.add("st.wait." + f); for (const m of code.match(/const OPENS = \{(.*?)\};/s)[1].matchAll(/(\w+):/g)) want.add("unlock." + m[1]); for (let k = 1; k <= 13; k++) want.add("how." + k); for (const m of code.matchAll(/\["(\w+)", (?:C\.happy|l\.why|T)\./g)) want.add("why." + m[1]);
  for (const m of (read("src/net.js") + read("src/town.js") + read("src/city.js")).matchAll(/why[:=]\s*(?:[^,;}]*?\?\s*)?"(\w+)"/g)) want.add("no." + m[1]);
  assert.deepEqual([...want].filter((k) => !(k in T.en)), []);
});
