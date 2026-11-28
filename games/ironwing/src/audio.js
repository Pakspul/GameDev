// Synthesised sounds (WebAudio, no files): a soft tick for the guns, crunchy noise for explosions sized to
// what blew up, a chime for credits, an alarm when the boss comes, a lock-on beep and a whoosh for SAM
// launches. Silent until the first tap.
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; this.master = null; }
  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.gain.value = 0.8;
    this.master.connect(this.ctx.destination);
    this.noiseBuf = this.ctx.createBuffer(1, this.ctx.sampleRate, this.ctx.sampleRate);
    const d = this.noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  suspend() { if (this.ctx && this.ctx.state === "running") this.ctx.suspend(); }
  ok(name, gap) {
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
    o.connect(g).connect(this.master);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, { gain = 0.1, freq = 1000, q = 0.8, to = null, delay = 0, type = "lowpass" } = {}) {
    const c = this.ctx, t = c.currentTime + delay;
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    src.buffer = this.noiseBuf;
    f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
    if (to) f.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(gain, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(f).connect(g).connect(this.master);
    src.start(t, Math.random() * 0.5); src.stop(t + dur + 0.02);
  }

  /** Once per step, the guns that fired (quiet, and at most a few times a second). */
  gun(id) {
    if (!id || !this.ok("gun", 0.075)) return;
    if (id === "lance") this.tone(900, 0.12, { type: "sawtooth", gain: 0.022, to: 300 });
    else if (id === "seekers") this.noise(0.08, { gain: 0.03, freq: 2400, type: "bandpass" });
    else if (id === "arc") this.tone(2400, 0.05, { type: "square", gain: 0.012, to: 1200 });
    else this.tone(1500, 0.035, { type: "square", gain: 0.012, to: 900 });
  }
  hits(n) { if (n && this.ok("hit", 0.05)) this.tone(320 + Math.random() * 60, 0.03, { type: "triangle", gain: 0.03 }); }

  play(e) {
    if (!this.ctx || !this.on) return;
    switch (e.type) {
      case "boom": {
        if (!this.ok("boom" + (e.size > 20 ? "L" : "S"), e.size > 20 ? 0.08 : 0.04)) return;
        const big = Math.min(1, e.size / 30);
        this.noise(0.25 + big * 0.6, { gain: 0.12 + big * 0.16, freq: 1800 - big * 1200, to: 80 });
        this.tone(140 - big * 60, 0.2 + big * 0.4, { type: "triangle", gain: 0.06 + big * 0.08, to: 40 });
        break;
      }
      case "pick":
        if (e.kind === "credit") { if (this.ok("coin", 0.03)) this.tone(e.value > 5 ? 1568 : 1318, 0.08, { type: "triangle", gain: 0.05, to: e.value > 5 ? 2093 : 1568 }); }
        else if (e.kind === "power") [523, 784, 1046, 1568].forEach((f, i) => this.tone(f, 0.14, { type: "triangle", gain: 0.07, delay: i * 0.06 }));
        else [660, 990].forEach((f, i) => this.tone(f, 0.18, { type: "sine", gain: 0.07, delay: i * 0.08 }));
        break;
      case "hurt":
        if (!this.ok("hurt", 0.08)) return;
        if (e.shield) { this.tone(1800, 0.12, { type: "sawtooth", gain: 0.03, to: 500 }); this.noise(0.1, { gain: 0.05, freq: 4000, type: "highpass" }); }
        else { this.noise(0.3, { gain: 0.2, freq: 900, to: 120 }); this.tone(90, 0.3, { type: "square", gain: 0.05, to: 50 }); }
        break;
      case "special":
        if (e.id === "pulse") { this.noise(1.1, { gain: 0.25, freq: 3000, to: 60 }); this.tone(220, 0.9, { type: "sawtooth", gain: 0.06, to: 40 }); }
        else if (e.id === "beam") { this.tone(160, 1.8, { type: "sawtooth", gain: 0.05, to: 120 }); this.tone(1200, 1.8, { type: "sine", gain: 0.03, to: 900 }); }
        else { for (let i = 0; i < 6; i++) this.noise(0.12, { gain: 0.06, freq: 2600, type: "bandpass", delay: i * 0.04 }); }
        break;
      case "bossIn": for (let i = 0; i < 3; i++) { this.tone(440, 0.28, { type: "square", gain: 0.05, delay: i * 0.5 }); this.tone(330, 0.22, { type: "square", gain: 0.05, delay: i * 0.5 + 0.25 }); } break;
      case "bossDown": this.noise(2.2, { gain: 0.3, freq: 1200, to: 40 }); this.tone(110, 2, { type: "triangle", gain: 0.12, to: 30 }); break;
      case "bossPart": this.tone(220, 0.4, { type: "sawtooth", gain: 0.05, to: 60 }); break;
      case "phase": this.tone(180, 0.5, { type: "sawtooth", gain: 0.05, to: 360 }); break;
      case "warn": if (this.ok("warn", 0.4)) [880, 880].forEach((f, i) => this.tone(f, 0.08, { type: "square", gain: 0.04, delay: i * 0.14 })); break;
      case "block": if (this.ok("block", 0.06)) this.tone(2600, 0.06, { type: "triangle", gain: 0.04, to: 1800 }); break;
      case "lock": if (this.ok("lock", 0.3)) [1760, 1760].forEach((f, i) => this.tone(f, 0.05, { type: "square", gain: 0.025, delay: i * 0.1 })); break;
      case "radarcall": if (this.ok("radarcall", 0.5)) [660, 990, 1320].forEach((f, i) => this.tone(f, 0.12, { type: "sine", gain: 0.04, delay: i * 0.09 })); break;
      case "launch":
        if (!this.ok("launch", 0.12)) return;
        this.noise(0.7, { gain: 0.1, freq: 500, to: 2600, q: 1.4, type: "bandpass" });
        this.tone(90, 0.35, { type: "triangle", gain: 0.06, to: 45 });
        break;
      case "surface": this.noise(1.2, { gain: 0.22, freq: 3200, to: 200 }); this.tone(70, 1.4, { type: "sawtooth", gain: 0.08, to: 40 }); break;
      case "pop": if (this.ok("pop", 0.05)) { this.noise(0.14, { gain: 0.08, freq: 2400, to: 300 }); this.tone(520, 0.1, { type: "triangle", gain: 0.03, to: 160 }); } break;
      case "takeoff":
        if (!this.ok("takeoff", 0.3)) return;
        if (e.heli) for (let i = 0; i < 8; i++) this.noise(0.06, { gain: 0.035, freq: 260, type: "lowpass", delay: i * 0.11 });
        else { this.noise(1.4, { gain: 0.07, freq: 300, to: 1600, q: 0.8, type: "bandpass" }); this.tone(120, 1.2, { type: "sawtooth", gain: 0.02, to: 320 }); }
        break;
      case "blast": if (this.ok("blast", 0.08)) { this.noise(0.7, { gain: 0.16, freq: 700, to: 60 }); this.tone(70, 0.6, { type: "triangle", gain: 0.08, to: 30 }); } break;
      case "radarDown": [1400, 1000, 700].forEach((f, i) => this.tone(f, 0.08, { type: "square", gain: 0.025, delay: i * 0.07 })); break;
      case "secret": [1046, 1568, 2093].forEach((f, i) => this.tone(f, 0.14, { type: "sine", gain: 0.06, delay: i * 0.08 })); break;
      case "flak": if (this.ok("flak", 0.06)) this.noise(0.12, { gain: 0.06, freq: 1400, to: 300 }); break;
      case "formation": [1046, 1318, 1568].forEach((f, i) => this.tone(f, 0.1, { type: "triangle", gain: 0.04, delay: i * 0.05 })); break;
      case "lost": [392, 330, 262, 196].forEach((f, i) => this.tone(f, 0.3, { type: "sawtooth", gain: 0.05, delay: 0.3 + i * 0.18 })); break;
      case "won": [523, 659, 784, 1046, 1318].forEach((f, i) => this.tone(f, 0.25, { type: "triangle", gain: 0.07, delay: i * 0.1 })); break;
      case "buy": [784, 1175].forEach((f, i) => this.tone(f, 0.12, { type: "triangle", gain: 0.07, delay: i * 0.07 })); break;
      case "sell": [1175, 784].forEach((f, i) => this.tone(f, 0.12, { type: "triangle", gain: 0.06, delay: i * 0.07 })); break;
      case "nope": this.tone(180, 0.12, { type: "square", gain: 0.04 }); break;
      case "tap": this.tone(1200, 0.03, { type: "triangle", gain: 0.03 }); break;
    }
  }
}
