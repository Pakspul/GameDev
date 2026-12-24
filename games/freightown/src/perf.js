// Freightown: how fast it runs, on the screen. Frames a second, the time a frame took on average and at worst, how much of
// that the rules and the drawing cost, and what was drawn. A switch in the menu shows it; `?fps` starts with it on.
// The page calls frame() once a frame, with what it measured itself.
const N = 120, FMT = (n) => (n >= 1e6 ? (n / 1e6).toFixed(2) + "M" : n >= 1e4 ? Math.round(n / 1e3) + "k" : String(Math.round(n)));

export class Perf {
  /** t: translates a key. more: gives extra lines, as [[label, value], …]. */
  constructor(t, more = () => []) { this.t = t; this.more = more; this.on = false; this.ms = new Float32Array(N); this.at = 0; this.n = 0; this.rules = 0; this.draw = 0; this.next = 0; }
  show(on) {
    this.on = on; if (on && !this.el) {
      const e = this.el = document.createElement("div"); e.id = "perf"; e.setAttribute("aria-hidden", "true"); e.innerHTML = '<div class="top"><b>–</b><span>fps</span></div><canvas width="120" height="32"></canvas><div class="lines"></div>'; document.body.append(e);
      this.big = e.querySelector("b"); this.g = e.querySelector("canvas").getContext("2d"); this.lines = e.querySelector(".lines");
    }
    if (this.el) this.el.hidden = !on; this.n = this.at = 0; this.next = 0;
  }
  /** The last frames: { fps, avg, worst } in milliseconds. worst is the slowest one in a hundred. */
  get sums() { const a = Array.from(this.ms.subarray(0, this.n)).sort((p, q) => p - q), avg = a.reduce((s, v) => s + v, 0) / (a.length || 1); return { fps: avg ? 1000 / avg : 0, avg, worst: a.length ? a[Math.min(a.length - 1, Math.floor(a.length * 0.99))] : 0 }; }
  /** gap: milliseconds since the frame before. rules, draw: what this frame's work took. r: the three.js renderer. */
  frame(now, gap, rules, draw, r, quality = 1) {
    if (!this.on || !(gap > 0) || gap > 1000) return; this.ms[this.at] = gap; this.at = (this.at + 1) % N; this.n = Math.min(N, this.n + 1); this.rules += (rules - this.rules) * 0.06; this.draw += (draw - this.draw) * 0.06; if (now < this.next) return; this.next = now + 400;
    const s = this.sums, i = r.info.render, t = this.t, c = r.domElement; this.big.textContent = Math.round(s.fps); this.el.className = s.fps >= 50 ? "good" : s.fps >= 28 ? "fair" : "poor";
    const rows = [[t("perf.frame"), s.avg.toFixed(1) + " ms"], [t("perf.worst"), s.worst.toFixed(0) + " ms"], [t("perf.rules"), this.rules.toFixed(1) + " ms"], [t("perf.draw"), this.draw.toFixed(1) + " ms"], [t("perf.tris"), FMT(i.triangles)], [t("perf.calls"), i.calls], [t("perf.pixels"), `${c.width}×${c.height}${quality < 0.99 ? " (" + Math.round(quality * 100) + "%)" : ""}`], ...this.more()];
    this.lines.innerHTML = rows.map(([a, b]) => `<span>${a}</span><i>${b}</i>`).join("");
    // A bar a frame: up to 16.7 ms is 60 a second, up to 33 is 30.
    const g = this.g; g.clearRect(0, 0, N, 32); g.fillStyle = "rgba(255,255,255,.28)"; for (const y of [16.7, 33.3]) g.fillRect(0, 32 - y * 0.64, N, 1); for (let k = 0; k < this.n; k++) { const v = this.ms[(this.at - this.n + k + N) % N], h = Math.min(32, v * 0.64); g.fillStyle = v < 20 ? "#5fe08a" : v < 36 ? "#ffd23a" : "#ff6a5a"; g.fillRect(N - this.n + k, 32 - h, 1, h); }
  }
}
