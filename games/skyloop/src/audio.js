// Synthesised sounds (WebAudio, no files): a click to pick up, a thunk to set down, a chime for a merge that
// climbs with the tier, a soft tick for coins off a lap, a cash-register blip for buying, a whoosh for turbo,
// fanfares for a new plane, a new airfield and a new season, a pop for a balloon, rising ticks for a merge chain. Silent until the first tap (browsers require one).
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
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 2);
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q; g.gain.value = gain;
    src.connect(f).connect(g).connect(c.destination);
    src.start(t);
  }
  chime(notes, step = 0.08, type = "triangle", gain = 0.08) { notes.forEach((f, i) => this.tone(f, 0.28, { type, gain, delay: i * step })); }

  play(e) {
    if (!this.ok(e.type, e.type === "lap" ? 0.09 : 0.02)) return;
    switch (e.type) {
      case "pick": this.tone(760, 0.06, { type: "triangle", gain: 0.05, to: 1100 }); break;
      case "move": case "swap": this.noise(0.07, { gain: 0.1, freq: 700 }); break;
      case "merge": {
        const steps = [0, 2, 4, 5, 7, 9, 11], n = e.tier - 2;
        const f = 330 * Math.pow(2, (Math.floor(n / 7) * 12 + steps[((n % 7) + 7) % 7]) / 12);
        this.tone(f, 0.3, { type: "triangle", gain: 0.09 }); this.tone(f * 1.5, 0.35, { type: "sine", gain: 0.05, delay: 0.06 });
        break;
      }
      case "lap": this.tone(1568, 0.07, { type: "sine", gain: 0.025 }); this.tone(2093, 0.09, { type: "sine", gain: 0.02, delay: 0.04 }); break;
      case "buy": this.tone(988, 0.08, { type: "square", gain: 0.03 }); this.tone(1319, 0.14, { type: "square", gain: 0.03, delay: 0.07 }); break;
      case "crate": this.noise(0.12, { gain: 0.14, freq: 300 }); this.tone(140, 0.12, { type: "triangle", gain: 0.06, to: 90 }); break;
      case "open": this.noise(0.18, { gain: 0.08, freq: 2400 }); this.chime([784, 988, 1319], 0.05, "triangle", 0.06); break;
      case "sell": this.noise(0.3, { gain: 0.1, freq: 500 }); this.tone(400, 0.25, { type: "sawtooth", gain: 0.025, to: 120 }); break;
      case "turbo": if (e.on) { this.noise(0.6, { gain: 0.12, freq: 900, q: 0.6 }); this.tone(220, 0.6, { type: "sawtooth", gain: 0.03, to: 660 }); } break;
      case "best": this.chime([523, 659, 784, 1046], 0.07, "triangle", 0.08); break;
      case "airfield": this.chime([523, 659, 784, 1046, 1318, 1568], 0.09, "triangle", 0.09); break;
      case "nope": this.tone(180, 0.1, { type: "square", gain: 0.035 }); break;
      case "balloon": this.tone(520, 0.25, { type: "sine", gain: 0.035, to: 700 }); break;
      case "pop": this.noise(0.08, { gain: 0.16, freq: 2600, q: 0.8 }); this.chime([880, 1175, 1568], 0.05, "triangle", 0.06); break;
      case "chain": { const f = 660 * Math.pow(2, Math.min(12, e.n - 3) / 12); this.tone(f, 0.12, { type: "triangle", gain: 0.06 }); this.tone(f * 2, 0.1, { type: "sine", gain: 0.03, delay: 0.05 }); break; }
      case "order": this.chime([659, 880, 1109, 1319], 0.06, "triangle", 0.07); break;
      case "perk": this.chime([392, 523, 784], 0.07, "sine", 0.08); this.noise(0.25, { gain: 0.05, freq: 3000 }); break;
      case "school": case "season": this.chime([392, 523, 659, 784, 1046, 1318, 1568, 2093], 0.08, "triangle", 0.08); break;
    }
  }
}
