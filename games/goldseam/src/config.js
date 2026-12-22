// Every number of the game in one place (the shapes are in vessel.js, the paintings in paint.js).
export const CONFIG = {
  // How a level grows. From the level on: how many shards, whether the first ones show the cracks on the ghost
  // of the pot (guide), whether shards lie turned in the tray, how many are lost (filled with gold) and how many
  // were borrowed from another pot (they fit, but the painting is a different one).
  bands: [
    { from: 1, shards: [4, 4], guide: true },
    { from: 2, shards: [5, 6], guide: true },
    { from: 4, shards: [6, 7] },
    { from: 7, shards: [7, 9], lost: 1 },
    { from: 11, shards: [8, 10], lost: 1, borrowed: 1 },
    { from: 13, shards: [8, 9], turned: true },
    { from: 16, shards: [10, 12], turned: true, lost: 1 },
    { from: 20, shards: [11, 13], turned: true, lost: 1, borrowed: 2 },
    { from: 25, shards: [12, 15], turned: true, lost: 2, borrowed: 2 },
    { from: 31, shards: [14, 17], turned: true, lost: 2, borrowed: 3 },
    { from: 37, shards: [13, 20], turned: true, lost: 2, borrowed: 3 },
  ],
  daily: { shards: [11, 14], turned: true, lost: 1, borrowed: 1 },
  // Three stars: at most this share of the shards dropped where they don't fit, and no hints. Two: a few of both.
  stars: { three: 0.1, two: 0.34, twoHints: 2 },
  // A shard set down within this many times its own radius of its place is taken as right.
  near: 0.55,
};
