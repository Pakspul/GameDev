// Every number of Block Party in one place: the board, the deals, scoring, the gem levels and the animations.
// Prices and rewards are in ../economy.js (docs/ECONOMY.md). See docs/BLOCK-PARTY.md for why each is what it is.

export const CONFIG = {
  size: 8,          // the board is size × size
  tray: 3,          // pieces offered at a time; three new ones come when all are placed
  colours: 7,       // block colours 1..colours (render.js has the palette)
  gemTypes: 4,      // 1 ruby, 2 sapphire, 3 emerald, 4 topaz

  // Deals. A tray is drawn from the shapes' weights (shapes.js). Then it is checked against the board:
  // a "lenient" tray is one where every piece fits somewhere on its own. Up to `tries` trays are drawn
  // until one is lenient; if none is, the first one with at least one piece that fits is kept. Fewer tries
  // as the score climbs (classic) makes it harder over time.
  deal: {
    tries: [[0, 6], [2000, 4], [5000, 3], [10000, 2], [20000, 1]], // [from score, tries]
    levelTries: 5,      // gem levels: always this lenient
    // When the board is crowded (more than `crowded` of it filled), big pieces are drawn less often.
    crowded: 0.55,
    bigFactor: 0.45,    // weight × this for shapes of 5+ cells on a crowded board
  },

  // Scoring. Placing a piece scores 1 per block. Clearing scores pointsPerCell for every block cleared,
  // times the number of lines cleared at once, times the combo. The combo grows with every placement
  // that clears and lasts while you clear at least once every `grace` placements.
  score: {
    perBlock: 1,
    pointsPerCell: 10,
    grace: 3,
    perfect: 300,       // the board left completely empty, × the combo
  },

  // Classic: the tier a price is counted at (economy), by score.
  classicTier: [[0, "easy"], [2500, "medium"], [8000, "hard"], [20000, "expert"]],
  // Classic: reaching a score for the first time ever pays like a level of that tier.
  milestones: [[1000, "easy"], [2500, "medium"], [5000, "medium"], [8000, "hard"], [12000, "hard"], [20000, "expert"]],
  milestoneStep: 10000, // after the list: every 10,000 more pays an expert level

  // Gem levels (levels.js). Each level asks for a number of gems of one to three kinds.
  levels: {
    tiers: [[1, "easy"], [11, "medium"], [26, "hard"], [51, "expert"]], // from level n on
    kinds: [[1, 1], [4, 2], [11, 3]],          // [from level, how many kinds of gem]
    gems: (n) => Math.min(48, Math.round(6 + 1.1 * n - 0.004 * n * n)), // total gems to collect
    fill: (n) => Math.min(0.42, 0.14 + 0.009 * n),  // share of the board filled at the start
    onBoard: 0.4,       // share of the goal that starts on the board (the rest comes in pieces)
    pieceGem: (n) => Math.max(0.3, 0.55 - 0.004 * n), // chance a dealt piece carries a gem
    // Par: pieces used for three stars. Two stars up to par × twoStar; one star for any win.
    par: (gems) => Math.round(6 + gems * 1.25),
    twoStar: 1.4,
  },
  daily: { level: 30 }, // the daily is a gem level as hard as this one, from today's date

  anim: {
    place: 0.16,
    clear: 0.42,
    stagger: 0.025,     // per block along a cleared line, from the piece outward
    gemFly: 0.65,
    deal: 0.32,
    back: 0.18,         // a dropped piece flying back to the tray
    popup: 1.1,
  },
};

const band = (list, v) => { let r = list[0][1]; for (const [from, x] of list) if (v >= from) r = x; return r; };
export const classicTier = (score) => band(CONFIG.classicTier, score);
export const levelTier = (n) => band(CONFIG.levels.tiers, n);
export const dealTries = (score) => band(CONFIG.deal.tries, score);
export const kindsFor = (n) => band(CONFIG.levels.kinds, n);

/** Every score milestone up to and including `score`, as [score, tier]. */
export function milestonesUpTo(score) {
  const out = CONFIG.milestones.filter(([s]) => s <= score);
  const lastFixed = CONFIG.milestones.at(-1)[0];
  for (let s = lastFixed + CONFIG.milestoneStep; s <= score; s += CONFIG.milestoneStep) out.push([s, "expert"]);
  return out;
}
/** The next milestone above `score`. */
export function nextMilestone(score) {
  const m = CONFIG.milestones.find(([s]) => s > score);
  if (m) return m[0];
  const lastFixed = CONFIG.milestones.at(-1)[0];
  return lastFixed + CONFIG.milestoneStep * (Math.floor((score - lastFixed) / CONFIG.milestoneStep) + 1);
}
