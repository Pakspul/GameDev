// Synthesised sounds (WebAudio, no files): a pick on rock for Mine, a blip to build and grow, a chime for
// research and for something new appearing, a whoosh for a launch, thuds for hits and rocks, a sweep for a scan, a
// hum for Brace, a zap for a drone's bolt, a boom for a drone, a sparkle for a find, fanfares for an arrival and a
// new outpost. Silent until the first tap.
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
    if (!this.ok(e.type, e.type === "loot" || e.type === "hit" ? 0.12 : 0.03)) return;
    switch (e.type) {
      case "tap": this.noise(0.05, { gain: 0.12, freq: 2600, q: 2 }); this.tone(520, 0.05, { type: "square", gain: 0.02 }); break;
      case "build": this.chime([660, 990], 0.06, "square", 0.03); break;
      case "upgrade": this.tone(880, 0.08, { type: "square", gain: 0.025 }); this.tone(1175, 0.1, { type: "square", gain: 0.02, delay: 0.05 }); break;
      case "milestone": this.chime([660, 880, 1320], 0.06, "triangle", 0.07); break;
      case "research": this.chime([523, 784, 1046, 1568], 0.08, "sine", 0.07); break;
      case "unfold": this.chime([1046, 1318], 0.12, "sine", 0.05); break;
      case "repair": case "shipup": this.noise(0.15, { gain: 0.08, freq: 1200 }); this.chime([440, 660], 0.07, "triangle", 0.05); break;
      case "launch": this.noise(0.9, { gain: 0.12, freq: 600, q: 0.5 }); this.tone(110, 0.9, { type: "sawtooth", gain: 0.03, to: 440 }); break;
      case "hit": this.noise(0.12, { gain: e.hull ? 0.16 : 0.08, freq: e.hull ? 300 : 900 }); break;
      case "brace": this.tone(220, 0.5, { type: "sine", gain: 0.08, to: 330 }); this.tone(440, 0.4, { type: "triangle", gain: 0.03 }); break;
      case "scan": this.tone(400, 0.4, { type: "sine", gain: 0.07, to: 1600 }); break;
      case "near": this.tone(1318, 0.12, { type: "sine", gain: 0.04 }); break;
      case "miss": this.tone(500, 0.25, { type: "sine", gain: 0.04, to: 250 }); break;
      case "loot": this.tone(1568, 0.06, { type: "sine", gain: 0.03 }); break;
      case "kill": this.noise(0.5, { gain: 0.16, freq: 200, q: 0.7 }); this.tone(160, 0.4, { type: "sawtooth", gain: 0.03, to: 50 }); break;
      case "stop": case "fight": this.tone(330, 0.15, { type: "square", gain: 0.03 }); break;
      case "log": this.chime([784, 659, 784], 0.12, "sine", 0.05); break;
      case "arrive": case "claim": this.chime([392, 523, 659, 784, 1046], 0.09, "triangle", 0.08); break;
      case "wreck": this.noise(0.8, { gain: 0.16, freq: 250, q: 0.6 }); break;
      case "nope": this.tone(180, 0.1, { type: "square", gain: 0.035 }); break;
      case "crash": this.noise(0.25, { gain: 0.18, freq: 220, q: 0.8 }); this.tone(90, 0.2, { type: "square", gain: 0.03, to: 50 }); break;
      case "pass": this.tone(700, 0.12, { type: "sine", gain: 0.02, to: 500 }); break;
      case "fire": this.tone(1200, 0.12, { type: "sawtooth", gain: 0.015, to: 300 }); break;
      case "find": this.chime([880, 1175, 1568, 2093], 0.07, "sine", 0.07); break;
      case "fork": case "route": this.chime([523, 659], 0.1, "triangle", 0.05); break;
      case "leg": this.noise(0.6, { gain: 0.1, freq: 500, q: 0.5 }); this.tone(140, 0.6, { type: "sawtooth", gain: 0.025, to: 520 }); break;
      case "mend": this.chime([392, 523, 659], 0.1, "sine", 0.06); break;
      case "event": this.chime([1046, 784, 1046], 0.1, "sine", 0.05); break;
      case "project": this.chime([392, 494, 587, 784], 0.08, "triangle", 0.07); break;
      case "spec": case "fit": case "place": case "answer": this.tone(988, 0.1, { type: "triangle", gain: 0.04 }); break;
    }
  }
}
