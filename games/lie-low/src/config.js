// Every number of Lie Low. A game is four nights; a night is a break-in and then getting home, move by move.
export const CONFIG = {
  version: 2,              // raise it when rules, numbers or maps change: a saved game from an older version is dropped
  map: { w: 100, h: 128, cols: 6, rows: 8, jitter: 3.2, bridges: 4, streets: 64, corners: 2 },
  nights: 4,
  moves: 11,               // moves you have each night to get home
  targets: 3,              // break-ins to choose from each night
  apart: 6,                // streets between tonight's targets, at least
  minJob: 5,               // a break-in closer to home than this isn't allowed (the officers know that rule too)
  cabs: 1, yards: 2,       // each night
  head: 1,                 // moves you make each night before the officers set off
  walk: 2,                 // corners an officer walks per turn
  busy: 2,                 // after walking this many corners he has no time left to ask or arrest (3: he always has)

  // How the officers think (hunters.js).
  mind: {
    home: 0.5,             // each street closer to a hideout makes it this much likelier that you're going there: 1 is not at all
    late: 0.02,            // what's left of a hideout you could no longer reach in time
    near: 0.62,            // how much an officer one corner further away still counts
    cover: 0.75,           // how much of a place one officer next to it takes care of
    guard: [0.3, 0.7],    // how much they think of your hideout instead of you: at the start of the night, at the end
    ask: 0.35,             // what a street they want to know about is worth
    post: 0.7,             // where they start the night: this much on your hideout, the rest spread over the town
  },
  // officers; arrest: how sure they have to be; blur: how much of where they walk is a guess;
  // doubt: how little they trust their sums of earlier nights
  levels: {
    easy: { officers: 2, arrest: 0.5, blur: 0.4, doubt: 0.4 },
    normal: { officers: 3, arrest: 0.5, blur: 0.25, doubt: 0.25 },
    hard: { officers: 4, arrest: 0.5, blur: 0.12, doubt: 0.2 },
  },
};
export const LEVELS = Object.keys(CONFIG.levels);
