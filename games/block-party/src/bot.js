// A plain autoplayer, for tuning (npm run block-party:sim) and tests: for every piece in the tray and every
// spot it fits, play it, look at the board, and keep the best. It looks one piece ahead, no further, and it
// never uses help. A person plans better, so what it reaches is a floor, not a target.
import { CONFIG } from "./config.js";

const N = CONFIG.size;

/** How good the board looks (higher is better). */
function judge(b, before) {
  const occ = b.cells;
  let v = (b.score - before.score);
  if (b.got) for (let k = 1; k < b.got.length; k++) v += Math.min(b.got[k], b.goal[k]) * 400 - Math.min(before.got[k], b.goal[k]) * 400;
  let holes = 0, edges = 0;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
    const i = r * N + c, f = !!occ[i];
    if (c < N - 1 && f !== !!occ[i + 1]) edges++;
    if (r < N - 1 && f !== !!occ[i + N]) edges++;
    if (!f) {
      let shut = 0;
      if (r === 0 || occ[i - N]) shut++;
      if (r === N - 1 || occ[i + N]) shut++;
      if (c === 0 || occ[i - 1]) shut++;
      if (c === N - 1 || occ[i + 1]) shut++;
      if (shut >= 3) holes += shut === 4 ? 2 : 1;
    }
  }
  v -= holes * 30 + edges * 4;
  // Lines close to full are worth something, more so with a gem in them (gems mode).
  for (let a = 0; a < N; a++) {
    let rf = 0, cf = 0, rg = 0, cg = 0;
    for (let k = 0; k < N; k++) {
      if (occ[a * N + k]) { rf++; if (b.gems[a * N + k] && b.need(b.gems[a * N + k])) rg++; }
      if (occ[k * N + a]) { cf++; if (b.gems[k * N + a] && b.need(b.gems[k * N + a])) cg++; }
    }
    v += (rf * rf + cf * cf) * 0.6 + (rg * rf + cg * cf) * 3;
  }
  for (const p of b.tray) if (p && !b.fitsAnywhere(p)) v -= 3000;
  if (b.status === "won") v += 1e6;
  if (b.status === "stuck") v -= 1e5;
  return v;
}

/** The best move for the tray as it is: { t, r, c } or null when nothing fits. */
export function bestMove(b) {
  const before = b.snapshot(), prev = b.prev, ev = b.events.length;
  let best = null, bestV = -Infinity;
  b.tray.forEach((p, t) => {
    if (!p) return;
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
      if (!b.fits(p, r, c)) continue;
      b.place(t, r, c);
      const v = judge(b, before);
      b.restore(before); b.prev = prev; b.events.length = ev;
      if (v > bestV) { bestV = v; best = { t, r, c }; }
    }
  });
  return best;
}

/** Play until the game is won or stuck (then give up), or `max` pieces are placed. */
export function autoplay(b, { max = 2000 } = {}) {
  while (b.status === "play" && b.placed < max) {
    const m = bestMove(b);
    if (!m) break;
    b.place(m.t, m.r, m.c);
    b.events.length = 0;
  }
  if (b.status === "stuck") b.end();
  b.events.length = 0;
  return { status: b.status, placed: b.placed, score: b.score, stars: b.stars() };
}
