// TBD's art styles. Frost won the comparison of 2026-12-11 (Atlas, Pixel and Signal are gone); Dead is Frost taken
// further: a truly dead world. Since 2026-12-12 Dead is the default, the look of the start of the game. Both are painted: shaded terrain, soft shadows and highlights, coloured light.
//   frost  cold and blue-grey, snow in the air, frost on the rocks
//   dead   ash and basalt, almost no colour, wind-scoured streaks, dust blowing past; the pod's window, the vents and
//          the ore are the only colour left
// This file paints the ground of a chunk once per style (the renderer caches it). Things, the hero and the light
// are drawn every frame in src/render.js, with the same palette.
import { CHUNK, SAMPLE, N, T, hash2, LAKE, ROCK, RIDGE, FLOOR } from "./world.js";

const rgb = (hex) => [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];

export const STYLES = {
  frost: {
    id: "frost", ppw: 2, snow: 70, dust: 0,
    bg: "#1a2230",
    ground: { [T.ICE]: rgb("#7fa6c4"), [T.FROST]: rgb("#a9b6c6"), [T.ROCK]: rgb("#5d6570"), [T.RIDGE]: rgb("#7a828e"), [T.DUST]: rgb("#6e6a70") },
    relief: [0.62, 0.7], grain: 16,
    dark: { color: "8,12,24", near: 0.8, far: 0.965 }, glow: 0.55,
    scenery: { drift: true, frostCap: true, pebbles: 1 },
    P: {
      rock: "#5a616b", rockLight: "#8a929c", rockDark: "#2c3038", snow: "#dfe8f2", crack: "rgba(30,50,80,.45)",
      metal: "#8c96a3", metalLight: "#c3ccd6", metalDark: "#3e454f", rust: "#b0623a", copper: "#4fae98",
      crystal: "#b58cff", warm: "#ffb35c", teal: "#5ff2d0", red: "#ff4a4a", amber: "#ffbe3d",
      nest: "#2a1e2c", cave: "#06070b", hero: "#d7dde6", heroDark: "#59616d", visor: "#7fe8ff",
      scan: "127,232,255",
    },
  },
  dead: {
    id: "dead", ppw: 2, snow: 0, dust: 22,
    bg: "#0b0c0f",
    // Pale ash on the plains, black glass where the lakes were, basalt on the rocks.
    ground: { [T.ICE]: rgb("#262b31"), [T.FROST]: rgb("#7c7b7a"), [T.ROCK]: rgb("#434345"), [T.RIDGE]: rgb("#5b5a5a"), [T.DUST]: rgb("#5a5450") },
    relief: [0.48, 0.95], grain: 11,
    streaks: { angle: -0.32, fill: 0.5 },
    dark: { color: "4,4,6", near: 0.86, far: 0.975 }, glow: 0.42,
    scenery: { drift: false, frostCap: false, pebbles: 0.5 },
    P: {
      rock: "#4b4a4b", rockLight: "#7a7877", rockDark: "#1e1e20", snow: "#b9b6b2", crack: "rgba(150,160,170,.18)",
      metal: "#7d7f82", metalLight: "#acaeb0", metalDark: "#36383b", rust: "#b8602f", copper: "#3fa88c",
      crystal: "#9d7ae0", warm: "#ffaa50", teal: "#55d9bc", red: "#ff4a4a", amber: "#ffbe3d",
      nest: "#241a1c", cave: "#030304", hero: "#d2d2d0", heroDark: "#55575a", visor: "#7fe8ff",
      scan: "200,210,220",
    },
  },
};
/** Dead first: it is the look of the start of the game (2026-12-12). Frost stays to compare. */
export const STYLE_IDS = ["dead", "frost"];

/** 0 below the level, 1 above it, a smooth step of the given width in between. */
function band(v, level, w) { const t = Math.min(1, Math.max(0, (v - level) / w + 0.5)); return t * t * (3 - 2 * t); }

/** Paint the ground of one chunk on a canvas of CHUNK × style.ppw pixels. */
export function paintGround(canvas, chunk, st) {
  const ctx = canvas.getContext("2d");
  const S = N + 1;
  const { shade, x0, y0 } = chunk;
  // Colours blend across a narrow band where the terrain changes, so edges come out smooth when scaled up.
  const img = new ImageData(S, S);
  const { lake, rock, rg, floor } = chunk.f;
  const G = st.ground, [rel0, rel1] = st.relief;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const k = j * S + i;
    const wK = band(rock[k], ROCK, 0.006), wR = band(rg[k], RIDGE, 0.006), wD = band(floor[k], FLOOR, 0.04), wI = band(-lake[k], -LAKE, 0.004);
    let r = G[T.FROST][0], g = G[T.FROST][1], b = G[T.FROST][2];
    for (const [w, c] of [[wK, G[T.ROCK]], [wR, G[T.RIDGE]], [wD, G[T.DUST]], [wI, G[T.ICE]]]) if (w > 0) { r += (c[0] - r) * w; g += (c[1] - g) * w; b += (c[2] - b) * w; }
    const f = rel0 + rel1 * shade[k];
    const n = (hash2(7, (x0 >> 1) + i, (y0 >> 1) + j) - 0.5) * st.grain; // grain
    r = r * f + n; g = g * f + n; b = b * f + n * 1.2;
    const o = k * 4;
    img.data[o] = r; img.data[o + 1] = g; img.data[o + 2] = b; img.data[o + 3] = 255;
  }
  // Sample k sits on pixel centre k: draw the S×S image half a cell up and left, stretched to the chunk.
  const tmp = new OffscreenCanvasOr(S, S);
  tmp.getContext("2d").putImageData(img, 0, 0);
  const cell = SAMPLE * st.ppw;
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(tmp, -cell / 2, -cell / 2, S * cell, S * cell);
  // From here on in world coordinates.
  ctx.setTransform(st.ppw, 0, 0, st.ppw, -x0 * st.ppw, -y0 * st.ppw);
  if (st.streaks) paintStreaks(ctx, x0, y0, st.streaks);
  for (const s of chunk.scenery) drawScenery(ctx, s, st);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

/**
 * Dead: long, faint streaks scoured by the wind, all in one direction. Placed on a world grid, and every chunk draws
 * every streak that reaches into it, so they run on across chunk edges.
 */
function paintStreaks(ctx, x0, y0, { angle, fill }) {
  const G = 70, L = 420, ca = Math.cos(angle), sa = Math.sin(angle);
  ctx.lineCap = "round";
  for (let gy = Math.floor((y0 - L) / G); gy <= Math.floor((y0 + CHUNK + L) / G); gy++)
    for (let gx = Math.floor((x0 - L) / G); gx <= Math.floor((x0 + CHUNK + L) / G); gx++) {
      if (hash2(91, gx, gy) > fill) continue;
      const sx = (gx + hash2(92, gx, gy)) * G, sy = (gy + hash2(93, gx, gy)) * G;
      const len = 160 + (L - 160) * hash2(94, gx, gy), light = hash2(95, gx, gy) < 0.5, w = 6 + 22 * hash2(96, gx, gy);
      const ex = sx + ca * len, ey = sy + sa * len;
      if (Math.max(sx, ex) + w < x0 || Math.min(sx, ex) - w > x0 + CHUNK || Math.max(sy, ey) + w < y0 || Math.min(sy, ey) - w > y0 + CHUNK) continue;
      // Broad and faint, a wider haze around a narrower core: scoured, not drawn.
      for (const [k, a] of [[1, 0.025], [0.4, 0.035]]) {
        ctx.strokeStyle = light ? `rgba(220,218,214,${a})` : `rgba(0,0,0,${a * 1.6})`;
        ctx.lineWidth = w * k;
        ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.stroke();
      }
    }
}

function OffscreenCanvasOr(w, h) {
  if (typeof OffscreenCanvas !== "undefined") return new OffscreenCanvas(w, h);
  const c = document.createElement("canvas"); c.width = w; c.height = h; return c;
}

/** An irregular round stone: n corners around (x, y), radius r, wobble from the seed. */
export function stonePath(ctx, x, y, r, v, n = 7) {
  ctx.beginPath();
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + v * 3;
    const rr = r * (0.75 + 0.35 * hash2(11, Math.floor(v * 1e6), i));
    const px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr * 0.85;
    i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
  }
  ctx.closePath();
}

function drawScenery(ctx, s, st) {
  const P = st.P, sc = st.scenery;
  if (s.kind === "boulder") {
    ctx.fillStyle = "rgba(0,0,0,.3)"; stonePath(ctx, s.x + s.r * 0.35, s.y + s.r * 0.45, s.r, s.v); ctx.fill();
    stonePath(ctx, s.x, s.y, s.r, s.v);
    const g = ctx.createLinearGradient(s.x - s.r, s.y - s.r, s.x + s.r, s.y + s.r);
    g.addColorStop(0, P.rockLight); g.addColorStop(0.55, P.rock); g.addColorStop(1, P.rockDark);
    ctx.fillStyle = g; ctx.fill();
    if (sc.frostCap) { ctx.fillStyle = "rgba(235,242,250,.55)"; stonePath(ctx, s.x - s.r * 0.15, s.y - s.r * 0.3, s.r * 0.5, s.v + 0.3, 5); ctx.fill(); }
  } else if (s.kind === "pebbles") {
    if (s.v > sc.pebbles) return;
    ctx.fillStyle = P.rockDark;
    for (let i = 0; i < 4; i++) {
      const a = s.v * 20 + i * 1.7, d = 3 + 5 * hash2(3, Math.floor(s.v * 1e5), i);
      const r = 1.2 + 1.2 * hash2(4, Math.floor(s.v * 1e5), i);
      ctx.beginPath(); ctx.arc(s.x + Math.cos(a) * d, s.y + Math.sin(a) * d, r, 0, Math.PI * 2); ctx.fill();
    }
  } else if (s.kind === "drift") {
    if (!sc.drift) return;
    ctx.fillStyle = "rgba(236,243,250,.35)";
    ctx.beginPath(); ctx.ellipse(s.x, s.y, 14 + 10 * s.v, 5 + 3 * s.v, -0.4, 0, Math.PI * 2); ctx.fill();
  } else if (s.kind === "crack") {
    ctx.strokeStyle = P.crack; ctx.lineWidth = 0.9;
    ctx.beginPath();
    let x = s.x, y = s.y;
    ctx.moveTo(x, y);
    for (let i = 0; i < 4; i++) { const a = s.v * 9 + i * 0.9 + hash2(5, Math.floor(s.v * 1e5), i); x += Math.cos(a) * 9; y += Math.sin(a) * 9; ctx.lineTo(x, y); }
    ctx.stroke();
  }
}
