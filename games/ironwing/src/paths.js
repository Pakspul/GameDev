// Movement paths for enemies in the air. A path is a few points in fractions of the field (0..1 across,
// 0..1 down), joined by a smooth curve (Catmull-Rom) and flown at a constant speed. A third number on a point
// holds there for that many seconds. `rel` paths are drawn around the event's own x, so one path serves every
// column. Every path ending in L gets a mirrored twin ending in R; any event can also say `flip: true`.
//
// Paths are compiled once into a table of positions every 1/30 s, so an enemy's position is a lookup.
import { W, H } from "./config.js";

const DEFS = {
  swoopL:   { speed: 150, pts: [[-0.08, 0.04], [0.22, 0.28], [0.55, 0.38], [0.85, 0.22], [1.12, 0.02]] },
  loopL:    { speed: 165, pts: [[-0.08, 0.3], [0.4, 0.3], [0.66, 0.18], [0.56, 0.05], [0.36, 0.12], [0.46, 0.32], [0.76, 0.44], [1.12, 0.5]] },
  sweepL:   { speed: 125, pts: [[-0.08, 0.12], [0.5, 0.2], [1.12, 0.14]] },
  crossL:   { speed: 140, pts: [[-0.08, 0.04], [0.5, 0.46], [1.1, 0.92]] },
  sideL:    { speed: 130, pts: [[-0.08, 0.55], [0.3, 0.45], [0.6, 0.2], [0.7, -0.08]] },
  dive:     { rel: true, speed: 165, pts: [[0, -0.05], [0, 1.08]] },
  slow:     { rel: true, speed: 70, pts: [[0, -0.06], [0, 1.1]] },
  // The zeppelin: about as slow as the ground goes by, drifting a little sideways; starts and ends with its whole
  // length (146 units) off the screen.
  drift:    { rel: true, speed: 32, pts: [[0, -0.12], [0.05, 0.5], [0.1, 1.13]] },
  zigzag:   { rel: true, speed: 135, pts: [[0, -0.05], [0.2, 0.18], [-0.2, 0.36], [0.2, 0.54], [-0.2, 0.72], [0, 1.08]] },
  hold:     { rel: true, speed: 120, pts: [[0, -0.06], [0, 0.2, 4], [0.06, -0.12]] },
  holdLong: { rel: true, speed: 100, pts: [[0, -0.08], [0, 0.17, 10], [0, -0.14]] },
  uturn:    { rel: true, speed: 150, pts: [[0, -0.05], [0, 0.36], [0.1, 0.44], [0.2, 0.36], [0.2, -0.08]] },
  rise:     { rel: true, speed: 175, pts: [[0, 1.08], [0, -0.08]] },
  riseL:    { speed: 170, pts: [[0.12, 1.08], [0.4, 0.5], [0.88, -0.08]] },
};
// Mirrored twins: swoopL → swoopR and so on.
for (const k of Object.keys(DEFS)) if (k.endsWith("L")) DEFS[k.slice(0, -1) + "R"] = { ...DEFS[k], mirror: true };
export const PATHS = DEFS;

const STEP = 1 / 30, SUB = 16;
const cache = new Map();

function catmull(p0, p1, p2, p3, t) {
  const t2 = t * t, t3 = t2 * t;
  return 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3);
}

/** The compiled path: { xy: Float32Array of x,y every 1/30 s, dur: seconds }. */
export function compile(name, x0 = W / 2, flip = false) {
  const key = name + "|" + Math.round(x0) + "|" + (flip ? 1 : 0);
  let c = cache.get(key);
  if (c) return c;
  const def = DEFS[name];
  if (!def) throw new Error("unknown path " + name);
  const mir = !!def.mirror !== !!flip;
  const pts = def.pts.map(([fx, fy, hold]) => {
    let x = def.rel ? x0 + (mir ? -fx : fx) * W : (mir ? 1 - fx : fx) * W;
    return [x, fy * H, hold || 0];
  });
  // A dense polyline, with the hold time at each control point's vertex.
  const vx = [], vy = [], hold = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[i], d = pts[i + 1], e = pts[Math.min(pts.length - 1, i + 2)];
    for (let s = 0; s < SUB; s++) {
      const t = s / SUB;
      vx.push(catmull(a[0], b[0], d[0], e[0], t));
      vy.push(catmull(a[1], b[1], d[1], e[1], t));
      hold.push(s === 0 ? b[2] : 0);
    }
  }
  const last = pts[pts.length - 1];
  vx.push(last[0]); vy.push(last[1]); hold.push(0);
  // Walk it at constant speed, writing a sample every STEP.
  const out = [vx[0], vy[0]];
  const stepLen = def.speed * STEP;
  let i = 0, x = vx[0], y = vy[0], left = hold[0];
  while (i < vx.length - 1) {
    if (left > 0) { left -= STEP; out.push(x, y); continue; }
    let budget = stepLen;
    while (budget > 0 && i < vx.length - 1) {
      const dx = vx[i + 1] - x, dy = vy[i + 1] - y, d = Math.hypot(dx, dy);
      if (d <= budget) {
        budget -= d; i++; x = vx[i]; y = vy[i];
        if (hold[i] > 0) { left = hold[i]; break; }
      } else { x += (dx / d) * budget; y += (dy / d) * budget; budget = 0; }
    }
    out.push(x, y);
  }
  c = { xy: new Float32Array(out), dur: (out.length / 2 - 1) * STEP };
  cache.set(key, c);
  return c;
}

/** Position on a compiled path at time t, into `o` ({x, y}); returns false once the path is over. */
export function at(c, t, o) {
  const f = t / STEP, n = c.xy.length / 2 - 1;
  if (f >= n) { o.x = c.xy[2 * n]; o.y = c.xy[2 * n + 1]; return false; }
  const i = Math.max(0, Math.floor(f)), k = f - i;
  o.x = c.xy[2 * i] + (c.xy[2 * i + 2] - c.xy[2 * i]) * k;
  o.y = c.xy[2 * i + 1] + (c.xy[2 * i + 3] - c.xy[2 * i + 1]) * k;
  return true;
}
