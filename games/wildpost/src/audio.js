// Synthesised sounds (WebAudio, no files): steps, splashes, a stamp, a bell. Silent until the first tap (browsers
// require one). The engine is Lasso's.
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC) this.ctx = new AC();
  }
  ok(name, gap = 0.02) {
    const c = this.ctx;
    if (!this.on || !c || c.state !== "running") return false;
    if (c.currentTime - (this.last[name] ?? -1) < gap) return false;
    this.last[name] = c.currentTime;
    return true;
  }
  tone(freq, dur, { type = "sine", gain = 0.1, to = null, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gain, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.06, freq = 1800, delay = 0, q = 1 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const buf = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain;
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  play(name) {
    if (!this.ok(name)) return;
    const T = (f, d, o) => this.tone(f, d, o), N = (d, o) => this.noise(d, o);
    switch (name) {
      case "tap": T(520, 0.05, { type: "triangle", gain: 0.05 }); break;
      case "step.w": N(0.09, { gain: 0.12, freq: 900 }); break;
      case "step.a": N(0.2, { gain: 0.1, freq: 520, q: 2 }); T(420, 0.12, { gain: 0.04, to: 780 }); break;
      case "step.r": N(0.05, { gain: 0.16, freq: 2100 }); N(0.05, { gain: 0.09, freq: 1600, delay: 0.06 }); break;
      case "step.m": N(0.07, { gain: 0.09, freq: 420 }); break;
      case "fly": for (let k = 0; k < 4; k++) N(0.13, { gain: 0.09, freq: 380 + k * 60, delay: k * 0.13 }); break;
      case "forage": for (let k = 0; k < 3; k++) T(660 + k * 110, 0.07, { type: "triangle", gain: 0.06, delay: k * 0.07 }); break;
      case "join": N(0.08, { gain: 0.2, freq: 220 }); T(523, 0.12, { type: "triangle", gain: 0.07, delay: 0.09 }); T(784, 0.22, { type: "triangle", gain: 0.07, delay: 0.19 }); break;
      case "clever": T(587, 0.08, { type: "triangle", gain: 0.06 }); T(880, 0.14, { type: "triangle", gain: 0.06, delay: 0.09 }); break;
      case "rest": T(494, 0.16, { type: "triangle", gain: 0.06 }); T(330, 0.3, { type: "triangle", gain: 0.06, delay: 0.14 }); break;
      case "found": T(784, 0.1, { type: "triangle", gain: 0.07 }); T(1047, 0.1, { type: "triangle", gain: 0.07, delay: 0.09 }); T(1319, 0.2, { type: "triangle", gain: 0.06, delay: 0.18 }); break;
      case "turn": T(659, 0.1, { type: "triangle", gain: 0.07 }); T(880, 0.18, { type: "triangle", gain: 0.07, delay: 0.1 }); break;
      case "weather": N(0.7, { gain: 0.06, freq: 700, q: 0.7 }); break;
      case "won": [523, 659, 784, 1047].forEach((f, k) => T(f, 0.3, { type: "triangle", gain: 0.08, delay: k * 0.13 })); break;
      case "lost": [440, 392, 330].forEach((f, k) => T(f, 0.3, { type: "triangle", gain: 0.07, delay: k * 0.17 })); break;
    }
  }
}
