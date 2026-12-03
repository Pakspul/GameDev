// Draws Skyloop's planes from their data (src/planes.js), top down, nose up, once per size, and keeps the
// pictures. A plane with a Blender picture in ART uses that picture instead; nothing else changes.
//
//   sprite(tier, px, look)  a canvas of px × px (device pixels) with the plane in the middle
//     look: "parked"  propellers still
//           "fly"     propellers as a blur (the game adds the spinning blades and the exhaust glow)
//           "shadow"  the outline only, in black, for the shadow on the ground
//           "locked"  the outline only, for planes not yet made (the shop's list)
//   engines(tier)           where the engines are, in units from the middle of the 100-unit box, mirrored
import { PLANES, ART } from "./planes.js";

const cache = new Map();
const images = {};
for (const [t, url] of Object.entries(ART)) {
  if (typeof Image === "undefined") break;
  const img = new Image();
  img.onload = () => { images[t] = img; for (const k of [...cache.keys()]) if (k.startsWith(t + "|")) cache.delete(k); };
  img.src = new URL("../" + url, import.meta.url).href;
}
/** True once the Blender picture of tier t is loaded (and used). */
export const hasArt = (t) => !!images[t];

export function sprite(tier, px, look = "parked") {
  px = Math.max(8, Math.round(px));
  const key = `${tier}|${px}|${look}`;
  let cv = cache.get(key);
  if (cv) return cv;
  if (cache.size > 400) cache.clear();
  cv = document.createElement("canvas");
  cv.width = cv.height = px;
  const ctx = cv.getContext("2d");
  if (look === "shadow" || look === "locked") {
    ctx.drawImage(sprite(tier, px, "parked"), 0, 0);
    ctx.globalCompositeOperation = "source-in";
    ctx.fillStyle = look === "shadow" ? "#000" : "#2b3542";
    ctx.fillRect(0, 0, px, px);
  } else if (images[tier]) {
    const img = images[tier], s = Math.min(px / img.width, px / img.height);
    ctx.drawImage(img, (px - img.width * s) / 2, (px - img.height * s) / 2, img.width * s, img.height * s);
  } else {
    const p = PLANES[tier], k = (px / 100) * (p.scale || 1);
    ctx.translate(px / 2, px / 2);
    ctx.scale(k, k);
    ctx.translate(0, -50);
    drawPlane(ctx, p, look === "fly");
  }
  cache.set(key, cv);
  return cv;
}

export function engines(tier) {
  const p = PLANES[tier], s = p.scale || 1, out = [];
  for (const e of p.engines || []) {
    out.push({ x: e.x * s, y: (e.y - 50) * s, kind: e.kind, r: e.r * s });
    if (e.x) out.push({ x: -e.x * s, y: (e.y - 50) * s, kind: e.kind, r: e.r * s });
  }
  return out;
}

// ---- Drawing --------------------------------------------------------------------------------------------------
// In units: x from the middle line (right is +), y from the top of the box (the nose end).
function shade(ctx, hex, amt) {
  const n = parseInt(hex.slice(1), 16);
  const f = (c) => Math.max(0, Math.min(255, Math.round(amt >= 0 ? c + (255 - c) * amt : c * (1 + amt))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}
/** Light from the top left: lighter on the left, darker on the right. */
function paint(ctx, hex, x0 = -50, x1 = 50) {
  const g = ctx.createLinearGradient(x0, 0, x1, 0);
  g.addColorStop(0, shade(ctx, hex, 0.28));
  g.addColorStop(0.5, hex);
  g.addColorStop(1, shade(ctx, hex, -0.22));
  return g;
}
function path(ctx, pts) {
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.closePath();
}
const flip = (pts) => pts.map(([x, y]) => [-x, y]);
function fillOutline(ctx, fill, dark) {
  ctx.fillStyle = fill; ctx.fill();
  ctx.strokeStyle = dark; ctx.lineWidth = 1.4; ctx.globalAlpha *= 0.6; ctx.stroke(); ctx.globalAlpha /= 0.6;
}
function wingPts(w) {
  const h = w.span / 2, pts = [[0, w.y]];
  const back = [[0, w.y + w.root]];
  if (w.kink) {
    const a = w.kink.at, chord = w.root + (w.tip - w.root) * a, le = w.y + w.sweep * a * w.kink.sweep;
    pts.push([h * a, le]); back.unshift([h * a, le + chord]);
  }
  pts.push([h, w.y + w.sweep], [h, w.y + w.sweep + w.tip]);
  return pts.concat(back);
}
function wing(ctx, w, c, light = 0) {
  const r = wingPts(w);
  for (const side of [r, flip(r)]) {
    path(ctx, side);
    fillOutline(ctx, paint(ctx, light ? shade(ctx, c.main, light) : c.main), c.dark);
  }
}
function bodyPath(ctx, b, side) {
  const s = side, hw = b.w / 2, y0 = b.y0, y1 = b.y0 + b.len, tw = (b.tail ?? 3) / 2;
  const nose = b.nose === "point" ? 0.3 : b.nose === "blunt" ? 0.1 : 0.18;
  ctx.moveTo(0, y0);
  ctx.quadraticCurveTo(s * hw * (b.nose === "blunt" ? 1 : 0.9), y0 + (b.nose === "blunt" ? 0 : 1), s * hw, y0 + b.len * nose);
  ctx.lineTo(s * hw, y0 + b.len * 0.58);
  ctx.quadraticCurveTo(s * hw, y0 + b.len * 0.8, s * tw, y1);
  ctx.lineTo(0, y1);
}
function body(ctx, b, c) {
  ctx.beginPath();
  bodyPath(ctx, b, 1);
  ctx.closePath();
  ctx.moveTo(0, b.y0);
  bodyPath(ctx, b, -1);
  ctx.closePath();
  ctx.fillStyle = paint(ctx, c.main, -b.w / 2 - 2, b.w / 2 + 2);
  ctx.fill();
  ctx.beginPath();
  bodyPath(ctx, b, 1);
  ctx.lineTo(0, b.y0 + b.len);
  bodyPath(ctx, b, -1);
  ctx.strokeStyle = c.dark; ctx.lineWidth = 1.4; ctx.globalAlpha = 0.6; ctx.stroke(); ctx.globalAlpha = 1;
  // A soft highlight down the spine.
  ctx.strokeStyle = "rgba(255,255,255,.28)"; ctx.lineWidth = b.w * 0.18;
  ctx.beginPath(); ctx.moveTo(-b.w * 0.12, b.y0 + b.len * 0.12); ctx.lineTo(-b.w * 0.12, b.y0 + b.len * 0.85); ctx.stroke();
}
function clipBody(ctx, b) {
  ctx.beginPath(); bodyPath(ctx, b, 1); ctx.lineTo(0, b.y0 + b.len); bodyPath(ctx, b, -1); ctx.closePath(); ctx.clip();
}
function pod(ctx, x, y, len, w, fill, dark) {
  for (const sx of x ? [x, -x] : [0]) {
    ctx.beginPath();
    ctx.roundRect(sx - w / 2, y, w, len, w / 2);
    fillOutline(ctx, paint(ctx, fill, sx - w, sx + w), dark);
  }
}
function canopy(ctx, k, c) {
  ctx.beginPath();
  ctx.ellipse(0, k.y + k.len / 2, k.w / 2, k.len / 2, 0, 0, Math.PI * 2);
  const g = ctx.createLinearGradient(-k.w / 2, k.y, k.w / 2, k.y + k.len);
  g.addColorStop(0, "#ffffff"); g.addColorStop(0.35, c.glass); g.addColorStop(1, shade(ctx, c.glass, -0.45));
  ctx.fillStyle = g; ctx.fill();
  ctx.strokeStyle = c.dark; ctx.lineWidth = 1; ctx.globalAlpha = 0.7; ctx.stroke(); ctx.globalAlpha = 1;
}
function stripe(ctx, p) {
  const s = p.stripe, b = p.body, w = p.wing;
  if (!s) return;
  ctx.save();
  ctx.fillStyle = s.c; ctx.strokeStyle = s.c;
  if (s.kind === "tips" && w) {
    const r = wingPts(w);
    for (const side of [r, flip(r)]) {
      ctx.save(); path(ctx, side); ctx.clip();
      const h = w.span / 2, sx = side === r ? 1 : -1;
      ctx.fillRect(sx > 0 ? h * 0.78 : -h - 1, 0, h * 0.22 + 1, 100);
      ctx.restore();
    }
  } else if (b) {
    clipBody(ctx, b);
    if (s.kind === "band") ctx.fillRect(-30, b.y0 + b.len * 0.62, 60, 5);
    else if (s.kind === "nose") ctx.fillRect(-30, b.y0 - 1, 60, b.len * 0.13);
    else if (s.kind === "line") { ctx.lineWidth = 1.6; for (const x of [-b.w * 0.3, b.w * 0.3]) { ctx.beginPath(); ctx.moveTo(x, b.y0); ctx.lineTo(x, b.y0 + b.len); ctx.stroke(); } }
    else if (s.kind === "check") {
      const q = 3.2;
      for (let y = 0; y < 5; y++) for (let x = -4; x < 4; x++) if ((x + y) % 2 === 0) ctx.fillRect(x * q, b.y0 + y * q, q, q);
    }
  }
  ctx.restore();
}
function engine(ctx, e, c, spin) {
  for (const x of e.x ? [e.x, -e.x] : [0]) {
    if (e.kind === "jet") {
      ctx.beginPath(); ctx.arc(x, e.y, e.r, 0, Math.PI * 2);
      ctx.fillStyle = "#30343b"; ctx.fill();
      ctx.beginPath(); ctx.arc(x, e.y, e.r * 0.55, 0, Math.PI * 2); ctx.fillStyle = "#111"; ctx.fill();
      continue;
    }
    if (spin) {
      ctx.beginPath(); ctx.ellipse(x, e.y, e.r, e.kind === "rotor" ? e.r : e.r * 0.32, 0, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(230,236,244,.28)"; ctx.fill();
    } else {
      // Parked: the blades seen from above (a thin bar for a propeller, three long blades for a rotor).
      ctx.strokeStyle = "#2a2e35"; ctx.lineCap = "round";
      if (e.kind === "rotor") {
        ctx.lineWidth = 2.4;
        for (let k = 0; k < 3; k++) { const a = Math.PI / 6 + (k * Math.PI * 2) / 3; ctx.beginPath(); ctx.moveTo(x, e.y); ctx.lineTo(x + Math.cos(a) * e.r, e.y + Math.sin(a) * e.r); ctx.stroke(); }
      } else {
        ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(x - e.r, e.y); ctx.lineTo(x + e.r, e.y); ctx.stroke();
      }
    }
    ctx.beginPath(); ctx.arc(x, e.y, e.kind === "rotor" ? 2.6 : 2.2, 0, Math.PI * 2);
    ctx.fillStyle = c.accent; ctx.fill(); ctx.strokeStyle = c.dark; ctx.lineWidth = 0.8; ctx.stroke();
  }
}

function drawPlane(ctx, p, spin) {
  const c = p.c;
  ctx.lineJoin = "round";
  if (p.special === "flying") {
    wing(ctx, p.wing, c);
    stripe(ctx, p);
    // The middle hump and the engine humps.
    ctx.beginPath(); ctx.ellipse(0, 48, 9, 28, 0, 0, Math.PI * 2);
    fillOutline(ctx, paint(ctx, c.main, -12, 12), c.dark);
    pod(ctx, 8, 52, 20, 6, shade(ctx, c.main, 0.12), c.dark);
    canopy(ctx, p.canopy, c);
    for (const e of p.engines) engine(ctx, e, c, spin);
    return;
  }
  if (p.special === "saucer") {
    const b = p.body;
    ctx.beginPath(); ctx.ellipse(0, b.y0 + b.len / 2, b.w / 2 + 8, b.len / 2, 0, 0, Math.PI * 2);
    fillOutline(ctx, paint(ctx, c.main, -30, 30), c.dark);
    ctx.beginPath(); ctx.ellipse(0, b.y0 + b.len / 2 + 4, b.w / 2 + 3, b.len / 2 - 8, 0, 0, Math.PI * 2);
    ctx.strokeStyle = c.accent; ctx.lineWidth = 3.2; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(0, b.y0 + b.len / 2 + 2, b.w / 2 - 6, b.len / 2 - 18, 0, 0, Math.PI * 2);
    ctx.fillStyle = paint(ctx, shade(ctx, c.main, -0.06), -20, 20); ctx.fill();
    canopy(ctx, p.canopy, c);
    for (const e of p.engines) engine(ctx, e, c, spin);
    return;
  }
  if (p.wing2 && !p.wing2.top) wing(ctx, p.wing2, c, 0.05);
  // Floats and engine pods hang under the wing: drawn first, so the wing covers them.
  if (p.floats) {
    const f = p.floats;
    pod(ctx, f.x, f.y, f.len, f.w, f.engine ? "#aab2bd" : shade(ctx, c.main, 0.15), c.dark);
    if (f.more) pod(ctx, f.more, f.y + 7, f.len, f.w, "#aab2bd", c.dark);
  }
  if (p.wing) wing(ctx, p.wing, c);
  if (p.solar) {
    const w = p.wing, h = w.span / 2;
    ctx.fillStyle = "#1d3b8f";
    for (let x = 6; x < h - 3; x += 5) for (const sx of [1, -1]) ctx.fillRect(sx > 0 ? x : -x - 4, w.y + 2, 4, w.root - 4);
  }
  if (p.booms) pod(ctx, p.booms.x, p.booms.y, p.booms.len, p.booms.w, c.main, c.dark);
  if (p.tail) wing(ctx, p.tail, c, -0.04);
  if (p.ring) {
    ctx.beginPath(); ctx.arc(0, p.ring.y, p.ring.r, 0, Math.PI * 2);
    ctx.lineWidth = p.ring.w + 2.4; ctx.strokeStyle = c.dark; ctx.globalAlpha = 0.6; ctx.stroke(); ctx.globalAlpha = 1;
    ctx.lineWidth = p.ring.w; ctx.strokeStyle = paint(ctx, c.main, -p.ring.r, p.ring.r); ctx.stroke();
    ctx.lineWidth = 2; ctx.strokeStyle = c.accent; ctx.stroke();
  }
  if (p.body) body(ctx, p.body, c);
  stripe(ctx, p);
  if (p.fin && p.body) {
    const b = p.body;
    ctx.strokeStyle = shade(ctx, c.main, -0.35); ctx.lineWidth = 2.2; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(0, b.y0 + b.len * 0.78); ctx.lineTo(0, b.y0 + b.len - 1); ctx.stroke();
  }
  if (p.wing2 && p.wing2.top) wing(ctx, p.wing2, c, 0.08);
  if (p.canopy) canopy(ctx, p.canopy, c);
  for (const e of p.engines || []) engine(ctx, e, c, spin);
}
