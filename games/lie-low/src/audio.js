// Synthesised sounds (WebAudio, no files): bicycle bell, train, notes from the machine, a siren when you're
// cornered. Silent until the first tap (browsers require one). The engine is Lasso's.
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
      case "bike": T(2100, 0.12, { gain: 0.05 }); T(2100, 0.25, { gain: 0.05, delay: 0.13 }); break;
      case "train": for (let k = 0; k < 6; k++) this.noise(0.07, { gain: 0.09, freq: k % 2 ? 420 : 300, delay: k * 0.11 }); T(392, 0.5, { type: "triangle", gain: 0.04 }); T(494, 0.5, { type: "triangle", gain: 0.04 }); break;
      case "lie": T(330, 0.4, { gain: 0.05, to: 220 }); break;
      case "friend": [523, 659, 784].forEach((f, k) => T(f, 0.2, { type: "triangle", gain: 0.06, delay: k * 0.09 })); break;
      case "cash": for (let k = 0; k < 4; k++) this.noise(0.05, { gain: 0.08, freq: 3200, delay: k * 0.07 }); T(1320, 0.12, { gain: 0.05, delay: 0.3 }); break;
      case "fake": T(880, 0.08, { type: "triangle", gain: 0.05 }); T(660, 0.16, { type: "triangle", gain: 0.05, delay: 0.09 }); break;
      case "van": T(110, 0.5, { type: "sawtooth", gain: 0.03, to: 90 }); break;
      case "cornered": for (let k = 0; k < 4; k++) T(k % 2 ? 587 : 784, 0.24, { type: "square", gain: 0.03, delay: k * 0.24 }); break;
      case "phew": T(440, 0.25, { type: "triangle", gain: 0.06, to: 660 }); break;
      case "escaped": [392, 523, 659, 784, 1046].forEach((f, k) => T(f, 0.35, { type: "triangle", gain: 0.08, delay: k * 0.12 })); T(98, 1.4, { type: "sawtooth", gain: 0.04, delay: 0.7 }); break;
      case "lost": [440, 349, 294, 220].forEach((f, k) => T(f, 0.35, { type: "sawtooth", gain: 0.03, delay: k * 0.17 })); break;
      case "tap": T(700, 0.04, { gain: 0.03 }); break;
    }
  }
}
