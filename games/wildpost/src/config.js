// Wildpost: every number. The rules that use them are in core.js, the map maker is in map.js.

/** What a strength is good for: woods, water, rock; y is any of those; m only gets you over meadows. */
export const KINDS = ["w", "a", "r"];

export const CONFIG = {
  tiles: { min: 3, max: 10, def: 5 },     // how long the route is
  rivals: { min: 1, max: 3, def: 2 },
  hand: 5,                                // you draw up to this many at the end of your turn
  pouch: 3,                               // berries you can keep for later
  smallest: 5,                            // a team can't get smaller than this
  camp: 5,                                // animals on offer
  weatherEvery: 2,                        // rounds until it changes
  rounds: 80,                             // nobody there by now: the one closest wins
};

/** The animals. pull: strength per kind; b: berries when it forages instead; cost: berries to let it join.
 *  draw, rest: what a clever one does instead of pulling. fly: carries you, once, then goes home. n: how many there are. */
export const ANIMALS = {
  // Your first team
  hare:      { pull: { w: 1 }, b: 1 },
  duckling:  { pull: { a: 1 }, b: 1 },
  kid:       { pull: { r: 1 }, b: 1 },
  squirrel:  { pull: { m: 1 }, b: 2 },
  // Woods
  fox:       { pull: { w: 2 }, b: 1, cost: 2, n: 4 },
  badger:    { pull: { w: 3 }, b: 1, cost: 4, n: 3 },
  elk:       { pull: { w: 5 }, b: 2, cost: 7, n: 2 },
  // Water
  otter:     { pull: { a: 2 }, b: 1, cost: 2, n: 4 },
  beaver:    { pull: { a: 3 }, b: 1, cost: 4, n: 3 },
  swan:      { pull: { a: 5 }, b: 2, cost: 7, n: 2 },
  // Rock
  goat:      { pull: { r: 2 }, b: 1, cost: 2, n: 4 },
  lynx:      { pull: { r: 3 }, b: 1, cost: 4, n: 3 },
  ibex:      { pull: { r: 5 }, b: 2, cost: 7, n: 2 },
  // Everywhere
  pony:      { pull: { y: 1 }, b: 1, cost: 3, n: 3 },
  sheepdog:  { pull: { y: 2 }, b: 1, cost: 5, n: 3 },
  // Berries
  hedgehog:  { pull: { m: 1 }, b: 3, cost: 3, n: 3 },
  bear:      { pull: { w: 2 }, b: 4, cost: 5, n: 2 },
  // Clever ones
  magpie:    { draw: 2, b: 1, cost: 4, n: 3 },
  owl:       { draw: 1, rest: 1, b: 1, cost: 4, n: 3 },
  eagle:     { fly: 2, b: 1, cost: 5, n: 3 },
};
export const START = ["hare", "hare", "hare", "duckling", "duckling", "kid", "kid", "squirrel", "squirrel"];

/** What's in a parcel, for one use. */
export const PARCELS = { jam: { b: 3 }, whistle: { draw: 2 }, rope: { y: 2 }, leave: { rest: 1 } };

/** The weather, with how often it comes. more: that kind costs 1 extra. */
export const WEATHER = {
  clear: { n: 3 }, frost: { n: 3 }, sun: { n: 3 },
  rain: { more: "a", n: 1 }, wind: { more: "r", n: 1 }, fog: { more: "w", n: 1 },
};

/** The land. mix: how often each kind gets a patch of a tile. */
export const LAND = {
  forest:   { w: 5, a: 1, r: 1, m: 2 },
  lake:     { w: 1, a: 5, r: 1, m: 2 },
  crags:    { w: 1, a: 1, r: 5, m: 2 },
  shore:    { w: 3, a: 3, r: 1, m: 2 },
  highland: { w: 3, a: 1, r: 3, m: 2 },
  fjord:    { w: 1, a: 3, r: 3, m: 2 },
};

export const LEVELS = ["easy", "normal", "hard"];
/** How the computer players think. slip: how far off they judge a plan (in turns); buys: how much
 *  they think of the team they'll have later. clever: keep a whistle for when it helps. */
export const BOTS = {
  easy:   { slip: 2.2, buys: 0.5, clever: false },
  normal: { slip: 0.9, buys: 0.7, clever: true },
  hard:   { slip: 0, buys: 0.7, clever: true },
};
