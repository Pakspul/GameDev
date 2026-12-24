// Lie Low: the app shell. The map you tap, the panel with what you can do, being cornered, the result,
// watching the hunt back, the lobby, sound and saving. The rules live in src/core.js, the hunters' heads
// in src/hunters.js; src/render.js draws.
//
// Saves under "lie-low.v1" in localStorage: the escape in progress, the last one (to watch back), the
// daily, how often you got away per level, and the switches. An escape is saved as its seed and moves.
//
// ?dev after index.html shows what the hunters believe, and every car, while you play (docs/LIE-LOW.md).
import { CONFIG as C, LEVELS, dayOf, partOf, ANNOUNCE } from "./src/config.js";
import { Game } from "./src/core.js";
import { railPath } from "./src/map.js";
import { believe } from "./src/hunters.js";
import { hash32 } from "./src/rng.js";
import { Renderer } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);
const DEV = new URLSearchParams(location.search).has("dev");

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "lie-low.v1";
function loadSave() {
  const fresh = { sound: true, haptics: true, level: "normal", run: null, last: null, tips: 0, stats: {}, daily: { date: "", won: false, run: null } };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") for (const k in fresh) if (k in s) fresh[k] = s[k];
  } catch (e) { /* storage blocked or broken: start fresh */ }
  if (!LEVELS.includes(fresh.level)) fresh.level = "normal";
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

// ---- State --------------------------------------------------------------------------------------------------
let state = "menu";            // menu | play | over | replay
let kind = "free";             // free | daily
let game = null, sel = -1, ticket = false, anim = null, raf = 0, belief = null;
let tape = null;               // watching back: { n, f, on }
const sound = new Sound();
sound.on = save.sound;
const R = new Renderer($("cv"));
const secs = () => performance.now() / 1000;
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
function haptic(ms) { if (save.haptics) Platform.haptic(ms); }
const nameOf = (i) => game.map.towns[i].name;
const pct = (p) => Math.round(p * 100);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu";
  $("result").hidden = s !== "over";
  placeNav(); layout(); kick();
}
function layout() { R.layout(); }

// ---- Starting, keeping, ending --------------------------------------------------------------------------------
function begin(g, k) {
  sound.unlock();
  game = g; kind = k; sel = -1; ticket = false; anim = null; tape = null;
  R.setMap(g.map);
  keep();
  setState("play");
  refresh();
}
function startNew(level = save.level, seed = (Math.random() * 4294967296) >>> 0) { save.level = level; begin(new Game(seed, level), "free"); }
function startDaily(fresh = false) {
  const d = save.daily;
  if (d.date !== today()) save.daily = { date: today(), won: false, run: null };
  begin((!fresh && Game.load(save.daily.run)) || new Game(hash32("lie-low daily", today()), "normal"), "daily");
}
/** Store the escape in progress after every move, so closing the page never loses it. */
function keep() {
  const run = game && (game.status === "play" || game.status === "cornered") ? game.toJSON() : null;
  if (kind === "daily") save.daily.run = run; else save.run = run;
  writeSave();
}
function finish() {
  keep();
  save.last = game.toJSON();
  if (kind === "daily") save.daily.won = save.daily.won || game.status === "escaped";
  else { const s = (save.stats[game.level] ??= { played: 0, away: 0 }); s.played++; if (game.status === "escaped") s.away++; }
  writeSave();
  sound.play(game.status === "escaped" ? "escaped" : "lost");
  showResult();
}
function showResult() {
  const st = game.status, s = game.summary(), town = nameOf(st === "caught" ? game.town : game.boat);
  $("resultEyebrow").textContent = kind === "daily" ? _t("daily") : _t("level." + game.level);
  $("resultTitle").textContent = _t("res." + st);
  $("resultText").textContent = _t(`res.${st}Text`, { town, d: dayOf(game.slot) });
  $("resultStats").innerHTML = [["cornered", s.cornered], ["close", s.missed], ["tricks", s.tricks ? `${s.worked} / ${s.tricks}` : "0"], ["towns", s.towns]].map(([k, v]) => `<dt>${_t("res." + k)}</dt><dd>${v}</dd>`).join("");
  $("resultNew").textContent = kind === "daily" ? _t("again") : _t("newEscape");
  setState("over");
}
$("resultWatch").onclick = () => watch();
$("resultNew").onclick = () => (kind === "daily" ? startDaily(true) : startNew(game.level));
$("resultMenu").onclick = () => toMenu();

// ---- Playing ----------------------------------------------------------------------------------------------------
function act(a) {
  if (state !== "play" || anim || !game.act(a)) return false;
  sound.unlock(); sound.play(a.do); haptic(10);
  if (a.do === "cash" || a.do === "fake") { sel = -1; ticket = false; keep(); refresh(); return true; }
  sel = -1; ticket = false;
  const rec = game.history[game.history.length - 1];
  anim = { rec, f: 0, cars: game.teams.map((_, i) => i).filter((i) => game.map.steps[game.town][rec.teams[i].path[rec.teams[i].path.length - 1]] <= C.sight || DEV), t0: secs(), dur: calm ? 0.05 : a.do === "lie" || a.do === "friend" ? 0.8 : 1.1 };
  keep(); refresh();
  return true;
}
function settle() { // the move has been drawn
  anim = null;
  if (game.status === "cornered") { sound.play("cornered"); haptic(120); }
  else if (game.status !== "play") return finish();
  else if (game.sees().length) sound.play("van");
  refresh();
}
function getOut(how) {
  if (!game.escape(how)) return;
  keep();
  if (game.status === "play") { sound.play("phew"); haptic(20); refresh(); } else finish();
}

const next = () => _t("in." + ((partOf(game.slot) + 1) % 4));
/** The latest news, most important first; and what you see around you. */
function newsHtml() {
  const g = game, out = [];
  for (const n of g.notes) {
    const v = { town: n.town !== undefined ? nameOf(n.town) : "", to: n.to !== undefined ? nameOf(n.to) : "", n: n.n };
    if (n.k === "known") {
      const what = n.fake ? "fake" : n.kind, tr = g.traces.some((t) => t.bluff && t.town === n.town && t.known === g.slot) ? "bluff" : what;
      out.push(`<span class="${n.fake || tr === "bluff" ? "good" : "bad"}">${_t("n.known." + tr, v)}</span>`);
    } else if (["tipped", "friendWatched", "hungry", "newTeam"].includes(n.k)) out.push(`<span class="bad">${_t("n." + n.k, v)}</span>`);
    else if (["friendFine", "boat", "out.hide", "out.bluff", "out.back"].includes(n.k)) out.push(`<span class="good">${_t("n." + n.k, v)}</span>`);
  }
  if (g.friendIntel) out.push(_t("n.friendIntel"));
  else { const d = Math.min(9, ...g.sees().map((t) => g.map.steps[g.town][t.at])); if (d <= C.sight) out.push(`<span class="bad">${_t("n.van", { n: d })}</span>`); }
  if (save.tips < 3 && g.slot < 3) out.push(_t("n.tip" + (g.slot + 1)));
  else if (!out.length) out.push(g.slot > ANNOUNCE ? _t("n.boatSoon", { town: nameOf(g.boat) }) : _t("n.quiet"));
  return out.join(" ");
}
/** A button for a move: what it does, what it costs, and what it gives away. */
function button({ a, label, cost = "", say, quick = false, wide = false, danger = false, why, onClick }) {
  const no = why !== undefined ? why : game.why(a);
  const b = el("button", "act" + (quick ? " quick" : "") + (wide ? " wide" : "") + (danger ? " danger" : ""), `<b><span>${label}</span><span>${cost}</span></b><small>${no ? _t("why." + no) : say}</small>`);
  b.type = "button"; b.disabled = !!no;
  if (a) b.dataset.do = a.do;
  b.onclick = onClick || (() => act(a));
  return b;
}
const poster = (town) => { const p = game.posterRisk(town); return p ? _t("say.poster", { n: pct(p) }) : ""; };

function refresh() {
  if (!game || state === "menu") return;
  hud();
  if (DEV && state === "play") belief = believe(game.map, game.clues(), game.slot).b;
  const P = $("panel");
  if (state === "replay") return tapePanel();
  if (state !== "play") return;
  if (anim) { P.querySelectorAll("button").forEach((b) => (b.disabled = true)); kick(); return; }
  if (game.status === "cornered") return cornerPanel(P);
  if (game.slot >= 3) save.tips = 3;
  const g = game, m = g.map, box = el("div", "acts"), kids = [];
  if (sel < 0) {
    const me = m.towns[g.town];
    kids.push(el("p", "news", newsHtml()), el("p", "where", `${me.name} <small>${_t("here")}</small>`));
    box.append(button({ a: { do: "lie" }, label: _t("do.lie"), cost: g.energy < C.energy.max ? _t("get.energy", { n: Math.min(g.lieGain(), C.energy.max - g.energy) }) : "", say: g.lieRisk() || g.posterRisk(g.town) ? _t("say.lieRisk", { n: pct(1 - (1 - g.lieRisk()) * (1 - g.posterRisk(g.town))) }) : _t("say.lie") }));
    box.append(button({ a: { do: "cash" }, quick: true, label: _t("do.cash"), cost: me.machine ? _t("get.cash", { n: C.cash.machine }) : "", say: _t("say.cash", { t: next() }) }));
    if (me.friend) box.append(button({ a: { do: "friend" }, wide: true, label: _t("do.friend"), cost: "", say: _t("say.friend", { c: C.cash.friend, n: pct(g.friendRisk()) }) }));
    kids.push(box, el("p", "hint", _t("tapTown")));
  } else if (ticket) {
    const p = railPath(m, g.town, sel);
    kids.push(el("p", "where", _t("ticket", { town: nameOf(sel) })));
    for (const off of p.slice(1).reverse()) box.append(button({ a: { do: "train", to: sel, off }, wide: p.length < 4, label: nameOf(off), say: [off === sel ? _t("ticket.end") : _t("ticket.early"), poster(off)].filter(Boolean).join(". ") }));
    const back = el("button", "plain", _t("do.back")); back.type = "button"; back.onclick = () => { ticket = false; refresh(); };
    kids.push(box, back);
  } else {
    const d = m.steps[g.town][sel], p = railPath(m, g.town, sel);
    kids.push(el("p", "where", `${nameOf(sel)} <small>${_t("roads", { n: d })}</small>`));
    box.append(button({ a: { do: "bike", to: sel }, label: _t("do.bike"), cost: d === 1 ? _t("use.energy", { n: g.bikeCost() }) : "", say: poster(sel) || _t("say.bike") }));
    const a = { do: "train", to: sel };
    box.append(button({ a, label: _t("do.train"), cost: p && !["noTrain"].includes(g.why(a)) ? _t("use.cash", { n: (p.length - 1) * C.cash.hop }) : "", say: _t("say.train", { t: next() }), onClick: () => { if (p.length > 2) { ticket = true; sound.play("tap"); refresh(); } else act({ ...a, off: sel }); } }));
    box.append(button({ a: { do: "fake", to: sel }, quick: true, wide: true, label: _t("do.fake"), cost: _t("use.cash", { n: C.cash.fake }), say: _t("say.fake", { t: next() }) }));
    kids.push(box);
  }
  P.replaceChildren(...kids);
  P.scrollTop = 0;
  kick();
}
function cornerPanel(P) {
  const x = game.exits(), s = game.cornered.sure, box = el("div", "acts");
  box.append(
    button({ a: { do: "hide" }, wide: true, danger: true, label: _t("c.hide"), say: _t("c.hideSay", { n: pct(x.hide.chance) }), why: null, onClick: () => getOut("hide") }),
    button({ a: { do: "back" }, danger: true, label: _t("c.back"), cost: "", say: x.back.ok ? `${_t("c.backSay", { town: nameOf(x.back.to) })} (${_t("use.energy", { n: C.energy.backdoor })})` : "", why: x.back.ok ? null : x.back.why, onClick: () => getOut("back") }),
    button({ a: { do: "bluff" }, danger: true, label: _t("c.bluff"), cost: _t("use.cash", { n: C.cash.bluff }), say: _t("c.bluffSay"), why: x.bluff.ok ? null : x.bluff.why, onClick: () => getOut("bluff") }),
  );
  P.replaceChildren(el("p", "where", _t("c.title", { town: nameOf(game.town) })), el("p", "news", _t(s < 0.2 ? "c.low" : s < 0.5 ? "c.mid" : "c.high")), box);
  kick();
}
function hud() {
  const r = tape ? game.history[tape.n] : null, slot = r ? r.slot : game.slot, e = r ? r.energy : game.energy;
  $("hudDay").textContent = _t("day", { d: dayOf(slot) });
  $("hudPart").textContent = _t("part." + partOf(slot));
  $("hudCash").textContent = "€" + (r ? r.cash : game.cash);
  const E = $("hudEnergy");
  E.innerHTML = Array.from({ length: C.energy.max }, (_, i) => `<i class="${i < e ? "on" : ""}"></i>`).join("");
  E.classList.toggle("low", e < C.energy.backdoor);
  E.setAttribute("aria-label", _t("energy", { n: e }));
}
$("cv").addEventListener("pointerup", (e) => {
  sound.unlock();
  if (state !== "play" || anim || game.status !== "play") return;
  const i = R.hit(e.clientX, e.clientY);
  sel = i === game.town || i === sel ? -1 : i;
  ticket = false;
  sound.play("tap");
  refresh();
});

// ---- Watching the hunt back ---------------------------------------------------------------------------------------
const PLAY = GameNav.icon("play"), PAUSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M8.5 5.5v13M15.5 5.5v13"/></svg>';
function watch() {
  if (!game.history.length) return;
  tape = { n: 0, f: 0, on: true, t0: secs() };
  $("panel").replaceChildren();
  setState("replay");
  refresh();
}
const HOT = new Set(["fooled", "seenThrough", "missed", "missedBy", "cornered"]);
/** How long a slot stays on the screen: longer when there's something to read. */
const tapeTime = (r) => (r.notes.some((n) => HOT.has(n.k) && n.k !== "missedBy") || r.exit ? 3.4 : r.news.some((t) => !t.hidden) || r.extra.length ? 2.4 : 1.5);
function story(r) {
  const out = [], mv = r.move, N = nameOf;
  for (const x of r.extra) out.push(_t("r." + x.do, { town: N(x.town) }));
  out.push(mv.do === "train" && mv.off !== mv.to ? _t("r.trainEarly", { ticket: N(mv.to), town: N(mv.off) }) : _t("r." + mv.do, { town: N(r.to) }));
  for (const t of r.news) if (!t.hidden && !t.fake) out.push(`<span class="bad">${_t("n.known." + (t.bluff ? "bluff" : t.kind), { town: N(t.town) })}</span>`);
  const said = new Set();
  for (const n of r.notes) {
    if (!HOT.has(n.k)) continue;
    const there = n.k === "fooled" && r.teams[n.team].path[r.teams[n.team].path.length - 1] === n.town, key = n.k === "fooled" && there ? "fooledThere" : n.k;
    if (said.has(key + n.town)) continue;
    said.add(key + n.town);
    out.push(`<span class="${n.k === "seenThrough" || n.k === "cornered" ? "bad" : "good"}">${_t("r." + key, { town: N(n.town) })}</span>`);
  }
  if (r.exit) out.push(r.caught ? `<span class="bad">${_t("r.caught")}</span>` : `<span class="good">${_t("n.out." + r.exit.how, { town: N(r.to), to: r.exit.to !== undefined ? N(r.exit.to) : "" })}</span>`);
  const lead = r.teams.find((t) => t.cold === false && t.path.length > 1);
  if (r.slot >= C.headStart && out.length < 3) out.push(lead ? _t("r.lead", { town: N(lead.target) }) : r.teams.every((t) => t.cold !== false) ? _t("r.cold") : "");
  return out.filter(Boolean).join(" ");
}
function tapePanel() {
  const P = $("panel"), H = game.history, r = H[tape.n];
  if (!P.querySelector(".tape")) {
    const bar = el("div", "tape"), go = el("button"), range = el("input"), done = el("button", "", _t("r.done"));
    go.type = done.type = "button"; go.id = "tapePlay"; range.id = "tapeAt"; done.id = "tapeDone";
    range.type = "range"; range.min = 0; range.max = H.length - 1; range.step = 1; range.setAttribute("aria-label", _t("r.title"));
    go.onclick = () => { if (!tape.on && tape.n === H.length - 1) tape.n = 0; tape.on = !tape.on; tape.t0 = secs(); refresh(); };
    range.oninput = () => { tape.n = +range.value; tape.on = false; tape.f = 1; refresh(); };
    done.onclick = () => endTape();
    bar.append(go, range, done);
    P.replaceChildren(el("p", "think"), el("p", "news"), bar);
  }
  let top = 0;
  r.belief.forEach((p, i) => { if (p > r.belief[top]) top = i; });
  P.querySelector(".think").innerHTML = r.slot < C.headStart ? _t("r.idle") : _t("r.think", { town: nameOf(top), p: pct(r.belief[top]), you: nameOf(r.to), q: pct(r.belief[r.to]) });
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
function frame() {
  raf = 0;
  const t = secs();
  if (!game || document.hidden) return;
  if (state === "replay") {
    const r = game.history[tape.n], len = tapeTime(r);
    if (tape.on) {
      tape.f = calm ? 1 : Math.min(1, (t - tape.t0) / 1.0);
      if (t - tape.t0 > len) {
        if (tape.n < game.history.length - 1) { tape.n++; tape.f = 0; tape.t0 = t; if (game.history[tape.n].notes.some((n) => n.k === "cornered")) sound.play("cornered"); }
        else tape.on = false;
        tapePanel();
      }
    }
    R.replay({ game, n: tape.n, f: tape.f, time: calm ? 0 : t });
    kick();
    return;
  }
  if (anim) {
    anim.f = Math.min(1, (t - anim.t0) / anim.dur);
    const e = anim.f; anim.f = e * e * (3 - 2 * e);
    if (e >= 1) settle();
  }
  // About 24 frames a second is enough while you think; full speed while something drives.
  if (anim || t - lastDraw > 0.04) { lastDraw = t; R.play({ game, sel, time: calm ? 0 : t, anim, belief: DEV ? belief : null }); }
  if (state === "play" && (anim || !calm)) kick();
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) { if (tape) tape.t0 = secs(); if (anim) anim.t0 = secs(); kick(); } });
addEventListener("resize", () => { layout(); lastDraw = 0; kick(); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { R.key = ""; lastDraw = 0; kick(); });

// ---- The lobby ----------------------------------------------------------------------------------------------------------
const CAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>';
function refreshMenu() {
  const d = save.daily.date === today() ? save.daily : { won: false, run: null, date: "" }, run = Game.load(save.run), st = save.stats[save.level] || { played: 0, away: 0 };
  const last = save.last && save.last.v === C.version;
  $("lobby").replaceChildren(
    GameLobby.daily({ eyebrow: _t("daily"), title: _t("daily.title"), icon: CAL, done: d.won, meta: d.won ? _t("daily.won") : d.run ? _t("daily.going") : d.date ? _t("daily.lost") : _t("daily.note"), label: d.run ? _t("resume") : d.date ? _t("again") : _t("play"), onClick: () => startDaily() }),
    GameLobby.tabs({ label: _t("lobby.levels.label"), value: save.level, options: LEVELS.map((v) => ({ value: v, label: _t("level." + v), note: _t("note." + v) })), onChoose: (v) => { save.level = v; writeSave(); refreshMenu(); } }),
    GameLobby.play({
      eyebrow: _t("level." + (run ? run.level : save.level)), title: _t("lobby.title"), text: run ? _t("lobby.going", { d: dayOf(run.slot), p: _t("part." + partOf(run.slot)).toLowerCase() }) : _t("lobby.text"),
      action: { label: run ? _t("resume") : _t("play"), onClick: () => (run ? begin(run, "free") : startNew()) },
      more: [run && { label: _t("newEscape"), onClick: () => startNew() }, !run && last && { label: _t("lobby.last"), onClick: () => { const g = Game.load(save.last); if (g) { begin(g, "last"); watch(); } } }],
      stats: [[st.away, _t("lobby.away")], [st.played, _t("lobby.runs")]],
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
  if (anim) { anim = null; if (game.status !== "play" && game.status !== "cornered") return finish(); }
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
  get state() { return state; }, get game() { return game; }, get busy() { return !!anim; }, get tape() { return tape; }, get save() { return save; },
  startNew, startDaily, act, getOut, toMenu, watch,
  /** Page point of a town, for the tests. */
  point: (i) => { const [x, y] = R.at(i); return [x + R.left, y + R.top]; },
};
