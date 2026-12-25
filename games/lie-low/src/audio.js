// Synthesised sounds (WebAudio, no files): footsteps, a cab, a fence, breaking glass, a police whistle.
// Silent until the first tap (browsers require one). The engine is Lasso's.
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
    const T = (f, d, o) => this.tone(f, d, o);
    switch (name) {
      case "walk": for (let k = 0; k < 4; k++) this.noise(0.05, { gain: 0.07, freq: k % 2 ? 900 : 700, delay: k * 0.12 }); break;
      case "cab": T(311, 0.14, { type: "square", gain: 0.03 }); T(311, 0.2, { type: "square", gain: 0.03, delay: 0.2 }); this.noise(0.6, { gain: 0.07, freq: 260, delay: 0.1 }); break;
      case "yard": for (let k = 0; k < 3; k++) this.noise(0.09, { gain: 0.1, freq: 420 - k * 60, delay: k * 0.13 }); break;
      case "fake": this.noise(0.14, { gain: 0.08, freq: 600 }); T(523, 0.1, { type: "triangle", gain: 0.06, delay: 0.08 }); T(494, 0.1, { type: "triangle", gain: 0.06, delay: 0.18 }); T(622, 0.22, { type: "triangle", gain: 0.06, delay: 0.28 }); break;
      case "job": for (let k = 0; k < 6; k++) T(1800 + ((k * 733) % 1500), 0.1, { type: "triangle", gain: 0.04, delay: k * 0.03 }); this.noise(0.25, { gain: 0.1, freq: 4200 }); break;
      case "none": T(330, 0.05, { type: "triangle", gain: 0.04 }); break;
      case "trace": T(392, 0.12, { type: "triangle", gain: 0.08 }); T(277, 0.25, { type: "triangle", gain: 0.08, delay: 0.1 }); break;
      case "arrest": for (let k = 0; k < 7; k++) T(k % 2 ? 2100 : 2350, 0.05, { type: "square", gain: 0.02, delay: k * 0.045 }); break;
      case "home": this.noise(0.12, { gain: 0.14, freq: 180 }); T(392, 0.2, { type: "triangle", gain: 0.07, delay: 0.12 }); T(587, 0.35, { type: "triangle", gain: 0.07, delay: 0.24 }); break;
      case "won": [392, 523, 659, 784, 1046].forEach((f, k) => T(f, 0.35, { type: "triangle", gain: 0.08, delay: k * 0.12 })); break;
      case "lost": [440, 349, 294, 220].forEach((f, k) => T(f, 0.35, { type: "sawtooth", gain: 0.03, delay: k * 0.17 })); break;
      case "tap": T(700, 0.04, { gain: 0.03 }); break;
    }
  }
}
