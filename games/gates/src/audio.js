// Synthesised sounds (WebAudio, no files): a soft wooden tick for every cell a piece slides, a whoosh and a
// rising chime when a piece leaves (higher with every piece out), a dull knock for a piece that can't move,
// a little fanfare for a cleared board. Silent until the first tap (browsers require one).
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
  note(step) { const k = Math.max(0, step); return 392 * Math.pow(2, (SCALE[k % 5] + 12 * Math.floor(k / 5)) / 12); }

  play(e) {
    if (!this.ok(e.type, e.type === "tick" ? 0.035 : 0.02)) return;
    switch (e.type) {
      case "grab": this.tone(520, 0.05, { type: "triangle", gain: 0.04 }); break;
      case "tick": this.noise(0.035, { gain: 0.05, freq: 2400, q: 4 }); this.tone(300, 0.04, { type: "triangle", gain: 0.03 }); break;
      case "exit":
        this.noise(0.32, { gain: 0.07, freq: 700, q: 0.7, sweep: 3 });
        [0, 2, 4].forEach((k, j) => this.tone(this.note(e.n + k), 0.32, { type: "triangle", gain: 0.06, delay: 0.08 + j * 0.05 }));
        break;
      case "stuck": this.tone(140, 0.12, { type: "square", gain: 0.03, to: 110 }); this.noise(0.08, { gain: 0.05, freq: 500, q: 2 }); break;
      case "undo": this.tone(660, 0.08, { type: "triangle", gain: 0.04, to: 440 }); break;
      case "hint": [784, 988].forEach((f, j) => this.tone(f, 0.2, { gain: 0.05, delay: j * 0.08 })); break;
      case "won": [523, 659, 784, 1046, 1318].forEach((f, j) => this.tone(f, 0.32, { type: "triangle", gain: 0.08, delay: j * 0.1 })); break;
    }
  }
}
