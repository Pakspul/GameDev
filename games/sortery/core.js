// Sortery: the rules, level generator and solver that every variant shares (Nuts & Bolts, Water).
// Pure logic, no DOM. Loaded as a classic script by each variant's page, which also turns
// SortCore.toString() into a Web Worker, so this one function must stay self-contained.
//
// The variants differ only in how they look and feel; the rules are the same: only the top group of
// one colour moves, onto the same colour or into an empty container, and only as much as fits.
//
// Every level is computed from a seed. Nuts & Bolts' seeds ("nuts-bolts:<diff>:<level>") and every
// line that touches them are frozen: change them and every Nuts & Bolts level changes for players who
// are halfway through. tests/sortery/rules.test.mjs holds fingerprints that fail if that happens.
function SortCore() {
  // Seeded RNG so every level is identical for every player.
  function hash(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffle(arr, r) {
    for (let i = arr.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = arr[i]; arr[i] = arr[j]; arr[j] = t; }
    return arr;
  }

  // Colour ids, most distinct first.
  const ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11];

  const DIFF_KEYS = ["easy", "medium", "hard", "expert"];
  const ramp = (from, to, every) => L => Math.min(from + Math.floor((L - 1) / every), to);

  // Level shapes per difficulty.
  //  mixed:   bolts of different lengths
  //  tall:    few long bolts, lots of nuts per colour
  //  short:   many 3-nut bolts
  //  mystery: mixed, but nuts under the top one are hidden until uncovered
  //  keyed:   mixed, but some bolts only take nuts of their own colour
  const SHAPES = {
    mixed: {
      easy:   { colors: ramp(3, 5, 5),  caps: [3, 4, 4],    extra: [4, 4], keepEmpty: 2, maxSame: 0.34, cand: 1 },
      medium: { colors: ramp(5, 7, 6),  caps: [3, 4, 5],    extra: [5, 4], keepEmpty: 2, maxSame: 0.25, cand: 2 },
      hard:   { colors: ramp(7, 9, 8),  caps: [4, 5, 6],    extra: [6, 5], keepEmpty: 1, maxSame: 0.2,  cand: 3 },
      expert: { colors: ramp(9, 11, 10), caps: [4, 5, 6, 6], extra: [6, 4], keepEmpty: 1, maxSame: 0.15, cand: 4 }
    },
    tall: {
      easy:   { colors: ramp(3, 3, 99), caps: [6],    extra: [6, 6], keepEmpty: 2, maxSame: 0.42, cand: 3 },
      medium: { colors: ramp(3, 4, 10), caps: [7],    extra: [7, 7], keepEmpty: 2, maxSame: 0.36, cand: 4 },
      hard:   { colors: ramp(4, 5, 12), caps: [8],    extra: [8, 8], keepEmpty: 1, maxSame: 0.3,  cand: 5 },
      expert: { colors: ramp(5, 6, 15), caps: [8, 9], extra: [9, 8], keepEmpty: 1, maxSame: 0.26, cand: 6 }
    },
    short: {
      easy:   { colors: ramp(4, 6, 8),  caps: [3], extra: [3, 3], keepEmpty: 2, maxSame: 0.3,  cand: 3 },
      medium: { colors: ramp(6, 8, 8),  caps: [3], extra: [3, 3], keepEmpty: 2, maxSame: 0.22, cand: 4 },
      hard:   { colors: ramp(8, 10, 10), caps: [3], extra: [3, 3], keepEmpty: 1, maxSame: 0.18, cand: 5 },
      expert: { colors: ramp(10, 12, 12), caps: [3], extra: [3, 3], keepEmpty: 1, maxSame: 0.14, cand: 6 }
    }
  };
  SHAPES.mystery = SHAPES.mixed;
  SHAPES.keyed = SHAPES.mixed;

  // Water: bottles of liquid instead of bolts of nuts. Same fields as above.
  //  classic: equal bottles of four layers, two of them empty (one on Expert)
  //  deep:    few tall bottles, lots of layers per colour
  //  flasks:  bottles of different sizes
  //  murky:   classic, but layers under the top one are hidden until uncovered
  //  labels:  classic, but some bottles only take their own colour
  SHAPES.classic = {
    easy:   { colors: ramp(3, 5, 5),   caps: [4], extra: [4, 4], keepEmpty: 2, maxSame: 0.34, cand: 2 },
    medium: { colors: ramp(5, 7, 6),   caps: [4], extra: [4, 4], keepEmpty: 2, maxSame: 0.25, cand: 3 },
    hard:   { colors: ramp(7, 9, 8),   caps: [4], extra: [4, 4], keepEmpty: 2, maxSame: 0.2,  cand: 4 },
    expert: { colors: ramp(9, 11, 10), caps: [4], extra: [4, 4], keepEmpty: 1, maxSame: 0.15, cand: 4 }
  };
  SHAPES.deep = {
    easy:   { colors: ramp(3, 3, 99), caps: [5], extra: [5, 5], keepEmpty: 2, maxSame: 0.4,  cand: 3 },
    medium: { colors: ramp(3, 4, 10), caps: [6], extra: [6, 6], keepEmpty: 2, maxSame: 0.34, cand: 4 },
    hard:   { colors: ramp(4, 5, 12), caps: [6], extra: [6, 6], keepEmpty: 1, maxSame: 0.3,  cand: 5 },
    expert: { colors: ramp(5, 6, 15), caps: [6], extra: [6, 6], keepEmpty: 1, maxSame: 0.26, cand: 6 }
  };
  SHAPES.flasks = {
    easy:   { colors: ramp(3, 5, 5),   caps: [3, 4, 4],    extra: [4, 4], keepEmpty: 2, maxSame: 0.34, cand: 2 },
    medium: { colors: ramp(5, 7, 6),   caps: [3, 4, 5],    extra: [5, 4], keepEmpty: 2, maxSame: 0.25, cand: 3 },
    hard:   { colors: ramp(7, 9, 8),   caps: [3, 4, 5],    extra: [5, 5], keepEmpty: 1, maxSame: 0.2,  cand: 3 },
    expert: { colors: ramp(9, 11, 10), caps: [3, 4, 5, 5], extra: [5, 4], keepEmpty: 1, maxSame: 0.15, cand: 4 }
  };
  SHAPES.murky = SHAPES.classic;
  SHAPES.labels = SHAPES.classic;
  // How many bolts a keyed level locks to a colour.
  const KEYS = { easy: 2, medium: 3, hard: 3, expert: 3 };
  const TYPE_CYCLE = ["mixed", "short", "tall", "keyed", "mystery"];
  function typeFor(level) {
    if (level <= 2) return "mixed";
    return TYPE_CYCLE[(level - 1) % TYPE_CYCLE.length];
  }

  function isComplete(b, counts) {
    if (!b.length || b.length !== counts[b[0]]) return false;
    for (let k = 1; k < b.length; k++) if (b[k] !== b[0]) return false;
    return true;
  }

  function topGroup(b) {
    if (!b.length) return 0;
    const c = b[b.length - 1]; let g = 1;
    while (g < b.length && b[b.length - 1 - g] === c) g++;
    return g;
  }

  // keys[j] is the only colour bolt j takes, or -1 for any colour. Left out: no keyed bolts.
  function canMove(bolts, caps, counts, i, j, keys) {
    if (i === j) return false;
    const a = bolts[i], b = bolts[j];
    if (!a.length || isComplete(a, counts) || isComplete(b, counts)) return false;
    if (b.length >= caps[j]) return false;
    if (keys && keys[j] >= 0 && keys[j] !== a[a.length - 1]) return false;
    return !b.length || b[b.length - 1] === a[a.length - 1];
  }

  function solve(bolts0, caps, counts, limit, keys) {
    const n = bolts0.length;
    keys = keys || bolts0.map(() => -1);
    const bolts = bolts0.map(b => b.slice());
    const colorSet = new Set();
    bolts.forEach(b => b.forEach(c => colorSet.add(c)));
    const need = colorSet.size;
    const visited = new Set();
    let nodes = 0, exhausted = false;
    const path = [];

    function key() {
      const parts = new Array(n);
      for (let i = 0; i < n; i++) {
        let s = caps[i] + (keys[i] >= 0 ? "#" + keys[i] : "") + ':';
        const b = bolts[i];
        for (let k = 0; k < b.length; k++) s += String.fromCharCode(97 + b[k]);
        parts[i] = s;
      }
      parts.sort();
      return parts.join('|');
    }
    function done() {
      let c = 0;
      for (let i = 0; i < n; i++) if (isComplete(bolts[i], counts)) c++;
      return c === need;
    }
    function dfs(depth) {
      if (done()) return true;
      if (nodes++ > limit) { exhausted = true; return false; }
      if (depth > 500) return false;
      const k = key();
      if (visited.has(k)) return false;
      visited.add(k);
      const moves = [];
      for (let i = 0; i < n; i++) {
        const b = bolts[i];
        if (!b.length || isComplete(b, counts)) continue;
        const top = b[b.length - 1];
        const g = topGroup(b);
        const homo = g === b.length;
        const seenEmpty = new Set();
        for (let j = 0; j < n; j++) {
          if (j === i) continue;
          const t = bolts[j];
          const room = caps[j] - t.length;
          if (room <= 0 || isComplete(t, counts)) continue;
          if (keys[j] >= 0 && keys[j] !== top) continue;
          let s = 0;
          const m = Math.min(g, room);
          if (t.length) {
            if (t[t.length - 1] !== top) continue;
            const tHomo = topGroup(t) === t.length;
            s += 10;
            if (tHomo) { s += 6; if (t.length + m === counts[top]) s += 60; }
            if (homo && !tHomo) s -= 8;
          } else {
            // Empty bolts of the same size and key are interchangeable.
            const kind = keys[j] >= 0 ? caps[j] + "#" + keys[j] : caps[j];
            if (seenEmpty.has(kind)) continue;
            seenEmpty.add(kind);
            if (homo && caps[j] <= caps[i] && keys[j] === keys[i]) continue;
            s -= 2;
            if (caps[j] >= counts[top]) s += 2;
            if (keys[j] === top) s += 4;
          }
          if (m === g) s += 3; else s -= 5;
          if (!homo && m === g) s += 1;
          moves.push(i, j, m, s);
        }
      }
      const order = [];
      for (let q = 0; q < moves.length; q += 4) order.push(q);
      order.sort((a, b) => moves[b + 3] - moves[a + 3]);
      for (const q of order) {
        const i = moves[q], j = moves[q + 1], m = moves[q + 2];
        for (let x = 0; x < m; x++) bolts[j].push(bolts[i].pop());
        path.push({ from: i, to: j, n: m });
        if (dfs(depth + 1)) return true;
        path.pop();
        for (let x = 0; x < m; x++) bolts[i].push(bolts[j].pop());
        if (exhausted) return false;
      }
      return false;
    }
    const solved = dfs(0);
    return { solved, moves: solved ? path.slice() : [], nodes, exhausted };
  }

  function build(D, level, r, nkeys) {
    const nc = D.colors(level);
    const pool = ORDER.slice(0, Math.max(nc + 2, 8)).slice(0, 12);
    shuffle(pool, r);
    const colors = pool.slice(0, nc);
    const counts = {};
    const specs = [];
    colors.forEach(c => {
      const cap = D.caps[Math.floor(r() * D.caps.length)];
      counts[c] = cap;
      specs.push({ cap, empty: false, color: c });
    });
    const extra = shuffle(D.extra.slice(), r);
    extra.forEach((cap, k) => specs.push({ cap, empty: k < D.keepEmpty }));
    shuffle(specs, r);

    const total = colors.reduce((s, c) => s + counts[c], 0);
    const fills = specs.map(s => (s.empty ? 0 : s.cap));
    let holes = fills.reduce((a, b) => a + b, 0) - total;
    let guard = 0;
    while (holes > 0 && guard++ < 1000) {
      const i = Math.floor(r() * specs.length);
      if (fills[i] > 1) { fills[i]--; holes--; }
    }
    if (holes > 0) return null;

    const nuts = [];
    colors.forEach(c => { for (let k = 0; k < counts[c]; k++) nuts.push(c); });
    shuffle(nuts, r);
    const bolts = specs.map(() => []);
    let p = 0;
    specs.forEach((s, i) => { for (let k = 0; k < fills[i]; k++) bolts[i].push(nuts[p++]); });

    let same = 0, pairs = 0;
    for (const b of bolts) {
      if (isComplete(b, counts)) return null;
      for (let k = 1; k < b.length; k++) { pairs++; if (b[k] === b[k - 1]) same++; }
    }
    if (pairs && same / pairs > D.maxSame) return null;

    // A keyed bolt is the home of its own colour: it was sized for it, so the colour fits.
    const keys = specs.map(() => -1);
    if (nkeys) {
      const own = shuffle(specs.map((s, i) => i).filter(i => specs[i].color !== undefined), r).slice(0, nkeys);
      for (const i of own) {
        const b = bolts[i], c = b[0];
        let run = 0;
        while (run < b.length && b[run] === c) run++;
        // Taking the top off would leave another colour complete on it, locked away from home.
        if (b.length && c !== specs[i].color && run === counts[c]) return null;
        keys[i] = specs[i].color;
      }
    }
    return { bolts, caps: specs.map(s => s.cap), counts, keys };
  }

  // seedKey defaults to diff+level, so a level number is the same puzzle for everyone.
  function generate(diff, level, type, seedKey) {
    type = type || typeFor(level);
    const D = SHAPES[type][diff];
    const seed = seedKey || ("nuts-bolts:" + diff + ":" + level);
    let best = null, found = 0;
    for (let attempt = 0; attempt < 120 && found < D.cand; attempt++) {
      const r = rng(hash(seed + ":" + type + ":" + attempt));
      const lvl = build(D, level, r, type === "keyed" || type === "labels" ? KEYS[diff] : 0);
      if (!lvl) continue;
      const res = solve(lvl.bolts, lvl.caps, lvl.counts, 60000, lvl.keys);
      if (!res.solved) continue;
      found++;
      if (!best || res.nodes > best.nodes) best = Object.assign(lvl, { nodes: res.nodes, solution: res.moves.length });
    }
    if (best) {
      best.type = type;
      best.par = best.solution + Math.ceil(best.solution * 0.12);
    }
    return best;
  }

  return { DIFF_KEYS, SHAPES, typeFor, generate, solve, canMove, isComplete, topGroup, hash, rng };
}
