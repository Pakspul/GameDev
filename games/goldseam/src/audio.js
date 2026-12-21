// Synthesised sounds (WebAudio, no files): the clink of a shard, a shimmer where the gold runs, and one plucked note
// for every shard that goes in. Each parcel has its own scale, so a pot from Kyoto sounds different from one from
// Fez; a finished pot plays its own tune back. Silent until the first tap (browsers require one).
const SCALES = {
  kyoto: [0, 1, 5, 7, 10], delft: [0, 2, 4, 7, 9], aegean: [0, 2, 3, 7, 9],
  jingdezhen: [0, 2, 5, 7, 9], fez: [0, 1, 4, 5, 7], home: [0, 4, 5, 7, 11],
};
const CLINK = [1, 2.32, 3.87, 5.21]; // how a bit of fired clay rings: nothing in tune with anything

export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; this.scale = SCALES.kyoto; this.tune = []; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const c = this.ctx = new AC();
    this.out = c.createGain(); this.out.gain.value = 0.9; this.out.connect(c.destination);
    // a small room: two echoes that fade into each other
    const d = c.createDelay(1), f = c.createGain(), lp = c.createBiquadFilter(), wet = c.createGain();
    d.delayTime.value = 0.19; f.gain.value = 0.36; lp.type = "lowpass"; lp.frequency.value = 2200; wet.gain.value = 0.3;
    this.send = c.createGain(); this.send.connect(d); d.connect(lp).connect(f).connect(d); lp.connect(wet).connect(this.out);
  }
  /** A new pot: which scale, and the notes it has so far. */
  pot(parcel, notes) { this.scale = SCALES[parcel] || SCALES.kyoto; this.tune = Array.from({ length: notes }, (_, i) => this.step(i)); }
  step(i) { const s = this.scale, up = [0, 2, 1, 3, 4, 2, 5, 4, 6, 3, 5, 7, 6, 8, 5, 7, 9, 8, 10, 7][i % 20]; return 293.7 * 2 ** ((s[up % 5] + 12 * Math.floor(up / 5)) / 12); }
  ok(name, gap = 0.03) {
    const c = this.ctx;
    if (!this.on || !c || c.state !== "running") return false;
    if (c.currentTime - (this.last[name] ?? -1) < gap) return false;
    this.last[name] = c.currentTime;
    return true;
  }
  tone(freq, dur, { type = "sine", gain = 0.1, delay = 0, room = 0.5, to = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain(), s = c.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.gain.value = room; o.connect(g); g.connect(this.out); g.connect(s).connect(this.send);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.05, freq = 3000, q = 1, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, b = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 3;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = b; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain;
    s.connect(f).connect(g).connect(this.out); s.start(t);
  }
  clink(base, gain, delay = 0) { CLINK.forEach((m, i) => this.tone(base * m * (0.985 + Math.random() * 0.03), 0.16 / (i + 1) + 0.03, { gain: gain / (i + 1.3), delay, room: 0.35 })); this.noise(0.025, { gain: gain * 0.7, freq: 5200, q: 0.8, delay }); }
  pluck(freq, gain, delay = 0) { this.tone(freq, 1.3, { type: "triangle", gain, delay, room: 0.8 }); this.tone(freq * 2, 0.6, { gain: gain * 0.4, delay }); this.tone(freq * 3.01, 0.22, { gain: gain * 0.2, delay }); }

  play(type) {
    if (!this.ok(type)) return;
    switch (type) {
      case "grab": this.clink(1180, 0.045); break;
      case "back": this.clink(820, 0.035); break;
      case "turn": this.clink(1500, 0.03); break;
      case "slip": this.clink(430, 0.1); this.clink(390, 0.06, 0.09); break;
      case "loose": this.clink(620, 0.06); this.tone(196, 0.25, { type: "triangle", gain: 0.05, to: 165 }); break;
      case "set": { const f = this.step(this.tune.length); this.tune.push(f); this.clink(1010, 0.08); this.pluck(f, 0.13, 0.12); break; }
      case "gold": for (let i = 0; i < 6; i++) this.tone(2100 + Math.random() * 2600, 0.5, { gain: 0.009, delay: i * 0.07 + Math.random() * 0.04, room: 1 }); this.noise(0.5, { gain: 0.012, freq: 7000, q: 0.6 }); break;
      case "hint": this.pluck(this.step(2), 0.06); this.pluck(this.step(4), 0.06, 0.12); break;
      case "done": {
        const gap = Math.min(0.13, 1.7 / Math.max(1, this.tune.length));
        this.tune.forEach((f, i) => this.pluck(f, 0.08, 0.35 + i * gap));
        const end = 0.45 + this.tune.length * gap;
        [0, 2, 4].forEach((k) => this.pluck(this.step(0) * 2 ** ([0, this.scale[3], 12][k / 2] / 12), 0.1, end));
        this.tone(this.step(0) / 2, 2.6, { gain: 0.12, delay: end, room: 0.8 });
        break;
      }
    }
  }
}
