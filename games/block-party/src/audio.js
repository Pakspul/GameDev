// Synthesised sounds (WebAudio, no files): a pop to pick up, a soft thud when a piece lands, a bright burst
// for cleared lines that climbs with the combo, a ting for each gem, a fanfare for a perfect board or a won
// level. Silent until the first tap (browsers require one).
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
    g.gain.exponentialRampToValueAtTime(gain, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(c.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.08, freq = 1800, delay = 0, q = 1 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const buf = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain;
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  chime(notes, step = 0.08, type = "triangle", gain = 0.08, delay = 0) { notes.forEach((f, i) => this.tone(f, 0.28, { type, gain, delay: delay + i * step })); }

  play(e, delay = 0) {
    if (!this.ok(e.type, 0.02)) return;
    switch (e.type) {
      case "pick": this.tone(660, 0.06, { type: "triangle", gain: 0.05, to: 990 }); break;
      case "place": this.tone(180, 0.12, { type: "sine", gain: 0.16, to: 90, delay }); this.noise(0.05, { gain: 0.08, freq: 1400, delay }); break;
      case "clear": {
        // Up the scale with the combo, more notes for more lines.
        const base = 523 * Math.pow(2, Math.min(e.combo - 1, 8) / 12);
        const notes = [1, 1.25, 1.5, 2, 2.5].slice(0, Math.min(5, 2 + e.lines)).map((k) => base * k);
        this.noise(0.3, { gain: 0.1, freq: 3000, delay, q: 0.6 });
        this.chime(notes, 0.05, "triangle", 0.07, delay);
        break;
      }
      case "gem": this.tone(1568 + Math.random() * 200, 0.18, { type: "sine", gain: 0.05, delay }); this.tone(2349, 0.12, { type: "sine", gain: 0.03, delay: delay + 0.04 }); break;
      case "perfect": this.chime([523, 659, 784, 1046, 1318, 1568], 0.07, "triangle", 0.08, delay); break;
      case "deal": this.noise(0.18, { gain: 0.05, freq: 2400 }); break;
      case "bomb": this.noise(0.6, { gain: 0.3, freq: 300, q: 0.5 }); this.tone(120, 0.5, { type: "sawtooth", gain: 0.06, to: 40 }); break;
      case "undo": this.tone(700, 0.12, { type: "triangle", gain: 0.05, to: 400 }); break;
      case "won": this.chime([523, 659, 784, 1046, 1318], 0.1, "triangle", 0.09); break;
      case "stuck": this.chime([392, 330, 262], 0.12, "triangle", 0.05); break;
      case "lost": this.chime([440, 349, 294, 220], 0.15, "sawtooth", 0.04); break;
      case "nope": this.tone(170, 0.1, { type: "square", gain: 0.035 }); break;
      case "coins": this.chime([1046, 1318, 1568], 0.06, "sine", 0.06); break;
    }
  }
}
