// Lie Low: the app shell. The town you tap, the panel with what you can do, the officers' turn acted out, the
// result, watching the game back, the lobby, sound and saving. The rules live in src/core.js, the officers'
// heads in src/hunters.js; src/render.js draws.
//
// Saves under "lie-low.v2" in localStorage: the game in progress, the last one (to watch back), the daily, how
// often you got away per level, and the switches. A game is saved as its seed and moves.
import { CONFIG as C, LEVELS } from "./src/config.js";
import { Game } from "./src/core.js";
import { homes } from "./src/hunters.js";
import { hash32 } from "./src/rng.js";
import { Renderer } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "lie-low.v2";
function loadSave() {
  const fresh = { sound: true, haptics: true, level: "easy", run: null, last: null, tips: 0, stats: {}, daily: { date: "", won: false, run: null } };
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
let game = null, sel = -1, way = "walk", eyes = false, raf = 0;
let anim = null;               // the move being acted out: { rec, t0, steps, at, heard }
let tape = null;               // watching back: { n, t0, on }
let belief = null, left = 0;   // what the officers think now, and how many streets can still be your hideout
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const secs = () => performance.now() / 1000;
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const nameOf = (i) => game.map.streets[i].name;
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

// ---- Starting, keeping, ending --------------------------------------------------------------------------------
function begin(g, k) {
  sound.unlock();
  game = g; kind = k; sel = -1; way = "walk"; eyes = false; anim = null; tape = null;
  R.setMap(g.map);
  keep(); learn();
  setState("play");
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
  const been = [f.job, ...game.history.filter((r) => r.night === rec.night && r.turn < rec.turn).map((r) => r.to)];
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
    home: game.home, asks: asks.filter((q) => q.yes || q.t === undefined || q.t >= rec.turn - 2), alarm, sel: -1,
    trail: go < 1 ? trail(been) : trail([...been, rec.to]), you: R.along(track, ease(go)),
    officers: rec.men.length ? rec.men.map((o, i) => ({ p: R.along(o.path.length > 1 ? o.path.map((c) => R.corner(c)) : [R.corner(o.path[0]), R.corner(o.path[0])], ease(walk ? part(walk) : 1)), busy: i === busy })) : rec.before.map((c) => ({ p: R.corner(c) })),
    jobs: [],
  };
}
/** The line you left through the streets of tonight. */
function trail(streets) {
  const recs = game.history.filter((r) => r.night === (tape ? game.history[tape.n].night : anim ? anim.rec.night : game.night));
  return streets.length < 2 ? [] : streets.slice(1).flatMap((s, i) => { const pts = R.track(recs[i].kind, streets[i], s); return i ? pts.slice(1) : pts; });
}

function act(a) {
  if (state !== "play" || anim || !game.act(a)) return false;
  sound.unlock(); haptic(10); keep();
  sel = -1; way = "walk";
  if (a.do === "hide" || a.do === "job") { sound.play(a.do === "job" ? "job" : "home"); learn(); refresh(); return true; }
  sound.play(a.do);
  const rec = game.history[game.history.length - 1], st = steps(rec);
  anim = { rec, st, t0: secs(), len: calm ? 0.05 : lengthOf(st), heard: 0 };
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
/** How many officers can walk to this street and still have time to do something there. */
const near = (s) => (game.turn + 1 > C.head ? game.officers.filter((o) => game.map.to[o][s] < C.busy).length : 0);

/** What the officers did after your last move. */
function news() {
  const g = game, r = g.history[g.history.length - 1];
  if (!g.turn) return _t("tip.1");
  if (save.tips < 3 && g.night === 1 && g.turn < 3) return _t("tip." + (g.turn + 1));
  const asks = r.men.flatMap((m) => m.asks), yes = asks.filter((q) => q.yes), raid = r.men.filter((m) => m.arrest !== null), out = [];
  if (raid.length) out.push(`<span class="good">${_t("n.fail", { street: nameOf(raid[0].arrest) })}</span>`);
  if (yes.length) out.push(`<span class="bad">${yes.length === 1 ? _t("n.trace", { street: nameOf(yes[0].s) }) : _t("n.traces", { n: yes.length, street: yes.map((q) => nameOf(q.s)).join(", ") })}</span>`);
  else if (!raid.length) out.push(_t("n.none", { n: asks.length }));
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
    if (sel < 0) { const any = goButton({ label: _t("hide.any"), id: "any" }); any.onclick = () => { sel = Math.floor(Math.random() * g.map.streets.length); refresh(); }; last.append(any); }
    else last.append(goButton({ label: _t("hide.go", { street: nameOf(sel) }), a: { do: "hide", s: sel } }));
  } else if (g.status === "job") {
    const ok = sel >= 0 && g.can({ do: "job", s: sel });
    kids.push(el("p", "where", _t("job.title")), el("p", "news", g.night > 1 ? `<span class="good">${_t("job.home")}</span> ${_t("job.homes", { n: left })}` : _t("job.text")));
    last.append(sel < 0 ? goButton({ label: _t("job.text").split(".")[0], off: true }) : goButton({ label: _t("job.go", { street: nameOf(sel) }), say: ok ? _t("toHome", { n: g.map.steps[sel][g.home] }) : _t("job.close"), off: !ok, a: { do: "job", s: sel } }));
    if (g.night > 1) last.append(eyeButton());
  } else {
    if (g.turn >= 3) save.tips = 3;
    const can = { walk: g.options("walk"), cab: g.options("cab"), yard: g.options("yard") };
    const ways = el("div", "ways");
    for (const k of ["walk", "cab", "yard"]) {
      const b = el("button", "way", _t("do." + k) + (k === "walk" ? "" : ` <small>${_t("times", { n: k === "cab" ? g.cabs : g.yards })}</small>`));
      b.type = "button"; b.dataset.way = k; b.disabled = !can[k].length; b.setAttribute("aria-pressed", way === k);
      b.onclick = () => { way = k; if (!can[k].includes(sel)) sel = -1; sound.play("tap"); refresh(); };
      ways.append(b);
    }
    kids.push(el("p", "news", way === "walk" ? (can.walk.length ? news() : `<span class="bad">${_t("say.shut")}</span>`) : _t("say." + way)), ways);
    const n = sel < 0 ? 0 : near(sel);
    last.append(sel < 0 ? goButton({ label: _t("go.none"), off: true })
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
  E.classList.toggle("low", C.moves - turn < 4);
}
$("cv").addEventListener("pointerup", (e) => {
  sound.unlock();
  if (state !== "play") return;
  if (anim) { hear(anim, Infinity); settle(); return; } // seen it: on with the game
  const g = game, among = g.status === "run" ? g.options(way) : g.status === "job" ? g.map.nights[g.night - 1] : [];
  const i = R.hit(e.clientX, e.clientY, among);
  if (i < 0 || (among.length && !among.includes(i))) { sel = -1; refresh(); return; }
  // A second tap on the same street goes there.
  if (i === sel && g.status === "run") { act({ do: way, s: i }); return; }
  sel = i;
  sound.play("tap");
  refresh();
});

// ---- Watching it back ----------------------------------------------------------------------------------------------
const PLAY = GameNav.icon("play"), PAUSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M8.5 5.5v13M15.5 5.5v13"/></svg>';
function watch() {
  if (!game.history.length) return;
  tape = { on: true };
  toTape(0);
  $("panel").replaceChildren();
  setState("replay");
  refresh();
}
function toTape(n) { const r = game.history[n]; Object.assign(tape, { n, t0: secs(), st: steps(r), belief: game.beliefAt(r.night, r.turn) }); tape.len = lengthOf(tape.st); }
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
  const g = game, run = g.status === "run", f = g.now;
  return {
    streets: run ? g.options(way) : [], sel, home: g.home,
    jobs: g.status === "job" ? g.map.nights[g.night - 1].map((s) => ({ s, on: g.can({ do: "job", s }) })) : [],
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
  const time = calm ? 0 : now;
  if (state === "replay") {
    const r = game.history[tape.n], t = tape.on && !calm ? now - tape.t0 : tape.len;
    R.draw({ time, ...sceneAt(r, tape.st, Math.min(t, tape.len)), belief: tape.belief });
    if (tape.on && now - tape.t0 > tape.len + 1.1) {
      if (tape.n < game.history.length - 1) toTape(tape.n + 1); else tape.on = false;
      tapePanel();
    }
    if (tape.on || !calm) kick();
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
  if (now - lastDraw > 0.04) { lastDraw = now; R.draw({ time, ...scene() }); }
  if (state === "play" && !calm) kick();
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
    { icon: "help", label: _t("how"), html: "<ul>" + [1, 2, 3, 4, 5, 6].map((n) => "<li>" + _t("how." + n) + "</li>").join("") + "</ul>" },
    { icon: "view", label: _t("legend"), html: _t("legend.text") },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "menu" || state === "over") { navBar.append(nav.back, nav.menu); if (state === "menu") nav.setBack(); else nav.setBack(toMenu, _t("backToMenu")); }
  else { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(tape ? endTape : toMenu, _t("backToMenu")); }
}
function toMenu() {
  if (anim) { anim = null; if (over(game)) return finish(); }
  tape = null; sel = -1;
  refreshMenu();
  setState("menu");
}

// ---- Start: the menu over a map ---------------------------------------------------------------------------------------
game = new Game(7, "normal");
R.setMap(game.map);
refreshMenu();
setState("menu");

window.LieLow = {
  get state() { return state; }, get game() { return game; }, get busy() { return !!anim; }, get tape() { return tape; }, get save() { return save; }, get left() { return left; },
  startNew, startDaily, act, toMenu, watch,
  /** Page point in the middle of a street, for the tests. */
  point: (i) => { const [x, y] = R.mid(i); return [x + R.left, y + R.top]; },
};
