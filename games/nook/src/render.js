// Draws the scene with WebGL: the ground, all shadows, then every object from back to front, in one go. Only when
// something changed. The graphics chip keeps the art at every size and blends between them, so zooming never
// jumps from one sharpness to the next; and all of it is on the chip before you start, so nothing hitches.
import { FRAMES, SHADOW_PX } from "../art/atlas.js";
import { CONFIG } from "./config.js";

const load = (src) => new Promise((ok, no) => {
  const im = new Image();
  im.onload = () => ok(im); im.onerror = () => no(new Error("can't load " + src));
  im.src = new URL("../art/" + src, import.meta.url).href;
});
let art = null;
export async function loadArt() {
  if (art) return art;
  const [atlas, shadows, ground] = await Promise.all([load("atlas.webp"), load("shadows.webp"), load("ground.webp")]);
  return (art = { atlas, shadows, ground });
}

const PIC = [`#version 300 es
in vec4 a; uniform vec4 v; out vec2 uv;
void main() { uv = a.zw; gl_Position = vec4(a.xy * v.xy + v.zw, 0., 1.); }`, `#version 300 es
precision mediump float; in highp vec2 uv; uniform sampler2D t; out vec4 c;
void main() { c = texture(t, uv, -.55); }`];
/** A ring round a place, with or without the rest in the shade: the hint, and the marks of ?dev. */
const RING = [`#version 300 es
in vec4 a; uniform vec4 v; out vec2 p;
void main() { p = a.xy; gl_Position = vec4(a.xy * v.xy + v.zw, 0., 1.); }`, `#version 300 es
precision highp float; in vec2 p; uniform vec4 r; uniform vec4 col; uniform float shade, one; out vec4 c;
void main() {
  float d = distance(p, r.xy) - r.z, w = r.w;
  float white = smoothstep(w + one, w, abs(d)), line = smoothstep(w * .55 + one, w * .55, abs(d));
  c = vec4(.08, .12, .24, 1.) * shade * smoothstep(-one, one, d);
  c = mix(c, vec4(1.), white * step(.001, shade)); c = mix(c, vec4(col.rgb, 1.), line); c *= col.a;
}`];

export class Renderer {
  constructor(canvas) {
    this.cv = canvas; this.hint = null; this.marks = false; this.gl = null; this.made = null;
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.gl = null; });
    canvas.addEventListener("webglcontextrestored", () => { this.prepare(); this.onback?.(); });
  }
  /** Everything onto the graphics chip. False when this browser can't. */
  prepare() {
    const g = this.cv.getContext("webgl2", { alpha: false, antialias: false, powerPreference: "low-power" });
    if (!g || !art) return false;
    const program = ([vs, fs]) => {
      const p = g.createProgram();
      for (const [type, src] of [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]]) { const s = g.createShader(type); g.shaderSource(s, src); g.compileShader(s); g.attachShader(p, s); }
      g.bindAttribLocation(p, 0, "a"); g.linkProgram(p);
      if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p) || "shader");
      return { p, u: new Proxy({}, { get: (o, n) => (o[n] ??= g.getUniformLocation(p, n)) }) };
    };
    this.pic = program(PIC); this.ring = program(RING);
    g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    this.tex = Object.fromEntries(Object.entries(art).map(([n, im]) => {
      const t = g.createTexture();
      g.bindTexture(g.TEXTURE_2D, t);
      g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im);
      g.generateMipmap(g.TEXTURE_2D);
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR);
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAX_LEVEL, 3);       // smaller ones would mix neighbours in the atlas
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE);
      return [n, t];
    }));
    this.buf = g.createBuffer();
    g.bindBuffer(g.ARRAY_BUFFER, this.buf);
    g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 4, g.FLOAT, false, 0, 0);
    g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    this.made = null; this.gl = g;
    return true;
  }
  get dpr() { return Math.min(3, window.devicePixelRatio || 1); }
  /**
   * The canvas covers just the window on the scene, never what's behind the bar or the tray. Chrome leaves out the
   * part of a canvas that something covers; with WebGL it then cut a strip as high as the tray off the top instead.
   */
  place(view) {
    const { left, top, w, h } = view, key = [left, top, w, h, this.dpr].join();
    if (key === this.placed) return;
    this.placed = key;
    Object.assign(this.cv.style, { left: left + "px", top: top + "px", width: w + "px", height: h + "px" });
    this.cv.width = Math.round(w * this.dpr); this.cv.height = Math.round(h * this.dpr);
  }
  /** All corners of all pictures; again only when something was picked up. */
  build(scene) {
    const v = [], n = {};
    const quad = (x, y, w, h, u0, v0, u1, v1) => v.push(x, y, u0, v0, x + w, y, u1, v0, x, y + h, u0, v1, x, y + h, u0, v1, x + w, y, u1, v0, x + w, y + h, u1, v1);
    quad(0, 0, scene.w, scene.h, 0, 0, 1, 1);
    const { width: aw, height: ah } = art.atlas, { width: sw, height: sh } = art.shadows;
    for (const q of scene.order) {
      const s = q.f.s;
      if (!s || q.lift || scene.gone.has(q.item)) continue;
      quad(q.x - s[4] / SHADOW_PX, q.y - s[5] / SHADOW_PX, s[2] / SHADOW_PX, s[3] / SHADOW_PX, s[0] / sw, s[1] / sh, (s[0] + s[2]) / sw, (s[1] + s[3]) / sh);
    }
    n.shadows = v.length / 4;
    for (const q of scene.order) {
      if (scene.gone.has(q.item)) continue;
      const f = q.f, a = f.x / aw, b = (f.x + f.w) / aw;
      quad(...scene.box(q), q.flip ? b : a, f.y / ah, q.flip ? a : b, (f.y + f.h) / ah);
    }
    n.all = v.length / 4;
    this.gl.bufferData(this.gl.ARRAY_BUFFER, new Float32Array(v), this.gl.STATIC_DRAW);
    this.made = { scene, gone: scene.gone.size, ...n };
  }
  draw(scene, view, t) {
    const g = this.gl, d = this.dpr;
    if (!g || g.isContextLost()) return;
    if (this.made?.scene !== scene || this.made.gone !== scene.gone.size) this.build(scene);
    this.place(view);
    const W = this.cv.width, H = this.cv.height;
    g.viewport(0, 0, W, H);
    g.clearColor(0.114, 0.337, 0.408, 1); g.clear(g.COLOR_BUFFER_BIT);
    const [px, py] = view.toPage(0, 0), ox = px - view.left, oy = py - view.top, v = [(2 * view.s * d) / W, (-2 * view.s * d) / H, (2 * ox * d) / W - 1, 1 - (2 * oy * d) / H];
    g.useProgram(this.pic.p); g.uniform4f(this.pic.u.v, ...v);
    const part = (tex, a, b) => { g.bindTexture(g.TEXTURE_2D, this.tex[tex]); g.drawArrays(g.TRIANGLES, a, b - a); };
    part("ground", 0, 6); part("shadows", 6, this.made.shadows); part("atlas", this.made.shadows, this.made.all);
    if (!this.marks && !this.hint) return;
    g.useProgram(this.ring.p); g.uniform4f(this.ring.u.v, ...v); g.uniform1f(this.ring.u.one, 1 / (view.s * d));
    const ring = (x, y, r, w, col, shade) => { g.uniform4f(this.ring.u.r, x, y, r, w); g.uniform4f(this.ring.u.col, ...col); g.uniform1f(this.ring.u.shade, shade); g.drawArrays(g.TRIANGLES, 0, 6); };
    if (this.marks) for (const q of scene.items) if (!scene.gone.has(q.item)) {
      const p = scene.seen(q.item);
      ring(p.x, p.y, 0.6, 1.8 / view.s, p.part < CONFIG.fair.visible ? [1, 0.1, 0.1, 1] : [1, 0.16, 0.83, 1], 0);
    }
    if (this.hint) {
      const h = this.hint, a = Math.max(0, Math.min(1, (h.until - t) / 500));
      ring(h.x, h.y, 0.85 + 0.12 * Math.sin(t / 170) + Math.max(0, 1 - (t - h.t0) / 450) * 3, 0.065, [0.94, 0.54, 0.2, a], 0.36);
    }
  }
}
/** An object as a small canvas of its own (the tray, the item that flies there). */
export function sprite(name, size, dpr = Math.min(3, window.devicePixelRatio || 1)) {
  const f = FRAMES[name], k = size / Math.max(f.w, f.h), c = document.createElement("canvas");
  c.width = Math.ceil(f.w * k * dpr); c.height = Math.ceil(f.h * k * dpr);
  c.style.width = f.w * k + "px"; c.style.height = f.h * k + "px";
  const g = c.getContext("2d");
  g.imageSmoothingQuality = "high";
  if (art) g.drawImage(art.atlas, f.x, f.y, f.w, f.h, 0, 0, c.width, c.height);
  return c;
}
