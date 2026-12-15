// TBD's map: what you have seen, what you found and what you built, as a map you can move and zoom like Google Maps.
//
// Drag to move it, pinch or the mouse wheel to zoom (around your fingers or the pointer), the + and − buttons, and the
// "me" button to go back to where you are. The legend is a set of filters: tap a kind to hide or show it. Tap an icon
// to see what it is and how far it is. The zoom is semantic: zoomed in, buildings have their real shape and drone hubs
// their reach; zoomed out, icons of the same kind that sit close together become one icon with a number.
//
// The land you have seen is painted into a small image, one pixel per map cell, and only painted again when you have
// seen more: drawing the map stays cheap however much you have explored.
import { CELL, DEEP, BUILD, SQ, BASE } from "./config.js";
import { drawIcon, drawRings, ICON } from "./render.js";
import { centreOf } from "./base.js";

const TAU = Math.PI * 2;
const MIN = 0.004, MAX = 1.2;  // CSS px per wu
/** Kinds of building that show on the map, each under a filter of its own. */
const BKIND = { dock: "base", storage: "base", portal: "portal", fab: "base", solar: "power", thermal: "power", pylon: "power", miner: "factory", smelter: "factory", press: "factory", assembler: "factory", lab: "factory", hub: "hub" };
const BCOLOR = { base: "#7fe8ff", portal: "#b48cff", power: "#ffd27a", factory: "#6dff9a", hub: "#ffc04a" };

export class MapView {
  /** d(): { world, hero, seen, found, buildings, net, mapColor(cls), rings, t } — what to draw, asked for on every draw. */
  constructor(canvas, legend, info, d, store) {
    this.cv = canvas; this.legend = legend; this.info = info; this.d = d; this.store = store;
    this.cx = 0; this.cy = 0; this.s = 0.05;
    this.off = new Set(store.off || []);
    this.land = null; this.landN = -1; this.cellCls = new Map();
    this.ptrs = new Map(); this.pinch = null; this.tap = null;
    canvas.addEventListener("pointerdown", (e) => this.down(e));
    canvas.addEventListener("pointermove", (e) => this.move(e));
    canvas.addEventListener("pointerup", (e) => this.up(e));
    canvas.addEventListener("pointercancel", (e) => this.up(e));
    canvas.addEventListener("wheel", (e) => { e.preventDefault(); const r = canvas.getBoundingClientRect(); this.zoomAt(Math.exp(-e.deltaY * 0.0018), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    legend.addEventListener("click", (e) => {
      const b = e.target.closest("[data-k]");
      if (!b) return;
      const k = b.dataset.k;
      if (k === "*all") this.off.clear();
      else if (this.off.has(k)) this.off.delete(k); else this.off.add(k);
      this.store.off = [...this.off];
      this.draw();
    });
  }

  /** Open on where you are, at the zoom you left it. */
  open() {
    const { hero } = this.d();
    this.cx = hero.x; this.cy = hero.y;
    this.s = Math.max(MIN, Math.min(MAX, this.store.zoom || 0.06));
    this.info.hidden = true;
    this.draw();
  }
  me() { const { hero } = this.d(); this.cx = hero.x; this.cy = hero.y; this.draw(); }
  zoomBy(k) { const r = this.cv.getBoundingClientRect(); this.zoomAt(k, r.width / 2, r.height / 2); }
  /** Zoom around a point on the canvas (CSS px), so what is under your fingers stays there. */
  zoomAt(k, px, py) {
    const r = this.cv.getBoundingClientRect();
    const wx = this.cx + (px - r.width / 2) / this.s, wy = this.cy + (py - r.height / 2) / this.s;
    this.s = Math.max(MIN, Math.min(MAX, this.s * k));
    this.cx = wx - (px - r.width / 2) / this.s; this.cy = wy - (py - r.height / 2) / this.s;
    this.store.zoom = this.s;
    this.draw();
  }

  down(e) {
    this.cv.setPointerCapture(e.pointerId);
    this.ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (this.ptrs.size === 1) this.tap = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now() };
    else { this.tap = null; const [a, b] = [...this.ptrs.values()]; this.pinch = { d: Math.hypot(a.x - b.x, a.y - b.y) || 1 }; }
  }
  move(e) {
    const p = this.ptrs.get(e.pointerId);
    if (!p) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y;
    p.x = e.clientX; p.y = e.clientY;
    if (this.tap && Math.hypot(p.x - this.tap.x, p.y - this.tap.y) > 8) this.tap = null;
    if (this.ptrs.size >= 2 && this.pinch) {
      const [a, b] = [...this.ptrs.values()], d = Math.hypot(a.x - b.x, a.y - b.y) || 1, r = this.cv.getBoundingClientRect();
      // Move with the middle of the fingers, zoom with their distance.
      this.cx -= dx / 2 / this.s; this.cy -= dy / 2 / this.s;
      this.zoomAt(d / this.pinch.d, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      this.pinch.d = d;
    } else if (this.ptrs.size === 1) {
      this.cx -= dx / this.s; this.cy -= dy / this.s;
      this.draw();
    }
  }
  up(e) {
    if (this.tap && this.tap.id === e.pointerId && e.type === "pointerup" && performance.now() - this.tap.t < 450) {
      const r = this.cv.getBoundingClientRect();
      this.pick(e.clientX - r.left, e.clientY - r.top);
    }
    this.tap = null;
    this.ptrs.delete(e.pointerId);
    if (this.ptrs.size < 2) this.pinch = null;
  }

  /** The land you have seen, one pixel per map cell, painted again only when you have seen more. */
  paintLand(D) {
    if (this.land && this.landN === D.seen.size && this.landWorld === D.world && this.landStyle === D.style) return;
    let i0 = 1e9, i1 = -1e9, j0 = 1e9, j1 = -1e9;
    const cells = [];
    for (const k of D.seen) { const c = k.indexOf(","), i = +k.slice(0, c), j = +k.slice(c + 1); cells.push(i, j); if (i < i0) i0 = i; if (i > i1) i1 = i; if (j < j0) j0 = j; if (j > j1) j1 = j; }
    if (!cells.length) { this.land = null; this.landN = 0; return; }
    const w = i1 - i0 + 1, h = j1 - j0 + 1;
    const c = (this.land && this.land.canvas) || document.createElement("canvas");
    c.width = w; c.height = h;
    const ctx = c.getContext("2d"), img = ctx.createImageData(w, h);
    if (this.landWorld !== D.world) this.cellCls.clear();
    for (let n = 0; n < cells.length; n += 2) {
      const i = cells[n], j = cells[n + 1], key = i * 100003 + j;
      let cls = this.cellCls.get(key);
      if (cls === undefined) { cls = D.world.sample((i + 0.5) * CELL, (j + 0.5) * CELL).cls; this.cellCls.set(key, cls); }
      const col = D.ground(cls), o = ((j - j0) * w + (i - i0)) * 4;
      img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2]; img.data[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    this.land = { canvas: c, i0, j0, w, h };
    this.landN = D.seen.size; this.landWorld = D.world; this.landStyle = D.style;
  }

  draw() {
    const D = this.d(), c = this.cv, box = c.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    if (!box.width) return;
    c.width = Math.round(box.width * dpr); c.height = Math.round(box.height * dpr);
    const ctx = c.getContext("2d"), k = this.s * dpr, W = c.width, H = c.height;
    const X = (x) => (x - this.cx) * k + W / 2, Y = (y) => (y - this.cy) * k + H / 2;
    const show = (kind) => !this.off.has(kind);
    ctx.fillStyle = "#070a12"; ctx.fillRect(0, 0, W, H);
    // The land.
    this.paintLand(D);
    if (this.land) {
      const L = this.land;
      ctx.imageSmoothingEnabled = this.s < 0.05;
      ctx.drawImage(L.canvas, X(L.i0 * CELL), Y(L.j0 * CELL), L.w * CELL * k, L.h * CELL * k);
    }
    // The Deep Dark (dev mode: every ring).
    if (D.rings) drawRings(ctx, X(0), Y(0), k, dpr);
    else {
      ctx.strokeStyle = "rgba(160,120,255,.5)"; ctx.setLineDash([6 * dpr, 6 * dpr]); ctx.lineWidth = 1.5 * dpr;
      ctx.beginPath(); ctx.arc(X(0), Y(0), DEEP * k, 0, TAU); ctx.stroke(); ctx.setLineDash([]);
      label(ctx, D.t("zone.deep"), X(0), Y(-DEEP) - 8 * dpr, dpr, "#b48cff");
    }
    // Veins as the seams they are, under everything else.
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    const icons = [];
    for (const [id, f] of D.found) {
      if (!show(f.kind)) continue;
      if (f.kind === "iron" || f.kind === "copper") {
        const t = D.vein(id, f);
        if (t && t.lines && this.s > 0.012) {
          ctx.strokeStyle = ICON[f.kind]; ctx.globalAlpha = 0.85; ctx.lineWidth = Math.max(2 * dpr, 9 * k);
          for (const L of t.lines) { ctx.beginPath(); L.forEach(([x, y], i) => (i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)))); ctx.stroke(); }
          ctx.globalAlpha = 1;
        }
      }
      icons.push({ kind: f.kind, x: f.x, y: f.y, id });
    }
    // What you built: real shapes zoomed in, small squares zoomed out; base areas and hub reach when close enough.
    const close = this.s >= 0.12;
    for (const b of D.buildings) {
      const kind = BKIND[b.type];
      if (!show(kind)) continue;
      const d = BUILD[b.type], cc = centreOf(b);
      if (b.type === "dock") {
        ctx.strokeStyle = "rgba(127,232,255,.35)"; ctx.setLineDash([5 * dpr, 5 * dpr]); ctx.lineWidth = 1.2 * dpr;
        ctx.beginPath(); ctx.arc(X(cc.x), Y(cc.y), Math.max(4 * dpr, BASE.r * SQ * k), 0, TAU); ctx.stroke(); ctx.setLineDash([]);
      }
      if (b.type === "hub" && close) {
        ctx.strokeStyle = "rgba(255,192,74,.4)"; ctx.setLineDash([4 * dpr, 4 * dpr]); ctx.lineWidth = 1.2 * dpr;
        ctx.beginPath(); ctx.arc(X(cc.x), Y(cc.y), D.hubReach * SQ * k, 0, TAU); ctx.stroke(); ctx.setLineDash([]);
      }
      const on = !D.net.sat.has(b) || D.net.sat.get(b) > 0;
      ctx.fillStyle = b.type === "miner" || D.net.sat.has(b) ? (on ? BCOLOR[kind] : "#ff5a5a") : BCOLOR[kind];
      if (close) { ctx.globalAlpha = 0.85; ctx.fillRect(X(b.i * SQ) + 0.5 * dpr, Y(b.j * SQ) + 0.5 * dpr, d.w * SQ * k - dpr, d.h * SQ * k - dpr); ctx.globalAlpha = 1; }
      else { const sz = Math.max(3 * dpr, d.w * SQ * k); ctx.fillRect(X(cc.x) - sz / 2, Y(cc.y) - sz / 2, sz, sz); }
      if (b.type === "dock" || b.type === "portal") icons.push({ kind: b.type === "dock" ? "dock" : "portal", x: cc.x, y: cc.y, name: b.name, b, big: true });
    }
    // Icons, clustered when zoomed out: icons of one kind within a cell of the screen become one, with a number.
    const R = 9 * dpr, cell = this.s < 0.04 ? 30 * dpr : 0, groups = new Map();
    for (const ic of icons) {
      const x = X(ic.x), y = Y(ic.y);
      if (x < -40 || y < -40 || x > W + 40 || y > H + 40) continue;
      const key = cell && !ic.big ? ic.kind + ":" + Math.floor(x / cell) + "," + Math.floor(y / cell) : ic.kind + ":" + ic.x + "," + ic.y;
      const g = groups.get(key);
      if (g) { g.n++; g.sx += x; g.sy += y; } else groups.set(key, { ...ic, n: 1, sx: x, sy: y });
    }
    this.drawn = [];
    for (const g of groups.values()) {
      const x = g.sx / g.n, y = g.sy / g.n;
      ctx.fillStyle = "rgba(5,8,16,.78)"; ctx.beginPath(); ctx.arc(x, y, g.big ? R * 1.2 : R, 0, TAU); ctx.fill();
      if (g.big) { ctx.strokeStyle = ICON[g.kind]; ctx.lineWidth = 1.5 * dpr; ctx.stroke(); }
      drawIcon(ctx, g.kind, x, y, (g.big ? 6.5 : 5.5) * dpr);
      if (g.n > 1) {
        ctx.font = `800 ${10 * dpr}px system-ui, sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        const tw = ctx.measureText(g.n).width + 6 * dpr;
        ctx.fillStyle = ICON[g.kind]; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x + R * 0.4, y - R * 1.4, tw, 13 * dpr, 6 * dpr) : ctx.rect(x + R * 0.4, y - R * 1.4, tw, 13 * dpr); ctx.fill();
        ctx.fillStyle = "#070a12"; ctx.fillText(g.n, x + R * 0.4 + tw / 2, y - R * 1.4 + 6.8 * dpr); ctx.textBaseline = "alphabetic";
      }
      if (g.name) label(ctx, g.name, x, y - R * 1.6, dpr, "#e2d4ff");
      this.drawn.push({ ...g, x, y });
    }
    // The pod's name, so you always know where home is.
    if (show("pod")) label(ctx, D.t("k.pod"), X(0), Y(0) + R * 2.3, dpr, "#ffb35c");
    // You: a bright arrow in the direction you face.
    const h = D.hero;
    ctx.save(); ctx.translate(X(h.x), Y(h.y)); ctx.rotate(h.face);
    ctx.fillStyle = "rgba(127,232,255,.25)"; ctx.beginPath(); ctx.arc(0, 0, 16 * dpr, 0, TAU); ctx.fill();
    ctx.fillStyle = "#7fe8ff"; ctx.strokeStyle = "#04202a"; ctx.lineWidth = 1.5 * dpr;
    ctx.beginPath(); ctx.moveTo(11 * dpr, 0); ctx.lineTo(-7 * dpr, -7 * dpr); ctx.lineTo(-3 * dpr, 0); ctx.lineTo(-7 * dpr, 7 * dpr); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
    this.scaleBar(ctx, W, H, k, dpr);
    this.renderLegend(D, icons);
  }

  /** A Google Maps style scale bar, bottom left: 1 m is 16 wu. */
  scaleBar(ctx, W, H, k, dpr) {
    const steps = [5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
    const want = 90 * dpr;
    let m = steps[0];
    for (const s of steps) if (s * 16 * k <= want) m = s;
    const len = m * 16 * k, x = 12 * dpr, y = H - 14 * dpr;
    ctx.strokeStyle = "rgba(234,242,251,.85)"; ctx.lineWidth = 2 * dpr;
    ctx.beginPath(); ctx.moveTo(x, y - 6 * dpr); ctx.lineTo(x, y); ctx.lineTo(x + len, y); ctx.lineTo(x + len, y - 6 * dpr); ctx.stroke();
    ctx.font = `700 ${11 * dpr}px system-ui, sans-serif`; ctx.textAlign = "left"; ctx.fillStyle = "rgba(234,242,251,.9)";
    ctx.fillText(m >= 1000 ? m / 1000 + " km" : m + " m", x + len + 6 * dpr, y);
  }

  /** The legend: a filter chip per kind, with how many there are. */
  renderLegend(D, icons) {
    const counts = new Map();
    for (const ic of icons) if (!ic.b) counts.set(ic.kind, (counts.get(ic.kind) || 0) + 1);
    for (const [id, f] of D.found) if (this.off.has(f.kind)) counts.set(f.kind, (counts.get(f.kind) || 0) + 1);
    const bk = new Map();
    // Bases count their docks; the base chip still filters every base building.
    for (const b of D.buildings) { const k = BKIND[b.type]; bk.set(k, (bk.get(k) || 0) + (k === "base" && b.type !== "dock" ? 0 : 1)); }
    const chips = [];
    for (const [k, n] of bk) chips.push([k, n, BCOLOR[k], D.t("map." + k)]);
    for (const [k, n] of counts) chips.push([k, n, ICON[k], D.t("k." + k)]);
    const html = (this.off.size ? `<button type="button" data-k="*all" class="all">${D.t("map.all")}</button>` : "") +
      chips.map(([k, n, col, name]) => `<button type="button" data-k="${k}" aria-pressed="${!this.off.has(k)}"><i style="background:${col}"></i>${esc(name)}${n > 1 ? " ×" + n : ""}</button>`).join("");
    if (this.legendHtml !== html) { this.legendHtml = html; this.legend.innerHTML = html; }
  }

  /** Tap: what is under your finger, and how far and which way it is. */
  pick(px, py) {
    const dpr = Math.min(2, devicePixelRatio || 1), D = this.d();
    let best = null, bd = 24 * dpr;
    for (const g of this.drawn || []) { const d = Math.hypot(g.x - px * dpr, g.y - py * dpr); if (d < bd) { bd = d; best = g; } }
    if (!best) { this.info.hidden = true; return; }
    const wx = this.cx + (best.x / dpr - this.cv.getBoundingClientRect().width / 2) / this.s, wy = this.cy + (best.y / dpr - this.cv.getBoundingClientRect().height / 2) / this.s;
    const far = Math.hypot(wx - D.hero.x, wy - D.hero.y);
    const name = best.name || D.t(best.kind === "dock" ? "b.dock" : best.kind === "portal" ? "b.portal" : "k." + best.kind);
    this.info.textContent = (best.n > 1 ? best.n + " × " : "") + name + " · " + D.dist(far, wx, wy);
    this.info.hidden = false;
  }
}

function label(ctx, text, x, y, dpr, color) {
  ctx.font = `700 ${11 * dpr}px system-ui, sans-serif`; ctx.textAlign = "center";
  const w = ctx.measureText(text).width + 8 * dpr;
  ctx.fillStyle = "rgba(5,8,16,.72)"; ctx.fillRect(x - w / 2, y - 11 * dpr, w, 14 * dpr);
  ctx.fillStyle = color; ctx.fillText(text, x, y);
}
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
