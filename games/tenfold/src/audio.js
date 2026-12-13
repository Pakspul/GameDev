// Synthesised sounds (WebAudio, no files): a click to pick up, a clack when pieces land, a chime for a
// merge that climbs with the number made, a shuffle for a deal, a fanfare for a new target. Silent until
// the first tap (browsers require one).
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
  noise(dur, { gain = 0.08, freq = 1800, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const buf = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; g.gain.value = gain;
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  clack(n = 1, delay = 0) { for (let k = 0; k < Math.min(n, 5); k++) this.noise(0.05, { gain: 0.12, freq: 2600 + k * 200, delay: delay + k * 0.035 }); }
  chime(notes, step = 0.08, type = "triangle", gain = 0.08) { notes.forEach((f, i) => this.tone(f, 0.25, { type, gain, delay: i * step })); }

  play(e, delay = 0) {
    if (!this.ok(e.type + (e.i ?? ""), 0.02)) return;
    switch (e.type) {
      case "pick": this.tone(900, 0.05, { type: "triangle", gain: 0.05, to: 1200 }); break;
      case "move": this.clack(e.n, delay + 0.18); break;
      case "place": this.noise(0.08, { gain: 0.12, freq: 900, delay: delay + 0.2 }); this.tone(220, 0.1, { type: "triangle", gain: 0.06, delay: delay + 0.2, to: 150 }); break;
      case "merge": {
        // Up a major scale with the number made, so higher merges sound higher.
        const steps = [0, 2, 4, 5, 7, 9, 11];
        const n = e.to - 2, f = 392 * Math.pow(2, (Math.floor(n / 7) * 12 + steps[((n % 7) + 7) % 7]) / 12);
        this.tone(f, 0.3, { type: "triangle", gain: 0.09, delay }); this.tone(f * 1.5, 0.35, { type: "sine", gain: 0.05, delay: delay + 0.06 });
        break;
      }
      case "deal": this.noise(0.25, { gain: 0.08, freq: 3200 }); this.clack(3, 0.15); break;
      case "target": this.chime([523, 659, 784, 1046], 0.07, "triangle", 0.08); break;
      case "unlock": this.chime([784, 988, 1175, 1568], 0.06, "sine", 0.07); break;
      case "clear": this.noise(0.35, { gain: 0.14, freq: 600 }); this.tone(500, 0.3, { type: "sawtooth", gain: 0.03, to: 120 }); break;
      case "undo": this.tone(700, 0.12, { type: "triangle", gain: 0.05, to: 400 }); break;
      case "won": this.chime([523, 659, 784, 1046, 1318], 0.09, "triangle", 0.09); break;
      case "lost": this.chime([440, 349, 294, 220], 0.15, "sawtooth", 0.04); break;
      case "park": case "stash": this.tone(520, 0.08, { type: "triangle", gain: 0.06, to: 330 }); break;
      case "unpark": this.tone(330, 0.08, { type: "triangle", gain: 0.06, to: 520 }); this.clack(e.n, delay + 0.18); break;
      case "wild": this.chime([988, 1319], 0.05, "sine", 0.06); break;
      case "thaw": this.noise(0.3, { gain: 0.09, freq: 5200 }); this.chime([1568, 2093], 0.07, "sine", 0.05); break;
      case "order": this.chime([659, 880, 1175], 0.06, "triangle", 0.09); break;
      case "nope": this.tone(180, 0.1, { type: "square", gain: 0.035 }); break;
    }
  }
}
