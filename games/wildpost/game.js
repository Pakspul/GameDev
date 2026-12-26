// Wildpost: the app shell. The map you tap and zoom, your hand, the camp, the other players' turns acted out, the
// lobby, sound and saving. The rules live in src/core.js, the computer players in src/bot.js; src/render.js draws.
//
// Saves under "wildpost.v1" in localStorage: the race in progress, the daily, what you chose in the lobby, how often
// you won per level, and the switches. A race is saved as its seed and moves.
import { CONFIG as C, ANIMALS, LEVELS } from "./src/config.js";
import { Game, total } from "./src/core.js";
import { think } from "./src/bot.js";
import { hash32 } from "./src/rng.js";
import { portrait, SIGNS, ink } from "./src/animals.js";
import { Renderer, badge } from "./src/render.js";
import { Sound } from "./src/audio.js";

const _t = I18n.t;
const $ = (id) => document.getElementById(id);

// ---- Saving -------------------------------------------------------------------------------------------------
const SAVE_KEY = "wildpost.v1";
function loadSave() {
  const fresh = { sound: true, haptics: true, quick: false, tiles: C.tiles.def, rivals: C.rivals.def, level: "easy", run: null, stats: {}, daily: { date: "", won: false, run: null } };
  try {
    const s = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (s && typeof s === "object") for (const k in fresh) if (k in s) fresh[k] = s[k];
  } catch (e) { /* storage blocked or broken: start fresh */ }
  const within = (v, o) => (Number.isInteger(v) && v >= o.min && v <= o.max ? v : o.def);
  fresh.tiles = within(fresh.tiles, C.tiles); fresh.rivals = within(fresh.rivals, C.rivals);
  if (!LEVELS.includes(fresh.level)) fresh.level = "easy";
  return fresh;
}
const save = loadSave();
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch (e) { /* storage blocked */ } }
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

// ---- State --------------------------------------------------------------------------------------------------
const ME = 0;
let state = "menu";        // menu | play | over
let kind = "free";         // free | daily
let game = null;
let sel = new Set();       // the animals you tapped
let box = -1;              // the parcel you tapped
let target = null;         // where you're about to go: { to, cards, path } or { to, fly }
let lit = null;            // Map(spot -> plan), worked out once after every change
let said = "";             // the last thing that happened, shown until you do something
let show = null;           // where the couriers are drawn while a move is acted out: [[x, y], ...]
let hop = null;            // { who, pts, t0, per, done } a courier on the move
let crew = null;           // { who, kinds, do, end } the animals at work, shown on the map; end: when they're done
let note = null;           // { p, n, t0 } berries just found
let run = 0;               // goes up when a race starts or is left, so old rivals' turns stop by themselves
let skip = false, acting = false, slot = -1;
const sound = new Sound();
sound.on = save.sound;
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const R = new Renderer($("cv"), $("ink"), () => kick());
const secs = () => performance.now() / 1000;
const haptic = (ms) => { if (save.haptics) Platform.haptic(ms); };
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const btn = (cls, html, fn) => { const b = el("button", cls, html); b.type = "button"; b.onclick = fn; return b; };
const who = (i) => (i === ME ? _t("you") : _t("bot." + i));
const animal = (k) => _t("a." + k);
const several = (kinds) => { const n = {}; for (const k of kinds) n[k] = (n[k] || 0) + 1; return Object.entries(n).map(([k, v]) => (v > 1 ? `${v}× ` : "") + animal(k).toLowerCase()).join(", "); };
const upper = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const mine = () => state === "play" && !acting && !game.over && game.turn === ME;

function setState(s) {
  state = s;
  document.body.className = "state-" + s;
  $("menu").hidden = s !== "menu";
  $("result").hidden = s !== "over";
  placeNav(); R.layout(); kick();
}

// ---- Starting, keeping, ending ------------------------------------------------------------------------------
function begin(g, k) {
  sound.unlock();
  run++;
  game = g; kind = k; hop = null; acting = false; skip = false; said = "";
  clear(); R.setMap(g.map); show = g.players.map((p) => R.P[p.at]);
  keep();
  setState("play");
  follow(g.over ? ME : g.turn, true);
  if (g.log.length === 0 && g.turn === ME) said = _t("say.start");
  refresh();
  if (g.over) finish(); else if (g.turn !== ME) rivals();
}
const newSeed = () => (Math.random() * 4294967296) >>> 0;
function startNew(seed = newSeed()) { begin(new Game(seed, { tiles: save.tiles, rivals: save.rivals, level: save.level }), "free"); }
function startDaily(fresh = false) {
  if (save.daily.date !== today()) save.daily = { date: today(), won: false, run: null };
  begin((!fresh && Game.load(save.daily.run)) || new Game(hash32("wildpost daily", today()), { tiles: 5, rivals: 2, level: "normal" }), "daily");
}
/** Store the race after every move, so closing the page never loses it. */
function keep() {
  const s = game && !game.over ? game.toJSON() : null;
  if (kind === "daily") save.daily.run = s; else save.run = s;
  writeSave();
}
function finish() {
  keep();
  const won = game.winner === ME;
  if (kind === "daily") save.daily.won = save.daily.won || won;
  else { const s = (save.stats[game.o.level] ??= { played: 0, won: 0 }); s.played++; if (won) s.won++; }
  writeSave();
  sound.play(won ? "won" : "lost");
  $("resultTitle").textContent = won ? _t("res.won") : _t("res.lost", { who: who(game.winner) });
  $("resultText").textContent = _t(won ? "res.wonText" : "res.lostText", { n: game.round });
  $("resultList").replaceChildren(...game.ranking().map((p) => el("li", p.i === ME ? "me" : "", `${badge(p.i)}<b>${who(p.i)}</b><span>${p.there ? _t("res.there") : _t("res.far", { n: game.ahead[p.at] })}<br>${_t("res.parcels", { n: p.opened })}</span>`)));
  $("resultNew").textContent = _t(kind === "daily" ? "again" : "new");
  $("resultSame").hidden = kind === "daily";
  $("resultTie").hidden = game.players.filter((p) => p.there).length < 2;
  setState("over");
  R.go(0, 0, 1, calm);
}
$("resultNew").onclick = () => (kind === "daily" ? startDaily(true) : startNew());
$("resultSame").onclick = () => begin(new Game(game.seed, game.o), "free");
$("resultMenu").onclick = () => toMenu();

// ---- The view -----------------------------------------------------------------------------------------------
/** Look at somebody, a little ahead of them: the route goes on that way. */
function follow(i, now = calm) {
  const p = R.P[game.players[i].at], f = R.P[game.map.finish[0]], a = Math.hypot(f[0] - p[0], f[1] - p[1]) || 1, k = Math.min(1.6, a) / a;
  const s = R.zoomed || state !== "play" || now ? Math.max(R.near, now ? 0 : R.cam.s) : R.cam.s;
  R.go(p[0] + (f[0] - p[0]) * k, p[1] + (f[1] - p[1]) * k, s, now);
  zoomButton(); kick();
}
function zoomButton() {
  const out = R.zoomed, b = $("zoom");
  b.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5M7.8 10.5h5.4${out ? "" : "M10.5 7.8v5.4"}"/></svg>`;
  b.setAttribute("aria-label", _t(out ? "zoom.out" : "zoom.in"));
}
$("zoom").onclick = () => {
  sound.play("tap");
  if (R.zoomed) R.go(0, 0, 1, calm); else { const p = R.P[game.players[ME].at]; R.go(p[0], p[1] - 1.5, R.near, calm); }
  setTimeout(zoomButton, calm ? 0 : 500); kick();
};

// ---- Your turn ----------------------------------------------------------------------------------------------
function clear() { sel = new Set(); crew = null; note = null; box = -1; target = null; lit = null; }
const hand = () => game.players[ME].hand;
const chosen = () => hand().filter((c) => sel.has(c.id));
const eagle = () => { const c = chosen(); return c.length === 1 && ANIMALS[c[0].k].fly ? c[0] : null; };
/** Where you can go now, with the animals you tapped or else with all of them. */
function plans() {
  if (!mine() || box >= 0) return new Map();
  if (lit) return lit;
  const p = game.players[ME], e = eagle();
  lit = new Map();
  if (e) for (const i of game.flights(p)) lit.set(i, { fly: e.id });
  else lit = game.plans(p, sel.size ? chosen() : p.hand);
  return lit;
}
function tapSpot(i) {
  if (!mine() || i < 0) return;
  if (box >= 0) { box = -1; lit = null; }
  const plan = plans().get(i);
  if (target && target.to === i) return go();
  if (!plan) {
    if (target) { target = null; said = ""; } else {
      const k = game.map.cells[i].k;
      said = i === game.players[ME].at ? "" : _t(k === "x" ? "say.peak" : game.taken(i) ? "say.taken" : "say.dear");
    }
    return refresh();
  }
  target = { to: i, ...plan };
  said = ""; sound.play("tap"); haptic(8);
  refresh();
}
function go() {
  const t = target;
  if (!t) return;
  if (t.fly !== undefined) act({ do: "fly", card: t.fly, to: t.to }); else act({ do: "go", cards: t.cards, path: t.path });
}
function tapCard(id) {
  if (!mine()) return;
  sound.play("tap");
  if (target) { target = null; }
  if (sel.has(id)) sel.delete(id); else sel.add(id);
  box = -1; lit = null; said = "";
  refresh();
}
/** Do one of your moves, and show it. */
async function act(m) {
  if (!mine()) return;
  const id = run, ev = game.act(m);
  if (!ev) return;
  clear(); keep();
  acting = true;
  refresh();
  await play(ev);
  if (id !== run) return;
  acting = false;
  settle(ev);
  if (game.over) return finish();
  if (game.turn !== ME) return rivals();
  refresh();
}
function undo() {
  if (!mine() || !game.undo()) return;
  clear(); said = ""; show = game.players.map((p) => R.P[p.at]);
  sound.play("tap"); keep(); follow(ME); refresh();
}

// ---- Acting out what happened -------------------------------------------------------------------------------
const wait = (ms) => new Promise((ok) => setTimeout(ok, skip || calm && ms < 300 ? 0 : ms * (save.quick && game.turn !== ME ? 0.5 : 1)));
/** Tell and show one move. The rules have already done it. */
async function play(ev) {
  const id = run, you = ev.by === ME, name = who(ev.by), kinds = ev.kinds ? several(ev.kinds) : ev.kind ? animal(ev.kind) : "";
  const line = { go: () => _t(ev.kinds.length ? "log.go" : "log.glide", { who: name, kinds, n: ev.path.length }), fly: () => _t("log.fly", { who: name }), forage: () => _t("log.forage", { who: name, n: ev.berries }), join: () => _t("log.join", { who: name, kind: kinds }), clever: () => _t("log.clever", { who: name, kind: kinds }), rest: () => _t("log.rest", { who: name, kind: kinds }), open: () => _t("log.open", { who: name, box: _t("b." + ev.box) }), end: () => (you ? "" : _t("log.end", { who: name })) }[ev.do]();
  said = you && !["join", "rest"].includes(ev.do) ? "" : line;
  if (!skip && ev.do !== "end" && ev.do !== "open") crew = { who: ev.by, kinds: ev.do === "fly" ? ["eagle"] : ev.kinds || [ev.kind], do: ev.do, end: Infinity };
  if (!skip && ev.do === "forage") note = { p: R.P[game.players[ev.by].at], n: ev.berries, t0: secs() };
  refresh();
  if (ev.do === "go" || ev.do === "fly") {
    const path = ev.do === "fly" ? [ev.to] : ev.path;
    if (!skip && !calm) {
      await new Promise((done) => { hop = { who: ev.by, pts: [ev.from, ...path], t0: secs(), per: (ev.do === "fly" ? 0.7 : 0.24) * (save.quick && !you ? 0.6 : 1), fly: ev.do === "fly", at: 0, done }; if (ev.do === "fly") sound.play("fly"); kick(); });
      if (id !== run) return;
    }
    show[ev.by] = R.P[path[path.length - 1]];
    if (!skip) { if (!you || ev.do === "fly" || path.length > 1 || R.zoomed) follow(ev.by); }
    if (ev.found.length && !skip) sound.play("found");
  } else if (!skip && ev.do !== "end") sound.play({ open: "found" }[ev.do] || ev.do);
  race();
  if (crew) { crew.end = secs() + (ev.do === "go" || ev.do === "fly" ? 0.5 : 1.1); setTimeout(kick, 1150); }
  if (!you) await wait(ev.do === "end" ? 250 : 700);
  kick();
}
/** What there is to say once a move has been shown. */
function settle(ev) {
  const you = ev.by === ME;
  if (ev.found && ev.found.length) {
    const f = ev.found[ev.found.length - 1];
    if (f === "there") said = you ? _t("there.you") : _t("there.bot", { who: who(ev.by) });
    else if (you) said = f === "hut" ? _t("found.hut") : _t("found.box", { box: _t("b." + f).toLowerCase(), text: _t("bt." + f) });
  }
}
/** The others' turns, one move at a time. */
async function rivals() {
  const id = run;
  let news = "", there = "";
  const hear = (ev) => { if (ev.found && ev.found.includes("there")) there = _t("there.bot", { who: who(ev.by) }); if (ev.weather) news = _t("new.weather", { w: _t("w." + ev.weather), text: _t("wt." + ev.weather) }); };
  acting = true; skip = false; clear();
  while (!game.over && game.turn !== ME) {
    if (!skip) follow(game.turn);
    said = _t("turn.bot", { who: who(game.turn) }) + "…";
    refresh();
    await wait(350);
    if (id !== run) return;
    const turn = game.turn;
    while (!game.over && game.turn === turn) {
      const ev = game.act(think(game)) || game.act({ do: "end", swap: [] });
      hear(ev); keep();
      await play(ev);
      if (id !== run) return;
    }
  }
  acting = false; skip = false;
  if (game.over) { show = game.players.map((p) => R.P[p.at]); await wait(500); return id === run && finish(); }
  const ones = [there || (game.players.some((p) => p.there) ? _t("there.bot", { who: who(game.players.find((p) => p.there).i) }) : ""), news].filter(Boolean);
  if (news) sound.play("weather");
  said = ones.length ? `${ones.join(" ")} ${_t("your")}` : "";
  show = game.players.map((p) => R.P[p.at]);
  sound.play("turn"); haptic(15);
  follow(ME); refresh();
}

// ---- The panel ----------------------------------------------------------------------------------------------
const gives = (k) => { const a = ANIMALS[k]; if (a.fly) return SIGNS.fly + a.fly; if (a.draw) return SIGNS.draw + a.draw; const [t, n] = Object.entries(a.pull)[0]; return SIGNS[t] + n; };
const does = (k) => { const a = ANIMALS[k]; return a.fly ? _t("does.fly", { n: a.fly }) : a.draw ? _t("does.draw", { n: a.draw }) + (a.rest ? `, ${_t("does.rest")}` : "") : _t("does." + Object.keys(a.pull)[0], { n: Object.values(a.pull)[0] }); };
const stampHtml = (k, b = ANIMALS[k].b) => `<span><span class="art">${portrait(k)}</span><span class="foot"><i>${gives(k)}</i><i class="b">${SIGNS.berry}${b}</i></span></span>`;
const stampName = (k, b = ANIMALS[k].b) => `${animal(k)}: ${does(k)}, ${_t("log.forage", { who: "", n: b }).trim()}`;

function race() {
  const far = Math.max(...game.map.start.map((i) => game.ahead[i])), box = $("race");
  if (box.children.length !== game.players.length || !box.children[0]) box.replaceChildren(...game.players.map((p) => el("span", "", badge(p.i))));
  game.players.forEach((p, i) => {
    const e = box.children[i], n = p.there ? 0 : game.ahead[p.at];
    e.style.left = Math.max(0, Math.min(100, 100 * (1 - n / far))) + "%";
    e.className = i === game.turn && !game.over ? "on" : "";
    e.title = _t("togo", { who: who(i), n });
  });
}
function refresh() {
  if (!game) return;
  const p = game.players[ME], my = mine(), es = chosen(), map = plans();
  $("hudTurn").textContent = game.turn === ME ? _t("turn.you") : _t("turn.bot", { who: who(game.turn) });
  $("hudRound").textContent = _t("round", { n: game.round });
  $("sky").innerHTML = `${SIGNS[game.weather]}<span>${_t("w." + game.weather)}</span><span class="then"><span class="word">${_t("next")}</span> ${SIGNS[game.next]}</span>`;
  $("sky").setAttribute("aria-label", skyText());
  race();
  $("panel").classList.toggle("bots", !my);

  // What's going on
  let text = said;
  if (my && target) text = target.fly !== undefined ? "" : target.cards.length ? _t("say.go", { who: upper(several(cardsOf(target.cards))), many: target.cards.length > 1 }) : _t("say.left");
  else if (my && !text) text = box >= 0 ? `${_t("b." + p.boxes[box])}: ${_t("bt." + p.boxes[box])}` : es.length === 1 && ANIMALS[es[0].k].draw ? _t("say.clever", { who: animal(es[0].k) }) : eagle() ? _t("say.fly") : es.length ? `${es.length === 1 ? `${animal(es[0].k)}. ` : ""}${_t("say.sel")}` : p.rests && p.hand.length && game.whole(p) > C.smallest ? _t("say.rest") : !p.hand.length && !map.size ? _t("say.done") : map.size ? _t("say.tap") : _t("say.none");
  $("say").textContent = text;

  // What you carry
  const tray = p.boxes.map((b, i) => { const e = btn("", `${SIGNS[b]}${_t("b." + b)}`, () => { if (!mine()) return; box = box === i ? -1 : i; sel.clear(); target = null; lit = null; said = ""; sound.play("tap"); refresh(); }); e.setAttribute("aria-pressed", String(box === i)); return e; });
  if (p.rests) tray.unshift(el("span", "", `${SIGNS.rest}${_t("tray.rests", { n: p.rests })}`));
  if (my && total(p.pool)) tray.unshift(el("span", "", `${_t("tray.left")} ${["w", "a", "r", "y", "m"].filter((k) => p.pool[k]).map((k) => `${SIGNS[k]}${p.pool[k]}`).join(" ")}`));
  $("tray").replaceChildren(...tray);

  // Your hand
  const H = $("hand"), x = H.scrollLeft;
  H.replaceChildren(...p.hand.map((c) => {
    const b = btn("stamp k-" + ink(c.k), stampHtml(c.k, game.berriesOf(c.k)), () => tapCard(c.id));
    b.dataset.card = c.id;
    b.setAttribute("aria-label", stampName(c.k, game.berriesOf(c.k)));
    b.setAttribute("aria-pressed", String(target ? (target.cards || [target.fly]).includes(c.id) : sel.has(c.id)));
    b.disabled = !my;
    return b;
  }));
  H.scrollLeft = x;

  // What you can do
  const A = [], main = (label, small, fn, off) => { const b = btn("big", `${label}${small ? `<small>${small}</small>` : ""}`, fn); b.id = "main"; b.disabled = !!off; A.push(b); };
  if (!my) main(_t("do.skip"), "", () => { skip = true; if (hop) hop.t0 = -1e9; kick(); }, skip || game.turn === ME);
  else {
    if (game.canUndo && !target && !sel.size && box < 0) { const u = btn("side icon", `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5L4 10l5 5"/><path d="M4 10h10a5.500 5.500 0 0 1 0 11h-3"/></svg>`, undo); u.id = "undo"; u.setAttribute("aria-label", _t("undo")); A.push(u); }
    if (es.length === 1 && !target && p.rests && game.whole(p) > C.smallest) { const s = btn("side hot", _t("do.rest"), () => act({ do: "rest", card: es[0].id })); s.id = "home"; A.push(s); }
    else {
      const can = !p.joined && game.camp.some((k, i) => game.price(i) <= p.berries), c = btn("side" + (can ? " hot" : ""), `${_t("camp")}<span class="n">${SIGNS.berry}${p.berries}</span>`, openCamp);
      c.id = "toCamp"; A.push(c);
    }
    const eat = es.reduce((s, c) => s + game.berriesOf(c.k), 0), clever = es.length === 1 && ANIMALS[es[0].k].draw;
    if (target) main(target.fly !== undefined ? _t("do.fly") : _t("do.go", { n: target.path.length }), "", go);
    else if (box >= 0) main(_t("do.open"), "", () => act({ do: "open", n: box }));
    else if (es.length) {
      if (clever) { const f = btn("side", `${_t("do.forage", { n: eat })}`, () => act({ do: "forage", cards: [...sel] })); f.id = "eat"; A.push(f); main(_t("do.draw", { n: clever }), "", () => act({ do: "clever", card: es[0].id })); }
      else main(_t("do.forage", { n: eat }), "", () => act({ do: "forage", cards: [...sel] }));
    } else main(_t("do.end"), p.hand.length ? _t("do.keep", { n: p.hand.length }) : "", () => act({ do: "end", swap: [] }));
  }
  $("acts").replaceChildren(...A);
  kick();
}
const cardsOf = (ids) => ids.map((id) => hand().find((c) => c.id === id)).filter(Boolean).map((c) => c.k);
const skyText = () => _t("weather", { now: _t("w." + game.weather), text: _t("wt." + game.weather), r: Math.floor((game.round - 1) / C.weatherEvery) * C.weatherEvery + C.weatherEvery + 1, next: _t("w." + game.next), nextText: _t("wt." + game.next) });
$("sky").onclick = () => { sound.play("tap"); target = null; said = skyText(); refresh(); };

// ---- The camp -----------------------------------------------------------------------------------------------
const camp = $("camp");
function openCamp() { slot = -1; drawCamp(); sound.play("tap"); camp.showModal(); }
function drawCamp() {
  const p = game.players[ME], may = (i) => mine() && !p.joined && game.price(i) <= p.berries;
  $("campHave").textContent = _t("camp.have", { n: p.berries });
  $("offer").replaceChildren(...game.camp.map((k, i) => {
    const box = el("div", "offer" + (may(i) ? "" : " dear")), b = btn("stamp k-" + ink(k), stampHtml(k), () => { slot = i; sound.play("tap"); drawCamp(); });
    b.setAttribute("aria-label", stampName(k)); b.setAttribute("aria-pressed", String(slot === i));
    box.append(b, el("span", "price", `${SIGNS.berry}${game.price(i)}`), el("b", "", animal(k)), el("span", "", does(k)));
    if (i === 0) box.append(el("em", "", _t("camp.leaves")));
    return box;
  }));
  const ask = $("campAsk");
  ask.disabled = slot < 0 || !may(slot);
  ask.innerHTML = p.joined ? _t("camp.joined") : _t("camp.ask", { who: slot < 0 ? "…" : animal(game.camp[slot]) });
  const n = {}, all = [...p.deck, ...p.hand, ...p.used, ...p.pile];
  for (const c of all) n[c.k] = (n[c.k] || 0) + 1;
  $("teamTitle").textContent = `${_t("camp.team")}: ${all.length}`;
  $("team").replaceChildren(...Object.keys(ANIMALS).filter((k) => n[k]).map((k) => el("span", "", `${portrait(k)}${n[k]}× ${animal(k)}`)));
}
$("campAsk").onclick = () => { const s = slot; camp.close(); act({ do: "join", slot: s }); };
$("campClose").onclick = () => camp.close();
camp.addEventListener("click", (e) => { if (e.target === camp) camp.close(); });

// ---- Fingers ------------------------------------------------------------------------------------------------
const cv = $("cv"), fingers = new Map();
let moved = false;
const local = (e) => [e.clientX - R.left, e.clientY - R.top];
cv.addEventListener("pointerdown", (e) => {
  if (state !== "play" || fingers.size >= 2) return;
  if (!fingers.size) moved = false;
  sound.unlock();
  const [x, y] = local(e);
  fingers.set(e.pointerId, { x, y, x0: x, y0: y });
  try { cv.setPointerCapture(e.pointerId); } catch (err) { /* already gone */ }
});
cv.addEventListener("pointermove", (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  const [x, y] = local(e), o = [...fingers.values()].find((q) => q !== f);
  if (!moved && !o && Math.hypot(x - f.x0, y - f.y0) < 9) return;
  moved = true; R.goal = null;
  const c = R.cam;
  if (o) { // pinch: what's between the fingers stays there
    const mid = R.world((f.x + o.x) / 2, (f.y + o.y) / 2);
    R.hold(mid, (x + o.x) / 2, (y + o.y) / 2, c.s * Math.hypot(x - o.x, y - o.y) / Math.max(20, Math.hypot(f.x - o.x, f.y - o.y)));
  } else R.hold(R.world(f.x, f.y), x, y, c.s);
  f.x = x; f.y = y;
  kick();
});
const lift = (e) => {
  if (!fingers.delete(e.pointerId) || fingers.size) return;
  if (moved) zoomButton(); else if (e.type === "pointerup") tapSpot(R.hit(...local(e)));
};
cv.addEventListener("pointerup", lift);
cv.addEventListener("pointercancel", lift);
cv.addEventListener("wheel", (e) => {
  e.preventDefault();
  if (state !== "play") return;
  const [x, y] = local(e);
  R.hold(R.world(x, y), x, y, R.cam.s * Math.exp(-e.deltaY * 0.0015));
  zoomButton(); kick();
}, { passive: false });
addEventListener("resize", () => { R.layout(); kick(); });
new ResizeObserver(() => { R.layout(); kick(); }).observe($("mapBox"));

// ---- Drawing: only while something moves ----------------------------------------------------------------------
// Water, trees and weather move at 30 frames a second, to spare the battery; whatever you do or watch at full speed.
let raf = 0, last = 0, drawn = 0, urgent = false, lags = [];
function kick() { urgent = true; ask(); }
function ask() { if (!raf) raf = requestAnimationFrame(frame); }
function frame() {
  raf = 0;
  const now = secs(), gap = now - last;
  last = now;
  // Slow for the better part of a second: ask for less (a pause, or a page in the background, doesn't count).
  if (gap < 1 && R.land) {
    lags.push(gap);
    const all = lags.reduce((a, b) => a + b, 0);
    if (all > 0.8 && lags.length > 3) { if (all / lags.length > 0.042) R.slower(all / lags.length); lags = []; }
  }
  if (!game || !R.w) return;
  if (!urgent && !hop && !R.goal && now - drawn < 0.03) return ask();
  const dt = Math.min(0.05, now - drawn);
  drawn = now; urgent = false;
  let busy = R.glide(dt);
  const pawns = game.players.map((p, i) => ({ i, p: show[i] })).filter((q) => state !== "menu" || q);
  if (hop) {
    const h = hop, t = (now - h.t0) / h.per, k = Math.floor(t), n = h.pts.length - 1;
    if (t >= n) { hop = null; h.done(); } else {
      const a = R.P[h.pts[k]], b = R.P[h.pts[k + 1]], f = t - k, e = f * f * (3 - 2 * f);
      show[h.who] = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e];
      Object.assign(pawns[h.who], { p: show[h.who], lift: Math.sin(Math.PI * f) * (h.fly ? 1.6 : 0.35) });
      if (k >= h.at && !h.fly) { h.at = k + 1; const c = game.map.cells[h.pts[k + 1]].k; sound.play("step." + ("war".includes(c) ? c : "m")); }
    }
    busy = true;
  }
  const my = mine();
  if (crew && now > crew.end) crew = null;
  if (note && now > note.t0 + 1.3) note = null;
  // On your turn the animals you mean to use stand ready.
  const ready = my ? (target ? (target.cards ? cardsOf(target.cards) : ["eagle"]) : chosen().map((c) => c.k)) : [];
  const team = ready.length ? { who: ME, kinds: ready, do: target && !target.cards ? "wait" : "ready" } : crew && { ...crew, on: !!hop, land: hop && game.map.cells[hop.pts[Math.min(hop.pts.length - 1, Math.max(1, hop.at))]].k };
  R.draw({ game, pawns, time: calm ? 0 : now, dt: calm ? 0 : dt, crew: team, note: note && { ...note, k: calm ? 0.5 : (now - note.t0) / 1.3 }, turn: state === "play" ? game.turn : -1, lit: my && !target ? plans().keys() : null, from: game.players[ME].at, path: my && target ? target.path || [target.to] : null });
  if (busy) kick(); else if (state === "play" && !calm && (!R.still || R.land.busy)) ask();
}

// ---- The lobby ----------------------------------------------------------------------------------------------
const CAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/></svg>';
function refreshMenu() {
  const d = save.daily.date === today() ? save.daily : { won: false, run: null, date: "" }, g = Game.load(save.run), st = save.stats[save.level] || { played: 0, won: 0 };
  const change = (k, v) => { save[k] = v; writeSave(); refreshMenu(); };
  const len = el("div", "set", `<span>${_t("set.tiles")}<small>${_t("set.tilesNote", { n: save.tiles, r: Math.round(3.5 + save.tiles * 1.15) })}</small></span>`), step = el("div", "step");
  for (const [by, sign, name] of [[-1, "−", "less"], [0], [1, "+", "more"]]) {
    if (!by) { step.append(Object.assign(document.createElement("output"), { textContent: save.tiles, id: "tiles" })); continue; }
    const b = btn("", sign, () => { change("tiles", save.tiles + by); $("lobby").querySelector(`[data-by="${by}"]`).focus({ preventScroll: true }); });
    b.dataset.by = by; b.setAttribute("aria-label", _t(name)); b.disabled = save.tiles + by < C.tiles.min || save.tiles + by > C.tiles.max;
    step.append(b);
  }
  len.append(step);
  const crowd = el("div", "set", `<span>${_t("set.players")}</span>`);
  crowd.append(GameLobby.choice({ label: _t("set.players"), value: save.rivals, options: [1, 2, 3].map((v) => ({ value: v, label: String(v + 1) })), onChoose: (v) => change("rivals", v) }));
  $("lobby").replaceChildren(...[
    GameLobby.daily({ eyebrow: _t("daily"), title: _t("daily.title"), icon: CAL, done: d.won, meta: d.won ? _t("daily.won") : d.run ? _t("daily.going") : d.date ? _t("daily.lost") : _t("daily.note"), label: d.run ? _t("resume") : d.date ? _t("again") : _t("play"), onClick: () => startDaily() }),
    g && GameLobby.play({ eyebrow: _t("level." + g.o.level), title: _t("card.going", { n: g.round }), text: _t("card.goingText", { t: g.o.tiles, p: g.o.rivals + 1 }), action: { label: _t("resume"), onClick: () => begin(g, "free") } }),
    len, crowd,
    GameLobby.tabs({ label: _t("set.level"), value: save.level, options: LEVELS.map((v) => ({ value: v, label: _t("level." + v) })), onChoose: (v) => change("level", v) }),
    GameLobby.play({ title: _t("card.title"), text: _t("card.text"), action: { label: _t("play"), onClick: () => startNew() }, stats: [[st.won, _t("stat.won")], [st.played, _t("stat.played")]] }),
  ].filter(Boolean));
}
$("stamps").innerHTML = ["fox", "swan"].map((k) => `<div class="stamp k-${ink(k)}">${stampHtml(k)}</div>`).join("");

const nav = GameNav.create({
  title: "Wildpost",
  items: () => [
    state === "play" && { icon: "play", label: _t("resume"), onSelect() {} },
    state === "play" && { icon: "restart", label: _t("restart"), onSelect() { begin(new Game(game.seed, game.o), kind); } },
    { icon: "timer", label: _t("quick"), note: _t("quickNote"), checked: save.quick, onToggle(on) { save.quick = on; writeSave(); } },
    { icon: "sound", label: _t("sound"), checked: save.sound, onToggle(on) { save.sound = sound.on = on; writeSave(); } },
    { icon: "tap", label: _t("haptics"), checked: save.haptics, onToggle(on) { save.haptics = on; writeSave(); } },
    { icon: "help", label: _t("how"), html: _t("how.html") },
    { icon: "view", label: _t("legend"), html: _t("legend.html") },
    state === "menu" && GameNav.language(),
  ],
});
const navBar = GameNav.bar(nav);
document.body.append(navBar);
function placeNav() {
  if (state === "play") { $("hud").prepend(nav.back); $("hud").append(nav.menu); nav.setBack(toMenu, _t("backToMenu")); }
  else { navBar.append(nav.back, nav.menu); if (state === "menu") nav.setBack(); else nav.setBack(toMenu, _t("backToMenu")); }
}
function toMenu() {
  run++; // whoever was moving stops; the race is kept as the rules have it
  hop = null; acting = false; clear();
  if (camp.open) camp.close();
  refreshMenu();
  setState("menu");
}

// ---- Start: the menu over a route -----------------------------------------------------------------------------
game = new Game(12, { tiles: 5, rivals: 3, level: "normal" });
R.setMap(game.map); show = game.players.map((p) => R.P[p.at]);
refreshMenu();
setState("menu");
document.fonts?.load('700 12px "Zilla Slab"').then(kick);

window.Wildpost = {
  get state() { return state; }, get game() { return game; }, get busy() { return acting || !!hop; }, get save() { return save; }, get gliding() { return !!R.goal; }, get ready() { return R.ready; }, get view() { return R; }, get zoomed() { return R.zoomed; }, get target() { return target; },
  startNew, startDaily, toMenu, act, plans: () => [...plans().keys()],
  /** Go on with a race, or with a saved one, for the tests. */
  show: (g) => begin(g instanceof Game ? g : Game.load(g), "free"),
  /** Page point of a spot, for the tests. */
  point: (i) => { const [x, y] = R.screen(R.P[i]); return [x + R.left, y + R.top]; },
};
