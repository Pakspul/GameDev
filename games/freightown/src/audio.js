// Freightown's sounds, made with WebAudio (no files): laying a road, zoning, clearing, coins, a building that's done, a
// train's horn, a plane, a goal. Silent until the first tap (browsers require one).
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (AC) this.ctx = new AC();
  }
  tone(freq, dur, { type = "sine", gain = 0.08, to = null, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.06, freq = 900, q = 1, sweep = 0, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, b = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * Math.min(1, i / d.length * 3 + 0.02)) * (1 - i / d.length);
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; f.type = "bandpass"; f.frequency.setValueAtTime(freq, t); f.Q.value = q; g.gain.value = gain;
    if (sweep) f.frequency.exponentialRampToValueAtTime(freq * sweep, t + dur); s.connect(f).connect(g).connect(c.destination); s.start(t);
  }
  play(name) {
    const c = this.ctx, gap = { coin: 0.18, tick: 0.03, train: 6, plane: 8, built: 0.4 }[name] || 0.04;
    if (!this.on || !c || c.state !== "running" || c.currentTime - (this.last[name] ?? -99) < gap) return;
    this.last[name] = c.currentTime;
    switch (name) {
      case "tick": this.tone(620, 0.03, { type: "triangle", gain: 0.02 }); break;
      case "road": this.noise(0.16, { gain: 0.12, freq: 380, q: 0.8, sweep: 0.6 }); this.tone(130, 0.1, { type: "triangle", gain: 0.06, to: 80 }); break;
      case "zone": [440, 554, 659].forEach((f, k) => this.tone(f, 0.09, { type: "triangle", gain: 0.04, delay: k * 0.035 })); break;
      case "clear": this.noise(0.4, { gain: 0.14, freq: 240, q: 0.6, sweep: 0.5 }); break;
      case "no": this.tone(190, 0.12, { type: "square", gain: 0.025 }); this.tone(150, 0.16, { type: "square", gain: 0.025, delay: 0.09 }); break;
      case "coin": this.tone(1240, 0.08, { type: "triangle", gain: 0.016 }); this.tone(1660, 0.1, { type: "triangle", gain: 0.014, delay: 0.05 }); break;
      case "built": this.noise(0.05, { gain: 0.06, freq: 1500, q: 2 }); this.noise(0.05, { gain: 0.06, freq: 1300, q: 2, delay: 0.1 }); break;
      case "train": for (const f of [311, 370, 466]) this.tone(f, 0.55, { type: "sawtooth", gain: 0.012 }); break;
      case "plane": this.noise(1.6, { gain: 0.05, freq: 300, q: 0.7, sweep: 3 }); break;
      case "level": [523, 659, 784].forEach((f, k) => this.tone(f, 0.14, { type: "triangle", gain: 0.035, delay: k * 0.06 })); break;
      case "goal": [523, 659, 784, 1047].forEach((f, k) => this.tone(f, 0.26, { type: "triangle", gain: 0.06, delay: k * 0.09 })); break;
    }
  }
}
