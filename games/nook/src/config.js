// Nook & Cranny: every number that decides how it feels.
export const CONFIG = {
  zoom: {
    sharp: 1.3,        // how far the sprites may be enlarged past their own pixels
    max: [58, 92],     // the closest zoom, in CSS pixels per unit, stays between these
    give: 0.18,        // past those limits it stretches like a rubber band, this much (0 = not at all)
    double: 2.4,       // a double tap zooms in this much, or back out
  },
  tap: {
    slop: 9,           // a finger that moves less than this many CSS pixels is a tap, not a drag
    slack: 15,         // how far beside an item still counts, in CSS pixels...
    slackMax: 0.55,    // ...but never more than this many units (matters zoomed out)
    double: 300,       // ms between the taps of a double tap
  },
  fair: {              // what every item in a scene must live up to (tests/nook)
    visible: 0.33,     // at least this part of it can be seen
    size: 30,          // and it is at least this big (its larger side, CSS pixels) at the closest zoom
    apart: 0.9,        // units between two items
  },
  hint: { ms: 4200, zoom: 2.2 },
  fling: 0.0042,       // how fast a flick slows down (per ms)
};
/** Stars for a finished scene: every hint takes one, down to one. */
export const starsFor = (hints) => Math.max(1, 3 - hints);
