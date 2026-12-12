// Synthesised sounds (WebAudio, no files): the soft snap of a card put down, a flick for the stock, a bright
// tick for a card going up to its foundation (higher for higher cards), a riffle for a new deal, a sweep for
// Spider's full runs and a fanfare for a win. Silent until the first tap (browsers require one).
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC) this.ctx = new AC();
  }
  ok(name, gap = 0.03) {
    const c = this.ctx;
    if (!this.on || !c || c.state !== "running") return false;
    if (c.currentTime - (this.last[name] || -1) < gap) return false;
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
    g.gain.exponentialRampToValueAtTime(gain, t + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.08, freq = 1800, delay = 0, q = 1 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const buf = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 4);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain;
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  chime(notes, step = 0.08, type = "triangle", gain = 0.07, delay = 0) { notes.forEach((f, i) => this.tone(f, 0.3, { type, gain, delay: delay + i * step })); }

  play(e) {
    if (!this.ok(e.type, e.type === "home" ? 0.04 : 0.02)) return;
    switch (e.type) {
      case "pick": this.noise(0.04, { gain: 0.06, freq: 4200, q: 0.8 }); break;
      case "place": this.noise(0.07, { gain: 0.14, freq: 2400, q: 0.7 }); this.tone(220, 0.06, { gain: 0.04, to: 140 }); break;
      case "flip": this.noise(0.05, { gain: 0.07, freq: 3200, q: 1.2 }); break;
      case "draw": this.noise(0.06, { gain: 0.1, freq: 3600, q: 0.9 }); break;
      case "home": { const f = 660 * Math.pow(2, ((e.rank || 1) - 1) / 12); this.noise(0.05, { gain: 0.08, freq: 2600 }); this.tone(f, 0.16, { type: "triangle", gain: 0.06 }); break; }
      case "pair": this.chime([784, 1175], 0.05, "triangle", 0.06); break;
      case "chain": { const f = 523 * Math.pow(2, Math.min(e.n - 1, 14) / 12); this.tone(f, 0.14, { type: "triangle", gain: 0.06 }); this.noise(0.04, { gain: 0.06, freq: 3000 }); break; }
      case "run": this.chime([392, 523, 659, 784, 1046], 0.05, "triangle", 0.07); break;
      case "deal": for (let i = 0; i < 8; i++) this.noise(0.04, { gain: 0.06, freq: 3000 + i * 120, delay: i * 0.035 }); break;
      case "undo": this.tone(620, 0.1, { type: "triangle", gain: 0.045, to: 380 }); break;
      case "hint": this.chime([880, 1320], 0.07, "sine", 0.04); break;
      case "won": this.chime([523, 659, 784, 1046, 1318, 1568], 0.11, "triangle", 0.08); break;
      case "lost": this.chime([440, 349, 294, 220], 0.15, "sawtooth", 0.035); break;
      case "nope": this.tone(170, 0.09, { type: "square", gain: 0.03 }); break;
    }
  }
}
