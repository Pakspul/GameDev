// Every number of Lie Low. A game is four nights; a night is a break-in and then getting home, move by move.
export const CONFIG = {
  version: 3,              // raise it when rules, numbers or maps change: a saved game from an older version is dropped
  // The town: a grid of corners, `wide` columns and rows of it `long` times as wide (their streets get two spots),
  // cut down to exactly `spots` spots by letting blocks grow together; `run`: streets between corners under one name.
  map: { w: 154, h: 203, cols: 8, rows: 11, jitter: 3.2, wide: 2, long: 1.55, run: 5, bridges: 5, spots: 156, corners: 3 },
  nights: 4,
  moves: 15,               // moves you have each night to get home
  targets: 4,              // break-ins to choose from each night
  double: 3,               // the night with two break-ins: the officers know both, not which one was the last
  apart: 7,                // steps between tonight's targets, at least
  minJob: 8,               // a break-in closer to home than this isn't allowed (the officers know that rule too)
  cabs: 2, yards: 2,       // each night
  fake: 4,                 // for every so many traces they find you get a false clue: no asking or raiding on that spot for a night
  head: 1,                 // moves you make each night before the officers set off
  walk: 2,                 // corners an officer walks per turn
  busy: 2,                 // after walking this many corners he has no time left to ask or arrest (3: he always has)

  // How the officers think (hunters.js).
  mind: {
    home: 0.5,             // each step closer to a hideout makes it this much likelier that you're going there: 1 is not at all
    late: 0.02,            // what's left of a hideout you could no longer reach in time
    near: 0.62,            // how much an officer one corner further away still counts
    cover: 0.75,           // how much of a place one officer next to it takes care of
    guard: [0.3, 0.7],    // how much they think of your hideout instead of you: at the start of the night, at the end
    ask: 0.35,             // what a spot they want to know about is worth
    post: 0.7,             // where they start the night: this much on your hideout, the rest spread over the town
  },
  // officers; arrest: how sure they have to be; blur: how much of where they walk is a guess;
  // doubt: how little they trust their sums of earlier nights
  levels: {
    easy: { officers: 3, arrest: 0.5, blur: 0.5, doubt: 0.5 },
    normal: { officers: 4, arrest: 0.55, blur: 0.3, doubt: 0.25 },
    hard: { officers: 5, arrest: 0.55, blur: 0.12, doubt: 0.2 },
  },
};
export const LEVELS = Object.keys(CONFIG.levels);
