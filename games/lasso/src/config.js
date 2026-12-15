// Every number of Lasso in one place: the board, the levels, the stars and the animations.
// See docs/LASSO.md for why each is what it is.

export const CONFIG = {
  cols: 7,
  rows: 7,
  maxColours: 5,      // dot colours 1..5 (render.js has the palette)
  // After every move, a firefly within this many gaps (along rows and columns) of a square of four dots of
  // one colour flies into it, and stays there until it is caught or the square breaks up.
  flyReach: 2,

  // Levels (levels.js). A level asks for dots of one to three colours and for fireflies, in a number of moves.
  levels: {
    tiers: [[1, "easy"], [11, "medium"], [26, "hard"], [51, "expert"]], // from level n on
    colours: [[1, 4], [9, 5]],                       // [from level, colours on the board]
    kinds: [[1, 1], [4, 2], [16, 3]],                // [from level, how many colours are asked for]
    perColour: (n) => Math.min(40, Math.round(11 + 0.75 * n)), // dots asked for, per colour
    flies: (n) => (n < 2 ? 0 : Math.min(9, 1 + Math.floor(n / 3))), // fireflies to catch
    // From this level on the fireflies drift: after a move, each one may hop to a free gap next to it.
    drift: (n) => (n < 14 ? 0 : Math.min(0.4, 0.2 + 0.005 * (n - 14))),
    // The autoplayer plays each level `runs` times. Sorted by moves, run `parRun` is the par (three stars)
    // and run `limitRun` × slack + extra the move limit. Room to learn: a person doesn't play like it.
    runs: 5,
    parRun: 1,
    limitRun: 3,
    spread: 1.7,         // a seed whose run `limitRun` needs more than par × spread + 4 moves is skipped
    slack: (n) => Math.max(1.15, 1.35 - 0.004 * n),
    extra: 3,
    botCap: 90,          // a level the autoplayer can't win in this many moves is thrown away (next seed)
  },
  daily: { level: 24 }, // the daily is a level as hard as this one, from today's date

  anim: {
    clear: 0.32,
    stagger: 0.03,       // per dot along the chain
    fall: 0.075,         // seconds per row fallen (eased in, so long drops speed up)
    flyCatch: 0.7,       // a caught firefly on its way to the counter
    drift: 0.45,
  },
};

const band = (list, v) => { let r = list[0][1]; for (const [from, x] of list) if (v >= from) r = x; return r; };
export const levelTier = (n) => band(CONFIG.levels.tiers, n);
export const coloursFor = (n) => band(CONFIG.levels.colours, n);
export const kindsFor = (n) => band(CONFIG.levels.kinds, n);
