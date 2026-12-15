// TBD: drawing what you build: every building, the power links between them, the drones of the drone hubs, the
// reach of bases and hubs, and the build grid while you place something. Drawn in world coordinates by
// src/render.js, in the same palette as the rest.
import { SQ, BUILD, BUILD_R } from "./config.js";
import { footprint } from "./base.js";

const TAU = Math.PI * 2;
export const ORE_COLOR = { iron: "208,120,74", copper: "79,208,176" };
/** A colour per item: cargo boxes on drones, chips, the storage. */
export const ITEM_COLOR = {
  scrap: "160,168,178", cell: "127,178,255", core: "255,74,106", iron: "208,120,74", copper: "79,208,176",
  ironbar: "196,204,216", copperbar: "232,140,88", plate: "150,176,204", wire: "245,178,80", circuit: "110,230,140",
  frame: "170,170,190", drone: "127,232,255",
};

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
 * One building. b: { type, i, j, ore, hopper, busy, … }; power: how much power it has, 0..1 (sources: 1).
 * lights: the frame's list of lights, to add to. ghost: drawn see-through while placing.
 */
export function drawBuilding(ctx, b, st, time, power, lights, ghost) {
  const P = st.P, d = BUILD[b.type], x0 = b.i * SQ, y0 = b.j * SQ, W = d.w * SQ, H = d.h * SQ, cx = x0 + W / 2, cy = y0 + H / 2;
  const on = power > 0, work = on && (b.type === "miner" || !!b.busy), spin = time * (0.3 + 0.7 * power);
  if (!["dock", "solar", "miner"].includes(b.type)) { drawMore(ctx, b, st, time, power, lights, ghost, { P, d, x0, y0, W, H, cx, cy, on, work, spin }); return; }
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
    const a = on ? spin * 5 : 0.3;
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
    lamp(ctx, x0 + 15, y0 + 15, power, time, lights, ghost);
    if (!ghost) {
      if (on) lights.push({ x: cx, y: cy, r: d.light, c: "255,190,110", a: 0.7 });
      // Dust where the drill bites.
      if (on) for (let k = 0; k < 3; k++) {
        const p = (time * 1.4 + k / 3) % 1, aa = k * 2.1 + time;
        ctx.fillStyle = `rgba(${ore},${0.5 * (1 - p)})`; ctx.beginPath(); ctx.arc(cx + Math.cos(aa) * (14 + 16 * p), cy + Math.sin(aa) * (14 + 16 * p), 1.6, 0, TAU); ctx.fill();
      }
    }
  }
  ctx.restore();
}

/** A status lamp: green with full power, amber when the grid is short, blinking red without power. */
function lamp(ctx, x, y, power, time, lights, ghost) {
  const blink = time % 1 < 0.5;
  const col = power >= 1 ? "#6dff9a" : power > 0 ? "#ffc04a" : blink ? "#ff4a4a" : "#333";
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 2.6, 0, TAU); ctx.fill();
  if (ghost) return;
  if (power >= 1) lights.push({ x, y, r: 26, c: "109,255,154", a: 0.8 });
  else if (power > 0) lights.push({ x, y, r: 26, c: "255,190,70", a: 0.8 });
  else if (blink) lights.push({ x, y, r: 30, c: "255,60,60", a: 0.8 });
}

/** A plated base for a building, with a shadow and a soft highlight. */
function plinth(ctx, P, x, y, w, h, r = 7, fill) {
  ctx.fillStyle = "rgba(0,0,0,.3)"; box(ctx, x + 4, y + 6, w, h, r); ctx.fill();
  box(ctx, x, y, w, h, r); ctx.fillStyle = fill || P.metalDark; ctx.fill(); shade(ctx, x, y, w, h);
  ctx.strokeStyle = "rgba(255,255,255,.08)"; ctx.lineWidth = 1; ctx.stroke();
}

/** The buildings of the first factory and the bases: storage, portal, fabricator, thermal tap, pylon, smelter, press,
 *  assembler, research center, drone hub. */
function drawMore(ctx, b, st, time, power, lights, ghost, g) {
  const { P, d, x0, y0, W, H, cx, cy, on, work, spin } = g;
  ctx.save();
  if (ghost) ctx.globalAlpha = 0.6;
  const L = (x, y, r, c, a) => { if (!ghost) lights.push({ x, y, r, c, a }); };
  switch (b.type) {
    case "storage": {
      // Crates on a pallet, filling up as it holds more.
      plinth(ctx, P, x0 + 5, y0 + 5, W - 10, H - 10, 5);
      const n = Math.min(4, Math.ceil(((b.fill || 0)) * 4));
      for (let k = 0; k < 4; k++) {
        const bx = x0 + 10 + (k % 2) * 23, by = y0 + 10 + Math.floor(k / 2) * 23;
        box(ctx, bx, by, 21, 21, 3); ctx.fillStyle = k < n ? "#6b5a3e" : "rgba(255,255,255,.05)"; ctx.fill();
        if (k < n) { shade(ctx, bx, by, 21, 21); ctx.strokeStyle = "rgba(0,0,0,.4)"; ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + 21, by + 21); ctx.moveTo(bx + 21, by); ctx.lineTo(bx, by + 21); ctx.stroke(); }
      }
      L(cx, cy, d.light, "255,220,170", 0.4);
      break;
    }
    case "portal": {
      // A ring standing on a plate; a swirl of light inside while it has power.
      const oct = () => { ctx.beginPath(); for (let k = 0; k < 8; k++) { const a = (k / 8) * TAU + Math.PI / 8, r = 58; k ? ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : ctx.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } ctx.closePath(); };
      ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.save(); ctx.translate(4, 6); oct(); ctx.fill(); ctx.restore();
      oct(); ctx.fillStyle = P.metalDark; ctx.fill(); shade(ctx, x0, y0, W, H);
      ctx.lineWidth = 7; ctx.strokeStyle = P.metal; ctx.beginPath(); ctx.arc(cx, cy, 38, 0, TAU); ctx.stroke();
      ctx.lineWidth = 2; ctx.strokeStyle = "rgba(0,0,0,.4)"; ctx.beginPath(); ctx.arc(cx, cy, 34, 0, TAU); ctx.stroke();
      for (let k = 0; k < 6; k++) { const a = (k / 6) * TAU; ctx.fillStyle = on ? "#b48cff" : P.metalDark; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 38, cy + Math.sin(a) * 38, 2.6, 0, TAU); ctx.fill(); }
      if (on) {
        const g2 = ctx.createRadialGradient(cx, cy, 2, cx, cy, 33);
        g2.addColorStop(0, "rgba(230,215,255,.95)"); g2.addColorStop(0.5, "rgba(160,110,255,.55)"); g2.addColorStop(1, "rgba(90,40,200,.1)");
        ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(cx, cy, 33, 0, TAU); ctx.fill();
        ctx.strokeStyle = "rgba(240,230,255,.6)"; ctx.lineWidth = 1.5;
        for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.arc(cx, cy, 10 + k * 8, spin * (1.5 + k) + k, spin * (1.5 + k) + k + 2.2); ctx.stroke(); }
        L(cx, cy, d.light, "180,140,255", 0.9);
      }
      if (b.name && !ghost) {
        ctx.font = "700 13px system-ui, sans-serif"; ctx.textAlign = "center";
        const w = ctx.measureText(b.name).width + 12;
        ctx.fillStyle = "rgba(5,8,16,.7)"; box(ctx, cx - w / 2, y0 - 22, w, 18, 6); ctx.fill();
        ctx.fillStyle = "#e2d4ff"; ctx.fillText(b.name, cx, y0 - 9);
      }
      lamp(ctx, x0 + 14, y0 + 14, power, time, lights, ghost);
      break;
    }
    case "fab": {
      // The quantum fabricator: a dark block with a glowing core held in three arms.
      plinth(ctx, P, x0 + 6, y0 + 6, W - 12, H - 12, 12, "#20202a");
      ctx.strokeStyle = P.metal; ctx.lineWidth = 3;
      for (let k = 0; k < 3; k++) { const a = (k / 3) * TAU + spin * 0.4; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 40, cy + Math.sin(a) * 40); ctx.lineTo(cx + Math.cos(a) * 18, cy + Math.sin(a) * 18); ctx.stroke(); }
      const p = on ? 0.6 + 0.4 * Math.sin(time * 3) : 0.15;
      const g2 = ctx.createRadialGradient(cx, cy, 1, cx, cy, 16); g2.addColorStop(0, `rgba(255,255,255,${p})`); g2.addColorStop(0.5, `rgba(127,232,255,${p})`); g2.addColorStop(1, "rgba(80,120,255,0)");
      ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(cx, cy, 16, 0, TAU); ctx.fill();
      if (on) L(cx, cy, d.light, "127,232,255", 0.7);
      lamp(ctx, x0 + 16, y0 + 16, power, time, lights, ghost);
      break;
    }
    case "thermal": {
      // A cap over the vent with a pipe ring; it glows and puffs steam.
      ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.beginPath(); ctx.arc(cx + 3, cy + 5, 27, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.arc(cx, cy, 27, 0, TAU); ctx.fillStyle = P.metalDark; ctx.fill(); shade(ctx, x0, y0, W, H);
      ctx.strokeStyle = P.metal; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(cx, cy, 20, 0, TAU); ctx.stroke();
      const g2 = ctx.createRadialGradient(cx, cy, 1, cx, cy, 12); g2.addColorStop(0, "#ffe2a0"); g2.addColorStop(0.5, P.warm); g2.addColorStop(1, "#3a1608");
      ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(cx, cy, 12, 0, TAU); ctx.fill();
      for (let k = 0; k < 3; k++) { const q = (time * 0.4 + k / 3) % 1; ctx.fillStyle = `rgba(230,236,245,${0.25 * (1 - q)})`; ctx.beginPath(); ctx.arc(cx + Math.sin(time + k) * 5 * q, cy - q * 40, 4 + q * 9, 0, TAU); ctx.fill(); }
      L(cx, cy, d.light, "255,150,70", 0.9);
      break;
    }
    case "pylon": {
      // A mast with a light on top: it carries power far.
      ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.beginPath(); ctx.ellipse(cx + 4, cy + 6, 12, 8, 0, 0, TAU); ctx.fill();
      ctx.strokeStyle = P.metal; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(cx - 10, cy + 10); ctx.lineTo(cx, cy - 12); ctx.lineTo(cx + 10, cy + 10); ctx.moveTo(cx - 6, cy + 2); ctx.lineTo(cx + 6, cy + 2); ctx.stroke();
      ctx.fillStyle = "#7fe8ff"; ctx.beginPath(); ctx.arc(cx, cy - 12, 3, 0, TAU); ctx.fill();
      L(cx, cy - 12, 40, "127,232,255", 0.6 + 0.3 * Math.sin(time * 2 + b.i));
      break;
    }
    case "smelter": {
      // A furnace: a squat block, a chimney and a mouth that glows while it works.
      plinth(ctx, P, x0 + 6, y0 + 8, W - 12, H - 14, 9);
      box(ctx, x0 + 18, y0 + 20, W - 36, H - 46, 6); ctx.fillStyle = "#2a1c16"; ctx.fill();
      const heat = work ? 0.7 + 0.3 * Math.sin(time * 7) : 0.12;
      const g2 = ctx.createLinearGradient(0, y0 + 20, 0, y0 + H - 26); g2.addColorStop(0, `rgba(255,120,40,${heat * 0.4})`); g2.addColorStop(1, `rgba(255,220,120,${heat})`);
      ctx.fillStyle = g2; box(ctx, x0 + 24, y0 + 40, W - 48, H - 72, 4); ctx.fill();
      box(ctx, x0 + W - 32, y0 + 2, 16, 22, 3); ctx.fillStyle = P.metal; ctx.fill(); shade(ctx, x0 + W - 32, y0 + 2, 16, 22);
      if (work) for (let k = 0; k < 3; k++) { const q = (time * 0.5 + k / 3) % 1; ctx.fillStyle = `rgba(80,80,90,${0.35 * (1 - q)})`; ctx.beginPath(); ctx.arc(x0 + W - 24 + q * 8, y0 - q * 30, 4 + q * 8, 0, TAU); ctx.fill(); }
      if (work) L(cx, cy + 6, d.light, "255,140,60", 0.9);
      cargo(ctx, b, x0 + 10, y0 + H - 18);
      lamp(ctx, x0 + 14, y0 + 16, power, time, lights, ghost);
      break;
    }
    case "press": {
      // A press: a frame with a stamp that goes up and down while it works.
      plinth(ctx, P, x0 + 6, y0 + 6, W - 12, H - 12, 8);
      ctx.fillStyle = "#151a22"; box(ctx, x0 + 22, y0 + 22, W - 44, H - 44, 4); ctx.fill();
      const up = work ? Math.abs(Math.sin(time * 4)) : 0.8;
      ctx.fillStyle = P.metal; box(ctx, x0 + 26, y0 + 26 + up * 10, W - 52, H - 62, 4); ctx.fill(); shade(ctx, x0 + 26, y0 + 26, W - 52, H - 62);
      ctx.strokeStyle = P.metal; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x0 + 16, y0 + 14); ctx.lineTo(x0 + 16, y0 + H - 14); ctx.moveTo(x0 + W - 16, y0 + 14); ctx.lineTo(x0 + W - 16, y0 + H - 14); ctx.stroke();
      if (work && up < 0.15) L(cx, cy, 60, "255,240,200", 0.7);
      cargo(ctx, b, x0 + 10, y0 + H - 18);
      lamp(ctx, x0 + 14, y0 + 14, power, time, lights, ghost);
      break;
    }
    case "assembler": {
      // Two arms over a work plate, turning while it works.
      plinth(ctx, P, x0 + 6, y0 + 6, W - 12, H - 12, 10, "#22303c");
      ctx.fillStyle = "#0e151d"; ctx.beginPath(); ctx.arc(cx, cy, 20, 0, TAU); ctx.fill();
      for (let k = 0; k < 2; k++) {
        const a = (work ? spin * 2.2 : 0.6) + k * Math.PI, bx = cx + (k ? 26 : -26), by = cy + (k ? 24 : -24);
        ctx.strokeStyle = P.metal; ctx.lineWidth = 5; ctx.lineCap = "round";
        ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(cx + Math.cos(a) * 12, cy + Math.sin(a) * 12); ctx.stroke();
        ctx.fillStyle = P.metal; ctx.beginPath(); ctx.arc(bx, by, 6, 0, TAU); ctx.fill();
      }
      if (work) { ctx.fillStyle = "rgba(110,230,140,.85)"; ctx.fillRect(cx - 5, cy - 5, 10, 10); L(cx, cy, d.light, "110,230,140", 0.6); }
      cargo(ctx, b, x0 + 10, y0 + H - 18);
      lamp(ctx, x0 + 14, y0 + 14, power, time, lights, ghost);
      break;
    }
    case "lab": {
      // The research center: a dome with a ring turning round it, lights running while it researches.
      plinth(ctx, P, x0 + 6, y0 + 6, W - 12, H - 12, 14, "#1c2233");
      ctx.beginPath(); ctx.arc(cx, cy, 30, 0, TAU); ctx.fillStyle = "#2c3650"; ctx.fill(); shade(ctx, cx - 30, cy - 30, 60, 60);
      ctx.strokeStyle = "rgba(180,140,255,.7)"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(cx, cy, 44, 16, work ? spin * 0.8 : 0.4, 0, TAU); ctx.stroke();
      for (let k = 0; k < 6; k++) { const a = (k / 6) * TAU + (work ? spin * 2 : 0); ctx.fillStyle = work && k % 2 === Math.floor(time * 3) % 2 ? "#e2d4ff" : "#5a4a80"; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 20, cy + Math.sin(a) * 20, 2.4, 0, TAU); ctx.fill(); }
      if (work) L(cx, cy, d.light, "180,140,255", 0.8);
      lamp(ctx, x0 + 16, y0 + 16, power, time, lights, ghost);
      break;
    }
    case "hub": {
      // A landing pad with a ring of lights; its drones are drawn on their own.
      plinth(ctx, P, x0 + 6, y0 + 6, W - 12, H - 12, 12);
      ctx.strokeStyle = "rgba(255,200,90,.7)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, 30, 0, TAU); ctx.stroke();
      ctx.fillStyle = "rgba(255,200,90,.85)"; ctx.font = "900 26px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("H", cx, cy + 1);
      ctx.textBaseline = "alphabetic";
      for (let k = 0; k < 8; k++) { const a = (k / 8) * TAU; const lit = on && (k + Math.floor(time * 6)) % 8 === 0; ctx.fillStyle = lit ? "#ffd27a" : "#4a3a20"; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 42, cy + Math.sin(a) * 42, 2.4, 0, TAU); ctx.fill(); }
      if (on) L(cx, cy, d.light, "255,200,110", 0.6);
      lamp(ctx, x0 + 14, y0 + 14, power, time, lights, ghost);
      break;
    }
  }
  ctx.restore();
}

/** The output of a machine as a little stack of its colour, so you see it fill up. */
function cargo(ctx, b, x, y) {
  const item = b.out && Object.keys(b.out).find((k) => b.out[k] >= 1);
  if (!item) return;
  const n = Math.min(5, Math.ceil(b.out[item] / 4));
  for (let k = 0; k < n; k++) { ctx.fillStyle = `rgb(${ITEM_COLOR[item] || "200,200,200"})`; box(ctx, x + k * 7, y, 6, 6, 1.5); ctx.fill(); }
}

/** The drones of the drone hubs: a small body with four rotors, a cargo box when it carries something. */
export function drawDrones(ctx, drones, time, lights) {
  for (const d of drones) {
    const carry = d.job && d.job.leg === 1 && d.job.n > 0;
    ctx.save(); ctx.translate(d.x, d.y);
    ctx.fillStyle = "rgba(0,0,0,.25)"; ctx.beginPath(); ctx.ellipse(6, 14, 9, 5, 0, 0, TAU); ctx.fill();
    ctx.rotate(d.face || 0);
    if (carry) { ctx.fillStyle = `rgb(${ITEM_COLOR[d.job.item] || "200,200,200"})`; box(ctx, -4, -4, 8, 8, 2); ctx.fill(); }
    ctx.strokeStyle = "#9aa8b8"; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(-6, -6); ctx.lineTo(6, 6); ctx.moveTo(6, -6); ctx.lineTo(-6, 6); ctx.stroke();
    for (const [rx, ry] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) {
      ctx.strokeStyle = "rgba(220,235,255,.45)"; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(rx, ry, 3.6, time * 40, time * 40 + 2.2); ctx.stroke();
    }
    ctx.fillStyle = "#c8d4e2"; box(ctx, -3, -3, 6, 6, 2); ctx.fill();
    ctx.fillStyle = carry ? "#ffd27a" : "#7fe8ff"; ctx.beginPath(); ctx.arc(3, 0, 1.4, 0, TAU); ctx.fill();
    ctx.restore();
    lights.push({ x: d.x, y: d.y, r: 34, c: carry ? "255,210,120" : "127,232,255", a: 0.7 });
  }
}

/** Circles on the ground: the area of each base, the reach of each drone hub. a: { x, y, r, c (rgb), label? }. */
export function drawAreas(ctx, areas, time, strong) {
  ctx.save();
  for (const a of areas) {
    ctx.strokeStyle = `rgba(${a.c},${strong ? 0.55 : 0.18})`; ctx.lineWidth = strong ? 2.5 : 1.6;
    ctx.setLineDash([14, 10]); ctx.lineDashOffset = -time * 8;
    ctx.beginPath(); ctx.arc(a.x, a.y, a.r, 0, TAU); ctx.stroke();
    if (strong) { ctx.fillStyle = `rgba(${a.c},.05)`; ctx.fill(); }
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
  if (p.areas) drawAreas(ctx, p.areas, time, true);
  drawBuilding(ctx, { type: p.type, i: p.i, j: p.j, ore: p.ore, hopper: 0 }, st, time, p.ok ? 1 : 0, [], true);
  ctx.fillStyle = `rgba(${col},${0.16 + 0.06 * Math.sin(time * 5)})`; ctx.fillRect(x, y, W, H);
  ctx.strokeStyle = `rgba(${col},.95)`; ctx.lineWidth = 2.5; ctx.strokeRect(x + 1, y + 1, W - 2, H - 2);
  ctx.restore();
}
