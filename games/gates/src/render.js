// Draws Gates on a 2D canvas, with the art made in Blender (blender/gates/art.py → art/atlas.webp).
//
// Layers, bottom to top: the felt and the stones (painted once per board and size), the pieces (each painted
// once into a sprite of its own, from quarter cells of the Blender block and ring), the frame and the gates
// (painted once). A piece leaving slides under its gate and out of sight. Pieces and gates are rendered grey in
// Blender and coloured here with the 'hard-light' blend (mid-grey becomes the colour itself).
//
// Nothing here changes the game: the renderer only follows the Game (core.js) and its events.
import { SPRITES, PX, FRAME } from "../art/atlas.js";
import { CONFIG } from "./config.js";

export const PALETTE = [null, "#e8453c", "#f59a23", "#f4cf2f", "#47b84f", "#21b8b0", "#3d7cf0", "#9a5ae0", "#ef6aae"];
const SIDE_KEY = { top: "T", bottom: "B", left: "L", right: "R" };
const OUT = { top: [0, -1], bottom: [0, 1], left: [-1, 0], right: [1, 0] };

let atlas = null, atlasReady = null;
/** Load the Blender art once. Resolves false if it can't load (the renderer then draws plain shapes). */
export function loadArt(url = new URL("../art/atlas.webp", import.meta.url).href) {
  if (!atlasReady) atlasReady = new Promise((res) => {
    const im = new Image();
    im.onload = () => { atlas = im; res(true); };
    im.onerror = () => res(false);
    im.src = url;
  });
  return atlasReady;
}

const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
/** Colour a grey picture: mid-grey becomes `colour`, lighter and darker greys light and shade it. */
function tint(grey, colour) {
  const c = canvas(grey.width, grey.height), x = c.getContext("2d");
  x.fillStyle = colour; x.fillRect(0, 0, c.width, c.height);
  x.globalCompositeOperation = "hard-light"; x.drawImage(grey, 0, 0);
  x.globalCompositeOperation = "destination-in"; x.drawImage(grey, 0, 0);
  return c;
}
/** The shape of a picture in one colour (shadows, the drag glow). */
function silhouette(src, colour) {
  const c = canvas(src.width, src.height), x = c.getContext("2d");
  x.drawImage(src, 0, 0);
  x.globalCompositeOperation = "source-in"; x.fillStyle = colour; x.fillRect(0, 0, c.width, c.height);
  return c;
}
const ease = (t) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);

export class Renderer {
  constructor(cv) {
    this.cv = cv;
    this.ctx = cv.getContext("2d");
    this.top = 80; this.bottom = 90;
    this.game = null;
    this.vis = [];        // where each piece is drawn (cells, fractional): [x, y]
    this.leaving = [];    // pieces sliding out: { i, x, y, dx, dy, t0 }
    this.shakes = [];     // { i, t0 }
    this.hint = null;     // { i, x, y, t0 }
    this.held = -1;
    this.sparks = [];
    this.last = 0;
  }
  setGame(g) {
    this.game = g;
    this.vis = g.px.map((x, i) => [x, g.py[i]]);
    this.leaving = []; this.shakes = []; this.hint = null; this.held = -1; this.sparks = [];
    this.sprites = null; this.layers = null;
    this.resize();
  }
  resize() {
    const dpr = Math.min(3, window.devicePixelRatio || 1);
    const W = innerWidth, H = innerHeight;
    this.dpr = dpr; this.W = W; this.H = H;
    this.cv.width = Math.round(W * dpr); this.cv.height = Math.round(H * dpr);
    if (!this.game) return;
    const { cols, rows } = this.game.spec;
    const availW = W - 24, availH = Math.max(160, H - this.top - this.bottom);
    const cs = Math.floor(Math.min(availW / (cols + 2 * FRAME), availH / (rows + 2 * FRAME), 96));
    this.cs = cs;
    this.ox = Math.round((W - cols * cs) / 2);
    this.oy = Math.round(this.top + (availH - rows * cs) / 2 + FRAME * cs * 0.1);
    this.sprites = null; this.layers = null;
  }
  /** Cell under a page point (fractional), for the finger. */
  toCell(px, py) { return [(px - this.ox) / this.cs, (py - this.oy) / this.cs]; }
  /** Page point of a cell's middle, for the tests. */
  cellPoint(x, y) { return [this.ox + (x + 0.5) * this.cs, this.oy + (y + 0.5) * this.cs]; }

  // ---- Sprites, made once per board and size ----------------------------------------------------------------
  build() {
    const g = this.game, d = this.dpr, cs = this.cs;
    this.sprites = g.spec.pieces.map((p) => this.pieceSprite(p, cs * d));
    this.layers = this.boardLayers(cs * d);
  }
  pieceSprite(p, cs) {
    const grey = canvas(p.w * cs, p.h * cs), x = grey.getContext("2d");
    const has = new Set(p.cells.map(([a, b]) => a + "," + b));
    const on = (a, b) => has.has(a + "," + b);
    const half = cs / 2;
    x.imageSmoothingQuality = "high";
    for (const [cx, cy] of p.cells) for (let qy = 0; qy < 2; qy++) for (let qx = 0; qx < 2; qx++) {
      const sx = qx ? 1 : -1, sy = qy ? 1 : -1;
      const h = on(cx + sx, cy), v = on(cx, cy + sy), dg = on(cx + sx, cy + sy);
      let src = "block", col, row;
      if (!h && !v) { col = qx ? 2 : 0; row = qy ? 2 : 0; }
      else if (h && !v) { col = 1; row = qy ? 2 : 0; }
      else if (!h && v) { col = qx ? 2 : 0; row = 1; }
      else if (dg) { col = 1; row = 1; }
      else { src = "ring"; col = qx ? 0 : 2; row = qy ? 0 : 2; }
      const dx0 = Math.round((cx * 2 + qx) * half), dx1 = Math.round((cx * 2 + qx + 1) * half);
      const dy0 = Math.round((cy * 2 + qy) * half), dy1 = Math.round((cy * 2 + qy + 1) * half);
      if (atlas) {
        const [ax, ay] = SPRITES[src], q = PX / 2;
        x.drawImage(atlas, ax + col * PX + qx * q, ay + row * PX + qy * q, q, q, dx0, dy0, dx1 - dx0, dy1 - dy0);
      } else {
        x.fillStyle = "#808080"; x.fillRect(dx0, dy0, dx1 - dx0, dy1 - dy0);
      }
    }
    const body = tint(grey, PALETTE[p.colour]);
    const shadow = silhouette(grey, "rgba(6, 22, 16, 1)");
    let ice = null;
    if (p.ice) {
      ice = canvas(body.width, body.height);
      const ix = ice.getContext("2d");
      ix.drawImage(silhouette(grey, "#e4f6ff"), 0, 0);
      ix.globalCompositeOperation = "source-atop";
      ix.strokeStyle = "rgba(255,255,255,.9)"; ix.lineWidth = Math.max(1, cs * 0.03);
      for (const [cx, cy] of p.cells) {
        const bx = cx * cs, by = cy * cs;
        ix.beginPath(); ix.moveTo(bx + cs * 0.18, by + cs * 0.3); ix.lineTo(bx + cs * 0.42, by + cs * 0.18); ix.moveTo(bx + cs * 0.6, by + cs * 0.82); ix.lineTo(bx + cs * 0.82, by + cs * 0.62); ix.stroke();
      }
    }
    return { body, shadow, ice, glow: silhouette(grey, "#fffbe0") };
  }
  boardLayers(cs) {
    const g = this.game, { cols, rows, gates, stone } = g.spec, f = FRAME * cs;
    const W = cols * cs + 2 * f, H = rows * cs + 2 * f;
    const floor = canvas(W, H), fx = floor.getContext("2d");
    const frame = canvas(W, H), rx = frame.getContext("2d");
    const put = (ctx, name, dx, dy, dw, dh) => {
      if (!atlas) return false;
      const [ax, ay, aw, ah] = SPRITES[name];
      ctx.drawImage(atlas, ax, ay, aw, ah, dx, dy, dw, dh);
      return true;
    };
    const cell = (k) => Math.round(f + k * cs);
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
      const X0 = cell(x), Y0 = cell(y), X1 = cell(x + 1), Y1 = cell(y + 1);
      if (!put(fx, "felt", X0, Y0, X1 - X0, Y1 - Y0)) { fx.fillStyle = (x + y) % 2 ? "#215c4e" : "#1d5447"; fx.fillRect(X0, Y0, X1 - X0, Y1 - Y0); }
      if (stone[y * cols + x] && !put(fx, "stone", X0, Y0, X1 - X0, Y1 - Y0)) { fx.fillStyle = "#8b8f96"; fx.fillRect(X0 + 4, Y0 + 4, X1 - X0 - 8, Y1 - Y0 - 8); }
    }
    // inner shadow along the frame
    const sh = fx.createLinearGradient(0, f, 0, f + cs * 0.35);
    sh.addColorStop(0, "rgba(0,0,0,.35)"); sh.addColorStop(1, "rgba(0,0,0,0)");
    fx.fillStyle = sh; fx.fillRect(f, f, cols * cs, cs * 0.35);
    const sl = fx.createLinearGradient(f, 0, f + cs * 0.25, 0);
    sl.addColorStop(0, "rgba(0,0,0,.28)"); sl.addColorStop(1, "rgba(0,0,0,0)");
    fx.fillStyle = sl; fx.fillRect(f, f, cs * 0.25, rows * cs);

    // the frame: rails cell by cell, then corner posts
    rx.fillStyle = "#c98f4f";
    for (let x = 0; x < cols; x++) {
      if (!put(rx, "frameT", cell(x), 0, cell(x + 1) - cell(x), f)) rx.fillRect(cell(x), 0, cell(x + 1) - cell(x), f);
      if (!put(rx, "frameB", cell(x), H - f, cell(x + 1) - cell(x), f)) rx.fillRect(cell(x), H - f, cell(x + 1) - cell(x), f);
    }
    for (let y = 0; y < rows; y++) {
      if (!put(rx, "frameL", 0, cell(y), f, cell(y + 1) - cell(y))) rx.fillRect(0, cell(y), f, cell(y + 1) - cell(y));
      if (!put(rx, "frameR", W - f, cell(y), f, cell(y + 1) - cell(y))) rx.fillRect(W - f, cell(y), f, cell(y + 1) - cell(y));
    }
    const post = (f + 0.06 * cs), over = 0.06 * cs;
    put(rx, "cornerTL", 0, 0, post, post);
    put(rx, "cornerTR", W - post, 0, post, post);
    put(rx, "cornerBL", 0, H - post, post, post);
    put(rx, "cornerBR", W - post, H - post, post, post);
    void over;
    // gates: the grey insert cut into first, middle and last cell, coloured
    for (const G of gates) {
      const k = SIDE_KEY[G.side], across = k === "T" || k === "B";
      const len = G.len * cs;
      const gw = across ? len : f, gh = across ? f : len;
      const grey = canvas(gw, gh), gx = grey.getContext("2d");
      if (atlas) {
        const [ax, ay] = SPRITES["gate" + k];
        const fp = FRAME * PX;
        for (let s = 0; s < G.len; s++) {
          const part = s === 0 ? 0 : s === G.len - 1 ? 2 : 1;
          const d0 = Math.round(s * cs), d1 = Math.round((s + 1) * cs);
          if (across) gx.drawImage(atlas, ax + part * PX, ay, PX, fp, d0, 0, d1 - d0, gh);
          else gx.drawImage(atlas, ax, ay + part * PX, fp, PX, 0, d0, gw, d1 - d0);
        }
      } else { gx.fillStyle = "#808080"; gx.fillRect(2, 2, gw - 4, gh - 4); }
      const col = tint(grey, PALETTE[G.colour]);
      const X = k === "L" ? 0 : k === "R" ? W - f : cell(G.at), Y = k === "T" ? 0 : k === "B" ? H - f : cell(G.at);
      rx.drawImage(col, X, Y);
      // an arrow pointing out
      const [ox, oy] = OUT[G.side];
      const mx = X + gw / 2, my = Y + gh / 2, a = f * 0.22;
      rx.save(); rx.translate(mx, my); rx.rotate(Math.atan2(oy, ox));
      rx.fillStyle = "rgba(255,255,255,.92)"; rx.shadowColor = "rgba(0,0,0,.35)"; rx.shadowBlur = f * 0.12;
      rx.beginPath(); rx.moveTo(a * 1.1, 0); rx.lineTo(-a * 0.6, -a); rx.lineTo(-a * 0.6, a); rx.closePath(); rx.fill();
      rx.restore();
    }
    return { floor, frame, W, H, f };
  }

  // ---- Events from the game -------------------------------------------------------------------------------
  onEvents(events, t) {
    for (const e of events) {
      if (e.type === "exit") {
        const G = this.game.spec.gates[e.gate], [dx, dy] = OUT[G.side];
        const [vx, vy] = this.vis[e.i];
        this.leaving.push({ i: e.i, x: vx, y: vy, tx: e.x, ty: e.y, dx, dy, t0: t, colour: G.colour });
        this.burst(e, G, t);
      } else if (e.type === "stuck") this.shakes.push({ i: e.i, t0: t });
      else if (e.type === "undo") this.vis = this.game.px.map((x, i) => [x, this.game.py[i]]);
    }
  }
  burst(e, G, t) {
    const p = this.game.spec.pieces[e.i], [dx, dy] = OUT[G.side];
    const { cols, rows } = this.game.spec;
    const cx = dx > 0 ? cols : dx < 0 ? 0 : e.x + p.w / 2, cy = dy > 0 ? rows : dy < 0 ? 0 : e.y + p.h / 2;
    for (let k = 0; k < 18; k++) {
      const a = Math.atan2(dy, dx) + (Math.random() - 0.5) * 2.2, sp = 2 + Math.random() * 4;
      this.sparks.push({ x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, t0: t + CONFIG.anim.exit * 0.35, life: 0.5 + Math.random() * 0.4, c: PALETTE[G.colour], s: 0.05 + Math.random() * 0.07 });
    }
  }
  busy(t) {
    if (!this.game) return false;
    if (this.held >= 0 || this.hint || this.leaving.length || this.sparks.length || this.shakes.length) return true;
    const g = this.game;
    return this.vis.some(([x, y], i) => !g.gone[i] && (Math.abs(x - g.px[i]) > 0.002 || Math.abs(y - g.py[i]) > 0.002));
  }

  // ---- Drawing --------------------------------------------------------------------------------------------
  draw(t) {
    const c = this.ctx, g = this.game, d = this.dpr;
    const dt = Math.min(0.05, Math.max(0, t - (this.last || t)));
    this.last = t;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, this.cv.width, this.cv.height);
    if (!g) return;
    if (!this.sprites) this.build();
    const cs = this.cs * d, L = this.layers, bx = (this.ox * d) - L.f, by = (this.oy * d) - L.f;
    // the tray's shadow on the table
    c.save();
    c.fillStyle = "rgba(10, 6, 30, .35)"; c.filter = `blur(${Math.round(cs * 0.25)}px)`;
    c.fillRect(bx + cs * 0.12, by + cs * 0.3, L.W, L.H);
    c.restore();
    c.drawImage(L.floor, bx, by);

    // pieces follow their cells
    const k = 1 - Math.exp(-CONFIG.anim.follow * dt);
    for (let i = 0; i < g.count; i++) {
      if (g.gone[i]) continue;
      const v = this.vis[i];
      v[0] += (g.px[i] - v[0]) * k; v[1] += (g.py[i] - v[1]) * k;
      if (Math.abs(v[0] - g.px[i]) < 0.002) v[0] = g.px[i];
      if (Math.abs(v[1] - g.py[i]) < 0.002) v[1] = g.py[i];
    }
    c.save();
    c.beginPath(); c.rect(bx, by, L.W, L.H); c.clip();
    const order = [...Array(g.count).keys()].filter((i) => !g.gone[i]).sort((a, b) => (a === this.held) - (b === this.held));
    for (const i of order) this.drawPiece(i, this.vis[i][0], this.vis[i][1], t, 1);
    // leaving pieces: slide out under the gate
    this.leaving = this.leaving.filter((L2) => {
      const a = (t - L2.t0) / CONFIG.anim.exit;
      if (a >= 1) return false;
      const p = g.spec.pieces[L2.i];
      const run = ease(a) * (Math.max(p.w, p.h) + 1.2);
      // catch up with the gate first (the finger may have been a cell behind), then out
      const sx = L2.x + (L2.tx - L2.x) * Math.min(1, a * 3), sy = L2.y + (L2.ty - L2.y) * Math.min(1, a * 3);
      this.drawPiece(L2.i, sx + L2.dx * run, sy + L2.dy * run, t, 1 - Math.max(0, a - 0.6) / 0.4);
      return true;
    });
    c.restore();
    c.drawImage(L.frame, bx, by);
    this.drawHint(t);
    this.drawSparks(t, dt);
  }
  drawPiece(i, x, y, t, alpha) {
    const c = this.ctx, g = this.game, S = this.sprites[i], d = this.dpr, cs = this.cs * d;
    const p = g.spec.pieces[i];
    let px = this.ox * d + x * cs, py = this.oy * d + y * cs;
    const sh = this.shakes.find((s) => s.i === i);
    if (sh) {
      const a = (t - sh.t0) / CONFIG.anim.shake;
      if (a >= 1) this.shakes.splice(this.shakes.indexOf(sh), 1);
      else px += Math.sin(a * Math.PI * 6) * (1 - a) * cs * 0.08;
    }
    const held = i === this.held;
    c.globalAlpha = alpha * (held ? 0.32 : 0.42);
    const lift = held ? 0.12 : 0.05;
    c.drawImage(S.shadow, px + cs * lift * 0.6, py + cs * lift);
    c.globalAlpha = alpha;
    if (held) {
      c.save(); c.globalAlpha = alpha * 0.55; c.filter = `blur(${Math.max(2, Math.round(cs * 0.06))}px)`;
      c.drawImage(S.glow, px - cs * 0.02, py - cs * 0.04, S.body.width + cs * 0.04, S.body.height + cs * 0.04);
      c.restore(); c.globalAlpha = alpha;
    }
    const up = held ? cs * 0.04 : 0;
    c.drawImage(S.body, px, py - up);
    // pieces that only slide one way: a double arrow on every button
    if (p.axis) {
      c.save();
      c.strokeStyle = "rgba(255,255,255,.85)"; c.lineWidth = Math.max(1.5, cs * 0.045); c.lineCap = "round"; c.lineJoin = "round";
      for (const [cx, cy] of p.cells) {
        const mx = px + (cx + 0.5) * cs, my = py - up + (cy + 0.5) * cs, a = cs * 0.17, b = cs * 0.08;
        c.beginPath();
        if (p.axis === "h") { c.moveTo(mx - a, my); c.lineTo(mx + a, my); c.moveTo(mx - a + b, my - b); c.lineTo(mx - a, my); c.lineTo(mx - a + b, my + b); c.moveTo(mx + a - b, my - b); c.lineTo(mx + a, my); c.lineTo(mx + a - b, my + b); }
        else { c.moveTo(mx, my - a); c.lineTo(mx, my + a); c.moveTo(mx - b, my - a + b); c.lineTo(mx, my - a); c.lineTo(mx + b, my - a + b); c.moveTo(mx - b, my + a - b); c.lineTo(mx, my + a); c.lineTo(mx + b, my + a - b); }
        c.stroke();
      }
      c.restore();
    }
    // ice: frosted over, with the number of pieces still to leave before it thaws
    const left = g.iceLeft(i);
    if (S.ice && left > 0) {
      c.globalAlpha = alpha * 0.55;
      c.drawImage(S.ice, px, py);
      c.globalAlpha = alpha;
      const [cx, cy] = p.cells[Math.floor(p.cells.length / 2)];
      const mx = px + (cx + 0.5) * cs, my = py + (cy + 0.5) * cs, r = cs * 0.26;
      c.fillStyle = "#1f4f7a"; c.beginPath(); c.arc(mx, my, r, 0, Math.PI * 2); c.fill();
      c.strokeStyle = "#e6f6ff"; c.lineWidth = Math.max(1.5, cs * 0.04); c.stroke();
      c.fillStyle = "#fff"; c.font = `700 ${Math.round(r * 1.25)}px Fredoka, system-ui, sans-serif`;
      c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(String(left), mx, my + r * 0.06);
    }
    c.globalAlpha = 1;
  }
  drawHint(t) {
    const h = this.hint;
    if (!h) return;
    const g = this.game;
    if (g.gone[h.i] || t - h.t0 > 4) { this.hint = null; return; }
    const c = this.ctx, d = this.dpr, cs = this.cs * d, S = this.sprites[h.i];
    const pulse = 0.5 + 0.5 * Math.sin((t - h.t0) * 6);
    // the piece glows, a ghost shows where it should go
    c.save();
    c.globalAlpha = 0.35 + 0.35 * pulse; c.filter = `blur(${Math.max(2, Math.round(cs * 0.08))}px)`;
    c.drawImage(S.glow, this.ox * d + this.vis[h.i][0] * cs, this.oy * d + this.vis[h.i][1] * cs);
    c.restore();
    c.save();
    c.globalAlpha = 0.3 + 0.25 * pulse;
    c.drawImage(S.body, this.ox * d + h.x * cs, this.oy * d + h.y * cs);
    c.restore();
  }
  drawSparks(t, dt) {
    const c = this.ctx, d = this.dpr, cs = this.cs * d;
    this.sparks = this.sparks.filter((s) => {
      const a = (t - s.t0) / s.life;
      if (a < 0) return true;
      if (a >= 1) return false;
      s.x += s.vx * dt; s.y += s.vy * dt; s.vx *= 0.94; s.vy *= 0.94;
      c.globalAlpha = 1 - a;
      c.fillStyle = s.c;
      c.beginPath(); c.arc(this.ox * d + s.x * cs, this.oy * d + s.y * cs, s.s * cs * (1 - a * 0.5), 0, Math.PI * 2); c.fill();
      return true;
    });
    c.globalAlpha = 1;
  }
}
