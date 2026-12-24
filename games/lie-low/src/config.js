// Every number of Lie Low. Time runs in slots: four a day (morning, afternoon, evening, night).
export const CONFIG = {
  version: 1,              // raise it when rules or maps change: a saved escape from an older version is dropped
  map: { w: 100, h: 118, towns: 24, minDist: 15.5, stations: 9, machines: 14, friends: 6, extraRoads: 0.45, maxRoad: 34 },
  days: 8,                 // the boat sails on the last day
  boatSlots: [1, 2],       // it waits there in the afternoon and the evening of the last day
  announceDay: 6,          // on the morning of this day you hear which harbour
  headStart: 2,            // slots before the hunters start driving

  energy: { max: 10, start: 10, bike: 2, bikeNight: 3, train: 1, lie: 3, lieNight: 5, backdoor: 4, hungry: 3 },
  cash: { start: 40, food: 10, hop: 10, machine: 60, fake: 10, bluff: 30, friend: 20 },
  maxTicket: 4,            // stations on one ticket
  fakeRange: 6,            // how many roads away your spare card can be used
  sight: 2,                // you see hunters this many roads away
  lieTip: [0, 0.2, 0.4, 0.6], // chance of a tip-off: first slot in one place, second in a row, …
  poster: { from: 2, chance: 0.12, village: 0.1 }, // from this day on, by day: somebody recognises you (town with a station, any other town)
  friendWatched: { base: 0.15, perDay: 0.05 },

  // How the hunters think. `k` is how much more likely a clue is when it is genuine: 1 says nothing.
  belief: {
    stay: 0.4, stayNight: 0.65,        // how often they expect you to stay put
    ticket: 0.6,                       // you get off where your ticket says
    k: { card: [200, 40, 8, 2], tip: 25, sure: 3000 }, // a card: less after each trick they saw through
    empty: 0.08,                       // searched and found nobody: what is left of the suspicion there
    seenThrough: 0.004,                // a card used where you can't have been
    coast: 3, coastFrom: 2,            // from this many slots before the last day they expect you to head for a harbour
    patience: 0.62,                    // a target one slot further away is worth this much
    cold: 0.1,                         // below this nobody has a lead: the cars drive one road per slot
    spread: 0.35,                      // what a second team thinks of the first one's target
  },
  hide: { best: 0.95, slope: 1.1, min: 0.1, max: 0.9 }, // chance = best − slope × how sure they are

  search: 2,               // slots a team keeps searching the town a lead brought it to
  delay: 1,                // slots before a clue reaches them: always the next slot
  reach: 2,                // roads a car drives per slot
  // The day each team of hunters joins.
  levels: { easy: { teams: [1, 6] }, normal: { teams: [1, 3, 6] }, hard: { teams: [1, 2, 3, 5] } },
};
export const LEVELS = Object.keys(CONFIG.levels);
export const PER_DAY = 4, NIGHT = 3;
export const dayOf = (s) => Math.floor(s / PER_DAY) + 1;
export const partOf = (s) => ((s % PER_DAY) + PER_DAY) % PER_DAY;
export const LAST = (CONFIG.days - 1) * PER_DAY + CONFIG.boatSlots[CONFIG.boatSlots.length - 1];
export const ANNOUNCE = (CONFIG.announceDay - 1) * PER_DAY;
