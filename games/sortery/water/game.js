// Sortery · Water: the shell. Levels, moves, undo, hints, stars, drops (the currency), the lab (this
// variant's lobby), the shop and saving. Drawing is render.js (a 2D canvas); the rules, the generator
// and the solver are ../core.js, shared with Nuts & Bolts. Nothing here touches Nuts & Bolts' page:
// the two variants share no code but core.js and ../variants.js. See docs/SORTERY.md.
(function () {
  "use strict";
  const C = SortCore();
  const _t = I18n.t;
  const RM = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);

  // ================================================================ data
  // The same colours and symbols as Nuts & Bolts (colour ids 0–11), tuned to look like liquid.
  const COLORS = [
    { hex: "#e5354d", icon: "heart" },
    { hex: "#ff8a2a", icon: "bolt" },
    { hex: "#ffd23a", icon: "sun" },
    { hex: "#2fb85a", icon: "club" },
    { hex: "#36cbf0", icon: "diamond" },
    { hex: "#2f63e6", icon: "drop" },
    { hex: "#ff74b8", icon: "crown" },
    { hex: "#9a58ef", icon: "star" },
    { hex: "#a8dc32", icon: "leaf" },
    { hex: "#eef1f8", icon: "moon" },
    { hex: "#14b49c", icon: "spade" },
    { hex: "#a8643a", icon: "paw" }
  ];
  const DIFF_KEYS = C.DIFF_KEYS;
  const DIFF_INFO = {};
  for (const k of DIFF_KEYS) DIFF_INFO[k] = { name: _t("diff." + k), meta: _t("diff." + k + ".meta") };
  const TYPES = ["classic", "deep", "flasks", "labels", "murky"];
  const TYPE_NAME = {};
  for (const k of TYPES) TYPE_NAME[k] = _t("type." + k);
  // Level types rotate as you climb (after two Classic levels to start with). Frozen: changing the order
  // changes every level, as does the seed below.
  const typeFor = level => (level <= 2 ? "classic" : TYPES[(level - 1) % TYPES.length]);
  const seedFor = (diff, level) => "water:" + diff + ":" + level;
  const MAX_SPARES = 1;
  const hintCost = () => ECO.price("hint", M ? M.diff : "medium");
  const spareCost = () => ECO.price("spare", M ? M.diff : "medium", M ? M.spares : 0);

  const BACKDROPS = [
    { id: "deep",   price: 0,   pat: "bubbles", v: { bg: "#0e2f44", deep: "#071a27", dot: "rgba(160,230,255,0.07)", glow: "rgba(80,200,230,0.2)",  panel: "#113a52", line: "#1f5672", muted: "#9fc9da" } },
    { id: "lagoon", price: 200, pat: "waves",   v: { bg: "#0b3f3b", deep: "#052522", dot: "rgba(170,255,230,0.08)", glow: "rgba(90,230,190,0.18)", panel: "#0f4744", line: "#1d6661", muted: "#9fd6c9" } },
    { id: "dusk",   price: 350, pat: "glow",    v: { bg: "#2f1f4a", deep: "#160d28", dot: "rgba(255,140,190,0.16)", glow: "rgba(255,170,120,0.18)", panel: "#36265a", line: "#4f3b7c", muted: "#c9b5e2" } },
    { id: "lab",    price: 500, pat: "tiles",   v: { bg: "#25333f", deep: "#141d25", dot: "rgba(255,255,255,0.06)", glow: "rgba(200,230,255,0.12)", panel: "#2b3b49", line: "#405567", muted: "#b2c4d2" } },
    { id: "ember",  price: 650, pat: "bubbles", v: { bg: "#3e1d17", deep: "#200c08", dot: "rgba(255,170,110,0.08)", glow: "rgba(255,120,70,0.18)",  panel: "#4a241c", line: "#6b3a2e", muted: "#e0b8a6" } },
    { id: "aurora", price: 800, pat: "glow",    v: { bg: "#0d1d2e", deep: "#050c16", dot: "rgba(150,110,255,0.16)", glow: "rgba(90,255,170,0.16)",  panel: "#13283d", line: "#24415c", muted: "#a6c0d8" } }
  ];
  const GLASS = [
    { id: "tube", price: 0 },
    { id: "vial", price: 250 },
    { id: "bottle", price: 450 },
    { id: "flask", price: 650 }
  ];
  BACKDROPS.forEach(b => { b.name = _t("backdrop." + b.id); });
  GLASS.forEach(g => { g.name = _t("glass." + g.id); });

  // ================================================================ storage
  const store = {
    get(k, d) { try { const v = localStorage.getItem("sortery.water:" + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem("sortery.water:" + k, JSON.stringify(v)); } catch (e) { /* storage full or blocked */ } }
  };
  const progress = Object.assign({ easy: 1, medium: 1, hard: 1, expert: 1 }, store.get("progress", {}));
  const eco = Object.assign({
    drops: ECO.start, earned: 0, best: {}, cleared: 0, stars: 0,
    owned: { backdrop: ["deep"], glass: ["tube"] },
    equip: { backdrop: "deep", glass: "tube" },
    daily: { last: null, streak: 0, bestStreak: 0, done: {} }
  }, store.get("eco", {}));
  const saveEco = () => store.set("eco", eco);
  let current = store.get("current", { mode: "level", diff: "easy", level: 1 });
  if (current.mode !== "daily") current.mode = "level";
  if (!DIFF_KEYS.includes(current.diff)) current.diff = "easy";
  current.level = Math.max(1, Math.min(current.level | 0 || 1, progress[current.diff] || 1));

  // ================================================================ dates
  const pad = n => (n < 10 ? "0" : "") + n;
  const dayKey = d => d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  const today = () => dayKey(new Date());
  const yesterday = () => { const d = new Date(); d.setDate(d.getDate() - 1); return dayKey(d); };
  function dailyType(key) {
    const p = key.split("-").map(Number);
    const n = Math.floor(Date.UTC(p[0], p[1] - 1, p[2]) / 86400000);
    return ["classic", "flasks", "murky", "deep", "labels"][n % 5];
  }
  const liveStreak = () => (eco.daily.last === today() || eco.daily.last === yesterday() ? eco.daily.streak : 0);

  // ================================================================ worker
  // The generator and solver run off the main thread, from core.js turned into a Blob.
  let worker = null, reqId = 0;
  const pending = new Map();
  const runLocal = msg => (msg.type === "gen" ? C.generate(msg.diff, msg.level, msg.ltype, msg.seed) : C.solve(msg.bolts, msg.caps, msg.counts, msg.limit, msg.keys));
  try {
    const src = "const C=(" + SortCore.toString() + ")();onmessage=function(e){var d=e.data;var out=d.type==='gen'?C.generate(d.diff,d.level,d.ltype,d.seed):C.solve(d.bolts,d.caps,d.counts,d.limit,d.keys);postMessage({id:d.id,out:out});};";
    worker = new Worker(URL.createObjectURL(new Blob([src], { type: "text/javascript" })));
    worker.onmessage = e => { const p = pending.get(e.data.id); if (p) { pending.delete(e.data.id); p.res(e.data.out); } };
    worker.onerror = () => {
      worker = null;
      for (const [id, p] of pending) { pending.delete(id); p.res(runLocal(p.msg)); }
    };
  } catch (e) { worker = null; }
  function call(msg) {
    return new Promise(res => {
      if (worker) { const id = ++reqId; pending.set(id, { res, msg }); worker.postMessage(Object.assign({ id }, msg)); }
      else setTimeout(() => res(runLocal(msg)), 20);
    });
  }

  // ================================================================ dom
  const $ = id => document.getElementById(id);
  $("earnNote").textContent = _t("earn", {
    e: ECO.reward("easy"), m: ECO.reward("medium"), h: ECO.reward("hard"), x: ECO.reward("expert"),
    hint: ECO.price("hint", "hard"), spare: ECO.price("spare", "hard")
  });
  const app = $("app"), stage = $("stage"), veil = $("veil"), toastEl = $("toast");
  const starSvg = (on, cls) => '<svg class="' + (on ? "on" : "off") + (cls ? " " + cls : "") + '"><use href="#i-star"/></svg>';
  const dropSvg = '<svg class="drop"><use href="#i-drop"/></svg>';
  const plural = (n, w) => _t(w + "s", { n });
  const shortDate = (d, o) => d.toLocaleDateString(I18n.lang === "nl" ? "nl-NL" : "en-GB", o);

  // ================================================================ state
  // M: the level being played. tubes[i] lists bottle i's layers bottom to top (colour ids), hid[i] which
  // of them are still murky, caps[i] how many fit, keys[i] the only colour it takes (-1: any).
  let M = null, sel = -1, loading = false, hintBusy = false, version = 0, winTimer = 0;
  const R = WaterRender($("board"), {
    reducedMotion: RM,
    colors: COLORS,
    state: () => M,
    isComplete: i => !!M && C.isComplete(M.tubes[i], M.counts),
    onBottleDone: () => Platform.haptic(14)
  });

  function applyTheme() {
    const b = BACKDROPS.find(x => x.id === eco.equip.backdrop) || BACKDROPS[0];
    const r = document.documentElement.style;
    r.setProperty("--bg", b.v.bg); r.setProperty("--bg-deep", b.v.deep); r.setProperty("--dot", b.v.dot); r.setProperty("--glow", b.v.glow);
    r.setProperty("--panel", b.v.panel); r.setProperty("--panel-line", b.v.line); r.setProperty("--muted", b.v.muted);
    app.className = "bd-" + b.pat;
    R.setStyle(eco.equip.glass);
  }
  const reserve = () => (M ? Math.max(0, MAX_SPARES - M.spares) : 0);

  // revealed layers of the same colour on top of a bottle: what one pour moves
  function groupSize(i) {
    const b = M.tubes[i], h = M.hid[i];
    if (!b.length) return 0;
    const c = b[b.length - 1]; let g = 0;
    for (let k = b.length - 1; k >= 0 && b[k] === c && !h[k]; k--) g++;
    return g;
  }
  // A murky layer clears once it reaches the top; a finished bottle shows everything.
  function revealTop(i) { const b = M.tubes[i]; if (b.length) M.hid[i][b.length - 1] = false; }
  function revealAll(i) { M.hid[i] = M.hid[i].map(() => false); }
  const isSolved = () => M.tubes.every(b => !b.length || C.isComplete(b, M.counts));

  // ================================================================ game actions
  function select(i) { sel = i; R.select(i); }
  function deselect() { sel = -1; R.deselect(); }
  function doMove(from, to) {
    const a = M.tubes[from], b = M.tubes[to];
    const m = Math.min(groupSize(from), M.caps[to] - b.length), c = a[a.length - 1];
    sel = -1;
    for (let k = 0; k < m; k++) { b.push(a.pop()); M.hid[to].push(M.hid[from].pop()); }
    M.history.push({ from, to, n: m });
    revealTop(from);
    const dur = R.pour(from, to, m, c);
    changed();
    if (C.isComplete(b, M.counts)) {
      revealAll(to);
      if (isSolved()) { clearTimeout(winTimer); winTimer = setTimeout(showWin, (dur + 0.9) * 1000); }
    }
  }
  function undo() {
    if (!M || !M.history.length || loading) return;
    R.finish();
    if (sel >= 0) deselect();
    clearTimeout(winTimer);
    $("win").hidden = true;
    const h = M.history.pop();
    const c = M.tubes[h.to][M.tubes[h.to].length - 1];
    for (let k = 0; k < h.n; k++) { M.tubes[h.from].push(M.tubes[h.to].pop()); M.hid[h.from].push(M.hid[h.to].pop()); }
    R.pour(h.to, h.from, h.n, c);  // pour it back
    changed();
  }
  function tap(i) {
    if (!M || loading) return;
    if (R.busy(i)) R.finish();
    const T = M.tubes;
    const selectable = j => T[j].length && !C.isComplete(T[j], M.counts);
    if (sel < 0) {
      if (selectable(i)) select(i);
      else if (T[i].length) R.nudge(i);
      return;
    }
    if (sel === i) { deselect(); return; }
    if (C.canMove(T, M.caps, M.counts, sel, i, M.keys)) { doMove(sel, i); return; }
    // It would fit but for the bottle's label: say so instead of picking that bottle up.
    if (C.canMove(T, M.caps, M.counts, sel, i)) { R.shake(sel); toast(_t("toast.labels")); return; }
    if (selectable(i)) { deselect(); select(i); return; }
    R.shake(sel);
  }

  // ---------------------------------------------------------------- drops
  function flashChip(cls) { const chip = $("dropChip"); chip.classList.remove("bump", "deny"); void chip.offsetWidth; chip.classList.add(cls); }
  function canPay(cost) {
    if (eco.drops >= cost) return true;
    toast(_t("toast.poor", { cost, n: eco.drops }));
    flashChip("deny");
    return false;
  }
  function pay(cost) { eco.drops -= cost; saveEco(); renderDrops(); }
  function renderDrops(gain) {
    $("dropCount").textContent = eco.drops;
    $("shopBalance").textContent = eco.drops;
    if (gain) flashChip("bump");
  }

  async function hint() {
    if (!M || hintBusy || loading || isSolved()) return;
    const cost = hintCost();
    if (!canPay(cost)) return;
    R.finish();
    hintBusy = true; updateHud();
    const v = version;
    const res = await call({ type: "solve", bolts: M.tubes, caps: M.caps, counts: M.counts, keys: M.keys, limit: 150000 });
    hintBusy = false; updateHud();
    if (!M || v !== version) return;
    if (!res || !res.solved) { toast(_t("toast.noWay")); return; }
    pay(cost);
    M.hints++;
    changed();
    const mv = res.moves[0];
    if (sel !== mv.from) select(mv.from);
    R.hint(mv.to);
  }
  function addSpare() {
    if (!M || loading || isSolved()) return;
    if (M.spares >= MAX_SPARES) { toast(_t("toast.spareMax")); return; }
    const cost = spareCost();
    if (!canPay(cost)) return;
    pay(cost);
    if (sel >= 0) deselect();
    M.spares++;
    M.caps.push(1); M.tubes.push([]); M.hid.push([]); M.keys.push(-1);
    R.relayout(reserve());
    R.popIn(M.tubes.length - 1);
    toast(_t("toast.spare"));
    changed();
  }
  function restart() {
    if (!M || loading) return;
    clearTimeout(winTimer);
    $("win").hidden = true;
    M.tubes = M.initial.tubes.map(b => b.slice());
    M.hid = M.initial.hid.map(b => b.slice());
    M.caps = M.initial.caps.slice();
    M.keys = M.initial.keys.slice();
    for (let s = 0; s < M.spares; s++) { M.caps.push(1); M.tubes.push([]); M.hid.push([]); M.keys.push(-1); }
    M.history = []; M.won = false; sel = -1;
    R.reset(reserve());
    changed();
  }

  // ---------------------------------------------------------------- stars
  function starsFor(moves, par, hints, spares) {
    let s = 3;
    if (moves > par) s--;
    if (hints || spares) s--;
    if (moves > Math.round(par * 1.5)) s--;
    return Math.max(1, s);
  }
  const liveStars = () => starsFor(M.history.length, M.par, M.hints, M.spares);

  function changed() { version++; updateHud(); saveState(); }
  function updateHud() {
    renderDrops();
    if (!M) return;
    if (M.mode === "daily") {
      $("diffPill").textContent = _t("dailyPill", { type: TYPE_NAME[M.type] });
      $("levelTitle").textContent = shortDate(new Date(M.day + "T12:00:00"), { day: "numeric", month: "short" });
    } else {
      $("diffPill").textContent = DIFF_INFO[M.diff].name + " · " + TYPE_NAME[M.type];
      $("levelTitle").textContent = _t("level", { n: M.level });
    }
    $("moveCount").textContent = plural(M.history.length, "move");
    $("parCount").textContent = M.par;
    const s = liveStars();
    $("liveStars").innerHTML = [1, 2, 3].map(k => starSvg(k <= s)).join("");
    $("liveStars").setAttribute("aria-label", _t("liveStars", { s }));
    $("undoBtn").disabled = !M.history.length;
    $("hintBtn").disabled = hintBusy || isSolved();
    const maxed = M.spares >= MAX_SPARES;
    $("hintCost").textContent = hintCost();
    $("spareBtn").disabled = maxed || isSolved();
    $("spareCost").textContent = maxed ? _t("max") : spareCost();
  }
  function snapshotM() {
    return M && { mode: M.mode, diff: M.diff, level: M.level, type: M.type, par: M.par, day: M.day, caps: M.caps, tubes: M.tubes, hid: M.hid, keys: M.keys, counts: M.counts, history: M.history, spares: M.spares, hints: M.hints, initial: M.initial, won: M.won };
  }
  function saveState() { if (M) store.set("state:" + M.mode, snapshotM()); }

  let toastTimer = 0;
  function toast(msg) {
    toastEl.textContent = msg; toastEl.hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => (toastEl.hidden = true), 3200);
  }

  // ================================================================ levels
  function adopt(data) {
    M = {
      mode: data.mode, diff: data.diff, level: data.level, type: data.type, par: data.par, day: data.day || null,
      caps: data.caps.slice(), tubes: data.tubes.map(b => b.slice()), hid: data.hid.map(b => b.slice()), keys: data.keys.slice(), counts: data.counts,
      history: (data.history || []).slice(), spares: data.spares | 0, hints: data.hints | 0, won: !!data.won,
      initial: data.initial || { caps: data.caps.slice(), tubes: data.tubes.map(b => b.slice()), hid: data.hid.map(b => b.slice()), keys: data.keys.slice() }
    };
    sel = -1;
    current = M.mode === "daily" ? { mode: "daily", diff: current.diff, level: current.level } : { mode: "level", diff: M.diff, level: M.level };
    store.set("current", current);
    R.reset(reserve());
    changed();
  }
  const hiddenMask = (tubes, type) => tubes.map(b => b.map((c, k) => type === "murky" && k < b.length - 1));
  let loadToken = 0;
  async function loadPuzzle(msg, meta) {
    clearTimeout(winTimer);
    $("win").hidden = true;
    loading = true; veil.hidden = false;
    const token = ++loadToken;
    if (M) { M = null; R.reset(0); }
    const gen = await call(msg);
    if (token !== loadToken) return;
    loading = false; veil.hidden = true;
    if (!gen) { toast(_t("toast.genFailed")); return; }
    adopt(Object.assign({ caps: gen.caps, tubes: gen.bolts, hid: hiddenMask(gen.bolts, gen.type), keys: gen.keys, counts: gen.counts, type: gen.type, par: gen.par }, meta));
  }
  function startLevel(diff, level) {
    current = { mode: "level", diff, level }; store.set("current", current);
    $("diffPill").textContent = DIFF_INFO[diff].name + " · " + TYPE_NAME[typeFor(level)];
    $("levelTitle").textContent = _t("level", { n: level });
    loadPuzzle({ type: "gen", diff, level, ltype: typeFor(level), seed: seedFor(diff, level) }, { mode: "level", diff, level });
  }
  function startDaily() {
    const day = today();
    current = { mode: "daily", diff: current.diff, level: current.level }; store.set("current", current);
    const saved = store.get("state:daily", null);
    if (valid(saved) && saved.day === day) {
      loadToken++; loading = false; veil.hidden = true;
      adopt(saved);
      if (isSolved()) setTimeout(showWin, 300);
      return;
    }
    $("diffPill").textContent = _t("dailyPill", { type: TYPE_NAME[dailyType(day)] });
    $("levelTitle").textContent = _t("today");
    loadPuzzle({ type: "gen", diff: "hard", level: 16, ltype: dailyType(day), seed: "water-daily:" + day }, { mode: "daily", diff: "hard", level: 16, day });
  }
  function resumeLevels() {
    const saved = store.get("state:level", null);
    if (valid(saved) && saved.diff === current.diff && saved.level === current.level) {
      loadToken++; loading = false; veil.hidden = true;
      adopt(saved);
      if (isSolved() && !M.won) setTimeout(showWin, 400);
    } else startLevel(current.diff, current.level);
  }

  function showWin() {
    if (!M || !isSolved()) return;
    const stars = liveStars(), firstWin = !M.won;
    let gain = 0, meta = "";
    M.won = true;
    if (M.mode === "daily") {
      const day = M.day, prev = eco.daily.done[day] || 0;
      if (!prev) {
        eco.daily.streak = eco.daily.last === yesterday() ? eco.daily.streak + 1 : 1;
        eco.daily.last = day;
        eco.daily.bestStreak = Math.max(eco.daily.bestStreak || 0, eco.daily.streak);
        gain = ECO.dailyPay(M.diff, stars, 0, eco.daily.streak);
        eco.daily.done[day] = stars;
      } else if (stars > prev) {
        gain = ECO.dailyPay(M.diff, stars, prev, eco.daily.streak);
        eco.daily.done[day] = stars;
      }
      $("winTitle").textContent = _t("win.daily");
      meta = _t("win.dailyMeta", { moves: plural(M.history.length, "move"), par: M.par, days: plural(eco.daily.streak, "day") });
      $("nextBtn").textContent = _t("backToLevels");
    } else {
      const key = M.diff + ":" + M.level, prev = eco.best[key] || 0;
      if (stars > prev) {
        gain = ECO.levelPay(M.diff, stars, prev);
        eco.best[key] = stars;
        eco.stars += stars - prev;
        if (!prev) eco.cleared++;
      }
      progress[M.diff] = Math.max(progress[M.diff] || 1, M.level + 1);
      store.set("progress", progress);
      $("winTitle").textContent = _t("win.level", { n: M.level });
      meta = _t("win.meta", { moves: plural(M.history.length, "move"), par: M.par }) + (prev ? _t("win.bestBefore", { stars: plural(prev, "star") }) : "");
      if (M.hints || M.spares) meta += _t("win.helpStar");
      $("nextBtn").textContent = _t("nextLevel");
    }
    if (gain) { eco.drops += gain; eco.earned += gain; }
    saveEco();
    saveState();
    renderDrops(gain);
    $("winStars").innerHTML = [1, 2, 3].map(k => starSvg(k <= stars, k <= stars ? "pop" : "")).join("");
    [...$("winStars").children].forEach((el, k) => (el.style.animationDelay = (0.15 + k * 0.18) + "s"));
    $("winReward").innerHTML = gain ? dropSvg + _t("win.gain", { n: gain }) : '<span class="none">' + _t("win.none") + "</span>";
    $("winMeta").innerHTML = meta;
    $("win").hidden = false;
    if (firstWin) {
      const s = R.size();
      R.burst(s.w * 0.25, s.h * 0.3, ["#5fe3d2", "#ff74b8", "#36cbf0", "#ffd23a"], 40, 7);
      R.burst(s.w * 0.75, s.h * 0.3, ["#e5354d", "#ff8a2a", "#2f63e6", "#ffffff"], 40, 7);
    }
    $("nextBtn").focus({ preventScroll: true });
  }

  // ================================================================ input
  stage.addEventListener("pointerdown", e => {
    if (e.button && e.button !== 0) return;
    const r = stage.getBoundingClientRect();
    const i = R.pick(e.clientX - r.left, e.clientY - r.top);
    if (i >= 0) tap(i);
    else if (sel >= 0) deselect();
  });
  $("undoBtn").addEventListener("click", undo);
  $("hintBtn").addEventListener("click", hint);
  $("spareBtn").addEventListener("click", addSpare);
  $("replayBtn").addEventListener("click", restart);
  $("nextBtn").addEventListener("click", () => {
    if (!M) return;
    $("win").hidden = true;
    if (M.mode === "daily") { current.mode = "level"; resumeLevels(); }
    else startLevel(M.diff, M.level + 1);
  });

  // fullscreen
  const root = document.documentElement;
  const fsSupported = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
  const fsElement = () => document.fullscreenElement || document.webkitFullscreenElement;
  async function toggleFs() {
    try {
      if (fsElement()) await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
      else await (root.requestFullscreen || root.webkitRequestFullscreen).call(root);
    } catch (e) { toast(_t("fs.denied")); }
  }
  document.addEventListener("fullscreenchange", () => nav.refresh());
  document.addEventListener("webkitfullscreenchange", () => nav.refresh());

  // ---------------------------------------------------------------- the lab (lobby)
  // Today's puzzle, the variant switch, the four difficulties as tabs, one tap to play on, and every level
  // with its stars. The puzzle you were on stays loaded behind it.
  let menuDiff = current.diff;
  const maxLevel = d => progress[d] || 1;
  const onLevel = (d, n) => current.mode === "level" && current.diff === d && current.level === n;
  function playFromMenu(d, n) { closeMenu(); if (!onLevel(d, n)) startLevel(d, n); }
  function renderMenu() {
    const d = new Date(), day = today(), done = eco.daily.done[day], streak = liveStreak(), next = maxLevel(menuDiff);
    $("menuWallet").replaceChildren(GameLobby.wallet({ value: eco.drops, icon: dropSvg, onClick: () => { closeMenu(); openShop(); } }));
    const cal = '<span class="cal"><small>' + shortDate(d, { month: "short" }) + "</small><b>" + d.getDate() + "</b></span>";
    $("lobby").replaceChildren(
      GameLobby.daily({
        icon: cal, eyebrow: _t("daily"), title: TYPE_NAME[dailyType(day)], done: !!done,
        meta: done ? _t("daily.solved", { stars: plural(done, "star") }) : streak ? _t("daily.streak", { days: plural(streak, "day") }) : _t("daily.start"),
        label: _t("play"), onClick: () => { closeMenu(); startDaily(); },
      }),
      Sortery.choice(),
      GameLobby.tabs({
        label: _t("difficulty"), value: menuDiff,
        options: DIFF_KEYS.map((k, i) => ({ value: k, label: DIFF_INFO[k].name, pips: [i + 1, 4], meta: _t("level", { n: maxLevel(k) }) })),
        onChoose: k => { menuDiff = k; renderMenu(); },
      }),
      GameLobby.play({
        eyebrow: DIFF_INFO[menuDiff].name, title: _t("level", { n: next }), text: TYPE_NAME[typeFor(next)] + " · " + DIFF_INFO[menuDiff].meta,
        action: { label: _t("play"), onClick: () => playFromMenu(menuDiff, next) },
        more: [!onLevel(menuDiff, next) && M && { label: _t("resume"), sub: $("diffPill").textContent, onClick: closeMenu }],
        stats: [[eco.cleared, _t("lobby.cleared")], [eco.stars, _t("lobby.stars")], [liveStreak(), _t("st.streak").toLowerCase()], [eco.earned, _t("st.earned").toLowerCase()]],
      }),
      GameLobby.levels({
        last: next, next: onLevel(menuDiff, current.level) ? current.level : next,
        stars: n => eco.best[menuDiff + ":" + n] || 0,
        onPick: n => playFromMenu(menuDiff, n),
      }),
      perfectRow());
  }
  // Under the levels: the lowest cleared level of this difficulty still short of 3 stars, or a quiet note
  // when every cleared one has all three. A replay only pays for new stars.
  function perfectRow() {
    const done = [];
    for (const key in eco.best) {
      const [d, n] = key.split(":");
      if (d === menuDiff && eco.best[key] > 0) done.push(+n);
    }
    if (!done.length) return "";
    const n = done.sort((a, b) => a - b).find(k => eco.best[menuDiff + ":" + k] < 3);
    if (!n) { const p = document.createElement("p"); p.className = "perfect-note"; p.textContent = _t("perfect.all"); return p; }
    const b = document.createElement("button");
    b.type = "button"; b.className = "btn pale perfect-btn"; b.textContent = _t("perfect.replay", { n, max: 3 });
    b.onclick = () => playFromMenu(menuDiff, n);
    return b;
  }
  function openMenu() {
    menuDiff = current.diff;
    renderMenu();
    $("shop").hidden = true;
    $("menu").hidden = false;
    syncNav();
    if (matchMedia("(hover: hover)").matches) { const go = $("lobby").querySelector(".lob-play .lob-go"); if (go) go.focus({ preventScroll: true }); }
  }
  const closeMenu = () => { $("menu").hidden = true; syncNav(); };

  // Back (top left) and the menu drawer (top right). In a puzzle, back opens the lab; in the lab it leaves
  // for the arcade (the bar then sits above the lab).
  const nav = GameNav.create({
    title: "Sortery",
    items: () => {
      const inPuzzle = $("menu").hidden;
      return [
        inPuzzle && { icon: "restart", label: _t("restart"), onSelect: restart },
        { icon: "shop", label: _t("shop"), onSelect: openShop },
        fsSupported && { icon: "fullscreen", label: _t("fs"), checked: !!fsElement(), onToggle: toggleFs },
        { icon: "help", label: _t("how"), html: [1, 2, 3].map(n => "<p>" + _t("how." + n) + "</p>").join("") },
        !inPuzzle && GameNav.language(),
      ];
    },
  });
  nav.back.classList.add("bub"); nav.menu.classList.add("bub");
  $("navLeft").append(nav.back);
  $("navRight").append(nav.menu);
  function syncNav() {
    const inMenu = !$("menu").hidden;
    app.classList.toggle("menu-open", inMenu);
    if (inMenu) nav.setBack(); else nav.setBack(openMenu, _t("backToMenu"));
  }
  syncNav();
  $("menu").addEventListener("pointerdown", e => { if (e.target === $("menu")) closeMenu(); });

  // ---------------------------------------------------------------- shop
  // Little pictures for the shop: a backdrop's colours, and each glass style as an outline with liquid in it.
  const GLASS_SVG = {
    tube: '<path d="M14 6v34a6 6 0 0 0 12 0V6"/><path class="liq" d="M14 24h12v16a6 6 0 0 1-12 0z"/>',
    vial: '<path d="M14 6v36a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V6"/><path class="liq" d="M14 26h12v16a3 3 0 0 1-3 3h-6a3 3 0 0 1-3-3z"/>',
    bottle: '<path d="M17 4v8c0 3-4 4-4 8v21a4 4 0 0 0 4 4h6a4 4 0 0 0 4-4V20c0-4-4-5-4-8V4"/><path class="liq" d="M13 27h14v14a4 4 0 0 1-4 4h-6a4 4 0 0 1-4-4z"/>',
    flask: '<path d="M10 5c3 2 4 5 4 9v26a6 6 0 0 0 12 0V14c0-4 1-7 4-9"/><path class="liq" d="M14 25h12v15a6 6 0 0 1-12 0z"/>'
  };
  function itemButton(kind, it) {
    const owned = eco.owned[kind].includes(it.id), on = eco.equip[kind] === it.id;
    if (on) return '<button class="on" disabled>' + _t("equipped") + "</button>";
    if (owned) return '<button class="equip" data-k="' + kind + '" data-id="' + it.id + '">' + _t("use") + "</button>";
    const short = eco.drops < it.price;
    return '<button class="' + (short ? "short" : "") + '" data-k="' + kind + '" data-id="' + it.id + '" aria-label="' + _t("buy", { name: it.name, price: it.price }) + '">' + dropSvg + it.price + "</button>";
  }
  function renderShop() {
    $("shopBalance").textContent = eco.drops;
    $("backdropGrid").innerHTML = BACKDROPS.map(b =>
      '<div class="item' + (eco.equip.backdrop === b.id ? " equipped" : "") + '"><div class="swatch bd-' + b.pat + '" style="--bg:' + b.v.bg + ";--bg-deep:" + b.v.deep + ";--dot:" + b.v.dot + ";--glow:" + b.v.glow + '"></div><span class="iname">' + b.name + "</span>" + itemButton("backdrop", b) + "</div>").join("");
    const theme = BACKDROPS.find(x => x.id === eco.equip.backdrop) || BACKDROPS[0];
    $("glassGrid").innerHTML = GLASS.map(g =>
      '<div class="item' + (eco.equip.glass === g.id ? " equipped" : "") + '"><div class="swatch" style="background:' + theme.v.deep + '"><svg viewBox="0 0 40 50" width="40" height="50" fill="none" stroke="rgba(225,242,255,0.8)" stroke-width="2.2" stroke-linejoin="round">' +
      GLASS_SVG[g.id].replace('class="liq"', 'fill="#5fe3d2" stroke="none" opacity="0.9"') + '</svg></div><span class="iname">' + g.name + "</span>" + itemButton("glass", g) + "</div>").join("");
  }
  function onShopClick(e) {
    const b = e.target.closest("button[data-k]"); if (!b) return;
    const kind = b.dataset.k, id = b.dataset.id;
    const it = (kind === "backdrop" ? BACKDROPS : GLASS).find(x => x.id === id);
    if (!eco.owned[kind].includes(id)) {
      if (eco.drops < it.price) { toast(_t("toast.cost", { name: it.name, price: it.price, n: eco.drops })); flashChip("deny"); return; }
      eco.drops -= it.price; eco.owned[kind].push(id);
    }
    eco.equip[kind] = id;
    saveEco(); applyTheme(); renderShop(); renderDrops();
  }
  $("backdropGrid").addEventListener("click", onShopClick);
  $("glassGrid").addEventListener("click", onShopClick);
  function openShop() { renderShop(); $("menu").hidden = true; syncNav(); $("shop").hidden = false; $("shopClose").focus({ preventScroll: true }); }
  const closeShop = () => { $("shop").hidden = true; };
  $("dropChip").addEventListener("click", openShop);
  $("shopClose").addEventListener("click", closeShop);
  $("shop").addEventListener("pointerdown", e => { if (e.target === $("shop")) closeShop(); });

  document.addEventListener("keydown", e => {
    if (e.target && e.target.tagName === "INPUT") return;
    if (e.key === "Escape") {
      if (!$("menu").hidden) closeMenu(); else if (!$("shop").hidden) closeShop(); else if (sel >= 0) deselect();
      return;
    }
    if (!$("menu").hidden || !$("win").hidden || !$("shop").hidden) return;
    const k = e.key.toLowerCase();
    if (k === "u" || ((e.ctrlKey || e.metaKey) && k === "z")) { e.preventDefault(); undo(); }
    else if (k === "h") hint();
    else if (k === "r") restart();
    else if (k === "b") addSpare();
    else if (k === "m") openMenu();
    else if (k === "s") openShop();
    else if (k === "f" && fsSupported) toggleFs();
  });

  // ================================================================ boot
  if (window.ResizeObserver) new ResizeObserver(() => R.resize()).observe(stage);
  else window.addEventListener("resize", () => R.resize());

  function valid(s) {
    return !!(s && (s.mode === "level" || s.mode === "daily") && DIFF_KEYS.includes(s.diff) && Array.isArray(s.tubes) && Array.isArray(s.caps) && Array.isArray(s.hid) && Array.isArray(s.keys) &&
      s.tubes.length === s.caps.length && s.hid.length === s.tubes.length && s.keys.length === s.tubes.length && s.counts && s.initial && s.initial.hid && TYPE_NAME[s.type] && s.par > 0);
  }
  // For tests (tests/sortery/e2e.mjs): look at the level and play it through the same taps a player makes.
  window.WaterGame = {
    state: () => M, loading: () => loading, selected: () => sel, solved: () => !!M && isSolved(), finish: () => R.finish(),
    point: i => { const p = R.point(i), r = stage.getBoundingClientRect(); return p && [r.left + p[0], r.top + p[1]]; }
  };

  applyTheme();
  R.resize();
  updateHud();
  if (current.mode === "daily") startDaily(); else resumeLevels();
  openMenu(); // the lab is the way in, with the puzzle you were on behind it
})();
