// Synthesised sounds (WebAudio, no files): a soft note for every dot added to the line, climbing a
// pentatonic scale, a chord when a loop closes, pops when dots clear, a twinkle for each firefly caught.
// Silent until the first tap (browsers require one).
const SCALE = [0, 2, 4, 7, 9]; // pentatonic steps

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
  note(step) { const k = Math.max(0, step); return 392 * Math.pow(2, (SCALE[k % 5] + 12 * Math.floor(k / 5)) / 12); }

  play(e) {
    if (!this.ok(e.type)) return;
    switch (e.type) {
      case "link": this.tone(this.note(e.n), 0.16, { type: "triangle", gain: 0.07 }); break;
      case "unlink": this.tone(this.note(e.n), 0.1, { type: "triangle", gain: 0.04, to: this.note(e.n) * 0.8 }); break;
      case "loop": [0, 2, 4].forEach((k, j) => this.tone(this.note(e.n + k), 0.45, { type: "sine", gain: 0.06, delay: j * 0.03 })); break;
      case "clear": {
        const n = Math.min(e.n, 10);
        for (let k = 0; k < n; k++) this.tone(this.note(k + 3), 0.09, { type: "sine", gain: 0.05, delay: k * 0.03, to: this.note(k + 3) * 1.5 });
        this.noise(0.12, { gain: 0.05, freq: 2600 });
        if (e.loop) { this.noise(0.5, { gain: 0.07, freq: 1200, q: 0.5, delay: 0.05 }); [0, 4, 7, 12].forEach((k, j) => this.tone(523 * Math.pow(2, k / 12), 0.5, { type: "triangle", gain: 0.05, delay: 0.08 + j * 0.06 })); }
        break;
      }
      case "fly": this.tone(1760 + Math.random() * 300, 0.2, { gain: 0.05 }); this.tone(2637, 0.15, { gain: 0.03, delay: 0.05 }); break;
      case "drift": this.tone(1200, 0.12, { gain: 0.015, to: 1600 }); break;
      case "shuffle": this.noise(0.4, { gain: 0.06, freq: 1500, q: 0.4 }); break;
      case "won": [523, 659, 784, 1046, 1318].forEach((f, j) => this.tone(f, 0.3, { type: "triangle", gain: 0.08, delay: j * 0.1 })); break;
      case "lost": [440, 349, 294, 220].forEach((f, j) => this.tone(f, 0.3, { type: "sawtooth", gain: 0.03, delay: j * 0.15 })); break;
      case "nope": this.tone(170, 0.1, { type: "square", gain: 0.03 }); break;
    }
  }
}
