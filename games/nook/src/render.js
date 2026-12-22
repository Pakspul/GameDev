// Draws the scene on a 2D canvas: the ground, all shadows, then every object from back to front. Only when
// something changed. The atlas is kept at three sizes, so a small picture stays clean instead of jagged.
import { FRAMES, PX, SHADOW_PX } from "../art/atlas.js";

const load = (src) => new Promise((ok, no) => {
  const im = new Image();
  im.onload = () => ok(im); im.onerror = () => no(new Error("can't load " + src));
  im.src = new URL("../art/" + src, import.meta.url).href;
});
function half(im) {
  const c = document.createElement("canvas");
  c.width = Math.ceil(im.width / 2); c.height = Math.ceil(im.height / 2);
  const g = c.getContext("2d");
  g.imageSmoothingQuality = "high";
  g.drawImage(im, 0, 0, im.width / 2, im.height / 2);
  return c;
}
let art = null;
export async function loadArt() {
  if (art) return art;
  const [atlas, shadows, ground] = await Promise.all([load("atlas.webp"), load("shadows.webp"), load("ground.webp")]);
  const a2 = half(atlas), g2 = half(ground);
  return (art = { atlas: [atlas, a2, half(a2)], shadows, ground: [ground, g2] });
}

export class Renderer {
  constructor(canvas) { this.cv = canvas; this.g = canvas.getContext("2d", { alpha: false }); this.hint = null; this.marks = false; }
  resize() {
    this.dpr = Math.min(3, window.devicePixelRatio || 1);
    this.cv.width = Math.round(innerWidth * this.dpr); this.cv.height = Math.round(innerHeight * this.dpr);
  }
  draw(scene, view, t) {
    const g = this.g, d = this.dpr;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = "#1d5668";
    g.fillRect(0, 0, this.cv.width, this.cv.height);
    if (!art) return;
    const k = view.s * d, [ox, oy] = view.toPage(0, 0);
    g.save();
    g.beginPath();
    g.rect(view.left * d, view.top * d, view.w * d, view.h * d);
    g.clip();
    g.setTransform(k, 0, 0, k, ox * d, oy * d);
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = "high";
    const [x0, y0] = view.toScene(view.left, view.top), [x1, y1] = view.toScene(view.left + view.w, view.top + view.h);
    const gi = art.ground[k * scene.w < art.ground[0].width * 0.6 ? 1 : 0];
    g.drawImage(gi, 0, 0, scene.w, scene.h);
    for (const q of scene.order) {
      const s = q.f.s;
      if (!s || q.lift || scene.gone.has(q.item)) continue;
      const X = q.x - s[4] / SHADOW_PX, Y = q.y - s[5] / SHADOW_PX, W = s[2] / SHADOW_PX, H = s[3] / SHADOW_PX;
      if (X > x1 || Y > y1 || X + W < x0 || Y + H < y0) continue;
      g.drawImage(art.shadows, s[0], s[1], s[2], s[3], X, Y, W, H);
    }
    const lv = k / PX < 0.3 ? 2 : k / PX < 0.62 ? 1 : 0, im = art.atlas[lv], z = 1 / (1 << lv);
    for (const q of scene.order) {
      if (scene.gone.has(q.item)) continue;
      const [X, Y, W, H] = scene.box(q), f = q.f;
      if (X > x1 || Y > y1 || X + W < x0 || Y + H < y0) continue;
      if (q.flip) {
        g.save(); g.translate(X + W, Y); g.scale(-1, 1);
        g.drawImage(im, f.x * z, f.y * z, f.w * z, f.h * z, 0, 0, W, H);
        g.restore();
      } else g.drawImage(im, f.x * z, f.y * z, f.w * z, f.h * z, X, Y, W, H);
    }
    if (this.marks) for (const q of scene.items) if (!scene.gone.has(q.item)) {
      const p = scene.seen(q.item);
      g.strokeStyle = p.part < 0.42 ? "#ff2a2a" : "#ff2ad4"; g.lineWidth = 2.5 / view.s;
      g.beginPath(); g.arc(p.x, p.y, 0.6, 0, 7); g.stroke();
    }
    if (this.hint) {
      const h = this.hint, a = Math.min(1, (h.until - t) / 500), r = 0.85 + 0.12 * Math.sin(t / 170) + Math.max(0, 1 - (t - h.t0) / 450) * 3;
      g.globalAlpha = Math.max(0, a);
      g.fillStyle = "rgba(20,30,60,.34)";
      g.beginPath(); g.rect(x0, y0, x1 - x0, y1 - y0); g.arc(h.x, h.y, r, 0, 7, true); g.fill();
      g.lineWidth = 0.13; g.strokeStyle = "#fff";
      g.beginPath(); g.arc(h.x, h.y, r, 0, 7); g.stroke();
      g.lineWidth = 0.07; g.strokeStyle = "#f08a34"; g.stroke();
      g.globalAlpha = 1;
    }
    g.restore();
  }
}
/** An object as a small canvas of its own (the tray, the item that flies there). */
export function sprite(name, size, dpr = Math.min(3, window.devicePixelRatio || 1)) {
  const f = FRAMES[name], k = size / Math.max(f.w, f.h), c = document.createElement("canvas");
  c.width = Math.ceil(f.w * k * dpr); c.height = Math.ceil(f.h * k * dpr);
  c.style.width = f.w * k + "px"; c.style.height = f.h * k + "px";
  const g = c.getContext("2d");
  g.imageSmoothingQuality = "high";
  if (art) g.drawImage(art.atlas[0], f.x, f.y, f.w, f.h, 0, 0, c.width, c.height);
  return c;
}
