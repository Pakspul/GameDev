// Synthesised sounds (WebAudio, no files): a soft pop for a find, higher with every one; a small chord when a
// kind is done; a rising line for the whole scene; a shimmer for a hint. Silent until the first tap.
const SCALE = [0, 2, 4, 7, 9];

export class Sound {
  constructor() { this.ctx = null; this.on = true; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC) this.ctx = new AC();
  }
  tone(freq, dur, { type = "sine", gain = 0.1, to = null, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gain, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  note(k) { return 330 * Math.pow(2, (SCALE[k % 5] + 12 * Math.floor(k / 5)) / 12); }
  play(name, n = 0) {
    if (!this.on || !this.ctx || this.ctx.state !== "running") return;
    if (name === "find") {
      this.tone(210, 0.09, { gain: 0.14, to: 520 });
      this.tone(this.note(n % 11), 0.34, { type: "triangle", gain: 0.09, delay: 0.05 });
    } else if (name === "kind") [0, 2, 4].forEach((k, i) => this.tone(this.note(5 + k), 0.6, { type: "triangle", gain: 0.06, delay: 0.32 + i * 0.07 }));
    else if (name === "miss") this.tone(170, 0.07, { gain: 0.05, to: 130 });
    else if (name === "hint") [7, 9, 11].forEach((k, i) => this.tone(this.note(k), 0.4, { gain: 0.04, delay: i * 0.09 }));
    else if (name === "done") [0, 2, 3, 5, 7, 8, 10].forEach((k, i) => this.tone(this.note(k), 0.8, { type: "triangle", gain: 0.07, delay: i * 0.1 }));
  }
}
