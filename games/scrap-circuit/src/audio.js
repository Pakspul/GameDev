// Sounds made in code (WebAudio, no files): your engine (a buzzing note that follows your speed and
// rises with the turbo), tyres squealing, the guns, hits, crashes, explosions, pickups and the start
// lights. Silent until the first tap; suspended while paused or hidden.
export class Sound {
  constructor() { this.ctx = null; this.on = true; this.last = {}; this.engine = null; }

  unlock() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const c = this.ctx = new AC();
    this.master = c.createGain(); this.master.gain.value = 0.7; this.master.connect(c.destination);
    this.noiseBuf = c.createBuffer(1, c.sampleRate, c.sampleRate);
    const d = this.noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  suspend() { this.engineOff(); if (this.ctx && this.ctx.state === "running") this.ctx.suspend(); }
  ready(name, gap) {
    const c = this.ctx;
    if (!this.on || !c || c.state !== "running") return false;
    if (gap && c.currentTime - (this.last[name] || -1) < gap) return false;
    this.last[name] = c.currentTime;
    return true;
  }
  tone(f, dur, { type = "sine", gain = 0.1, to = null, delay = 0 } = {}) {
    const c = this.ctx, t = c.currentTime + delay, o = c.createOscillator(), g = c.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(this.master); o.start(t); o.stop(t + dur + 0.03);
  }
  noise(dur, { gain = 0.1, freq = 1000, q = 0.8, to = null, delay = 0, type = "lowpass" } = {}) {
    const c = this.ctx, t = c.currentTime + delay, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noiseBuf; f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
    if (to) f.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(f).connect(g).connect(this.master); s.start(t, Math.random() * 0.5); s.stop(t + dur + 0.03);
  }

  /** Your engine and tyres, every frame while racing. */
  drive(speed, top, throttle, slip, turbo) {
    if (!this.ready("drive")) { this.engineOff(); return; }
    const c = this.ctx;
    if (!this.engine) {
      const o = c.createOscillator(), o2 = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain();
      o.type = "sawtooth"; o2.type = "square"; o2.detune.value = -1200;
      f.type = "lowpass"; f.frequency.value = 600; f.Q.value = 3;
      g.gain.value = 0;
      o.connect(f); o2.connect(f); f.connect(g).connect(this.master);
      o.start(); o2.start();
      const sq = c.createBufferSource(), sf = c.createBiquadFilter(), sg = c.createGain();
      sq.buffer = this.noiseBuf; sq.loop = true; sf.type = "bandpass"; sf.frequency.value = 1800; sf.Q.value = 6; sg.gain.value = 0;
      sq.connect(sf).connect(sg).connect(this.master); sq.start();
      this.engine = { o, o2, f, g, sq, sg };
    }
    const e = this.engine, t = c.currentTime, k = Math.min(1.3, Math.abs(speed) / top);
    // A few "gears": the note climbs and drops back as the car speeds up.
    const gear = Math.min(3, Math.floor(k * 4)), within = k * 4 - gear;
    const f = 55 + gear * 8 + within * 55 + (turbo ? 25 : 0);
    e.o.frequency.setTargetAtTime(f, t, 0.05); e.o2.frequency.setTargetAtTime(f, t, 0.05);
    e.f.frequency.setTargetAtTime(380 + throttle * 700 + k * 500, t, 0.08);
    e.g.gain.setTargetAtTime(0.05 + throttle * 0.04, t, 0.08);
    e.sg.gain.setTargetAtTime(slip > 3.5 ? Math.min(0.06, (slip - 3.5) * 0.012) : 0, t, 0.05);
  }
  engineOff() {
    if (!this.engine) return;
    const e = this.engine;
    try { e.o.stop(); e.o2.stop(); e.sq.stop(); } catch (err) { /* already stopped */ }
    this.engine = null;
  }

  /** What happened this frame; `me` is your car's id, so your own hits sound closer. */
  events(list, me) {
    if (!this.ctx || !this.on) return;
    for (const e of list) {
      switch (e.type) {
        case "count": if (this.ready("count")) this.tone(440, 0.22, { type: "square", gain: 0.06 }); break;
        case "go": if (this.ready("go")) this.tone(880, 0.5, { type: "square", gain: 0.07 }); break;
        case "gun": if (this.ready("gun" + (e.car === me ? "me" : ""), e.car === me ? 0.06 : 0.12)) { const k = e.car === me ? 1 : 0.4; this.noise(0.06, { gain: 0.09 * k, freq: 2600, type: "bandpass", q: 1.2 }); this.tone(180, 0.05, { type: "square", gain: 0.03 * k }); } break;
        case "hit": if (this.ready("hit", 0.05)) this.tone(e.car === me ? 520 : 900, 0.04, { type: "triangle", gain: e.car === me ? 0.07 : 0.035 }); break;
        case "wall": if (e.car === me && this.ready("wall", 0.12)) { const k = Math.min(1, e.power / 18); this.noise(0.18, { gain: 0.1 + k * 0.15, freq: 500, to: 120 }); this.tone(90, 0.15, { type: "square", gain: 0.04 * k }); } break;
        case "ram": if ((e.a === me || e.b === me) && this.ready("ram", 0.1)) { const k = Math.min(1, e.power / 15); this.noise(0.22, { gain: 0.12 + k * 0.18, freq: 900, to: 150 }); this.tone(130, 0.2, { type: "sawtooth", gain: 0.05 * k, to: 60 }); } break;
        case "boom": if (this.ready("boom", 0.05)) { this.noise(0.7, { gain: 0.3, freq: 1400, to: 60 }); this.tone(100, 0.6, { type: "triangle", gain: 0.12, to: 35 }); } break;
        case "wreck": if (this.ready("wreck", 0.05)) { this.noise(1.3, { gain: 0.36, freq: 1100, to: 40 }); this.tone(80, 1.0, { type: "triangle", gain: 0.15, to: 28 }); } break;
        case "pick":
          if (e.car !== me) break;
          if (e.kind === "cash") [1046, 1568].forEach((f, i) => this.tone(f, 0.12, { type: "triangle", gain: 0.07, delay: i * 0.06 }));
          else if (e.kind === "repair") [523, 659, 784].forEach((f, i) => this.tone(f, 0.16, { type: "sine", gain: 0.08, delay: i * 0.07 }));
          else if (e.kind === "turbo") this.tone(400, 0.3, { type: "sawtooth", gain: 0.04, to: 1200 });
          else this.noise(0.12, { gain: 0.1, freq: 1800, type: "bandpass" });
          break;
        case "drop": if (e.car === me) this.tone(160, 0.12, { type: "square", gain: 0.05, to: 90 }); break;
        case "turbo": if (e.car === me) this.noise(1.2, { gain: 0.12, freq: 600, to: 3000, type: "bandpass", q: 2 }); break;
        case "oil": if (e.car === me) this.noise(0.4, { gain: 0.1, freq: 300, to: 800, type: "bandpass", q: 3 }); break;
        case "lap": if (e.car === me) [784, 1046].forEach((f, i) => this.tone(f, 0.18, { type: "triangle", gain: 0.07, delay: i * 0.1 })); break;
        case "finish": if (e.car === me) [523, 659, 784, 1046, 1318].forEach((f, i) => this.tone(f, 0.28, { type: "triangle", gain: 0.08, delay: i * 0.1 })); break;
      }
    }
  }

  ui(kind) {
    if (!this.ready("ui", 0.03)) return;
    if (kind === "buy") [784, 1175].forEach((f, i) => this.tone(f, 0.12, { type: "triangle", gain: 0.07, delay: i * 0.07 }));
    else if (kind === "nope") this.tone(170, 0.14, { type: "square", gain: 0.05 });
    else if (kind === "repair") [392, 523, 659].forEach((f, i) => this.tone(f, 0.12, { type: "sine", gain: 0.07, delay: i * 0.06 }));
    else this.tone(1200, 0.03, { type: "triangle", gain: 0.03 });
  }
}
