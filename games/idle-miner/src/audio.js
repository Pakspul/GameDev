// Synthesised sounds (WebAudio, no files): a gritty thunk for each load you dig, a jingle when you tip your bag
// into the sluice box, a softer coin for what the plant washes into money, a thud when your bag is full, a
// rumble when a truck dumps, a boom for a blast, a click for buying. Silent until the first tap (browsers require one).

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
    g.gain.exponentialRampToValueAtTime(gain, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.06, freq = 1800, delay = 0, q = 1, sweep = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const buf = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 2);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.setValueAtTime(freq, t); f.Q.value = q; g.gain.value = gain;
    if (sweep) f.frequency.exponentialRampToValueAtTime(freq * sweep, t + dur);
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  play(type) {
    if (!this.ok(type, type === "coin" ? 0.12 : 0.04)) return;
    switch (type) {
      case "dig": this.noise(0.09, { gain: 0.09, freq: 900, q: 1.2 }); this.tone(110, 0.08, { type: "triangle", gain: 0.05, to: 70 }); break;
      case "full": this.tone(220, 0.12, { type: "triangle", gain: 0.06 }); this.tone(165, 0.16, { type: "triangle", gain: 0.06, delay: 0.1 }); break;
      case "cash": [988, 1318, 1568].forEach((f, j) => this.tone(f, 0.16, { type: "triangle", gain: 0.05, delay: j * 0.05 })); break;
      case "coin": this.tone(1318, 0.09, { type: "triangle", gain: 0.025 }); break;
      case "buy": this.tone(523, 0.08, { type: "square", gain: 0.03 }); this.tone(784, 0.14, { type: "triangle", gain: 0.06, delay: 0.06 }); break;
      case "dump": this.noise(0.7, { gain: 0.07, freq: 320, q: 0.7, sweep: 0.5 }); this.tone(60, 0.4, { type: "sine", gain: 0.06, to: 45 }); break;
      case "boom": this.noise(0.9, { gain: 0.22, freq: 180, q: 0.5, sweep: 0.4 }); this.tone(70, 0.6, { type: "sine", gain: 0.2, to: 35 }); break;
    }
  }
}
