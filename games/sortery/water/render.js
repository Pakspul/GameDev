// Sortery · Water: draws the bottles on a 2D canvas and animates pouring.
//
// No rules live here. The shell (game.js) owns the level and changes it at once when a move is made;
// it then tells the renderer what happened (pour, select, hint, ...), and the renderer animates from
// what was to what is. While a pour runs, the renderer draws the poured layers back on top of the
// source and leaves them off the target, so the logical state never waits for an animation.
//
// Liquid is drawn the way it really sits in a glass: every bottle's inside is a polygon, and a layer is
// the slice of it between two horizontal lines. Upright, a unit of liquid is one band of equal height.
// Tilted, the same amount (the area of that band) is found again by bisection, so the liquid stays level
// and runs towards the mouth while the bottle turns.
//
// Drawing happens only while something moves (a pour, a lift, a particle); an idle board costs nothing.
function WaterRender(canvas, opt) {
  "use strict";
  const ctx = canvas.getContext("2d");
  const SPEED = opt.reducedMotion ? 0.6 : 1;
  const TAU = Math.PI * 2;

  // ---------------------------------------------------------------- colour helpers
  function rgb(hex) { const n = parseInt(hex.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
  function mix(a, b, t) {
    const x = rgb(a), y = rgb(b);
    return "rgb(" + Math.round(x[0] + (y[0] - x[0]) * t) + "," + Math.round(x[1] + (y[1] - x[1]) * t) + "," + Math.round(x[2] + (y[2] - x[2]) * t) + ")";
  }
  const toHex = s => { const m = s.match(/\d+/g).map(Number); return "#" + m.map(v => v.toString(16).padStart(2, "0")).join(""); };
  const MURK = "#4a4360";

  // ---------------------------------------------------------------- icons (same shapes as Nuts & Bolts, so a colour keeps its symbol)
  function poly(c, pts) { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); c.fill(); }
  function circle(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function cut(c, draw) { c.save(); c.globalCompositeOperation = "destination-out"; draw(); c.restore(); }
  const ICONS = {
    heart(c) { c.beginPath(); c.moveTo(50, 84); c.bezierCurveTo(14, 60, 8, 40, 16, 28); c.bezierCurveTo(24, 14, 44, 14, 50, 30); c.bezierCurveTo(56, 14, 76, 14, 84, 28); c.bezierCurveTo(92, 40, 86, 60, 50, 84); c.fill(); },
    bolt(c) { poly(c, [[60, 8], [24, 56], [46, 56], [38, 92], [78, 40], [55, 40], [66, 8]]); },
    sun(c) {
      circle(c, 50, 50, 17);
      for (let k = 0; k < 8; k++) { c.save(); c.translate(50, 50); c.rotate(k * Math.PI / 4); poly(c, [[-6.5, -24], [6.5, -24], [0, -39]]); c.restore(); }
    },
    club(c) { circle(c, 50, 31, 15); circle(c, 31, 55, 15); circle(c, 69, 55, 15); circle(c, 50, 49, 11); poly(c, [[50, 46], [37, 89], [63, 89]]); },
    diamond(c) {
      poly(c, [[30, 22], [70, 22], [88, 42], [50, 86], [12, 42]]);
      cut(c, () => { c.lineWidth = 3.5; c.lineJoin = "round"; c.beginPath(); c.moveTo(12, 42); c.lineTo(88, 42); c.moveTo(39, 22); c.lineTo(33, 42); c.lineTo(50, 86); c.lineTo(67, 42); c.lineTo(61, 22); c.stroke(); });
    },
    drop(c) { c.beginPath(); c.moveTo(50, 10); c.bezierCurveTo(60, 30, 78, 46, 78, 62); c.arc(50, 62, 28, 0, Math.PI, false); c.bezierCurveTo(22, 46, 40, 30, 50, 10); c.fill(); },
    crown(c) { poly(c, [[14, 72], [14, 28], [33, 50], [50, 18], [67, 50], [86, 28], [86, 72]]); c.fillRect(14, 77, 72, 10); },
    star(c) { const p = []; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 17 : 41; p.push([50 + Math.cos(a) * r, 54 + Math.sin(a) * r]); } poly(c, p); },
    leaf(c) {
      c.beginPath(); c.moveTo(16, 84); c.bezierCurveTo(14, 40, 46, 14, 88, 14); c.bezierCurveTo(88, 58, 58, 86, 16, 84); c.fill();
      cut(c, () => { c.lineWidth = 5; c.lineCap = "round"; c.beginPath(); c.moveTo(24, 76); c.quadraticCurveTo(50, 52, 76, 26); c.stroke(); });
    },
    moon(c) { circle(c, 50, 52, 35); cut(c, () => circle(c, 67, 38, 28)); },
    spade(c) { c.save(); c.translate(0, 100); c.scale(1, -1); c.translate(0, 12); ICONS.heart(c); c.restore(); poly(c, [[50, 54], [37, 92], [63, 92]]); },
    paw(c) { c.beginPath(); c.ellipse(50, 65, 20, 17, 0, 0, TAU); c.fill(); circle(c, 24, 44, 9.5); circle(c, 40, 27, 9.5); circle(c, 60, 27, 9.5); circle(c, 76, 44, 9.5); },
    question(c) {
      c.lineWidth = 13; c.lineCap = "round"; c.lineJoin = "round";
      c.beginPath(); c.moveTo(30, 34); c.bezierCurveTo(30, 12, 70, 12, 70, 34); c.bezierCurveTo(70, 50, 50, 50, 50, 64); c.stroke();
      circle(c, 50, 85, 7.5);
    }
  };
  // One tinted sprite per icon, colour and size, made once.
  const sprites = new Map();
  function sprite(icon, col, px) {
    const key = icon + col + px;
    let s = sprites.get(key);
    if (s) return s;
    const S = Math.max(8, Math.round(px * dpr));
    s = document.createElement("canvas"); s.width = s.height = S;
    const c = s.getContext("2d");
    c.scale(S / 100, S / 100); c.fillStyle = col; c.strokeStyle = col;
    ICONS[icon](c);
    sprites.set(key, s);
    return s;
  }

  // ---------------------------------------------------------------- polygons
  // Keep the part of a polygon at or below the line y = yl (canvas y grows downwards).
  function clipBelow(P, yl) {
    const out = [];
    for (let i = 0, n = P.length; i < n; i++) {
      const a = P[i], b = P[(i + 1) % n], ain = a[1] >= yl, bin = b[1] >= yl;
      if (ain) out.push(a);
      if (ain !== bin) { const t = (yl - a[1]) / (b[1] - a[1]); out.push([a[0] + (b[0] - a[0]) * t, yl]); }
    }
    return out;
  }
  function area(P) {
    let s = 0;
    for (let i = 0, n = P.length; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; s += a[0] * b[1] - b[0] * a[1]; }
    return Math.abs(s) / 2;
  }
  // The height (world y) where `vol` of liquid in polygon P comes up to.
  function surface(P, vol) {
    let lo = Infinity, hi = -Infinity;
    for (const p of P) { if (p[1] < lo) lo = p[1]; if (p[1] > hi) hi = p[1]; }
    if (vol <= 0) return hi;
    for (let k = 0; k < 26; k++) {
      const mid = (lo + hi) / 2;
      if (area(clipBelow(P, mid)) > vol) lo = mid; else hi = mid;
    }
    return (lo + hi) / 2;
  }
  // Local point → world, for a bottle turned by `a` around its local point pl, which sits at world pw.
  function pose(P, a, pl, pw) {
    const c = Math.cos(a), s = Math.sin(a);
    return P.map(p => { const x = p[0] - pl[0], y = p[1] - pl[1]; return [pw[0] + x * c - y * s, pw[1] + x * s + y * c]; });
  }

  // ---------------------------------------------------------------- bottle shapes
  // Local frame: x across, y down, origin at the bottom centre of the inside. Liquid fills from y = 0 up
  // to y = -cap·u; above that is headroom and, for some glass styles, a neck. The outline runs from the
  // top left down and round to the top right, so it can be stroked open (the mouth has no glass).
  const STYLES = {
    tube:   { head: 0.42, glass: 0.085 },
    vial:   { head: 0.34, glass: 0.11 },
    bottle: { head: 0.95, glass: 0.085 },
    flask:  { head: 0.7,  glass: 0.085 }
  };
  const shapeCache = new Map();
  function shape(style, cap, u) {
    const key = style + cap + ":" + u.toFixed(3);
    let S = shapeCache.get(key);
    if (S) return S;
    const st = STYLES[style] || STYLES.tube;
    const bw = 0.9 * u, r = bw / 2, top = cap * u + st.head * u, pts = [];
    const arc = (cx, cy, rad, a0, a1, n) => { for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push([cx + Math.cos(a) * rad, cy + Math.sin(a) * rad]); } };
    let mr = r;
    if (style === "vial") {
      const rc = bw * 0.2;
      pts.push([-r, -top]); arc(-r + rc, -rc, rc, Math.PI, Math.PI / 2, 5); arc(r - rc, -rc, rc, Math.PI / 2, 0, 5); pts.push([r, -top]);
    } else if (style === "bottle") {
      const rc = bw * 0.3, body = cap * u + 0.1 * u, nr = r * 0.6, sh = 0.45 * u;
      pts.push([-nr, -top]); pts.push([-nr, -body - sh]);
      for (let i = 1; i <= 6; i++) { const t = i / 6, e = 1 - Math.cos(t * Math.PI / 2); pts.push([-nr - (r - nr) * Math.sin(t * Math.PI / 2), -body - sh + sh * e]); }
      arc(-r + rc, -rc, rc, Math.PI, Math.PI / 2, 6); arc(r - rc, -rc, rc, Math.PI / 2, 0, 6);
      for (let i = 0; i <= 5; i++) { const t = 1 - i / 6, e = 1 - Math.cos(t * Math.PI / 2); pts.push([nr + (r - nr) * Math.sin(t * Math.PI / 2), -body - sh + sh * e]); }
      pts.push([nr, -body - sh]); pts.push([nr, -top]);
      mr = nr;
    } else if (style === "flask") {
      // A round-bottomed tube that flares to a funnel mouth.
      const fl = r * 1.28, neck = cap * u + 0.12 * u;
      const flare = t => (fl - r) * Math.pow(1 - t, 2);       // t: 0 at the mouth, 1 where the tube starts
      for (let i = 0; i <= 4; i++) { const t = i / 4; pts.push([-r - flare(t), -top + (top - neck) * t]); }
      for (let i = 0; i <= 14; i++) { const a = Math.PI - Math.PI * i / 14; pts.push([Math.cos(a) * r, -r + Math.sin(a) * r]); }
      for (let i = 4; i >= 0; i--) { const t = i / 4; pts.push([r + flare(t), -top + (top - neck) * t]); }
      mr = fl;
    } else {
      pts.push([-r, -top]);
      for (let i = 0; i <= 14; i++) { const a = Math.PI - Math.PI * i / 14; pts.push([Math.cos(a) * r, -r + Math.sin(a) * r]); }
      pts.push([r, -top]);
    }
    S = { pts, top, bw, r, mr, glass: st.glass * u, cap, u, vol: [] };
    for (let k = 0; k <= cap * 8; k++) S.vol.push(area(clipBelow(pts, -k * u / 8)));
    shapeCache.set(key, S);
    return S;
  }
  // Amount of liquid (area) that fills an upright bottle to `f` units.
  function volumeAt(S, f) {
    const x = Math.max(0, Math.min(S.cap * 8, f * 8)), i = Math.floor(x), t = x - i;
    return i >= S.cap * 8 ? S.vol[S.cap * 8] : S.vol[i] + (S.vol[i + 1] - S.vol[i]) * t;
  }

  // ---------------------------------------------------------------- state
  let W = 1, H = 1, dpr = 1, u = 40;
  let slots = [];       // per bottle: { x, y (bottom of the inside), cap, lift, scale, cork, glow, shake, fog[] }
  let pads = [];        // places kept free for a spare vial not bought yet: { x, y }
  let pours = [];       // running pours
  let effects = [];     // short timed tweens: { t0, dur, fn, done }
  let parts = [];       // particles
  let sel = -1, hintTo = -1, hintT0 = 0, raf = 0, last = 0, style = "tube";
  const now = () => performance.now() / 1000;
  const ease = {
    inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    out: t => 1 - Math.pow(1 - t, 3),
    sine: t => 0.5 - Math.cos(Math.PI * t) / 2
  };

  function wake() { if (!raf) { last = now(); raf = requestAnimationFrame(frame); } }

  // ---------------------------------------------------------------- layout
  const LIFT = 0.6, FOOT = 0.62, GAP_X = 0.62, ROW_GAP = 0.3;
  function layout(reserve) {
    const S = opt.state();
    if (!S) { slots = []; pads = []; wake(); return; }
    const caps = S.caps.concat(new Array(reserve).fill(1)), N = caps.length, head = (STYLES[style] || STYLES.tube).head;
    let best = null;
    for (let cols = 1; cols <= N; cols++) {
      const rows = Math.ceil(N / cols), base = Math.floor(N / rows), extra = N % rows, counts = [];
      for (let r = 0; r < rows; r++) counts.push(base + (r < extra ? 1 : 0));
      let idx = 0, hu = 0; const hs = [];
      for (let r = 0; r < rows; r++) { const h = Math.max.apply(null, caps.slice(idx, idx + counts[r])) + head + LIFT + FOOT; hs.push(h); hu += h; idx += counts[r]; }
      hu += (rows - 1) * ROW_GAP;
      const wu = Math.max.apply(null, counts) * (0.9 + GAP_X) + 0.4;
      const uu = Math.min(W / wu, H / hu, 64);
      if (!best || uu > best.u + 1e-6) best = { u: uu, counts, hs, hu };
    }
    u = best.u;
    const prev = slots;
    slots = []; pads = [];
    let idx = 0, top = Math.max(0, (H - best.hu * u) / 2);
    best.counts.forEach((cnt, r) => {
      const y = top + (best.hs[r] - FOOT) * u;
      for (let k = 0; k < cnt; k++, idx++) {
        const x = W / 2 + (k - (cnt - 1) / 2) * (0.9 + GAP_X) * u;
        if (idx < S.caps.length) {
          const old = prev[idx];
          slots.push({ x, y, cap: S.caps[idx], lift: old ? old.lift : 0, scale: old ? old.scale : 1, cork: old ? old.cork : -1, sparkled: old ? old.sparkled : false, shake: 0, hop: 0, fog: old ? old.fog : null });
        } else pads.push({ x, y });
      }
      top += (best.hs[r] + ROW_GAP) * u;
    });
    wake();
  }

  function resize() {
    const r = canvas.getBoundingClientRect();
    W = Math.max(1, r.width); H = Math.max(1, r.height);
    const d = Math.min(window.devicePixelRatio || 1, 2);
    if (d !== dpr) sprites.clear();
    dpr = d;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    if (opt.state()) layout(pads.length);
    wake();
  }

  // ---------------------------------------------------------------- what a bottle holds right now
  // Each entry is one unit (or less, at the top of a pour): { c: colour id, a: amount 0–1, fog: 0–1 }.
  function contents(i, S) {
    const units = S.tubes[i], hid = S.hid[i], fog = slots[i].fog || [];
    const out = [];
    let n = units.length;
    for (const p of pours) if (p.to === i && p.phase < 3) n -= p.n;  // the target doesn't have it yet...
    for (let k = 0; k < n; k++) out.push({ c: units[k], a: 1, fog: fog[k] != null ? fog[k] : hid[k] ? 1 : 0 });
    for (const p of pours) {
      let a = 0;
      if (p.from === i) a = p.n * (1 - p.q);           // ...and the source still has what hasn't run out
      else if (p.to === i && p.phase < 3) a = p.n * p.q;
      while (a > 1e-4) { const t = Math.min(1, a); out.push({ c: p.c, a: t, fog: 0 }); a -= t; }
    }
    return out;
  }
  const level = list => list.reduce((s, e) => s + e.a, 0);

  // ---------------------------------------------------------------- pours
  // A pour turns the source around the corner of its mouth, held just above the target's mouth:
  //   0 travel there while tilting until the liquid reaches the lip, 1 pour (tilting further as it
  //   empties), 2 travel home, 3 done. The amount that left is p.q (0 → 1).
  function lipOf(S, side) { return [side * S.mr, -S.top]; }
  // The tilt at which `vol` of liquid just reaches the lip (side = +1 tilts clockwise, mouth to the right).
  function touchAngle(S, vol, side) {
    const pl = lipOf(S, side);
    let lo = 0, hi = 2.0;
    for (let k = 0; k < 20; k++) {
      const a = (lo + hi) / 2, P = pose(S.pts, a * side, pl, [0, 0]);
      if (surface(P, vol) <= 0) hi = a; else lo = a;
    }
    return hi;
  }
  function pour(from, to, n, c) {
    finishOn(from); finishOn(to);
    const S0 = opt.state(), A = slots[from], B = slots[to];
    const SA = shape(style, A.cap, u), SB = shape(style, B.cap, u);
    // Come from the side with more room, so the tilted bottle stays on screen.
    const side = B.x >= W / 2 ? 1 : -1;
    const before = S0.tubes[from].length + n;
    const vol0 = volumeAt(SA, before), vol1 = volumeAt(SA, before - n);
    const a0 = touchAngle(SA, vol0, side), a1 = Math.max(a0 + 0.05, touchAngle(SA, vol1, side));
    // Hold the lip high enough that the turned bottle clears the target's mouth.
    const clear = (SB.mr + SA.glass + 0.12 * u) / Math.tan(Math.max(0.35, a0));
    const ly = Math.max(SA.bw, B.y - SB.top - 0.25 * u - Math.min(2.6 * u, clear));
    const lx = B.x - side * 0.04 * u;
    const pl = lipOf(SA, side);
    const p = {
      from, to, n, c, side, pl, a0: a0 * side, a1: a1 * side, L: [lx, ly], q: 0, phase: 0, t0: now(),
      d0: 0.3 * SPEED, d1: (0.22 + 0.11 * n) * SPEED, d2: 0.28 * SPEED, a: 0, pw: null
    };
    pours.push(p);
    if (sel === from) sel = -1;
    wake();
    return p.d0 + p.d1 + p.d2;
  }
  function homeLip(p) { const A = slots[p.from]; return [A.x + p.pl[0], A.y - A.lift * LIFT * u + p.pl[1]]; }
  function stepPour(p, t, S) {
    const A = slots[p.from], SA = shape(style, A.cap, u);
    let e = t - p.t0;
    if (p.phase === 0) {
      const k = Math.min(1, e / p.d0), s = ease.inOut(k), h = homeLip(p);
      p.pw = [h[0] + (p.L[0] - h[0]) * s, h[1] + (p.L[1] - h[1]) * s];
      p.a = p.a0 * s;
      if (k >= 1) { p.phase = 1; p.t0 = t; }
    } else if (p.phase === 1) {
      const k = Math.min(1, e / p.d1);
      p.q = ease.sine(k);
      p.pw = p.L;
      const vol = volumeAt(SA, S.tubes[p.from].length + p.n * (1 - p.q));
      p.a = p.side * Math.max(Math.abs(p.a0), Math.min(Math.abs(p.a1) + 0.08, touchAngle(SA, vol, p.side)));
      // A few drops splash where the stream lands.
      if (Math.random() < 0.35 && k < 0.95) {
        const B = slots[p.to], lvl = S.tubes[p.to].length - p.n + p.n * p.q;
        splash(B.x, B.y - lvl * u, opt.colors[p.c].hex);
      }
      if (k >= 1) { p.phase = 2; p.t0 = t; p.aEnd = p.a; p.q = 1; landed(p); }
    } else if (p.phase === 2) {
      const k = Math.min(1, e / p.d2), s = ease.inOut(k), h = homeLip(p);
      p.pw = [p.L[0] + (h[0] - p.L[0]) * s, p.L[1] + (h[1] - p.L[1]) * s];
      p.a = p.aEnd * (1 - s);
      if (k >= 1) p.phase = 3;
    }
  }
  // The pour reached the target: bubbles, and a cork and sparkles if that finished the bottle.
  function landed(p) {
    const B = slots[p.to], col = opt.colors[p.c].hex;
    for (let k = 0; k < 5; k++) parts.push({ kind: "bubble", x: B.x + (Math.random() - 0.5) * 0.5 * u, y: B.y - Math.random() * 0.8 * u, vx: 0, vy: -(18 + Math.random() * 24), life: 0, max: 0.6 + Math.random() * 0.5, r: 1.2 + Math.random() * 1.8, col, bottle: p.to });
  }
  function finishOn(i) {
    for (const p of pours) if (p.from === i || p.to === i) { if (p.phase < 2) landed(p); p.phase = 3; p.q = 1; }
    pours = pours.filter(p => p.phase < 3);
  }
  function busy(i) { return pours.some(p => p.from === i || p.to === i); }
  function finish() { for (const p of pours) { if (p.phase < 2) landed(p); p.phase = 3; } pours = []; effects.forEach(f => f.done && f.done()); effects = []; wake(); }

  // ---------------------------------------------------------------- particles
  function splash(x, y, col) {
    for (let k = 0; k < 2; k++) parts.push({ kind: "drop", x: x + (Math.random() - 0.5) * 0.3 * u, y, vx: (Math.random() - 0.5) * 60, vy: -(40 + Math.random() * 70), life: 0, max: 0.35, r: 1.4 + Math.random() * 1.6, col });
  }
  function burst(x, y, cols, count, power) {
    if (opt.reducedMotion) count = Math.ceil(count / 3);
    for (let k = 0; k < count; k++) {
      const a = Math.random() * TAU, v = (0.4 + Math.random()) * power * 60;
      parts.push({ kind: "spark", x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - power * 30, life: 0, max: 0.8 + Math.random() * 0.6, r: 2 + Math.random() * 3, col: cols[k % cols.length], spin: Math.random() * TAU });
    }
    wake();
  }

  // ---------------------------------------------------------------- drawing
  function pathPts(P, close) { ctx.beginPath(); P.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); if (close) ctx.closePath(); }
  function worldT() { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }

  function drawBottle(i, S, t, p) {
    const B = slots[i], SB = shape(style, B.cap, u), key = S.keys[i];
    const list = contents(i, S);
    let a = 0, pl = [0, 0], pw = [B.x + B.shake * u, B.y - (B.lift * LIFT + B.hop) * u];
    if (p && p.pw) { a = p.a; pl = p.pl; pw = p.pw; }
    const tilted = Math.abs(a) > 1e-3;
    const sc = B.scale;

    // shadow (or the label of a bottle that only takes one colour), drawn at home
    worldT();
    ctx.save();
    ctx.translate(B.x, B.y);
    if (sc !== 1) ctx.scale(sc, sc);
    if (key >= 0) drawLabel(SB, key);
    else {
      ctx.fillStyle = "rgba(0,0,0,0.22)";
      ctx.beginPath(); ctx.ellipse(0, SB.glass + 0.06 * u, SB.bw * 0.62, 0.13 * u, 0, 0, TAU); ctx.fill();
    }
    if (i === hintTo) {
      const k = (t - hintT0) / 2.4;
      if (k < 1) {
        ctx.strokeStyle = "rgba(124,240,226," + (0.9 * Math.abs(Math.sin(k * Math.PI * 3)) * (1 - k * 0.3)).toFixed(3) + ")";
        ctx.lineWidth = 0.08 * u;
        ctx.beginPath(); ctx.ellipse(0, SB.glass + 0.06 * u, SB.bw * 0.78, 0.2 * u, 0, 0, TAU); ctx.stroke();
      } else hintTo = -1;
    }
    ctx.restore();

    // into the bottle's own frame
    worldT();
    ctx.save();
    ctx.translate(pw[0], pw[1]);
    if (tilted) ctx.rotate(a);
    ctx.translate(-pl[0], -pl[1]);
    if (sc !== 1) ctx.scale(sc, sc);

    // back of the glass
    pathPts(SB.pts, true);
    ctx.fillStyle = "rgba(200,235,255,0.07)";
    ctx.fill();

    // liquid
    if (list.length) {
      ctx.save();
      pathPts(SB.pts, true);
      ctx.clip();
      if (!tilted) drawUpright(SB, list);
      else drawTilted(SB, list, a, pl, pw);
      ctx.restore();
    }

    // glass
    const g = SB.glass;
    ctx.lineJoin = "round"; ctx.lineCap = "round";
    pathPts(SB.pts, false);
    ctx.lineWidth = g * 1.35;
    ctx.strokeStyle = i === sel || (p && p.phase < 3) ? "rgba(255,255,255,0.92)" : "rgba(214,236,255,0.62)";
    ctx.stroke();
    // highlight down the left side, and a softer one on the right
    ctx.lineWidth = g * 0.9;
    ctx.strokeStyle = "rgba(255,255,255,0.34)";
    ctx.beginPath(); ctx.moveTo(-SB.mr * 0.52, -SB.top + 0.35 * u); ctx.lineTo(-SB.mr * 0.52, -Math.min(SB.top - 0.6 * u, 0.55 * u)); ctx.stroke();
    ctx.strokeStyle = "rgba(255,255,255,0.12)";
    ctx.beginPath(); ctx.moveTo(SB.r * 0.6, -SB.cap * u * 0.85); ctx.lineTo(SB.r * 0.6, -0.45 * u); ctx.stroke();
    // rim
    ctx.fillStyle = "rgba(235,246,255,0.8)";
    roundRect(-SB.mr - g * 1.1, -SB.top - g * 0.7, (SB.mr + g * 1.1) * 2, g * 1.5, g * 0.7);
    ctx.fill();
    // cork on a finished bottle
    if (B.cork > 0) drawCork(SB, B.cork);
    ctx.restore();
  }

  function roundRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
  function bandColour(e) {
    const hex = opt.colors[e.c].hex;
    return e.fog > 0.001 ? mix(hex, MURK, Math.min(1, e.fog)) : hex;
  }
  // Upright: every unit is a band of height u.
  function drawUpright(SB, list) {
    const x0 = -SB.bw, w = SB.bw * 2;
    let h = 0;
    for (let k = 0; k < list.length; k++) {
      const e = list[k], h1 = h + e.a * u;
      ctx.fillStyle = bandColour(e);
      ctx.fillRect(x0, -h1 - 0.5, w, h1 - h + (k ? 0.5 : 0) + (k === 0 ? 2 : 0));
      h = h1;
    }
    const lvl = h;
    // seams between hidden layers, so their number shows but not their colour
    for (let k = 1; k < list.length; k++) {
      if (list[k].fog > 0.05 || list[k - 1].fog > 0.05) {
        ctx.fillStyle = "rgba(20,14,40," + (0.5 * Math.max(list[k].fog, list[k - 1].fog)).toFixed(3) + ")";
        ctx.fillRect(x0, -k * u - 0.06 * u, w, 0.12 * u);
      }
    }
    shade(SB, -lvl);
    // the surface: a light line where liquid meets air
    ctx.fillStyle = "rgba(255,255,255,0.28)";
    ctx.fillRect(x0, -lvl, w, Math.max(1, 0.07 * u));
    // symbols, so colour is never the only clue
    const px = Math.min(SB.bw * 0.56, u * 0.56);
    for (let k = 0; k < list.length; k++) {
      const e = list[k];
      if (e.a < 0.999) continue;
      const cy = -(k + 0.5) * u;
      if (e.fog < 0.999) {
        ctx.globalAlpha = 1 - e.fog;
        const C = opt.colors[e.c];
        ctx.drawImage(sprite(C.icon, toHex(mix(C.hex, "#10061f", C.hex === "#eef1f8" ? 0.32 : 0.38)), px), -px / 2, cy - px / 2, px, px);
      }
      if (e.fog > 0.001) {
        ctx.globalAlpha = e.fog;
        ctx.drawImage(sprite("question", "#b8b0d6", px), -px / 2, cy - px / 2, px, px);
      }
      ctx.globalAlpha = 1;
    }
  }
  // Rounded-glass shading over the liquid: light on the left, shade on the right.
  function shade(SB, yTop) {
    const g = ctx.createLinearGradient(-SB.r, 0, SB.r, 0);
    g.addColorStop(0, "rgba(255,255,255,0.2)");
    g.addColorStop(0.3, "rgba(255,255,255,0.04)");
    g.addColorStop(0.65, "rgba(0,0,0,0)");
    g.addColorStop(1, "rgba(0,0,0,0.2)");
    ctx.fillStyle = g;
    ctx.fillRect(-SB.bw, yTop, SB.bw * 2, -yTop + SB.bw);
  }
  // Tilted: find where each layer's top lies in the world, then fill level bands under the clip.
  function drawTilted(SB, list, a, pl, pw) {
    const P = pose(SB.pts, a, pl, pw);
    let minX = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const q of P) { if (q[0] < minX) minX = q[0]; if (q[0] > maxX) maxX = q[0]; if (q[1] > maxY) maxY = q[1]; }
    worldT();
    let f = 0, yPrev = maxY + 1;
    const tops = [];
    for (const e of list) {
      f += e.a;
      const y = surface(P, volumeAt(SB, f));
      ctx.fillStyle = bandColour(e);
      ctx.fillRect(minX - 2, y - 0.5, maxX - minX + 4, yPrev - y + 1);
      tops.push(y);
      yPrev = y;
    }
    const yTop = tops[tops.length - 1];
    ctx.fillStyle = "rgba(255,255,255,0.28)";
    ctx.fillRect(minX - 2, yTop, maxX - minX + 4, Math.max(1, 0.07 * u));
    // back to the bottle's frame for the glass shading
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.translate(pw[0], pw[1]); ctx.rotate(a); ctx.translate(-pl[0], -pl[1]);
    const g = ctx.createLinearGradient(-SB.r, 0, SB.r, 0);
    g.addColorStop(0, "rgba(255,255,255,0.14)");
    g.addColorStop(0.4, "rgba(255,255,255,0)");
    g.addColorStop(1, "rgba(0,0,0,0.14)");
    ctx.fillStyle = g;
    ctx.fillRect(-SB.bw, -SB.top, SB.bw * 2, SB.top + SB.bw);
  }
  function drawLabel(SB, key) {
    const C = opt.colors[key], w = SB.bw * 1.2, h = 0.46 * u, y = SB.glass + 0.04 * u;
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    roundRect(-w / 2, y + 0.06 * u, w, h, h * 0.4); ctx.fill();
    ctx.fillStyle = C.hex;
    roundRect(-w / 2, y, w, h, h * 0.4); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.3)";
    ctx.fillRect(-w / 2 + h * 0.4, y + 0.05 * u, w - h * 0.8, 0.05 * u);
    const px = h * 0.82;
    ctx.drawImage(sprite(C.icon, toHex(mix(C.hex, "#10061f", 0.45)), px), -px / 2, y + (h - px) / 2, px, px);
  }
  function drawCork(SB, k) {
    const w = SB.mr * 2 * 0.82, h = 0.42 * u, y = -SB.top - 0.18 * u - (1 - ease.out(Math.min(1, k))) * 1.1 * u;
    ctx.globalAlpha = Math.min(1, k * 2);
    const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0);
    g.addColorStop(0, "#b77d45"); g.addColorStop(0.45, "#e6b47a"); g.addColorStop(1, "#9a6334");
    ctx.fillStyle = g;
    roundRect(-w / 2, y, w, h, Math.min(w, h) * 0.3); ctx.fill();
    ctx.fillStyle = "rgba(80,40,10,0.35)";
    for (let k2 = 0; k2 < 3; k2++) { ctx.beginPath(); ctx.arc(-w * 0.2 + k2 * w * 0.2, y + h * (0.35 + 0.2 * (k2 % 2)), Math.max(0.8, w * 0.04), 0, TAU); ctx.fill(); }
    ctx.globalAlpha = 1;
  }
  function drawPad(P) {
    const SB = shape(style, 1, u);
    worldT();
    ctx.save(); ctx.translate(P.x, P.y);
    ctx.setLineDash([0.12 * u, 0.12 * u]);
    ctx.strokeStyle = "rgba(255,255,255,0.18)"; ctx.lineWidth = 0.06 * u;
    ctx.beginPath(); ctx.ellipse(0, SB.glass + 0.06 * u, SB.bw * 0.62, 0.13 * u, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }
  function drawStream(p, S) {
    if (p.phase !== 1) return;
    const k = Math.min(1, (now() - p.t0) / p.d1);
    const w = 0.2 * u * Math.min(1, k * 7, (1 - k) * 7 + 0.15) * (shape(style, slots[p.from].cap, u).mr / (0.45 * u));
    if (w <= 0.2) return;
    const B = slots[p.to], lvl = S.tubes[p.to].length - p.n + p.n * p.q;
    const y0 = p.L[1], y1 = B.y - lvl * u, x = p.L[0];
    worldT();
    ctx.fillStyle = opt.colors[p.c].hex;
    roundRect(x - w / 2, y0, w, Math.max(0, y1 - y0), w / 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.3)";
    ctx.fillRect(x - w * 0.25, y0 + w, Math.max(1, w * 0.18), Math.max(0, y1 - y0 - w * 2));
  }
  function drawParts() {
    worldT();
    for (const q of parts) {
      const f = 1 - q.life / q.max;
      if (q.kind === "bubble") {
        ctx.strokeStyle = "rgba(255,255,255," + (0.55 * f).toFixed(3) + ")"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.arc(q.x, q.y, q.r, 0, TAU); ctx.stroke();
      } else if (q.kind === "drop") {
        ctx.fillStyle = q.col; ctx.globalAlpha = f;
        ctx.beginPath(); ctx.arc(q.x, q.y, q.r, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
      } else {
        ctx.save(); ctx.globalAlpha = Math.min(1, f * 1.4); ctx.fillStyle = q.col;
        ctx.translate(q.x, q.y); ctx.rotate(q.spin + q.life * 6);
        ctx.fillRect(-q.r, -q.r * 0.45, q.r * 2, q.r * 0.9);
        ctx.restore();
      }
    }
  }

  // ---------------------------------------------------------------- the frame loop
  function settle(cur, want, rate, dt) { const d = want - cur; return Math.abs(d) < 0.002 ? want : cur + d * (1 - Math.exp(-rate * dt)); }
  function frame() {
    raf = 0;
    const t = now(), dt = Math.min(0.05, t - last);
    last = t;
    const S = opt.state();
    let moving = false;

    for (let k = effects.length - 1; k >= 0; k--) {
      const f = effects[k], p = (t - f.t0) / f.dur;
      if (p < 0) { moving = true; continue; }
      f.fn(Math.min(1, p));
      if (p >= 1) { effects.splice(k, 1); if (f.done) f.done(); } else moving = true;
    }
    if (S) {
      for (const p of pours) stepPour(p, t, S);
      if (pours.length) moving = true;
      pours = pours.filter(p => p.phase < 3);
      slots.forEach((B, i) => {
        const lift = sel === i && !busy(i) ? 1 : 0;
        B.lift = settle(B.lift, lift, 22, dt);
        B.scale = settle(B.scale, 1, 14, dt);
        // A bottle that is finished gets a cork: dropped in (with sparkles) when it was just finished,
        // already in place when the level starts that way.
        const done = opt.isComplete(i) && !busy(i);
        if (B.cork < 0) { B.cork = done ? 1 : 0; B.sparkled = done; }
        else if (!done) { B.cork = 0; B.sparkled = false; }
        else if (B.cork < 1) B.cork = Math.min(1, B.cork + dt / (0.4 * SPEED));
        if (done && B.cork >= 1 && !B.sparkled) { B.sparkled = true; celebrateBottle(i, S); }
        const hid = S.hid[i], n = S.tubes[i].length;
        if (!B.fog) B.fog = hid.map(h => (h ? 1 : 0));
        B.fog.length = Math.min(B.fog.length, n);
        for (let k = 0; k < n; k++) {
          const want = hid[k] ? 1 : 0;
          if (B.fog[k] == null) B.fog[k] = want;
          B.fog[k] = settle(B.fog[k], want, 9, dt);
          if (B.fog[k] !== want) moving = true;
        }
        if (B.lift !== lift || B.scale !== 1 || (done && B.cork < 1)) moving = true;
      });
    }
    for (let k = parts.length - 1; k >= 0; k--) {
      const q = parts[k];
      q.life += dt;
      if (q.life >= q.max) { parts.splice(k, 1); continue; }
      if (q.kind === "bubble") { q.y += q.vy * dt; q.x += Math.sin(q.life * 9 + q.r) * 0.3; }
      else { q.vy += 520 * dt; q.x += q.vx * dt; q.y += q.vy * dt; }
    }
    if (parts.length) moving = true;
    if (hintTo >= 0) moving = true;

    // draw
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (S) {
      pads.forEach(drawPad);
      const front = new Set(pours.map(p => p.from));
      slots.forEach((B, i) => { if (!front.has(i)) drawBottle(i, S, t, null); });
      for (const p of pours) drawStream(p, S);
      for (const p of pours) drawBottle(p.from, S, t, p);
    }
    drawParts();
    if (moving) raf = requestAnimationFrame(frame);
  }
  function celebrateBottle(i, S) {
    const B = slots[i], SB = shape(style, B.cap, u), c = S.tubes[i][0];
    if (c == null) return;
    const hex = opt.colors[c].hex;
    burst(B.x, B.y - SB.top - 0.2 * u, [hex, "#ffffff", toHex(mix(hex, "#ffffff", 0.5))], 16, 2.4);
    if (opt.onBottleDone) opt.onBottleDone(i);
  }

  // ---------------------------------------------------------------- picking
  function pick(px, py) {
    let best = -1, bd = 1e9;
    slots.forEach((B, i) => {
      const SB = shape(style, B.cap, u);
      const hw = SB.bw / 2 + 0.3 * u, top = B.y - SB.top - LIFT * u - 0.2 * u, bot = B.y + 0.6 * u;
      const dx = Math.max(0, Math.abs(px - B.x) - hw), dy = Math.max(0, top - py, py - bot);
      const d = Math.hypot(dx, dy);
      if (d < bd) { bd = d; best = i; }
    });
    return bd < 22 ? best : -1;
  }

  return {
    resize,
    /** A new level (or a restart, an undo of everything): forget every animation and lay out again. */
    reset(reserve) {
      pours = []; effects = []; parts = []; sel = -1; hintTo = -1;
      slots = []; layout(reserve || 0);
    },
    /** Lay out again, keeping what's in motion (a spare vial was added). */
    relayout(reserve) { layout(reserve || 0); },
    setStyle(s) { style = STYLES[s] ? s : "tube"; shapeCache.clear(); if (opt.state()) layout(pads.length); wake(); },
    select(i) { sel = i; wake(); },
    deselect() { sel = -1; wake(); },
    pour, busy, finish,
    shake(i) {
      const B = slots[i]; if (!B) return;
      effects.push({ t0: now(), dur: 0.3, fn: p => { B.shake = Math.sin(p * Math.PI * 6) * (1 - p) * 0.12; }, done: () => { B.shake = 0; } });
      wake();
    },
    nudge(i) {
      const B = slots[i]; if (!B || effects.length) return;
      effects.push({ t0: now(), dur: 0.3, fn: p => { B.hop = Math.sin(p * Math.PI) * 0.2; }, done: () => { B.hop = 0; } });
      wake();
    },
    popIn(i) { const B = slots[i]; if (B) { B.scale = 0.05; wake(); } },
    hint(to) { hintTo = to; hintT0 = now(); wake(); },
    pick,
    /** The middle of bottle i on the canvas (for tests that tap it). */
    point(i) { const B = slots[i]; return B ? [B.x, B.y - shape(style, B.cap, u).top / 2] : null; },
    burst(x, y, cols, n, power) { burst(x, y, cols, n, power); },
    size: () => ({ w: W, h: H }),
    invalidate: wake
  };
}
