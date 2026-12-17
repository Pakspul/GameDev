// Every number of Gates in one place: boards, levels, stars and animations. See docs/GATES.md for why
// each is what it is.

export const CONFIG = {
  maxColours: 8,       // piece and gate colours 1..8 (render.js has the palette)

  // Levels (levels.js). Each band holds from its level on. A level is built backwards from an empty board,
  // so it can always be solved; the solver then measures it, and a seed outside the band's `extra` range
  // (relocations needed on top of one move per piece) is skipped for the next one.
  levels: {
    tiers: [[1, "easy"], [11, "medium"], [26, "hard"], [51, "expert"]],
    bands: [
      //  from  cols rows colours pieces  fill  extra    stones  locked  ice
      { from: 1,  cols: 4, rows: 5, colours: 2, pieces: [3, 3], fill: 0.45, extra: [0, 0], stones: 0, locked: 0, ice: 0 },
      { from: 3,  cols: 5, rows: 5, colours: 3, pieces: [4, 4], fill: 0.5,  extra: [0, 1], stones: 0, locked: 0, ice: 0 },
      { from: 6,  cols: 5, rows: 6, colours: 3, pieces: [5, 6], fill: 0.55, extra: [1, 1], stones: 0, locked: 0, ice: 0 },
      { from: 11, cols: 6, rows: 7, colours: 4, pieces: [6, 7], fill: 0.55, extra: [1, 2], stones: 1, locked: 1, ice: 0 },
      { from: 18, cols: 6, rows: 7, colours: 4, pieces: [7, 8], fill: 0.6,  extra: [1, 2], stones: 2, locked: 2, ice: 0 },
      { from: 26, cols: 6, rows: 8, colours: 5, pieces: [7, 9], fill: 0.6,  extra: [2, 3], stones: 2, locked: 2, ice: 1 },
      { from: 40, cols: 7, rows: 8, colours: 5, pieces: [8, 10], fill: 0.6, extra: [2, 3], stones: 2, locked: 3, ice: 2 },
      { from: 51, cols: 7, rows: 9, colours: 6, pieces: [9, 11], fill: 0.62, extra: [2, 4], stones: 3, locked: 3, ice: 2 },
    ],
    attempts: 60,       // seeds tried per level before the best one so far is taken
    solverCap: 30000,   // states the solver may visit; a board that needs more is skipped
  },
  daily: { level: 30 }, // the daily is a level as hard as this one, made from today's date

  // Stars: three for par (the fewest moves there are, from the solver), two for up to `two` more.
  stars: { two: (par) => Math.max(2, Math.ceil(par / 3)) },

  anim: {
    follow: 28,          // how fast a dragged piece catches up with its cell (per second, exponential)
    exit: 0.42,          // seconds a piece takes to slide out through its gate
    settle: 0.12,
    shake: 0.3,          // a piece that can't move yet (iced) shakes
  },
};

const pick = (list, n) => { let r = list[0]; for (const b of list) if (n >= b.from) r = b; return r; };
export const bandFor = (n) => pick(CONFIG.levels.bands, n);
export const levelTier = (n) => { let r = CONFIG.levels.tiers[0][1]; for (const [from, t] of CONFIG.levels.tiers) if (n >= from) r = t; return r; };
