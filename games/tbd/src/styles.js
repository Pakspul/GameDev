// TBD's four art styles, to choose from while the game is young. Each style has a palette and a mode:
//   painted  Frost:  shaded terrain, soft shadows and highlights, snow in the air, coloured light
//   flat     Atlas:  flat map colours in height bands, clean outlines (the "Google Maps" direction)
//   pixel    Pixel:  the whole scene at 2 wu per pixel, dithered shading, dark pixel outlines, hard light
//   line     Signal: the robot's own sensors: contour lines on black, things as outlines
// This file paints the ground of a chunk once per style (the renderer caches it). Things, the hero and the light
// are drawn every frame in src/render.js, with the same palette.
import { CHUNK, SAMPLE, N, T, hash2, LAKE, ROCK, RIDGE, FLOOR } from "./world.js";

const rgb = (hex) => [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];

export const STYLES = {
  frost: {
    id: "frost", mode: "painted", ppw: 2, snow: 70,
    bg: "#1a2230",
    ground: { [T.ICE]: rgb("#7fa6c4"), [T.FROST]: rgb("#a9b6c6"), [T.ROCK]: rgb("#5d6570"), [T.RIDGE]: rgb("#7a828e"), [T.DUST]: rgb("#6e6a70") },
    dark: { color: "8,12,24", near: 0.8, far: 0.965 }, glow: 0.55,
    P: {
      rock: "#5a616b", rockLight: "#8a929c", rockDark: "#2c3038", snow: "#dfe8f2", crack: "rgba(30,50,80,.45)",
      metal: "#8c96a3", metalLight: "#c3ccd6", metalDark: "#3e454f", rust: "#9a5a3a", copper: "#4fae98",
      crystal: "#b58cff", warm: "#ffb35c", teal: "#5ff2d0", red: "#ff4a4a", amber: "#ffbe3d",
      nest: "#2a1e2c", cave: "#06070b", outline: "rgba(0,0,0,0)", hero: "#d7dde6", heroDark: "#59616d", visor: "#7fe8ff",
      scan: "127,232,255",
    },
  },
  atlas: {
    id: "atlas", mode: "flat", ppw: 2, snow: 0,
    bg: "#2c3440",
    ground: { [T.ICE]: rgb("#8fb9d8"), [T.FROST]: rgb("#c9d1da"), [T.ROCK]: rgb("#9aa0a8"), [T.RIDGE]: rgb("#aeb3ba"), [T.DUST]: rgb("#b3aba0") },
    edge: rgb("#5c6672"),
    dark: { color: "18,24,38", near: 0.72, far: 0.93 }, glow: 0.3,
    P: {
      rock: "#868c95", rockLight: "#a9afb7", rockDark: "#5f656d", snow: "#eef2f6", crack: "rgba(70,110,150,.5)",
      metal: "#a4adb8", metalLight: "#c8cfd7", metalDark: "#6b7480", rust: "#c0764d", copper: "#4dbd9f",
      crystal: "#a77bff", warm: "#ff9f43", teal: "#2ed3b0", red: "#ef4b4b", amber: "#f5b428",
      nest: "#4b3a50", cave: "#202630", outline: "#3a424d", hero: "#f4f6f9", heroDark: "#3a424d", visor: "#2fb8e6",
      scan: "47,184,230",
    },
  },
  pixel: {
    id: "pixel", mode: "pixel", ppw: 0.5, snow: 45,
    bg: "#141a29",
    ground: { [T.ICE]: rgb("#5d8db5"), [T.FROST]: rgb("#94a3b8"), [T.ROCK]: rgb("#555b6e"), [T.RIDGE]: rgb("#6c7288"), [T.DUST]: rgb("#6b5f6e") },
    dark: { color: "10,10,26", near: 0.8, far: 0.97 }, glow: 0.6,
    P: {
      rock: "#555b6e", rockLight: "#8b93a7", rockDark: "#2b2e3d", snow: "#e6eef7", crack: "#3b5f86",
      metal: "#8b93a7", metalLight: "#c2c9d6", metalDark: "#3d4152", rust: "#a65e3e", copper: "#3fa88a",
      crystal: "#c08cff", warm: "#ffa14a", teal: "#4ff0c8", red: "#ff4d4d", amber: "#ffc23d",
      nest: "#2b1d33", cave: "#07060d", outline: "#141223", hero: "#dfe4ec", heroDark: "#4a5061", visor: "#6fe6ff",
      scan: "111,230,255",
    },
  },
  signal: {
    id: "signal", mode: "line", ppw: 2, snow: 0,
    bg: "#020709",
    line: "#43f5b0",
    dark: { color: "1,6,8", near: 0.62, far: 0.9 }, glow: 0.35,
    P: {
      rock: "#2a8f6c", rockLight: "#43f5b0", rockDark: "#1b5c46", snow: "#43f5b0", crack: "#2aa7c9",
      metal: "#8ffcd2", metalLight: "#8ffcd2", metalDark: "#2a8f6c", rust: "#ffb15e", copper: "#5ee8ff",
      crystal: "#c79bff", warm: "#ffb15e", teal: "#5ff2d0", red: "#ff5e6e", amber: "#ffd15e",
      nest: "#ff5e6e", cave: "#2a8f6c", outline: "#43f5b0", hero: "#e8fff6", heroDark: "#43f5b0", visor: "#ffffff",
      scan: "67,245,176",
    },
  },
};
export const STYLE_IDS = Object.keys(STYLES);

/** 0 below the level, 1 above it, a smooth step of the given width in between. */
function band(v, level, w) { const t = Math.min(1, Math.max(0, (v - level) / w + 0.5)); return t * t * (3 - 2 * t); }

/** Contour lines (marching squares) of a field of (N+1)² samples at one level, on a chunk canvas (k pixels per wu). */
function contour(ctx, val, level, k, step, style, width) {
  const S = N + 1;
  ctx.strokeStyle = style; ctx.lineWidth = width; ctx.lineCap = "round"; ctx.beginPath();
  for (let j = 0; j < N; j += step) for (let i = 0; i < N; i += step) {
    const a = val[j * S + i], b = val[j * S + i + step], c = val[(j + step) * S + i + step], d = val[(j + step) * S + i];
    const idx = (a > level ? 8 : 0) | (b > level ? 4 : 0) | (c > level ? 2 : 0) | (d > level ? 1 : 0);
    if (idx === 0 || idx === 15) continue;
    const cx = i * SAMPLE * k, cy = j * SAMPLE * k, sz = step * SAMPLE * k;
    const t = (p, q) => (level - p) / (q - p || 1e-6);
    const top = [cx + sz * t(a, b), cy], right = [cx + sz, cy + sz * t(b, c)], bottom = [cx + sz * t(d, c), cy + sz], left = [cx, cy + sz * t(a, d)];
    const seg = (p, q) => { ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); };
    switch (idx) {
      case 1: case 14: seg(left, bottom); break;
      case 2: case 13: seg(bottom, right); break;
      case 3: case 12: seg(left, right); break;
      case 4: case 11: seg(top, right); break;
      case 6: case 9: seg(top, bottom); break;
      case 7: case 8: seg(left, top); break;
      case 5: seg(left, top); seg(bottom, right); break;
      case 10: seg(top, right); seg(left, bottom); break;
    }
  }
  ctx.stroke();
}

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((n) => n / 16 - 0.5);

/** Paint the ground of one chunk on a canvas of CHUNK × style.ppw pixels. */
export function paintGround(canvas, chunk, st) {
  const ctx = canvas.getContext("2d");
  const S = N + 1;
  const { h, shade, cls, x0, y0 } = chunk;
  if (st.mode === "line") return paintSignal(ctx, chunk, st);
  if (st.mode === "pixel") {
    // One pixel per sample: shade in three steps with ordered dithering.
    const img = ctx.createImageData(N, N);
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = j * S + i, c = st.ground[cls[k]];
      const s = shade[k] + BAYER[(j & 3) * 4 + (i & 3)] * 0.35;
      const f = s < 0.38 ? 0.72 : s > 0.7 ? 1.18 : 0.95;
      const o = (j * N + i) * 4;
      img.data[o] = Math.min(255, c[0] * f); img.data[o + 1] = Math.min(255, c[1] * f); img.data[o + 2] = Math.min(255, c[2] * f); img.data[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  } else {
    // Colours blend across a narrow band where the terrain changes, so edges come out smooth when scaled up.
    const img = new ImageData(S, S);
    const { lake, rock, rg, floor } = chunk.f;
    const soft = st.mode === "painted" ? 1 : 0.35;
    const G = st.ground;
    for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
      const k = j * S + i;
      const wK = band(rock[k], ROCK, 0.006 * soft), wR = band(rg[k], RIDGE, 0.006 * soft), wD = band(floor[k], FLOOR, 0.04 * soft), wI = band(-lake[k], -LAKE, 0.004 * soft);
      let r = G[T.FROST][0], g = G[T.FROST][1], b = G[T.FROST][2];
      for (const [w, c] of [[wK, G[T.ROCK]], [wR, G[T.RIDGE]], [wD, G[T.DUST]], [wI, G[T.ICE]]]) if (w > 0) { r += (c[0] - r) * w; g += (c[1] - g) * w; b += (c[2] - b) * w; }
      if (st.mode === "painted") {
        const f = 0.62 + 0.7 * shade[k];
        const n = (hash2(7, (x0 >> 1) + i, (y0 >> 1) + j) - 0.5) * 16; // grain
        r = r * f + n; g = g * f + n; b = b * f + n * 1.2;
      } else {
        // Atlas: flat colour, a slightly darker band every other height step (outlines come after, as lines).
        const bnd = Math.floor(h[k] * 16) % 2 ? 0.95 : 1;
        r *= bnd; g *= bnd; b *= bnd;
      }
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
    if (st.mode === "flat") {
      // Clean outlines where the terrain changes.
      const k = st.ppw, e = `rgb(${st.edge.join(",")})`;
      contour(ctx, chunk.f.lake, LAKE, k, 1, "rgba(60,100,140,.9)", 1.6);
      contour(ctx, chunk.f.rock, ROCK, k, 1, e, 1.1);
      contour(ctx, chunk.f.rg, RIDGE, k, 1, e, 1.1);
      contour(ctx, chunk.f.floor, FLOOR, k, 1, e, 1.1);
    }
  }
  // Scenery, in world coordinates.
  ctx.setTransform(st.ppw, 0, 0, st.ppw, -x0 * st.ppw, -y0 * st.ppw);
  for (const s of chunk.scenery) drawScenery(ctx, s, st);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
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
  const P = st.P, m = st.mode;
  if (s.kind === "boulder") {
    if (m === "painted") {
      ctx.fillStyle = "rgba(0,0,0,.3)"; stonePath(ctx, s.x + s.r * 0.35, s.y + s.r * 0.45, s.r, s.v); ctx.fill();
      stonePath(ctx, s.x, s.y, s.r, s.v);
      const g = ctx.createLinearGradient(s.x - s.r, s.y - s.r, s.x + s.r, s.y + s.r);
      g.addColorStop(0, P.rockLight); g.addColorStop(0.55, P.rock); g.addColorStop(1, P.rockDark);
      ctx.fillStyle = g; ctx.fill();
      ctx.fillStyle = "rgba(235,242,250,.55)"; stonePath(ctx, s.x - s.r * 0.15, s.y - s.r * 0.3, s.r * 0.5, s.v + 0.3, 5); ctx.fill(); // frost cap
    } else if (m === "flat") {
      stonePath(ctx, s.x, s.y, s.r, s.v); ctx.fillStyle = P.rock; ctx.fill(); ctx.strokeStyle = P.outline; ctx.lineWidth = 1; ctx.stroke();
    } else if (m === "pixel") {
      stonePath(ctx, s.x, s.y, s.r, s.v, 5); ctx.fillStyle = P.rock; ctx.fill(); ctx.strokeStyle = P.outline; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = P.rockLight; ctx.fillRect(s.x - s.r * 0.5, s.y - s.r * 0.5, 2, 2);
    } else {
      stonePath(ctx, s.x, s.y, s.r, s.v, 6); ctx.strokeStyle = P.rock; ctx.lineWidth = 1; ctx.stroke();
    }
  } else if (s.kind === "pebbles") {
    ctx.fillStyle = m === "line" ? P.rockDark : P.rockDark;
    for (let i = 0; i < 4; i++) {
      const a = s.v * 20 + i * 1.7, d = 3 + 5 * hash2(3, Math.floor(s.v * 1e5), i);
      const r = m === "pixel" ? 2 : 1.2 + 1.2 * hash2(4, Math.floor(s.v * 1e5), i);
      if (m === "line") { ctx.fillRect(s.x + Math.cos(a) * d, s.y + Math.sin(a) * d, 1.2, 1.2); continue; }
      ctx.beginPath(); ctx.arc(s.x + Math.cos(a) * d, s.y + Math.sin(a) * d, r, 0, Math.PI * 2); ctx.fill();
    }
  } else if (s.kind === "drift") {
    if (m === "line") return;
    ctx.fillStyle = m === "painted" ? "rgba(236,243,250,.35)" : m === "flat" ? "rgba(255,255,255,.35)" : P.snow;
    ctx.beginPath(); ctx.ellipse(s.x, s.y, 14 + 10 * s.v, 5 + 3 * s.v, -0.4, 0, Math.PI * 2); ctx.fill();
  } else if (s.kind === "crack") {
    ctx.strokeStyle = P.crack; ctx.lineWidth = m === "pixel" ? 2 : 0.9;
    ctx.beginPath();
    let x = s.x, y = s.y;
    ctx.moveTo(x, y);
    for (let i = 0; i < 4; i++) { const a = s.v * 9 + i * 0.9 + hash2(5, Math.floor(s.v * 1e5), i); x += Math.cos(a) * 9; y += Math.sin(a) * 9; ctx.lineTo(x, y); }
    ctx.stroke();
  }
}

/** Signal: dark ground with contour lines from the height field (marching squares) and the shores of frozen lakes. */
function paintSignal(ctx, chunk, st) {
  const { h, x0, y0 } = chunk, k = st.ppw;
  ctx.fillStyle = st.bg; ctx.fillRect(0, 0, CHUNK * k, CHUNK * k);
  // A faint dot grid every 32 wu.
  ctx.fillStyle = "rgba(67,245,176,.18)";
  for (let y = 0; y < CHUNK; y += 32) for (let x = 0; x < CHUNK; x += 32) ctx.fillRect(x * k, y * k, 1.5, 1.5);
  for (let lv = 0.1; lv < 1.2; lv += 0.035) {
    const major = Math.round(lv / 0.035) % 4 === 0;
    contour(ctx, h, lv, k, 2, major ? "rgba(67,245,176,.6)" : "rgba(67,245,176,.28)", major ? 1.6 : 1);
  }
  contour(ctx, chunk.f.lake, LAKE, k, 1, "rgba(94,232,255,.85)", 2);
  contour(ctx, chunk.f.rg, RIDGE, k, 2, "rgba(67,245,176,.5)", 1.2);
  ctx.setTransform(k, 0, 0, k, -x0 * k, -y0 * k);
  for (const s of chunk.scenery) drawScenery(ctx, s, st);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}
