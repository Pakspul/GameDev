// The small map in the corner: the track's outline once, the cars as dots on top (yours bigger, ringed).
// Also draws a track's outline on its own, for the race list.
export function outline(ctx, track, w, h, pad, width, color) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < track.n; i++) { x0 = Math.min(x0, track.X[i]); x1 = Math.max(x1, track.X[i]); y0 = Math.min(y0, track.Y[i]); y1 = Math.max(y1, track.Y[i]); }
  const s = Math.min((w - pad * 2) / (x1 - x0), (h - pad * 2) / (y1 - y0));
  const ox = (w - (x1 - x0) * s) / 2 - x0 * s, oy = (h - (y1 - y0) * s) / 2 - y0 * s;
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  ctx.beginPath();
  for (let i = 0; i <= track.n; i += 3) { const k = i % track.n; const px = track.X[k] * s + ox, py = track.Y[k] * s + oy; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
  ctx.closePath();
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
  // The start line.
  const sx = track.X[0] * s + ox, sy = track.Y[0] * s + oy;
  ctx.fillStyle = "#fff"; ctx.fillRect(sx - width * 0.4, sy - width * 0.9, width * 0.8, width * 1.8);
  return { s, ox, oy };
}

export class Minimap {
  constructor(canvas) {
    this.cv = canvas; this.ctx = canvas.getContext("2d");
    this.bg = document.createElement("canvas");
    this.track = null;
  }

  setTrack(track) {
    const dpr = Math.min(2, devicePixelRatio || 1);
    const w = Math.round(this.cv.clientWidth * dpr) || 200, h = Math.round(this.cv.clientHeight * dpr) || 130;
    this.cv.width = this.bg.width = w; this.cv.height = this.bg.height = h;
    const ctx = this.bg.getContext("2d");
    ctx.clearRect(0, 0, w, h);
    outline(ctx, track, w, h, 8 * dpr, 7 * dpr, "rgba(0,0,0,0.55)");
    this.map = outline(ctx, track, w, h, 8 * dpr, 4 * dpr, "rgba(235,228,214,0.85)");
    this.dpr = dpr; this.track = track;
  }

  draw(race) {
    if (!this.track) return;
    const { ctx, cv, map, dpr } = this;
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.drawImage(this.bg, 0, 0);
    for (const c of race.cars) {
      if (c.player) continue;
      this.dot(c.x * map.s + map.ox, c.y * map.s + map.oy, 3.4 * dpr, c.wrecked ? "#555" : c.color, "rgba(0,0,0,0.7)");
    }
    const p = race.player;
    if (p) this.dot(p.x * map.s + map.ox, p.y * map.s + map.oy, 4.6 * dpr, p.color, "#fff");
  }

  dot(x, y, r, fill, stroke) {
    const ctx = this.ctx;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = fill; ctx.fill();
    ctx.lineWidth = 1.5 * this.dpr; ctx.strokeStyle = stroke; ctx.stroke();
  }
}
