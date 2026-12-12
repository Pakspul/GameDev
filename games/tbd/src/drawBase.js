// TBD: drawing what you build: the charging dock, solar panels, miners, the power links between them, and the build
// grid while you place something. Drawn in world coordinates by src/render.js, in the same palette as the rest.
import { SQ, BUILD, BUILD_R } from "./config.js";
import { footprint } from "./base.js";

const TAU = Math.PI * 2;
export const ORE_COLOR = { iron: "208,120,74", copper: "79,208,176" };

function box(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x, y, w, h, r) : ctx.rect(x, y, w, h); }
function shade(ctx, x, y, w, h) {
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, "rgba(255,255,255,.22)"); g.addColorStop(0.5, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(0,0,0,.35)");
  ctx.fillStyle = g; ctx.fill();
}

/** The power links: thin lines from each source to the machines it feeds, with a pulse running along them. */
export function drawLinks(ctx, links, time) {
  ctx.save();
  ctx.lineCap = "round";
  for (const [s, m] of links) {
    const a = centre(s), b = centre(m);
    ctx.strokeStyle = "rgba(127,232,255,.22)"; ctx.lineWidth = 2.2; ctx.setLineDash([]);
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    ctx.strokeStyle = "rgba(160,240,255,.6)"; ctx.lineWidth = 1.2; ctx.setLineDash([4, 14]); ctx.lineDashOffset = -time * 30;
    ctx.stroke();
  }
  ctx.restore();
}
export const centre = (b) => ({ x: (b.i + BUILD[b.type].w / 2) * SQ, y: (b.j + BUILD[b.type].h / 2) * SQ });

/**
 * One building. b: { type, i, j, ore, hopper }; on: powered (machines) or always true (sources).
 * lights: the frame's list of lights, to add to. ghost: drawn see-through while placing.
 */
export function drawBuilding(ctx, b, st, time, on, lights, ghost) {
  const P = st.P, d = BUILD[b.type], x0 = b.i * SQ, y0 = b.j * SQ, W = d.w * SQ, H = d.h * SQ, cx = x0 + W / 2, cy = y0 + H / 2;
  ctx.save();
  if (ghost) ctx.globalAlpha = 0.6;
  // A shadow under every building.
  const oct = (ox, oy) => { ctx.beginPath(); for (let k = 0; k < 8; k++) { const a = (k / 8) * TAU + Math.PI / 8, r = 58; k ? ctx.lineTo(cx + ox + Math.cos(a) * r, cy + oy + Math.sin(a) * r) : ctx.moveTo(cx + ox + Math.cos(a) * r, cy + oy + Math.sin(a) * r); } ctx.closePath(); };
  ctx.fillStyle = "rgba(0,0,0,.3)";
  if (b.type === "dock") oct(4, 6); else box(ctx, x0 + 8, y0 + 10, W - 12, H - 12, 8);
  ctx.fill();
  if (b.type === "dock") {
    // A plated pad with a charging ring in the middle, the salvaged solar cell on a mast at one corner, a beacon.
    oct(0, 0); ctx.fillStyle = P.metalDark; ctx.fill(); shade(ctx, x0, y0, W, H);
    ctx.strokeStyle = "rgba(0,0,0,.35)"; ctx.lineWidth = 1; ctx.beginPath();
    for (const k of [-1, 1]) { ctx.moveTo(cx + k * 20, cy - 50); ctx.lineTo(cx + k * 20, cy + 50); ctx.moveTo(cx - 50, cy + k * 20); ctx.lineTo(cx + 50, cy + k * 20); }
    ctx.stroke();
    const pulse = 0.6 + 0.4 * Math.sin(time * 2.4);
    ctx.beginPath(); ctx.arc(cx, cy, 24, 0, TAU); ctx.fillStyle = "#0b1420"; ctx.fill();
    ctx.strokeStyle = `rgba(127,232,255,${0.5 + 0.5 * pulse})`; ctx.lineWidth = 3; ctx.stroke();
    ctx.strokeStyle = "rgba(127,232,255,.25)"; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(cx, cy, 15, 0, TAU); ctx.stroke();
    for (let k = 0; k < 8; k++) { const a = (k / 8) * TAU + time * 0.6; ctx.fillStyle = `rgba(127,232,255,${0.3 + 0.7 * ((k + Math.floor(time * 4)) % 8 === 0)})`; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 44, cy + Math.sin(a) * 44, 2, 0, TAU); ctx.fill(); }
    // The salvaged cell on its mast (top left), tilted.
    ctx.save(); ctx.translate(x0 + 26, y0 + 24); ctx.rotate(-0.5);
    box(ctx, -18, -11, 36, 22, 2); ctx.fillStyle = "#1c2a44"; ctx.fill(); shade(ctx, -18, -11, 36, 22);
    ctx.strokeStyle = "rgba(140,180,230,.35)"; ctx.lineWidth = 0.8; ctx.beginPath();
    for (let k = -1; k <= 1; k++) { ctx.moveTo(k * 9, -11); ctx.lineTo(k * 9, 11); }
    ctx.moveTo(-18, 0); ctx.lineTo(18, 0); ctx.stroke();
    ctx.restore();
    const blink = (time % 1.8) < 0.25;
    ctx.fillStyle = blink ? P.warm : P.metalDark; ctx.beginPath(); ctx.arc(x0 + W - 18, y0 + 18, 3, 0, TAU); ctx.fill();
    if (!ghost) {
      lights.push({ x: cx, y: cy, r: d.light, c: "200,230,255", a: 0.95, wide: true });
      lights.push({ x: cx, y: cy, r: 70, c: "127,232,255", a: 0.6 * pulse });
      if (blink) lights.push({ x: x0 + W - 18, y: y0 + 18, r: 40, c: "255,170,90", a: 0.9 });
    }
  } else if (b.type === "solar") {
    // A panel on a post, tilted toward a sun you can't see.
    box(ctx, x0 + 6, y0 + 10, W - 12, H - 20, 3); ctx.fillStyle = "#1a2740"; ctx.fill(); shade(ctx, x0 + 6, y0 + 10, W - 12, H - 20);
    ctx.strokeStyle = "rgba(150,190,240,.35)"; ctx.lineWidth = 0.8; ctx.beginPath();
    for (let k = 1; k < 4; k++) { ctx.moveTo(x0 + 6 + (k * (W - 12)) / 4, y0 + 10); ctx.lineTo(x0 + 6 + (k * (W - 12)) / 4, y0 + H - 10); }
    ctx.moveTo(x0 + 6, cy); ctx.lineTo(x0 + W - 6, cy); ctx.stroke();
    ctx.strokeStyle = P.metal; ctx.lineWidth = 1.6; box(ctx, x0 + 6, y0 + 10, W - 12, H - 20, 3); ctx.stroke();
    // A glint sliding over it now and then.
    const g = (time * 0.25 + b.i * 0.13 + b.j * 0.07) % 1;
    if (g < 0.3) { ctx.fillStyle = `rgba(200,230,255,${0.25 * Math.sin((g / 0.3) * Math.PI)})`; ctx.fillRect(x0 + 6 + (W - 12) * (g / 0.3) - 4, y0 + 10, 8, H - 20); }
    if (!ghost) lights.push({ x: cx, y: cy, r: d.light, c: "150,190,255", a: 0.5 });
  } else if (b.type === "miner") {
    // A frame straddling the vein, a drill head turning in the middle while it has power, a hopper with the ore.
    const ore = ORE_COLOR[b.ore] || "200,200,200";
    box(ctx, x0 + 7, y0 + 7, W - 14, H - 14, 6); ctx.fillStyle = P.metalDark; ctx.fill(); shade(ctx, x0 + 7, y0 + 7, W - 14, H - 14);
    ctx.strokeStyle = P.metal; ctx.lineWidth = 2; ctx.stroke();
    const a = on ? time * 5 : 0.3;
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(a);
    ctx.fillStyle = P.metal; ctx.beginPath();
    for (let k = 0; k < 6; k++) { const r = k % 2 ? 9 : 16, aa = (k / 6) * TAU; k ? ctx.lineTo(Math.cos(aa) * r, Math.sin(aa) * r) : ctx.moveTo(Math.cos(aa) * r, Math.sin(aa) * r); }
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = P.metalDark; ctx.beginPath(); ctx.arc(0, 0, 5, 0, TAU); ctx.fill();
    ctx.restore();
    // The hopper, filling up.
    const f = Math.min(1, (b.hopper || 0) / d.hopper);
    box(ctx, x0 + W - 19, y0 + 11, 8, H - 22, 2); ctx.fillStyle = "rgba(0,0,0,.5)"; ctx.fill();
    if (f > 0) { box(ctx, x0 + W - 19, y0 + 11 + (H - 22) * (1 - f), 8, (H - 22) * f, 2); ctx.fillStyle = `rgb(${ore})`; ctx.fill(); }
    // Status: green while it runs, red and blinking without power.
    const lamp = on ? "#6dff9a" : (time % 1 < 0.5 ? "#ff4a4a" : P.metalDark);
    ctx.fillStyle = lamp; ctx.beginPath(); ctx.arc(x0 + 15, y0 + 15, 2.6, 0, TAU); ctx.fill();
    if (!ghost) {
      if (on) { lights.push({ x: cx, y: cy, r: d.light, c: "255,190,110", a: 0.7 }); lights.push({ x: x0 + 15, y: y0 + 15, r: 26, c: "109,255,154", a: 0.8 }); }
      else if (time % 1 < 0.5) lights.push({ x: x0 + 15, y: y0 + 15, r: 30, c: "255,60,60", a: 0.8 });
      // Dust where the drill bites.
      if (on) for (let k = 0; k < 3; k++) {
        const p = (time * 1.4 + k / 3) % 1, aa = k * 2.1 + time;
        ctx.fillStyle = `rgba(${ore},${0.5 * (1 - p)})`; ctx.beginPath(); ctx.arc(cx + Math.cos(aa) * (14 + 16 * p), cy + Math.sin(aa) * (14 + 16 * p), 1.6, 0, TAU); ctx.fill();
      }
    }
  }
  ctx.restore();
}

/**
 * While placing: the squares around the ghost (free ones outlined, vein squares in the colour of their ore, what you
 * can't build on in red), the reach around the hero, and the ghost itself, green where it fits and red where not.
 * p: { type, i, j, ok, squares, buildings, hero }
 */
export function drawGrid(ctx, p, st, time) {
  const R = 7, d = BUILD[p.type];
  const taken = new Set();
  for (const b of p.buildings) for (const [a, c] of footprint(b.type, b.i, b.j)) taken.add(a + "," + c);
  ctx.save();
  ctx.lineWidth = 1;
  for (let j = p.j - R; j <= p.j + R; j++) for (let i = p.i - R; i <= p.i + R; i++) {
    const k = Math.hypot(i - p.i, j - p.j) / R;
    if (k > 1 || taken.has(i + "," + j)) continue;
    const s = p.squares.at(i, j), fade = 1 - k * k, x = i * SQ, y = j * SQ;
    if (s.kind === "free") {
      ctx.strokeStyle = `rgba(230,240,255,${0.16 * fade})`; ctx.strokeRect(x + 1.5, y + 1.5, SQ - 3, SQ - 3);
    } else if (s.kind === "ore") {
      ctx.fillStyle = `rgba(${ORE_COLOR[s.ore]},${(d.on === "ore" ? 0.3 : 0.12) * fade})`; ctx.fillRect(x + 1.5, y + 1.5, SQ - 3, SQ - 3);
      ctx.strokeStyle = `rgba(${ORE_COLOR[s.ore]},${0.6 * fade})`; ctx.strokeRect(x + 1.5, y + 1.5, SQ - 3, SQ - 3);
    } else {
      ctx.fillStyle = `rgba(255,80,80,${0.1 * fade})`; ctx.fillRect(x + 1.5, y + 1.5, SQ - 3, SQ - 3);
      ctx.strokeStyle = `rgba(255,90,90,${0.18 * fade})`; ctx.beginPath(); ctx.moveTo(x + 12, y + 12); ctx.lineTo(x + SQ - 12, y + SQ - 12); ctx.moveTo(x + SQ - 12, y + 12); ctx.lineTo(x + 12, y + SQ - 12); ctx.stroke();
    }
  }
  // How far the hero reaches.
  ctx.strokeStyle = "rgba(127,232,255,.35)"; ctx.setLineDash([10, 8]); ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.arc(p.hero.x, p.hero.y, BUILD_R, 0, TAU); ctx.stroke(); ctx.setLineDash([]);
  // The ghost.
  const W = d.w * SQ, H = d.h * SQ, x = p.i * SQ, y = p.j * SQ, col = p.ok ? "110,255,170" : "255,90,90";
  drawBuilding(ctx, { type: p.type, i: p.i, j: p.j, ore: p.ore, hopper: 0 }, st, time, p.ok, [], true);
  ctx.fillStyle = `rgba(${col},${0.16 + 0.06 * Math.sin(time * 5)})`; ctx.fillRect(x, y, W, H);
  ctx.strokeStyle = `rgba(${col},.95)`; ctx.lineWidth = 2.5; ctx.strokeRect(x + 1, y + 1, W - 2, H - 2);
  ctx.restore();
}
