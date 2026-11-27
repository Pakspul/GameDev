// Seeded randomness for the world: drops, jitter, the ground map. Integer hashing only (Math.imul and
// shifts), so the same seed gives the same level on every device. Math.random is never used in the rules.
//
// FROZEN once released: changing anything here changes every map and every daily (docs/ARCHITECTURE.md).

export function mix32(h) {
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return (h ^ (h >>> 16)) >>> 0;
}

/** Hash integers and strings into one unsigned 32-bit integer. */
export function hash32(...parts) {
  let h = 0x9e3779b9;
  for (const p of parts) {
    if (typeof p === "string") {
      for (let i = 0; i < p.length; i++) h = mix32((h ^ p.charCodeAt(i)) + 0x632be5ab);
      h = mix32(h ^ p.length);
    } else h = mix32((h ^ (p >>> 0)) + 0x6a09e667);
  }
  return h >>> 0;
}

/** A number in [0, 1) from a few integers, with no state: for the map, which is drawn in any order. */
export function hashUnit(...parts) { return hash32(...parts) / 4294967296; }

/** mulberry32: one integer of state. */
export function rng(seed) {
  let s = seed >>> 0;
  const next = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  next.range = (a, b) => a + (b - a) * next();
  next.int = (n) => Math.floor(next() * n);
  return next;
}
