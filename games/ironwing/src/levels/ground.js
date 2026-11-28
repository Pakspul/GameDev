// "Just the ground": a long level with no enemies, made from a region's own mix of map features and a
// seed, so a region's look can be judged in the level selector before any level for it exists. The same
// region and seed give the same ground every time. One maker per region whose ground can be drawn
// (render/regions/); a region without one can't be flown yet. A maker is (r, length) → features: r a seeded
// rng (rng.js), length the level's length in map units; it only makes feature types its region's painter
// knows (Painter.FEATURES), sorted by `from`.
import { W } from "../config.js";
import { rng } from "../rng.js";

/** How far "just the ground" goes: about 18 minutes at the normal scroll speed. */
export const GROUND_LENGTH = 40000;

const round = Math.round;
/** Keep features inside [0, length - 50) and drop what's left too short to see; sort by `from`. */
function fit(out, length) {
  for (const f of out) f.to = Math.min(f.to, length - 50);
  return out.filter((f) => f.to - f.from >= 100).sort((a, b) => a.from - b.from);
}

/** The desert: roads that come and go, and between stretches of sand one big piece at a time
 *  (salt flats, a mesa, a canyon, a base, a river to cross, a dry riverbed). r: a seeded rng. */
function sahara(r, length) {
  const out = [];
  for (let m = 300 + r.int(500); m < length - 600;) {
    const len = r.range(900, 3200);
    out.push({ type: "road", from: round(m), to: round(Math.min(length - 100, m + len)), x: round(r.range(50, W - 50)) });
    m += len + r.range(200, 1400);
  }
  // The big pieces come from a shuffled deck, so every kind shows up every few thousand units.
  const DECK = ["flats", "mesa", "canyon", "canyon", "base", "base", "river", "dry"];
  let deck = [];
  for (let m = 500 + r.int(400); m < length - 800;) {
    if (!deck.length) { deck = DECK.slice(); for (let i = deck.length - 1; i > 0; i--) { const j = r.int(i + 1); [deck[i], deck[j]] = [deck[j], deck[i]]; } }
    const k = deck.pop();
    let f;
    if (k === "flats") f = { type: "flats", len: r.range(1200, 2200) };
    else if (k === "mesa") f = { type: "mesa", len: r.range(1200, 2200) };
    else if (k === "canyon") { const w = round(r.range(130, 300)); f = { type: "canyon", len: r.range(500, 1600), x: round(r.range(20, W - w - 20)), w }; }
    else if (k === "base") { const w = round(r.range(140, 320)); f = { type: "base", len: r.range(300, 650), x: round(r.range(10, W - w - 10)), w }; }
    else if (k === "river") f = { type: "river", len: r.range(250, 330) };
    else f = { type: "river", len: r.range(1200, 2600), x: round(r.range(40, W - 160)), w: 120, dry: true };
    const { len, ...rest } = f;
    out.push({ ...rest, from: round(m), to: round(m + len) });
    m += len + r.range(250, 800);
  }
  return fit(out, length);
}

/** Europe: fields everywhere (the painter's base), and on them one piece at a time (a village, a wood or two, a
 *  coast, a base, a river along the map), rivers across the map now and then, and roads and a railway that
 *  keep out of the sea and off rivers along the map. r: a seeded rng. */
function europe(r, length) {
  const out = [], big = [];
  const DECK = ["village", "village", "wood", "wood", "wood", "coast", "base", "along"];
  let deck = [];
  for (let m = 400 + r.int(300); m < length - 700;) {
    if (!deck.length) { deck = DECK.slice(); for (let i = deck.length - 1; i > 0; i--) { const j = r.int(i + 1); [deck[i], deck[j]] = [deck[j], deck[i]]; } }
    const k = deck.pop();
    let len;
    if (k === "village") {
      const w = round(r.range(130, 200)); len = r.range(220, 360);
      big.push({ type: "village", from: round(m), to: round(m + len), x: round(r.range(10, W - w - 10)), w });
    } else if (k === "wood") {
      const w = round(r.range(90, 210)); len = r.range(300, 900);
      const x = round(r.range(10, W - w - 10));
      big.push({ type: "wood", from: round(m), to: round(m + len), x, w });
      // Sometimes a second wood on the other side.
      const room = x > W / 2 ? x - 30 : W - (x + w) - 30;
      if (room > 80 && r() < 0.5) {
        const w2 = round(r.range(70, Math.min(160, room))), x2 = x > W / 2 ? round(r.range(10, x - w2 - 20)) : round(r.range(x + w + 20, W - w2 - 10));
        const off = r.range(-80, 120);
        big.push({ type: "wood", from: round(m + off), to: round(m + off + r.range(250, 700)), x: x2, w: w2 });
      }
    } else if (k === "coast") {
      len = r.range(1400, 2800);
      big.push({ type: "coast", from: round(m), to: round(m + len), side: r() < 0.5 ? "left" : "right", w: round(r.range(70, 130)) });
    } else if (k === "base") {
      const w = round(r.range(140, 260)); len = r.range(300, 550);
      big.push({ type: "base", from: round(m), to: round(m + len), x: round(r.range(10, W - w - 10)), w });
    } else {
      const w = round(r.range(50, 80)); len = r.range(900, 2000);
      big.push({ type: "river", from: round(m), to: round(m + len), x: round(r.range(30, W - w - 30)), w });
    }
    m += len + r.range(150, 600);
  }
  out.push(...big);
  // Rivers across the map, never through a village, a wood, a base or a river along the map.
  const blocked = (a, b) => big.some((f) => f.type !== "coast" && f.from < b + 40 && f.to > a - 40);
  for (let m = 900 + r.int(800); m < length - 600;) {
    const len = r.range(220, 300);
    if (blocked(m, m + len)) { m += 120; continue; }
    out.push({ type: "river", from: round(m), to: round(m + len) });
    m += len + r.range(1200, 3000);
  }
  // Roads and the railway: x away from the sea, from rivers along the map they'd overlap, and from each other.
  const lines = [];
  const pickX = (a, b, margin) => {
    for (let tries = 0; tries < 10; tries++) {
      const x = r.range(50, W - 50);
      const bad = big.some((f) => f.from < b + 60 && f.to > a - 60 && (
        f.type === "coast" ? (f.side === "left" ? x < f.w + margin : x > W - f.w - margin)
          : f.type === "river" ? x > f.x - margin && x < f.x + f.w + margin : false))
        || lines.some((l) => l.from < b + 60 && l.to > a - 60 && Math.abs(l.x - x) < 80);
      if (!bad) { lines.push({ from: a, to: b, x }); return round(x); }
    }
    return null;
  };
  for (let m = 200 + r.int(500); m < length - 600;) {
    const len = r.range(1800, 5000), to = Math.min(length - 100, m + len), x = pickX(m, to, 70);
    if (x != null) out.push({ type: "road", from: round(m), to: round(to), x });
    m += len * r.range(0.5, 1.1) + r.range(100, 900);
  }
  for (let m = 1500 + r.int(1500); m < length - 1000;) {
    const len = r.range(2000, 5000), to = Math.min(length - 100, m + len), x = pickX(m, to, 60);
    if (x != null) out.push({ type: "rail", from: round(m), to: round(to), x });
    m += len + r.range(1500, 4000);
  }
  return fit(out, length);
}

/** The North Pole: an ice sheet with leads of open water along the map most of the way (one at a time, now
 *  and then a second beside it), cracks of open water across it, pressure ridges, and between the leads one
 *  piece at a time (a field of floes, icebergs frozen in, a research station, a base), plus snowcat tracks that
 *  keep off the water. Icebreakers sail the leads (levels/ice.js). r: a seeded rng. */
function northpole(r, length) {
  const out = [], leads = [];
  // Leads: most of the map has one, so an icebreaker always has somewhere to sail.
  for (let m = 200 + r.int(300); m < length - 700;) {
    const len = r.range(1300, 3400), w = round(r.range(60, 104));
    const x = round(r.range(30, W - w - 30));
    leads.push({ type: "lead", from: round(m), to: round(m + len), x, w });
    // Now and then a second, narrower lead on the other side.
    const room = x > W / 2 ? x - 60 : W - (x + w) - 60;
    if (room > 110 && r() < 0.3) {
      const w2 = round(r.range(56, Math.min(80, room - 40))), x2 = x > W / 2 ? round(r.range(30, x - w2 - 30)) : round(r.range(x + w + 30, W - w2 - 30));
      const off = r.range(0, 500);
      leads.push({ type: "lead", from: round(m + off), to: round(m + off + r.range(900, 1800)), x: x2, w: w2 });
    }
    m += len + r.range(150, 700);
  }
  out.push(...leads);
  const wet = (a, b, x0, x1) => leads.some((f) => f.from < b + 40 && f.to > a - 40 && f.x - 34 < x1 && f.x + f.w + 34 > x0);
  // Cracks across and pressure ridges, now and then.
  for (let m = 700 + r.int(900); m < length - 500;) {
    if (r() < 0.5) out.push({ type: "crack", from: round(m), to: round(m + r.range(110, 170)) });
    else out.push({ type: "ridge", from: round(m), to: round(m + r.range(70, 120)) });
    m += r.range(900, 2200);
  }
  // One piece at a time beside the leads.
  const DECK = ["floes", "bergs", "bergs", "station", "base", "floes"];
  let deck = [];
  for (let m = 500 + r.int(400); m < length - 700;) {
    if (!deck.length) { deck = DECK.slice(); for (let i = deck.length - 1; i > 0; i--) { const j = r.int(i + 1); [deck[i], deck[j]] = [deck[j], deck[i]]; } }
    const k = deck.pop();
    const [wmin, wmax, lmin, lmax] = k === "floes" ? [110, 190, 500, 1100] : k === "bergs" ? [90, 170, 400, 900] : k === "station" ? [110, 160, 170, 260] : [140, 230, 300, 520];
    const len = r.range(lmin, lmax);
    for (let tries = 0; tries < 8; tries++) {
      const w = round(r.range(wmin, wmax)), x = round(r.range(10, W - w - 10));
      if (wet(m, m + len, x, x + w)) continue;
      out.push({ type: k, from: round(m), to: round(m + len), x, w });
      break;
    }
    m += len + r.range(200, 700);
  }
  // Snowcat tracks: two grooves winding along the map, never across a lead.
  for (let m = 300 + r.int(600); m < length - 800;) {
    const len = r.range(1200, 3000), to = Math.min(length - 100, m + len);
    for (let tries = 0; tries < 8; tries++) {
      const x = round(r.range(50, W - 74));
      if (wet(m, to, x - 30, x + 54)) continue;
      out.push({ type: "track", from: round(m), to: round(to), x, w: 24 });
      break;
    }
    m += len + r.range(600, 2200);
  }
  return fit(out, length);
}

// ---- The Mountains ---------------------------------------------------------------------------------------------
// Features (all plain data, so the generator and the tests can work with them in Node):
//   road    { from, to, x, pts: [[m, x], …] }   a mountain road through the given points, with hairpin bends
//   tunnel  { from, to, x0, x1 }                a road runs inside the rock from `from` to `to`; x0 is the lower
//                                                mouth (where tanks drive out towards you), x1 the upper one
//   cable   { from, to, m0, slope }             a cableway across the map: at x it hangs over m0 + slope · x
//   peak    { from, to, cx, cm, r }             a summit (snow on top) at (cx, cm)
//   lake    { from, to, x, w }                  a frozen lake
//   dam     { from, to, x, w }                  a dam wall across a valley at `from`, its reservoir above it
//   base    { from, to, x, w }                  a base, as in every region
const MOUNTAIN_EDGE = 40;
/** x of a mountain road (its pts) at m, or null where it doesn't run. */
export function roadXAt(pts, m) {
  if (!pts.length || m < pts[0][0] || m > pts[pts.length - 1][0]) return null;
  for (let i = 1; i < pts.length; i++) {
    const [ma, xa] = pts[i - 1], [mb, xb] = pts[i];
    if (m <= mb) return mb === ma ? xb : xa + ((xb - xa) * (m - ma)) / (mb - ma);
  }
  return pts[pts.length - 1][1];
}
/** Where a cable hangs at x (its map position m). */
export const cableM = (f, x) => f.m0 + f.slope * x;
/** A cable's feature, given where it hangs at x = 0 and its slope. */
export function cableFeature(m0, slope) {
  const a = m0 + slope * -20, b = m0 + slope * (W + 20);
  return { type: "cable", from: round(Math.min(a, b) - 40), to: round(Math.max(a, b) + 40), m0: round(m0), slope };
}
/** Every tunnel's lower mouth { m, x }: where tunnel tanks come out. */
export const tunnelMouths = (features) => features.filter((f) => f.type === "tunnel").map((f) => ({ m: f.from, x: f.x0 }));

/** A road from m upwards: straight stretches with a bend now and then, and sometimes a flight of hairpins up a
 *  slope. Returns its points. */
function mountainRoad(r, m, to) {
  const pts = [];
  let x = r.range(90, W - 90), k = m;
  const clampX = (v) => Math.max(MOUNTAIN_EDGE + 20, Math.min(W - MOUNTAIN_EDGE - 20, v));
  while (k < to) {
    pts.push([round(k), round(x)]);
    if (r() < 0.22 && k + 400 < to) {
      // Hairpins: legs back and forth across a slope.
      const legs = 3 + r.int(3), span = r.range(70, 120), mid = clampX(x);
      for (let i = 0; i < legs; i++) {
        k += r.range(42, 60);
        x = clampX(mid + (i % 2 ? -span / 2 : span / 2));
        pts.push([round(k), round(x)]);
      }
      k += r.range(60, 90);
    } else {
      k += r.range(110, 190);
      x = clampX(x + r.range(-70, 70));
    }
  }
  pts.push([round(to), round(x)]);
  return pts;
}
/** A tunnel on a road: a stretch of at least `len` between two of its points that's long and straight enough
 *  for tanks to drive out of the lower mouth. null if there's none. */
function tunnelOn(r, road) {
  const p = road.pts;
  const ok = [];
  for (let i = 2; i < p.length - 1; i++) if (p[i][0] - p[i - 1][0] >= 100 && p[i + 1][0] - p[i][0] >= 120) ok.push(i);
  if (!ok.length) return null;
  const i = ok[r.int(ok.length)], from = p[i][0], to = Math.min(p[i + 1][0], from + round(r.range(150, 260)));
  return { type: "tunnel", from, to, x0: p[i][1], x1: round(roadXAt(p, to)) };
}

/** The Mountains: roads through the valleys with hairpins and tunnels, and on and around them one piece at a
 *  time: summits, a frozen lake, a dam with its reservoir, a cableway, a base. r: a seeded rng. */
function mountains(r, length) {
  const out = [];
  const roads = [];
  for (let m = 150 + r.int(400); m < length - 700;) {
    const to = Math.min(length - 100, m + r.range(1400, 3600));
    const pts = mountainRoad(r, m, to);
    const road = { type: "road", from: pts[0][0], to: pts[pts.length - 1][0], x: round(pts.reduce((a, q) => a + q[1], 0) / pts.length), pts };
    out.push(road); roads.push(road);
    if (r() < 0.6) { const t = tunnelOn(r, road); if (t) out.push(t); }
    m = to + r.range(250, 1100);
  }
  // Is [a, b] on x in [x0, x1] clear of the roads (with room)?
  const clearOfRoads = (a, b, x0, x1, pad) => !roads.some((rd) => {
    for (let m = Math.max(a, rd.from); m <= Math.min(b, rd.to); m += 20) { const x = roadXAt(rd.pts, m); if (x != null && x > x0 - pad && x < x1 + pad) return true; }
    return false;
  });
  const DECK = ["peak", "peak", "peak", "lake", "dam", "cable", "base", "peak"];
  let deck = [];
  for (let m = 350 + r.int(300); m < length - 600;) {
    if (!deck.length) { deck = DECK.slice(); for (let i = deck.length - 1; i > 0; i--) { const j = r.int(i + 1); [deck[i], deck[j]] = [deck[j], deck[i]]; } }
    const k = deck.pop();
    let len = 200;
    if (k === "peak") {
      const rr = round(r.range(60, 110));
      let placed = false;
      for (let t = 0; t < 6 && !placed; t++) {
        const cx = round(r() < 0.5 ? r.range(30, 120) : r.range(W - 120, W - 30));
        if (clearOfRoads(m, m + 2 * rr, cx - rr * 0.6, cx + rr * 0.6, 10)) { out.push({ type: "peak", from: round(m), to: round(m + 2 * rr), cx, cm: round(m + rr), r: rr }); placed = true; }
      }
      len = rr * 1.2;
    } else if (k === "lake" || k === "dam" || k === "base") {
      len = k === "lake" ? r.range(160, 300) : k === "dam" ? r.range(280, 480) : r.range(300, 500);
      // The widest stretch across the map that no road crosses over [m, m + len].
      let lo = MOUNTAIN_EDGE, hi = W - MOUNTAIN_EDGE;
      for (const rd of roads) {
        let a = Infinity, b = -Infinity;
        for (let q = Math.max(m, rd.from); q <= Math.min(m + len, rd.to); q += 15) { const x = roadXAt(rd.pts, q); if (x != null) { a = Math.min(a, x - 20); b = Math.max(b, x + 20); } }
        if (a > b) continue;
        if (a - lo >= hi - b) hi = Math.min(hi, a); else lo = Math.max(lo, b);
      }
      const room = hi - lo, want = k === "base" ? 140 : 100;
      if (room >= want) {
        const w = round(Math.min(room, k === "base" ? r.range(140, 240) : r.range(100, 200)));
        const x = round(lo + r() * (room - w));
        out.push({ type: k, from: round(m), to: round(m + len), x, w });
      }
    } else {
      const slope = +(r.range(-0.16, 0.16)).toFixed(3);
      out.push(cableFeature(m + 60, slope));
      len = 180;
    }
    m += len + r.range(200, 700);
  }
  return fit(out, length);
}

export const GROUND = { sahara, europe, mountains, northpole };

/** The ground-only level for a region ({ id, world }), or null if its ground can't be drawn yet. */
export function groundLevel(region, seed = 1) {
  const make = GROUND[region.id];
  if (!make) return null;
  const s = (seed * 7919 + region.id.length * 104729) >>> 0;
  return {
    id: "ground-" + region.id, world: region.world, region: region.id, ground: true,
    length: GROUND_LENGTH, hp: 1, pay: 1, fire: 1, seed: s, boss: null,
    map: { features: make(rng(s), GROUND_LENGTH) }, script: [],
  };
}
