// Synthesised sounds (WebAudio, no files): a soft pop for a find, higher with every one; a small chord when a kind
// is done; a rising line for the whole scene; lids, locks and everything in the picture you can tap. And per place
// a quiet background: water, gulls, crickets or wind. Silent until the first tap.
const SCALE = [0, 2, 4, 7, 9];
const between = (a, b) => a + Math.random() * (b - a);

export class Sound {
  constructor() { this.ctx = null; this.on = true; this.air = true; this.place = null; this.bed = null; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended" && !document.hidden) this.ctx.resume().then(() => this.ambient(this.place), () => {}); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.ctx.onstatechange = () => { if (this.ready && this.place && !this.bed) this.ambient(this.place); };      // it often only runs a moment after the tap
    const n = this.ctx.sampleRate * 2, b = this.noise = this.ctx.createBuffer(1, n, this.ctx.sampleRate), d = b.getChannelData(0);
    let last = 0;
    for (let i = 0; i < n; i++) d[i] = (last = last * 0.97 + (Math.random() * 2 - 1) * 0.12) * 1.6;
    for (let i = 0; i < 4000; i++) d[n - 4000 + i] = d[n - 4000 + i] * (1 - i / 4000) + d[i] * (i / 4000);        // so it goes round without a click
    this.ambient(this.place);
  }
  get ready() { return this.ctx && this.ctx.state === "running"; }
  tone(freq, dur, { type = "sine", gain = 0.1, to = null, delay = 0, out = this.ctx.destination } = {}) {
    const c = this.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gain, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(out);
    o.start(t); o.stop(t + dur + 0.02);
  }
  /** A puff of noise: leaves, cloth, water, a thud. */
  puff(freq, dur, { gain = 0.2, to = freq, q = 1, delay = 0, out = this.ctx.destination } = {}) {
    const c = this.ctx, t = c.currentTime + delay, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noise; f.type = "bandpass"; f.Q.value = q;
    f.frequency.setValueAtTime(freq, t); f.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(f).connect(g).connect(out); s.start(t, Math.random()); s.stop(t + dur + 0.02);
  }
  note(k) { return 330 * Math.pow(2, (SCALE[k % 5] + 12 * Math.floor(k / 5)) / 12); }
  play(name, n = 0) {
    if (!this.on || !this.ready || !SOUNDS[name]) return;
    SOUNDS[name](this, n);
  }
  /** The background of a place; null for none. */
  ambient(place) {
    this.place = place;
    if (this.bed) { const b = this.bed; this.bed = null; clearTimeout(b.timer); b.out.gain.setTargetAtTime(0.0001, this.ctx.currentTime, 0.3); setTimeout(() => { b.src.stop(); b.lfo.stop(); b.out.disconnect(); }, 1500); }
    if (!place || !this.on || !this.air || !this.ready) return;
    const c = this.ctx, out = c.createGain(), src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), lfo = c.createOscillator(), deep = c.createGain();
    const [freq, gain, rate] = { water: [500, 0.05, 0.13], sea: [420, 0.055, 0.09], night: [300, 0.03, 0.07], wind: [360, 0.045, 0.06], field: [800, 0.035, 0.1] }[place] || [500, 0.04, 0.1];
    out.gain.setValueAtTime(0.0001, c.currentTime); out.gain.setTargetAtTime(1, c.currentTime, 1.2); out.connect(c.destination);
    src.buffer = this.noise; src.loop = true; f.type = "lowpass"; f.frequency.value = freq; g.gain.value = gain;
    lfo.frequency.value = rate; deep.gain.value = gain * 0.6; lfo.connect(deep).connect(g.gain); lfo.start();
    src.connect(f).connect(g).connect(out); src.start();
    const bed = this.bed = { out, src, lfo, timer: 0 }, now = () => {
      if (this.bed !== bed) return;
      if (this.ready && !document.hidden) this.life(place, out);
      bed.timer = setTimeout(now, between(2200, 7000));
    };
    bed.timer = setTimeout(now, 1500);
  }
  life(place, out) {
    const quiet = { out, gain: 0.018 };
    if (place === "night") for (let i = 0; i < 3; i++) for (let k = 0; k < 3; k++) this.tone(4300 + between(-60, 60), 0.035, { ...quiet, gain: 0.006, delay: i * 0.42 + k * 0.055 });
    else if (place === "sea" && Math.random() < 0.6) for (let i = 0; i < 3; i++) this.tone(1250, 0.22, { ...quiet, type: "triangle", gain: 0.012, to: 820, delay: i * 0.3 });
    else if (place === "wind") [between(0, 4) | 0, between(5, 9) | 0].forEach((k, i) => this.tone(this.note(k + 5), 1.6, { ...quiet, gain: 0.008, delay: i * 0.5 }));
    else { const f = between(2300, 3300), n = 2 + ((Math.random() * 3) | 0); for (let i = 0; i < n; i++) this.tone(f * between(0.95, 1.1), 0.09, { ...quiet, to: f * between(0.8, 1.3), delay: i * 0.13 }); }
  }
}
const SOUNDS = {
  find(s, n) { s.tone(210, 0.09, { gain: 0.14, to: 520 }); s.tone(s.note(n % 11), 0.34, { type: "triangle", gain: 0.09, delay: 0.05 }); },
  kind(s) { [0, 2, 4].forEach((k, i) => s.tone(s.note(5 + k), 0.6, { type: "triangle", gain: 0.06, delay: 0.32 + i * 0.07 })); },
  miss(s) { s.tone(170, 0.07, { gain: 0.05, to: 130 }); },
  hint(s) { [7, 9, 11].forEach((k, i) => s.tone(s.note(k), 0.4, { gain: 0.04, delay: i * 0.09 })); },
  done(s) { [0, 2, 3, 5, 7, 8, 10].forEach((k, i) => s.tone(s.note(k), 0.8, { type: "triangle", gain: 0.07, delay: i * 0.1 })); },
  thanks(s) { [4, 6, 9].forEach((k, i) => s.tone(s.note(k), 0.5, { type: "triangle", gain: 0.06, delay: i * 0.12 })); },
  secret(s) { [9, 7, 9, 11, 14].forEach((k, i) => s.tone(s.note(k), 0.45, { gain: 0.05, delay: i * 0.08 })); },
  place(s) { [2, 4, 7, 9].forEach((k, i) => s.tone(s.note(k), 0.7, { type: "triangle", gain: 0.05, delay: 0.5 + i * 0.13 })); },
  tap(s) { s.tone(420, 0.06, { gain: 0.05, to: 560 }); },
  // lids and locks
  creak(s) { s.tone(190, 0.22, { type: "sawtooth", gain: 0.018, to: 330 }); s.puff(700, 0.12, { gain: 0.12, delay: 0.16 }); },
  click(s) { s.tone(1500, 0.03, { type: "square", gain: 0.02 }); s.tone(1100, 0.03, { type: "square", gain: 0.02, delay: 0.09 }); s.puff(500, 0.12, { gain: 0.15, delay: 0.1 }); },
  paper(s) { s.puff(2600, 0.2, { gain: 0.25, to: 1500, q: 0.6 }); },
  cloth(s) { s.puff(900, 0.3, { gain: 0.3, to: 400, q: 0.7 }); },
  clunk(s) { s.tone(120, 0.12, { gain: 0.14, to: 80 }); s.puff(1400, 0.06, { gain: 0.15 }); },
  door(s) { s.tone(150, 0.1, { gain: 0.12, to: 95 }); s.tone(230, 0.3, { type: "sawtooth", gain: 0.012, to: 420, delay: 0.08 }); },
  close(s) { s.tone(140, 0.1, { gain: 0.12, to: 85 }); s.puff(600, 0.08, { gain: 0.15 }); },
  unlock(s) { [0, 0.07, 0.14].forEach((d) => s.tone(1900 + d * 3000, 0.03, { type: "square", gain: 0.02, delay: d })); s.tone(s.note(8), 0.5, { type: "triangle", gain: 0.06, delay: 0.24 }); },
  rattle(s) { [0, 0.09, 0.18].forEach((d) => { s.puff(2100, 0.05, { gain: 0.16, q: 4, delay: d }); s.tone(260, 0.04, { gain: 0.05, delay: d }); }); },
  // everything else you can tap
  rustle(s) { [0, 0.08, 0.17].forEach((d) => s.puff(3000, 0.12, { gain: 0.2, to: 2000, q: 0.5, delay: d })); },
  thud(s) { s.tone(130, 0.12, { gain: 0.14, to: 70 }); },
  clank(s) { [820, 1340, 2010].forEach((f) => s.tone(f, 0.25, { type: "triangle", gain: 0.025 })); },
  splash(s) { s.puff(900, 0.35, { gain: 0.3, to: 350, q: 0.7 }); [0.1, 0.2].forEach((d) => s.tone(500, 0.08, { gain: 0.03, to: 900, delay: d })); },
  bells(s) { [0, 0.09, 0.2].forEach((d, i) => s.tone([2100, 2500, 2300][i], 0.35, { gain: 0.03, delay: d })); },
  bike(s) { [0, 0.13].forEach((d) => { s.tone(2300, 0.4, { gain: 0.035, delay: d }); s.tone(3450, 0.3, { gain: 0.015, delay: d }); }); },
  horn(s) { s.tone(116, 0.7, { type: "sawtooth", gain: 0.035 }); s.tone(174, 0.7, { type: "sawtooth", gain: 0.025 }); },
  buzz(s) { s.tone(190, 0.5, { type: "sawtooth", gain: 0.02, to: 230 }); s.tone(196, 0.5, { type: "sawtooth", gain: 0.02, to: 214 }); },
  gull(s) { [0, 0.17].forEach((d) => s.tone(1300, 0.15, { type: "triangle", gain: 0.05, to: 800, delay: d })); },
  honk(s) { [0, 0.16].forEach((d) => s.tone(330, 0.12, { type: "square", gain: 0.02, to: 280, delay: d })); },
  moo(s) { s.tone(150, 0.8, { type: "sawtooth", gain: 0.035, to: 115 }); },
  baa(s) { for (let i = 0; i < 6; i++) s.tone(420 - i * 12, 0.07, { type: "sawtooth", gain: 0.022, delay: i * 0.075 }); },
  hello(s) { const f = between(380, 620); [1, 1.25, 1.12].forEach((k, i) => s.tone(f * k, 0.09, { type: "triangle", gain: 0.05, to: f * k * 1.12, delay: i * 0.1 })); },
};
