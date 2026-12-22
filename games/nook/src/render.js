// Draws a scene with WebGL: the ground, all shadows, then every object from back to front, in one go; after dark
// the light of lamps and windows over it, and snow or fireflies in front. The graphics chip keeps the art at every
// size and blends between them, so zooming never jumps from one sharpness to the next.
//
// Everything that moves by itself (trees, boats, sails, a box that wobbles) moves on the graphics chip: the
// list of corners is only made again when something was picked up or opened.
import { FRAMES, SHADOW_PX, PX } from "../art/atlas.js";
import { CONFIG } from "./config.js";
import { movesOf, TURNS, lightsOf } from "./kit.js";

const pics = {};
/** A picture from art/, loaded once. */
const load = (name) => (pics[name] ||= new Promise((ok, no) => {
  const im = new Image();
  im.onload = () => { im.decode ? im.decode().then(() => ok(im), () => ok(im)) : ok(im); };
  im.onerror = () => { delete pics[name]; no(new Error("can't load " + name)); };
  im.src = new URL(`../art/${name}.webp`, import.meta.url).href;
}));
let atlases = [];
/** What a scene needs before it can be drawn. */
export const artOf = (def) => ["atlas", "atlas2", "shadows", ...(def.look === "day" || !def.look ? [] : ["mask", "mask2"]), def.ground];
export async function loadArt(def) {
  const got = await Promise.all(artOf(def).map(load));
  atlases = got.slice(0, 2);
  return got;
}

const COS = Math.cos((42 * Math.PI) / 180).toFixed(4);
const VERT = `#version 300 es
in vec4 a, b, c; in vec2 d;               // where + where in the atlas; sway, bob, phase, hop; foot x, y, wobble, turn; number, which atlas
uniform vec4 v; uniform float time, party; uniform vec4 poke[4];
out vec2 uv, at; flat out float tex;
void main() {
  vec2 p = a.xy; uv = a.zw; tex = d.y;
  if (c.w != 0.) {                         // it turns round its foot, flat towards the viewer, who looks down on it
    float s = sin(time * c.w), k = cos(time * c.w); vec2 q = (p - c.xy) * vec2(1., 1. / ${COS});
    p = c.xy + vec2(q.x * k - q.y * s, q.x * s + q.y * k) * vec2(1., ${COS});
  }
  float up = c.y - p.y;
  p.x += b.x * up * sin(time * 1.1 + b.z * 6.3);
  p.y += b.y * sin(time * 1.4 + b.z * 6.3) - party * b.w * abs(sin(time * 5.5 + b.z * 6.3));
  float f = fract(time / 6. + b.z);        // now and then, a wobble: there is something in it
  p.x += c.z * up * sin(f * 210.) * smoothstep(0., .02, f) * smoothstep(.13, .07, f);
  for (int i = 0; i < 4; i++) if (abs(poke[i].x - d.x) < .5) {
    p.x += poke[i].y * up; p.y = c.y - up * (1. + poke[i].w) - poke[i].z; p.x = c.x + (p.x - c.x) * (1. - poke[i].w * .6);
  }
  at = p; gl_Position = vec4(p * v.xy + v.zw, 0., 1.);
}`;
const FRAG = `#version 300 es
precision highp float; precision highp int;
in vec2 uv, at; flat in float tex; out vec4 o;
uniform sampler2D t0, t1, m0, m1; uniform int part; uniform vec4 look; uniform float time; uniform vec4 spots[8]; uniform vec2 size;
// look: night, winter, sketch, live water
float lum(vec3 c) { return dot(c, vec3(.3, .59, .11)); }
void main() {
  vec4 c, m = vec4(0.);
  if (part == 0) {                         // the ground; its water moves
    c = texture(t0, uv, -.55);
    float w = look.w * smoothstep(.2, .34, c.b - c.r);
    if (w > 0.) c = mix(c, texture(t0, uv + vec2(sin(at.y * 5. + time * 1.1) * .05, sin(at.x * 2.3 + time * .8) * .035) / size, -.55), w);
  } else if (part == 1) { c = texture(t0, uv, -.55) * mix(1., .55, look.x); }
  else {
    vec2 dx = dFdx(uv) * .68, dy = dFdy(uv) * .68;
    c = tex > .5 ? textureGrad(t1, uv, dx, dy) : textureGrad(t0, uv, dx, dy);
    if (look.x + look.y > 0.) m = tex > .5 ? textureGrad(m1, uv, dx, dy) : textureGrad(m0, uv, dx, dy);
  }
  float l = lum(c.rgb) / max(c.a, .01);
  if (look.y > 0.) c.rgb = mix(c.rgb, vec3(.93, .96, 1.) * (.7 + .36 * l) * c.a, min(1., m.r * 1.15) * look.y);
  if (look.x > 0.) {
    vec3 n = mix(c.rgb, vec3(l) * c.a, .22) * vec3(.36, .43, .72);
    c.rgb = mix(c.rgb, mix(n, vec3(1., .84, .5) * (.62 + .5 * l) * c.a, min(1., m.g * 1.1)), look.x);
  }
  if (look.z > 0. && part != 1) {          // the map: a pencil drawing until a place is done, then in colour
    float k = 0.;
    for (int i = 0; i < 8; i++) { vec2 q = (at - spots[i].xy) * vec2(1., 1.25); k = max(k, spots[i].w * smoothstep(spots[i].z, spots[i].z * .72, length(q) + .5 * sin(q.x * 2.1) * cos(q.y * 1.7))); }
    vec3 paper = mix(vec3(.36, .33, .42), vec3(.985, .955, .885), smoothstep(.02, .78, l)) * c.a;
    c.rgb = mix(paper, c.rgb, k);
  }
  o = c;
}`;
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
/** Light: a soft pool. a = where, and -1..1 across it; b = its colour. Also the beam of the lighthouse. */
const GLOW = [`#version 300 es
in vec4 a, b; uniform vec4 v; uniform float time; out vec2 q; out vec4 col;
void main() { q = a.zw; col = b; gl_Position = vec4(a.xy * v.xy + v.zw, 0., 1.); }`, `#version 300 es
precision mediump float; in vec2 q; in vec4 col; out vec4 c;
void main() { float d = col.a > 1.5 ? 1. - (1. - abs(q.y) / max(.05, q.x)) * step(abs(q.y), q.x) * (1. - q.x) : length(q); float f = max(0., 1. - d); c = vec4(col.rgb * f * f * (3. - 2. * f), 1.); }`];
/** What drifts in front of it all: snow, fireflies, petals. */
const DRIFT = [`#version 300 es
in vec4 a; uniform vec4 v; uniform float time, px; uniform vec4 kind; uniform vec2 cam; out float al; out float k;
void main() {
  float z = .5 + a.z; vec2 p;
  if (kind.x < 1.5) p = vec2(a.x + sin(time * .5 + a.w * 6.3) * .03 + time * .012 * z, a.y + time * .055 * z);
  else p = vec2(a.x + sin(time * .23 * z + a.w * 6.3) * .06, a.y + cos(time * .31 * z + a.w * 9.) * .05);
  p = fract(p - cam * .05 * z);
  al = kind.x < 1.5 ? .9 : .25 + .75 * max(0., sin(time * 1.3 + a.w * 20.)); k = kind.x;
  gl_Position = vec4(p * vec2(2., -2.) + vec2(-1., 1.), 0., 1.); gl_PointSize = px * (kind.x < 1.5 ? 2. + 4.5 * a.z : 9. + 5. * a.z);
}`, `#version 300 es
precision mediump float; in float al; in float k; uniform vec4 col; out vec4 c;
void main() { float d = length(gl_PointCoord - .5) * 2., f = k < 1.5 ? smoothstep(1., .6, d) : pow(max(0., 1. - d), 2.2); c = vec4(col.rgb * f * al, k < 1.5 ? f * al : 0.); }`];

const LOOKS = { day: [0, 0, 0, 1], night: [1, 0, 0, 1], winter: [0, 1, 0, 0], map: [0, 0, 1, 1] };
const STRIDE = 14;

export class Renderer {
  constructor(canvas) {
    this.cv = canvas; this.hint = null; this.marks = false; this.gl = null; this.made = null;
    this.pokes = []; this.party = 0; this.spots = []; this.live = true; this.box = null;
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.gl = null; });
    canvas.addEventListener("webglcontextrestored", async () => { if (this.def) { await this.prepare(this.def); this.onback?.(); } });
  }
  /** Everything of a scene onto the graphics chip. False when this browser can't. */
  async prepare(def) {
    const names = artOf(def), got = await loadArt(def);
    if (!this.gl && !this.begin()) return false;
    const g = this.gl;
    // only one ground at a time; the masks go when nothing needs them
    for (const n in this.tex) if (!names.includes(n) && (n.startsWith("ground") || n.startsWith("mask"))) { g.deleteTexture(this.tex[n]); delete this.tex[n]; }
    names.forEach((n, i) => { if (!this.tex[n]) this.tex[n] = this.upload(got[i]); this.dims[n] = [got[i].width, got[i].height]; });
    this.def = def; this.made = null;
    return true;
  }
  upload(im) {
    const g = this.gl, t = g.createTexture();
    g.bindTexture(g.TEXTURE_2D, t);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im);
    g.generateMipmap(g.TEXTURE_2D);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAX_LEVEL, 3);       // smaller ones would mix neighbours in the atlas
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE);
    return t;
  }
  begin() {
    const g = this.cv.getContext("webgl2", { alpha: false, antialias: false, powerPreference: "low-power" });
    if (!g) return false;
    const program = (vs, fs) => {
      const p = g.createProgram();
      for (const [type, src] of [[g.VERTEX_SHADER, vs], [g.FRAGMENT_SHADER, fs]]) { const s = g.createShader(type); g.shaderSource(s, src); g.compileShader(s); g.attachShader(p, s); }
      ["a", "b", "c", "d"].forEach((n, i) => g.bindAttribLocation(p, i, n)); g.linkProgram(p);
      if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p) || "shader");
      return { p, u: new Proxy({}, { get: (o, n) => (o[n] ??= g.getUniformLocation(p, n)) }) };
    };
    this.pic = program(VERT, FRAG); this.ring = program(...RING); this.glow = program(...GLOW); this.drift = program(...DRIFT);
    g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    const list = (stride, sizes) => {
      const va = g.createVertexArray(), buf = g.createBuffer();
      g.bindVertexArray(va); g.bindBuffer(g.ARRAY_BUFFER, buf);
      let at = 0;
      sizes.forEach((n, i) => { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, n, g.FLOAT, false, stride * 4, at * 4); at += n; });
      return { va, buf };
    };
    this.objects = list(STRIDE, [4, 4, 4, 2]); this.lights = list(8, [4, 4]); this.flakes = list(4, [4]);
    const f = new Float32Array(4 * 170);
    for (let i = 0; i < f.length; i++) f[i] = (Math.sin(i * 78.233 + 4.1) * 43758.5453) % 1 * 0.5 + 0.5;
    g.bindBuffer(g.ARRAY_BUFFER, this.flakes.buf); g.bufferData(g.ARRAY_BUFFER, f, g.STATIC_DRAW);
    g.enable(g.BLEND);
    this.tex = {}; this.dims = {}; this.made = null; this.gl = g;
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
  /** All corners of all pictures; again only when something was picked up or opened. */
  build(scene) {
    const g = this.gl, v = [], n = {}, still = [0, 0, 0, 0, 0, 0, 0, 0, -9, 0];
    const quad = (x, y, w, h, u0, v0, u1, v1, more = still) => { for (const [p, q, r, s] of [[x, y, u0, v0], [x + w, y, u1, v0], [x, y + h, u0, v1], [x, y + h, u0, v1], [x + w, y, u1, v0], [x + w, y + h, u1, v1]]) v.push(p, q, r, s, ...more); };
    quad(0, 0, scene.w, scene.h, 0, 0, 1, 1);
    const [sw, sh] = this.dims.shadows, there = scene.order.filter((q) => scene.there(q));
    for (const q of there) {
      const s = scene.frame(q).s;
      if (!s || q.lift) continue;
      quad(q.x - s[4] / SHADOW_PX, q.y - s[5] / SHADOW_PX, s[2] / SHADOW_PX, s[3] / SHADOW_PX, s[0] / sw, s[1] / sh, (s[0] + s[2]) / sw, (s[1] + s[3]) / sh);
    }
    n.shadows = v.length / STRIDE;
    const full = new Set(scene.items.filter((t) => t.box_ && !t.box_.open && !scene.gone.has(t.item)).map((t) => t.box_));
    const sprite = (f, x, y, w, h, flip, more) => { const [aw, ah] = this.dims[f.t ? "atlas2" : "atlas"], a = f.x / aw, b = (f.x + f.w) / aw; quad(x, y, w, h, flip ? b : a, f.y / ah, flip ? a : b, (f.y + f.h) / ah, more); };
    for (const q of there) {
      const f = scene.frame(q), [sway, bob, hop] = q.float ? [0, 0.03, 0] : q.item >= 0 ? [0, 0, 0] : movesOf(q.o), phase = (q.x * 0.37 + q.y * 0.61) % 1;
      const turn = TURNS[q.o] ? TURNS[q.o] * (q.flip ? -1 : 1) : 0;
      sprite(f, ...scene.box(q), q.flip, [sway, bob, phase, hop, q.x, q.y - q.lift, full.has(q) ? (q.lift || q.o.startsWith("shutters") ? 0.02 : 0.045) : 0, turn, q.i, f.t]);
    }
    for (const q of scene.people) if (scene.asks(q)) {                // what they miss, in a bubble over their head
      const [x, y, w, h] = scene.bubble(q), f = FRAMES[q.wants], k = Math.min(0.74 / (f.w / PX), 0.62 / (f.h / PX)), fw = (f.w / PX) * k, fh = (f.h / PX) * k, m = [0, 0.03, (q.x * 0.37) % 1, 0, x, y + h, 0, 0, q.i, 0];
      sprite(FRAMES.bubble, x, y, w, h, false, m);
      sprite(f, x + w * 0.5 - fw / 2, y + h * 0.41 - fh / 2, fw, fh, false, [...m.slice(0, 9), f.t]);
    }
    n.all = v.length / STRIDE;
    g.bindBuffer(g.ARRAY_BUFFER, this.objects.buf); g.bufferData(g.ARRAY_BUFFER, new Float32Array(v), g.STATIC_DRAW);
    n.lights = n.halos = 0;
    if (scene.def.look === "night") {
      const l = [], pool = (x, y, r, col, k) => { for (const [i, j] of [[-1, -1], [1, -1], [-1, 1], [-1, 1], [1, -1], [1, 1]]) l.push(x + i * r, y + j * r * 0.86, i, j, col[0] * k, col[1] * k, col[2] * k, 1); };
      const lit = there.flatMap((q) => lightsOf(scene.name(q)).map((e) => [q.x + (q.flip ? -e[0] : e[0]), q.y - q.lift - e[1], ...e.slice(2)]));
      for (const [x, y, r, col, k] of lit) pool(x, y, r, col, k * 0.95);
      n.lights = l.length / 8;
      for (const [x, y, r, col, k] of lit) pool(x, y, r * 0.42, col, k * 0.2);
      n.halos = l.length / 8;
      this.pool = l; this.beams = there.filter((q) => q.o === "lighthouse").map((q) => [q.x, q.y - 3.95]);
      g.bindBuffer(g.ARRAY_BUFFER, this.lights.buf); g.bufferData(g.ARRAY_BUFFER, new Float32Array(l), g.DYNAMIC_DRAW);
    } else this.beams = [];
    this.made = { scene, version: scene.version, ...n };
  }
  /** Something was tapped: it shakes, hops, flies up or squashes for a moment. */
  poke(i, how, t = performance.now()) { this.pokes = this.pokes.filter((p) => p.i !== i).slice(-3); this.pokes.push({ i, how, t0: t }); }
  poking(t) {
    const out = new Float32Array(16).fill(-99);
    this.pokes = this.pokes.filter((p) => t - p.t0 < (p.how === "fly" ? 1100 : 700));
    this.pokes.forEach((p, k) => {
      const e = Math.max(0, (t - p.t0) / (p.how === "fly" ? 1100 : 700)), end = 1 - e;
      const q = p.how === "shake" ? [0.09 * Math.sin(e * 28) * end, 0, 0] : p.how === "hop" ? [0, 0.42 * Math.abs(Math.sin(e * 6.28)) * end, 0.1 * Math.sin(e * 12.6) * end] : p.how === "fly" ? [0.05 * Math.sin(e * 20) * end, 1.7 * 4 * e * end * 0.6, 0]
        : p.how === "pop" ? [0, 0.3 * Math.sin(Math.min(1, e * 1.6) * 3.14), 0.22 * Math.sin(e * 15) * end * end] : [0, 0, -0.12 * Math.sin(e * 16) * end];
      out.set([p.i, ...q], k * 4);
    });
    return out;
  }
  /** Is there something in the picture that moves by itself? */
  get moving() { return this.pokes.length > 0 || this.party > 0 || !!this.hint; }
  draw(scene, view, t) {
    const g = this.gl, d = this.dpr;
    if (!g || g.isContextLost() || this.def?.ground !== scene.def.ground || this.def.look !== scene.def.look) return;
    if (this.made?.scene !== scene || this.made.version !== scene.version) this.build(scene);
    this.place(view);
    const W = this.cv.width, H = this.cv.height, look = LOOKS[scene.def.look || "day"], sec = this.live ? (t / 1000) % 3600 : 0;
    g.viewport(0, 0, W, H);
    g.clearColor(0.114, 0.337, 0.408, 1); g.clear(g.COLOR_BUFFER_BIT);
    const [px, py] = view.toPage(0, 0), ox = px - view.left, oy = py - view.top, v = [(2 * view.s * d) / W, (-2 * view.s * d) / H, (2 * ox * d) / W - 1, 1 - (2 * oy * d) / H];
    const bind = (unit, name) => { g.activeTexture(g.TEXTURE0 + unit); g.bindTexture(g.TEXTURE_2D, this.tex[name] || this.tex.shadows); };
    g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    let u = this.pic.u;
    g.useProgram(this.pic.p); g.bindVertexArray(this.objects.va);
    g.uniform4f(u.v, ...v); g.uniform1f(u.time, sec); g.uniform1f(u.party, this.party); g.uniform4fv(u["poke[0]"], this.poking(t));
    g.uniform4f(u.look, look[0], look[1], look[2], this.live ? look[3] : 0); g.uniform2f(u.size, scene.w, scene.h);
    if (look[2]) { const s = new Float32Array(32); this.spots.slice(0, 8).forEach((q, i) => s.set(q, i * 4)); g.uniform4fv(u["spots[0]"], s); }
    g.uniform1i(u.t0, 0); g.uniform1i(u.t1, 1); g.uniform1i(u.m0, 2); g.uniform1i(u.m1, 3);
    bind(1, "atlas2"); bind(2, "mask"); bind(3, "mask2");
    [["ground", 0, 6], ["shadows", 6, this.made.shadows], ["atlas", this.made.shadows, this.made.all]].forEach(([tex, a, b], i) => {
      bind(0, i ? tex : scene.def.ground); g.uniform1i(u.part, i); g.drawArrays(g.TRIANGLES, a, b - a);
    });
    g.activeTexture(g.TEXTURE0);
    if (look[0]) {
      g.useProgram(this.glow.p); g.bindVertexArray(this.lights.va); g.uniform4f(this.glow.u.v, ...v);
      g.blendFunc(g.DST_COLOR, g.ONE);                    // light shows what is there
      g.drawArrays(g.TRIANGLES, 0, this.made.lights);
      g.blendFunc(g.ONE, g.ONE);                          // and hangs in the air a little
      g.drawArrays(g.TRIANGLES, this.made.lights, this.made.halos - this.made.lights);
      for (const [x, y] of this.beams) {
        const b = [], L = 15, w = 0.17;
        for (const turn of [0, Math.PI]) {
          const a = sec * 0.45 + turn, c = Math.cos(a), s = Math.sin(a), at = (r, q) => [x + (c * r - s * q * w) * L, y + (s * r + c * q * w) * L * 0.67, r, q, 0.42, 0.37, 0.24, 2];
          b.push(...at(0, 0), ...at(1, 1), ...at(1, -1));
        }
        g.bindBuffer(g.ARRAY_BUFFER, this.lights.buf); g.bufferData(g.ARRAY_BUFFER, new Float32Array(b), g.DYNAMIC_DRAW);
        g.drawArrays(g.TRIANGLES, 0, 6);
        g.bufferData(g.ARRAY_BUFFER, new Float32Array(this.pool), g.DYNAMIC_DRAW);
      }
    }
    const drift = scene.def.drift;
    if (drift && this.live) {
      const p = this.drift, snow = drift === "snow";
      g.useProgram(p.p); g.bindVertexArray(this.flakes.va);
      g.blendFunc(g.ONE, snow ? g.ONE_MINUS_SRC_ALPHA : g.ONE);
      g.uniform1f(p.u.time, sec); g.uniform1f(p.u.px, d); g.uniform4f(p.u.kind, snow ? 1 : 2, 0, 0, 0); g.uniform2f(p.u.cam, view.cx * view.s / 100, view.cy * view.s / 100);
      g.uniform4f(p.u.col, ...(snow ? [1, 1, 1, 1] : [0.85, 1, 0.4, 1]));
      g.drawArrays(g.POINTS, 0, snow ? 170 : 26);
    }
    if (!this.marks && !this.hint && !this.box) return;
    g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    g.useProgram(this.ring.p); g.bindVertexArray(this.objects.va); g.uniform4f(this.ring.u.v, ...v); g.uniform1f(this.ring.u.one, 1 / (view.s * d));
    const ring = (x, y, r, w, col, shade) => { g.uniform4f(this.ring.u.r, x, y, r, w); g.uniform4f(this.ring.u.col, ...col); g.uniform1f(this.ring.u.shade, shade); g.drawArrays(g.TRIANGLES, 0, 6); };
    if (this.marks) for (const q of scene.items) if (!scene.gone.has(q.item)) {
      const p = scene.seen(q.item);
      ring(p.x, p.y, 0.6, 1.8 / view.s, q.secret ? [1, 0.85, 0.1, 1] : p.part < CONFIG.fair.visible ? [1, 0.1, 0.1, 1] : [1, 0.16, 0.83, 1], 0);
    }
    if (this.box) ring(...this.box, 2.4 / view.s, [0.1, 0.75, 1, 1], 0);
    if (this.hint) {
      const h = this.hint, a = Math.max(0, Math.min(1, (h.until - t) / 500));
      ring(h.x, h.y, (h.r || 0.85) + 0.12 * Math.sin(t / 170) + Math.max(0, 1 - (t - h.t0) / 450) * 3, 0.065, [0.94, 0.54, 0.2, a], 0.36);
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
  if (atlases[f.t]) g.drawImage(atlases[f.t], f.x, f.y, f.w, f.h, 0, 0, c.width, c.height);
  return c;
}
