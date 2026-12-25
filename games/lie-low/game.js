// Lie Low: the app shell. The town you tap and zoom, the panel with what you can do, the officers' turn acted out, the
// result, watching the game back, the lobby, sound and saving. The rules live in src/core.js, the officers'
// heads in src/hunters.js; src/render.js draws.
//
// Saves under "lie-low.v2" in localStorage: the game in progress, the last one (to watch back), the daily, how
// often you got away per level, and the switches. A game is saved as its seed and moves.
import { CONFIG as C, LEVELS } from "./src/config.js";
import { Game } from "./src/core.js";
import { homes, shielded } from "./src/hunters.js";
import { hash32 } from "./src/rng.js";
import { Renderer } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "lie-low.v2";
function loadSave() {
  const fresh = { sound: true, haptics: true, level: "easy", run: null, last: null, tips: 0, zoom: 0, stats: {}, daily: { date: "", won: false, run: null } };
  try {
    localStorage.removeItem("lie-low.v1"); // the first Lie Low, another game (docs/LIE-LOW-MANHUNT.md)
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") for (const k in fresh) if (k in s) fresh[k] = s[k];
  } catch (e) { /* storage blocked or broken: start fresh */ }
  if (!LEVELS.includes(fresh.level)) fresh.level = "easy";
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | play | over | replay
let kind = "free";             // free | daily | last (only to watch back)
let game = null, sel = -1, pair = [], way = "walk", eyes = false, raf = 0;
// pair: the break-ins tapped in the night with two; the second is where you start. way: walk | cab | yard | fake.
let anim = null;               // the move being acted out: { rec, t0, steps, at, heard }
let tape = null;               // watching back: { n, t0, on }
let belief = null, left = 0;   // what the officers think now, and how many spots can still be your hideout
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const secs = () => performance.now() / 1000;
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const nameOf = (i) => game.map.spots[i].name;
const pct = (p) => Math.round(p * 100);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const over = (g) => g.status === "won" || g.status === "lost";

function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu";
  $("result").hidden = s !== "over";
  placeNav(); R.layout(); kick();
}

// ---- The view: near you while you're on the run, the whole town when there's something to choose -------------------
/** Where you are in the town: also while a move is acted out or watched back. */
const youAt = () => (tape ? game.history[tape.n].to : game.status === "run" || over(game) ? game.at : -1);
/** Show what belongs to this moment. save.zoom: how close you like it (0: near you, 1: the whole town). */
function look(now = calm) {
  const at = youAt(), m = game.map;
  if (at < 0 || state === "over") R.go(m.w / 2, m.h / 2, 1, now);
  else R.go(m.spots[at].x, m.spots[at].y, tape ? R.cam.z : save.zoom || R.near, now);
  zoomButton(); kick();
}
function zoomButton() {
  const b = $("zoom"), out = R.zoomed;
  b.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5M7.8 10.5h5.4${out ? "" : "M10.5 7.8v5.4"}"/></svg>`;
  b.setAttribute("aria-label", _t(out ? "zoom.out" : "zoom.in"));
}
$("zoom").onclick = () => {
  const out = R.zoomed, at = youAt(), m = game.map, p = at >= 0 ? m.spots[at] : sel >= 0 ? m.spots[sel] : { x: m.w / 2, y: m.h / 2 };
  sound.play("tap");
  if (out) R.go(m.w / 2, m.h / 2, 1, calm); else R.go(p.x, p.y, R.near, calm);
  if (state === "play" && game.status === "run") { save.zoom = out ? 1 : 0; writeSave(); }
  zoomButton(); kick();
};

// ---- Starting, keeping, ending --------------------------------------------------------------------------------
function begin(g, k) {
  sound.unlock();
  game = g; kind = k; sel = -1; pair = []; way = "walk"; eyes = false; anim = null; tape = null;
  R.setMap(g.map);
  keep(); learn();
  setState("play");
  look(true);
  refresh();
}
function startNew(level = save.level, seed = (Math.random() * 4294967296) >>> 0) { save.level = level; begin(new Game(seed, level), "free"); }
function startDaily(fresh = false) {
  const d = save.daily;
  if (d.date !== today()) save.daily = { date: today(), won: false, run: null };
  begin((!fresh && Game.load(save.daily.run)) || new Game(hash32("lie-low daily", today()), "normal"), "daily");
}
/** Store the game in progress after every move, so closing the page never loses it. */
function keep() {
  if (kind === "last") return;
  const run = game && !over(game) ? game.toJSON() : null;
  if (kind === "daily") save.daily.run = run; else save.run = run;
  writeSave();
}
/** Work out once per move what the officers think; everything on the screen comes from this. */
function learn() { belief = game.belief(); left = homes(game.map, game.facts); }
function finish() {
  keep();
  save.last = game.toJSON();
  if (kind === "daily") save.daily.won = save.daily.won || game.status === "won";
  else { const s = (save.stats[game.level] ??= { played: 0, won: 0 }); s.played++; if (game.status === "won") s.won++; }
  writeSave();
  sound.play(game.status === "won" ? "won" : "lost");
  showResult();
}
function showResult() {
  const end = game.status === "won" ? "won" : game.why, s = game.summary();
  $("resultEyebrow").textContent = kind === "daily" ? _t("daily") : _t("level." + game.level);
  $("resultTitle").textContent = _t("res." + end);
  $("resultText").textContent = _t(`res.${end}Text`, { street: nameOf(game.at), n: game.night });
  $("resultStats").innerHTML = [["nights", `${s.nights} / ${C.nights}`], ["moves", s.moves], ["traces", s.traces], ["fails", s.fails], ["homes", left]].map(([k, v]) => `<dt>${_t("res." + k)}</dt><dd>${v}</dd>`).join("");
  $("resultNew").textContent = kind === "daily" ? _t("again") : _t("newGame");
  setState("over");
  look(true);
}
$("resultWatch").onclick = () => watch();
$("resultNew").onclick = () => (kind === "daily" ? startDaily(true) : startNew(game.level));
$("resultMenu").onclick = () => toMenu();

// ---- A move acted out: you go, the officers walk, and then one after the other they ask or raid ------------------
/** The steps of a move, each { do, at (starts), len }. Playing and watching back both use this. */
function steps(rec) {
  const out = [], add = (what, len, more = {}) => { const p = out[out.length - 1]; out.push({ do: what, at: p ? p.at + p.len : 0, len, ...more }); };
  add("go", rec.kind === "walk" ? 0.45 : 0.65);
  if (rec.men.length) add("walk", rec.men.some((m) => m.path.length > 1) ? 0.6 : 0.1);
  rec.men.forEach((m, i) => {
    for (const q of m.asks) add("ask", q.yes ? 0.55 : 0.28, { man: i, q });
    if (m.arrest !== null) add("raid", 0.8, { man: i, s: m.arrest });
  });
  if (rec.end) add("end", rec.end === "home" ? 0.5 : 0.8);
  return out;
}
const lengthOf = (st) => st[st.length - 1].at + st[st.length - 1].len;
/** The picture `t` seconds into a move. */
function sceneAt(rec, st, t) {
  const f = game.facts[rec.night - 1];
  const been = [game.history.find((r) => r.night === rec.night).from, ...game.history.filter((r) => r.night === rec.night && r.turn < rec.turn).map((r) => r.to)];
  const part = (s) => Math.max(0, Math.min(1, (t - s.at) / s.len)), ease = (e) => e * e * (3 - 2 * e);
  const track = R.track(rec.kind, rec.from, rec.to), go = part(st[0]), walk = st.find((s) => s.do === "walk");
  const asks = f.asks.filter((q) => q.t < rec.turn);
  let busy = -1, alarm = null;
  for (const s of st) {
    if (t < s.at) break;
    if (s.do === "ask") asks.push({ ...s.q, pop: part(s) });
    if (s.do === "raid" && t < s.at + s.len) alarm = { s: s.s, f: (part(s) * 3) % 1 };
    if (s.man !== undefined && t < s.at + s.len) busy = s.man;
  }
  return {
    home: game.home, asks: asks.filter((q) => q.yes || q.t === undefined || q.t >= rec.turn - 2), alarm, sel: -1, fakes: f.fakes.filter((q) => q.t < rec.turn),
    trail: go < 1 ? trail(been) : trail([...been, rec.to]), you: R.along(track, ease(go)),
    officers: rec.men.length ? rec.men.map((o, i) => ({ p: R.along(o.path.length > 1 ? o.path.map((c) => R.corner(c)) : [R.corner(o.path[0]), R.corner(o.path[0])], ease(walk ? part(walk) : 1)), busy: i === busy })) : rec.before.map((c) => ({ p: R.corner(c) })),
    jobs: [],
  };
}
/** The line you left through the town tonight. */
function trail(spots) {
  const recs = game.history.filter((r) => r.night === (tape ? game.history[tape.n].night : anim ? anim.rec.night : game.night));
  return spots.length < 2 ? [] : spots.slice(1).flatMap((s, i) => { const pts = R.track(recs[i].kind, spots[i], s); return i ? pts.slice(1) : pts; });
}

function act(a) {
  if (state !== "play" || anim || !game.act(a)) return false;
  sound.unlock(); haptic(10); keep();
  sel = -1; pair = []; way = "walk";
  if (a.do === "fake") { sound.play("fake"); refresh(); return true; }
  if (a.do === "hide" || a.do === "job") { sound.play(a.do === "job" ? "job" : "home"); learn(); look(); refresh(); return true; }
  sound.play(a.do);
  const rec = game.history[game.history.length - 1], st = steps(rec);
  anim = { rec, st, t0: secs(), len: calm ? 0.05 : lengthOf(st), heard: 0 };
  if (R.zoomed) R.go(game.map.spots[a.s].x, game.map.spots[a.s].y, R.cam.z, calm);
  refresh();
  return true;
}
/** Sounds of the steps that have begun since the last frame. */
function hear(a, t) {
  while (a.heard < a.st.length && a.st[a.heard].at <= t) {
    const s = a.st[a.heard++];
    if (s.do === "ask") { sound.play(s.q.yes ? "trace" : "none"); if (s.q.yes) haptic(25); }
    if (s.do === "raid") { sound.play("arrest"); haptic(60); }
    if (s.do === "end" && a.rec.end === "home") sound.play("home");
  }
}
function settle() {
  anim = null;
  learn();
  if (over(game)) return finish();
  if (game.status === "job") look();
  refresh();
}

// ---- The panel ------------------------------------------------------------------------------------------------------
const EYE = '<svg viewBox="0 0 26 20" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M2 10s4-6.5 11-6.5S24 10 24 10s-4 6.5-11 6.5S2 10 2 10Z"/><circle cx="13" cy="10" r="3" fill="currentColor"/></svg>';
function eyeButton() {
  const b = el("button", "eye", EYE + _t("view"));
  b.type = "button"; b.id = "eye"; b.setAttribute("aria-pressed", eyes);
  b.onclick = () => { eyes = !eyes; sound.play("tap"); refresh(); };
  return b;
}
function goButton({ label, say = "", bad = false, a = null, off = false, id = "go" }) {
  const b = el("button", "go", `<b>${label}</b>${say ? `<small class="${bad ? "bad" : ""}">${say}</small>` : ""}`);
  b.type = "button"; b.id = id; b.disabled = off;
  if (a) b.onclick = () => act(a);
  return b;
}
/** How many officers can walk to this spot and still have time to do something there. */
const near = (s) => (game.turn + 1 > C.head && !shielded(game.now, s) ? game.officers.filter((o) => game.map.to[o][s] < C.busy).length : 0);

/** What the officers did after your last move. */
function news() {
  const g = game, r = g.history[g.history.length - 1];
  if (!g.turn) return _t(g.now.jobs.length > 1 ? "tip.double" : "tip.1");
  if (save.tips < 3 && g.night === 1 && g.turn < 3) return _t("tip." + (g.turn + 1));
  const asks = r.men.flatMap((m) => m.asks), yes = asks.filter((q) => q.yes), raid = r.men.filter((m) => m.arrest !== null), out = [];
  if (raid.length) out.push(`<span class="good">${_t("n.fail", { street: nameOf(raid[0].arrest) })}</span>`);
  if (yes.length) out.push(`<span class="bad">${yes.length === 1 ? _t("n.trace", { street: nameOf(yes[0].s) }) : _t("n.traces", { n: yes.length, street: yes.map((q) => nameOf(q.s)).join(", ") })}</span>`);
  else if (!raid.length) out.push(_t("n.none", { n: asks.length }));
  if (Math.floor(g.traces / C.fake) > Math.floor((g.traces - yes.length) / C.fake)) out.push(`<span class="good">${_t("n.fake")}</span>`);
  return out.join(" ");
}

function refresh() {
  if (!game || state === "menu") return;
  hud();
  const P = $("panel"), g = game;
  if (state === "replay") return tapePanel();
  if (state !== "play") return;
  if (anim) { P.querySelectorAll("button").forEach((b) => (b.disabled = true)); kick(); return; }
  const kids = [], last = el("div", "last");
  if (g.status === "hide") {
    kids.push(el("p", "where", _t("hide.title")), el("p", "news", _t("hide.text")));
    if (sel < 0) { const any = goButton({ label: _t("hide.any"), id: "any" }); any.onclick = () => { sel = Math.floor(Math.random() * g.map.spots.length); refresh(); }; last.append(any); }
    else last.append(goButton({ label: _t("hide.go", { street: nameOf(sel) }), a: { do: "hide", s: sel } }));
  } else if (g.status === "job") {
    const open = g.jobs(), ok = sel >= 0 && open.includes(sel), two = g.double;
    kids.push(el("p", "where", _t(two ? "job.title2" : "job.title")), el("p", "news", (g.night > 1 ? `<span class="good">${_t("job.home")}</span> ${_t("job.homes", { n: left })} ` : "") + (two ? (pair.length < 2 ? _t("job.text2") : "") : g.night > 1 ? "" : _t("job.text"))));
    const say = ok ? _t("toHome", { n: g.map.steps[sel][g.home] }) : _t("job.close", { n: C.minJob });
    last.append(sel < 0 ? goButton({ label: _t(two ? "job.tap2" : "job.tap"), off: true })
      : !ok ? goButton({ label: nameOf(sel), say, off: true })
      : two && pair.length < 2 ? goButton({ label: _t("job.first", { street: nameOf(sel) }), say: _t("job.second"), off: true })
      : two ? goButton({ label: _t("job.go2", { a: nameOf(pair[0]), b: nameOf(sel) }), say: _t("job.start2", { n: g.map.steps[sel][g.home] }), a: { do: "job", s: sel, first: pair[0] } })
      : goButton({ label: _t("job.go", { street: nameOf(sel) }), say, a: { do: "job", s: sel } }));
    if (g.night > 1) last.append(eyeButton());
  } else {
    if (g.turn >= 3) save.tips = 3;
    const can = { walk: g.options("walk"), cab: g.options("cab"), yard: g.options("yard") }, times = { cab: g.cabs, yard: g.yards, fake: g.fakes };
    const ways = el("div", "ways");
    for (const k of ["walk", "cab", "yard", "fake"]) {
      const b = el("button", "way", _t("do." + k) + (k === "walk" ? "" : ` <small>${_t("times", { n: times[k] })}</small>`));
      b.type = "button"; b.dataset.way = k; b.disabled = k === "fake" ? !g.fakes : !can[k].length; b.setAttribute("aria-pressed", way === k);
      b.onclick = () => { way = k; if (k !== "fake" && !can[k].includes(sel)) sel = -1; sound.play("tap"); refresh(); };
      ways.append(b);
    }
    kids.push(el("p", "news", way === "walk" ? (can.walk.length ? news() : `<span class="bad">${_t("say.shut")}</span>`) : _t("say." + way)), ways);
    const n = sel < 0 ? 0 : near(sel);
    last.append(sel < 0 ? goButton({ label: _t(way === "fake" ? "go.nofake" : "go.none"), off: true })
      : way === "fake" ? goButton({ label: _t("go.fake", { street: nameOf(sel) }), off: !g.can({ do: "fake", s: sel }), a: { do: "fake", s: sel } })
      : sel === g.home ? goButton({ label: _t("go.home"), say: nameOf(sel), a: { do: way, s: sel } })
      : goButton({ label: _t("go." + way, { street: nameOf(sel) }), say: _t("go.near", { n }), bad: n > 0, a: { do: way, s: sel } }), eyeButton());
  }
  kids.push(last);
  P.replaceChildren(...kids);
  P.scrollTop = 0;
  kick();
}
function hud() {
  const g = game, r = tape ? g.history[tape.n] : anim ? anim.rec : null;
  const night = r ? r.night : g.night, turn = r ? r.turn : g.turn, run = r || g.status === "run";
  $("hudNight").textContent = _t("night", { n: night });
  $("hudSub").textContent = run ? _t("toHome", { n: g.map.steps[r ? r.to : g.at][g.home] }) : _t(g.status === "hide" ? "sub.hide" : "sub.job");
  $("hudLeft").textContent = run ? _t("left", { n: C.moves - turn }) : "";
  const E = $("hudPips");
  E.innerHTML = run ? Array.from({ length: C.moves }, (_, i) => `<i class="${i < C.moves - turn ? "on" : ""}"></i>`).join("") : "";
  E.classList.toggle("low", C.moves - turn < 5);
}
/** A tap on the map, at a page point. */
function tap(px, py) {
  if (state !== "play") return;
  if (anim) { hear(anim, Infinity); settle(); return; } // seen it: on with the game
  const g = game, among = g.status === "job" ? g.map.nights[g.night - 1] : g.status === "run" && way !== "fake" ? g.options(way) : [];
  const i = R.hit(px, py, among);
  if (i < 0 || (among.length && !among.includes(i))) { sel = -1; pair = []; refresh(); return; }
  // A second tap on the same spot goes there.
  if (i === sel && g.status === "run") { act({ do: way, s: i }); return; }
  if (g.status === "job" && g.double) {
    // The first bag, then the second one; a chosen bag again takes it back.
    if (!g.jobs().includes(i)) pair = [];
    else if (pair.includes(i)) { pair = pair.filter((s) => s !== i); sound.play("tap"); sel = pair.at(-1) ?? -1; refresh(); return; }
    else pair = [...pair.slice(0, 1), i];
  }
  sel = i;
  sound.play("tap");
  refresh();
}
// One finger taps or moves the view, two zoom it; so does a mouse wheel.
const fingers = new Map();
let moved = false;
const middle = () => { const f = [...fingers.values()], n = f.length; return { x: f.reduce((a, p) => a + p.x, 0) / n, y: f.reduce((a, p) => a + p.y, 0) / n, d: n > 1 ? Math.hypot(f[0].x - f[1].x, f[0].y - f[1].y) : 0 }; };
/** The zoom you leave it at is how close the game stays. */
function keepZoom() { zoomButton(); if (state === "play" && game.status === "run") { save.zoom = R.zoomed ? R.cam.z : 1; writeSave(); } }
const cv = $("cv");
cv.addEventListener("pointerdown", (e) => {
  sound.unlock();
  if (e.button > 0) return;
  if (!fingers.size) moved = false; else moved = true;
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY });
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* already gone */ }
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  if (!moved && Math.hypot(e.clientX - f.x0, e.clientY - f.y0) < 10) return;
  const a = middle();
  moved = R.held = true;
  f.x = e.clientX; f.y = e.clientY;
  const b = middle();
  R.drag(a.x, a.y, b.x - a.x, b.y - a.y, a.d > 0 ? b.d / a.d : 1);
  kick();
});
function lift(e) {
  if (!fingers.delete(e.pointerId) || fingers.size) return;
  R.held = false;
  if (moved) { keepZoom(); kick(); } else if (e.type === "pointerup") tap(e.clientX, e.clientY);
}
cv.addEventListener("pointerup", lift);
cv.addEventListener("pointercancel", lift);
cv.addEventListener("wheel", (e) => { e.preventDefault(); R.drag(e.clientX, e.clientY, 0, 0, Math.exp(-e.deltaY * 0.0015)); keepZoom(); kick(); }, { passive: false });

// ---- Watching it back ----------------------------------------------------------------------------------------------
const PLAY = GameNav.icon("play"), PAUSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M8.5 5.5v13M15.5 5.5v13"/></svg>';
function watch() {
  if (!game.history.length) return;
  tape = { on: true };
  toTape(0);
  $("panel").replaceChildren();
  setState("replay");
  zoomButton();
  refresh();
}
function toTape(n) { const r = game.history[n]; Object.assign(tape, { n, t0: secs(), st: steps(r), belief: game.beliefAt(r.night, r.turn) }); tape.len = lengthOf(tape.st); if (R.zoomed) look(); }
function story(r) {
  const out = [r.end === "home" ? _t("r.home") : _t("r." + r.kind, { street: nameOf(r.to) })];
  for (const m of r.men) {
    for (const q of m.asks) if (q.yes) out.push(`<span class="bad">${_t("n.trace", { street: nameOf(q.s) })}</span>`);
    if (m.arrest !== null && m.arrest !== r.to) out.push(`<span class="good">${_t("n.fail", { street: nameOf(m.arrest) })}</span>`);
  }
  if (r.end && r.end !== "home") out.push(`<span class="bad">${_t("r." + r.end)}</span>`);
  return out.join(" ");
}
function tapePanel() {
  const P = $("panel"), H = game.history, r = H[tape.n], b = tape.belief;
  if (!P.querySelector(".tape")) {
    const bar = el("div", "tape"), go = el("button"), range = el("input"), done = el("button", "", _t("r.done"));
    go.type = done.type = "button"; go.id = "tapePlay"; range.id = "tapeAt"; done.id = "tapeDone";
    range.type = "range"; range.min = 0; range.max = H.length - 1; range.step = 1; range.setAttribute("aria-label", _t("r.title"));
    go.onclick = () => { if (!tape.on && tape.n === H.length - 1) toTape(0); else tape.t0 = secs(); tape.on = !tape.on; refresh(); };
    range.oninput = () => { toTape(+range.value); tape.on = false; refresh(); };
    done.onclick = () => endTape();
    bar.append(go, range, done);
    P.replaceChildren(el("p", "think"), el("p", "news"), bar);
  }
  const top = b.at.reduce((x, p, i) => (p > b.at[x] ? i : x), 0), hide = _t("r.hide", { p: pct(b.hide[game.home]) });
  P.querySelector(".think").innerHTML = (r.end === "home" ? "" : _t("r.think", { street: nameOf(top), p: pct(b.at[top]), you: nameOf(r.to), q: pct(b.at[r.to]) }) + " ") + hide;
  P.querySelector(".news").innerHTML = story(r);
  const go = P.querySelector("#tapePlay");
  go.innerHTML = tape.on ? PAUSE : PLAY; go.setAttribute("aria-label", _t(tape.on ? "r.pause" : "r.play"));
  P.querySelector("#tapeAt").value = tape.n;
  hud();
  kick();
}
function endTape() { tape = null; showResult(); hud(); }

// ---- Drawing ----------------------------------------------------------------------------------------------------------
function kick() { if (!raf) raf = requestAnimationFrame(frame); }
let lastDraw = 0;
/** The town while you think. */
function scene() {
  const g = game, run = g.status === "run", f = g.now, lit = run && way !== "fake" ? g.options(way) : [];
  return {
    spots: lit, ways: way === "walk" ? lit.map((s) => R.track("walk", g.at, s)) : [], sel: g.status === "job" && g.double && pair.length ? -1 : sel, home: g.home,
    jobs: g.status === "job" ? g.map.nights[g.night - 1].map((s) => ({ s, on: g.jobs().includes(s), nr: pair.indexOf(s) + 1 })) : [], fakes: run ? f.fakes : [],
    trail: run ? trail(g.path) : [], you: run ? R.mid(g.at) : null,
    officers: g.status === "hide" ? [] : g.officers.map((c) => ({ p: R.corner(c) })),
    // Every trace of tonight stays; a "nobody saw him" only for two turns, it's old news after that.
    asks: run ? f.asks.filter((q) => q.yes || q.t >= g.turn - 1) : [], belief: eyes ? belief : null,
  };
}
function frame() {
  raf = 0;
  const now = secs();
  if (!game || document.hidden) return;
  const time = calm ? 0 : now, moving = R.glide(now) || R.held;
  if (state === "replay") {
    const r = game.history[tape.n], t = tape.on && !calm ? now - tape.t0 : tape.len;
    R.draw({ time, ...sceneAt(r, tape.st, Math.min(t, tape.len)), belief: tape.belief });
    if (tape.on && now - tape.t0 > tape.len + 1.1) {
      if (tape.n < game.history.length - 1) toTape(tape.n + 1); else tape.on = false;
      tapePanel();
    }
    if (tape.on || moving || !calm) kick();
    return;
  }
  if (anim) {
    const t = calm ? Infinity : now - anim.t0;
    hear(anim, t);
    R.draw({ time, ...sceneAt(anim.rec, anim.st, t), belief: null });
    if (t >= anim.len) settle();
    kick();
    return;
  }
  // About 24 frames a second is enough while you think.
  if (moving || now - lastDraw > 0.04) { lastDraw = now; R.draw({ time, ...scene() }); }
  if (moving || (state === "play" && !calm)) kick();
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) { if (tape) tape.t0 = secs(); if (anim) { anim.t0 = secs(); anim.heard = 0; } kick(); } });
addEventListener("resize", () => { R.layout(); lastDraw = 0; kick(); });

// ---- The lobby ----------------------------------------------------------------------------------------------------------
const CAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>';
function refreshMenu() {
  const d = save.daily.date === today() ? save.daily : { won: false, run: null, date: "" }, run = Game.load(save.run), st = save.stats[save.level] || { played: 0, won: 0 };
  const last = save.last && save.last.v === C.version;
  $("lobby").replaceChildren(
    GameLobby.daily({ eyebrow: _t("daily"), title: _t("daily.title"), icon: CAL, done: d.won, meta: d.won ? _t("daily.won") : d.run ? _t("daily.going") : d.date ? _t("daily.lost") : _t("daily.note"), label: d.run ? _t("resume") : d.date ? _t("again") : _t("play"), onClick: () => startDaily() }),
    GameLobby.tabs({ label: _t("lobby.levels.label"), value: save.level, options: LEVELS.map((v) => ({ value: v, label: _t("level." + v), note: _t("note." + v) })), onChoose: (v) => { save.level = v; writeSave(); refreshMenu(); } }),
    GameLobby.play({
      eyebrow: _t("level." + (run ? run.level : save.level)), title: _t("lobby.title"), text: run ? _t("lobby.going", { n: run.night }) : _t("lobby.text"),
      action: { label: run ? _t("resume") : _t("play"), onClick: () => (run ? begin(run, "free") : startNew()) },
      more: [run && { label: _t("newGame"), onClick: () => startNew() }, !run && last && { label: _t("lobby.last"), onClick: () => { const g = Game.load(save.last); if (g) { begin(g, "last"); watch(); } } }],
      stats: [[st.won, _t("lobby.won")], [st.played, _t("lobby.played")]],
    }),
  );
}
const nav = GameNav.create({
  title: "Lie Low",
  onOpen: () => { if (tape) tape.on = false; },
  onClose: () => { if (tape) refresh(); },
  items: () => [
    state === "play" && { icon: "play", label: _t("resume"), onSelect() {} },
    state === "play" && { icon: "restart", label: _t("restart"), onSelect() { begin(new Game(game.seed, game.level), kind); } },
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "help", label: _t("how"), html: "<ul>" + [1, 2, 3, 4, 5, 6, 7].map((n) => "<li>" + _t("how." + n, { moves: C.moves, cabs: C.cabs, fake: C.fake }) + "</li>").join("") + "</ul>" },
    { icon: "view", label: _t("legend"), html: _t("legend.text") },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu" || state === "over") { navBar.append(nav.back, nav.menu); if (state === "menu") nav.setBack(); else nav.setBack(toMenu, _t("backToMenu")); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(state === "replay" ? endTape : toMenu, _t("backToMenu")); }
}
function toMenu() {
  if (anim) { anim = null; if (over(game)) return finish(); }
  tape = null; sel = -1;
  refreshMenu();
  setState("menu");
}

// The street names are part of a picture that's kept: draw it again once their letters are here.
document.fonts?.load('600 12px "Barlow Semi Condensed"').then(() => { R.whole = R.sharp = null; lastDraw = 0; kick(); });

// ---- Start: the menu over a map ---------------------------------------------------------------------------------------
game = new Game(7, "normal");
R.setMap(game.map);
refreshMenu();
setState("menu");

window.LieLow = {
  get state() { return state; }, get game() { return game; }, get busy() { return !!anim; }, get tape() { return tape; }, get save() { return save; }, get left() { return left; },
  startNew, startDaily, act, toMenu, watch,
  /** Go on with a game, or with a saved one, for the tests. */
  show: (g) => begin(g instanceof Game ? g : Game.load(g), "free"),
  /** The view: how far it's zoomed in, and whether it's still moving. */
  get zoom() { return R.cam.z; }, get gliding() { return !!R.goal; },
  /** Page point of a spot, for the tests. */
  point: (i) => { const [x, y] = R.mid(i); return [x + R.left, y + R.top]; },
};
