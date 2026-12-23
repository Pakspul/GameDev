// What the objects of the kit can do: open, move, make a sound, give light. By sprite name; the part before the
// dash is enough ("lamp" also covers "lamp-red"). Pure data, no DOM.

/** Things of this kind always open. to: the open picture; at: where what's inside then lies, [x, up] in units on the
 *  screen from its foot; lock: needs a key. */
export const OPENS = {
  crate: { to: "crate-open", at: [0, 0.44], sound: "creak" },
  barrel: { to: "barrel-open", at: [0, 0.73], sound: "creak" },
  suitcase: { to: "suitcase-open", at: [0, 0.2], sound: "click" },
  "carton-shut": { to: "carton", at: [0, 0.36], sound: "paper" },
  basket: { to: "basket-open", at: [0, 0.27], sound: "creak" },
  parasol: { to: "parasol-shut", at: [0, 0.62], sound: "cloth" },
  van: { to: "van-open", at: [0.02, -0.06], sound: "clunk" },
  shutters: { to: "shutters-open", at: [0, 0.1], sound: "creak" },
  "shutters-red": { to: "shutters-red-open", at: [0, 0.1], sound: "creak" },
  chest: { to: "chest-open", at: [0, 0.32], sound: "creak", lock: true },
  door: { to: "door-open", at: [0, 0], sound: "door", lock: true },
  "door-blue": { to: "door-blue-open", at: [0, 0], sound: "door", lock: true },
  "postbox-locked": { to: "postbox-open", at: [0, 0.4], sound: "clunk", lock: true },
};

const of = (table, name) => table[name] ?? table[name.split("-")[0]] ?? null;

/** How things move by themselves: [sway, bob, hop at the end of a scene]. */
const MOVES = {
  tree: [0.012, 0, 0], tree2: [0.012, 0, 0], cypress: [0.014, 0, 0], bush: [0.012, 0, 0], bush2: [0.012, 0, 0], appletree: [0.012, 0, 0],
  tulips: [0.014, 0, 0], pot: [0.012, 0, 0], sunflowers: [0.02, 0, 0], tulipbed: [0.02, 0, 0], tuft: [0.03, 0, 0], daisies: [0.03, 0, 0], poppies: [0.03, 0, 0],
  boat: [0, 0.03, 0], rowboat: [0, 0.035, 0], swan: [0, 0.03, 0.08], sailboat: [0.006, 0.04, 0], trawler: [0.003, 0.035, 0], lightstring: [0, 0.01, 0],
  gull: [0, 0, 0.3], goose: [0, 0, 0.2], cow: [0, 0, 0.12], sheep: [0, 0, 0.18], seal: [0, 0, 0.15], snowman: [0, 0, 0.06],
};
export const PEOPLE = ["baker", "gardener", "girl", "lady", "boy", "painter", "postie", "captain", "sailor", "fisher", "fishwife", "swimmer", "violinist", "stargazer", "nightgirl",
  "keeper", "miller", "farmer", "kiteboy", "picnicker", "skater", "cook"];
export const isPerson = (name) => PEOPLE.includes(name.split("-")[0]);
export const movesOf = (name) => of(MOVES, name) || (isPerson(name) ? [0.004, 0, 0.22] : [0, 0, 0]);
/** What turns, in radians per second. */
export const TURNS = { sails: 0.35 };

/** What a tap on it does when there is nothing to find: [sound, kind of jump]. */
const TAPS = {
  tree: ["rustle", "shake"], tree2: ["rustle", "shake"], cypress: ["rustle", "shake"], bush: ["rustle", "shake"], bush2: ["rustle", "shake"], hedge: ["rustle", "shake"], appletree: ["rustle", "shake"], xmastree: ["bells", "shake"],
  gull: ["gull", "fly"], swan: ["honk", "hop"], goose: ["honk", "hop"], cow: ["moo", "hop"], sheep: ["baa", "hop"], seal: ["honk", "hop"], bicycle: ["bike", "shake"], football: ["thud", "fly"], beachball: ["thud", "fly"],
  churn: ["clank", "shake"], bucket: ["clank", "shake"], can: ["clank", "shake"], lamp: ["clank", "shake"], bench: ["thud", "squash"], sack: ["thud", "squash"], hay: ["rustle", "squash"], haybale: ["rustle", "squash"],
  pot: ["rustle", "shake"], tulips: ["rustle", "shake"], tulipbed: ["rustle", "shake"], planter: ["rustle", "shake"], sunflowers: ["rustle", "shake"], fountain: ["splash", "squash"], well: ["splash", "squash"],
  boat: ["splash", "shake"], rowboat: ["splash", "shake"], sailboat: ["splash", "shake"], trawler: ["horn", "shake"], lighthouse: ["horn", "squash"], buoybig: ["bells", "shake"], tractor: ["horn", "shake"],
  snowman: ["thud", "squash"], sled: ["bells", "shake"], beehive: ["buzz", "shake"], scarecrow: ["rustle", "shake"], signboard: ["thud", "shake"], cheeses: ["thud", "squash"], pumpkins: ["thud", "squash"], bakery: ["door", "squash"],
  icecart: ["bells", "shake"], wafflecart: ["bells", "shake"], koekstall: ["bells", "shake"], fishstall: ["splash", "shake"], greengrocer: ["thud", "shake"], flowerstall: ["rustle", "shake"], cheesecart: ["bells", "shake"], crane: ["clank", "shake"],
  crate: ["thud", "shake"], barrel: ["thud", "shake"], carton: ["thud", "shake"], beachhut: ["door", "squash"], millbody: ["creak", "squash"], sails: ["creak", "shake"], anchorbig: ["clank", "shake"], netpile: ["rustle", "squash"], lightstring: ["bells", "shake"],
};
export const tapOf = (name) => of(TAPS, name) || (isPerson(name) ? ["hello", "hop"] : null);

/** Light after dark: [x, up, how far, colour, how bright]. A pool on what's around, in units. */
const WARM = [1, 0.78, 0.42], RED = [1, 0.5, 0.3], MOON = [0.75, 0.85, 1];
const LIGHTS = {
  lamp: [[0, 2.35, 2.2, WARM, 0.55], [0, 0.2, 2.8, WARM, 0.95]],
  house: [[-0.45, -1.1, 1.5, WARM, 0.45]], warehouse: [[1.4, -1.0, 1.6, WARM, 0.5]], bakery: [[-0.9, -1.3, 2.8, WARM, 0.8]],
  lightstring: [[-0.9, 1.4, 2.2, WARM, 0.7], [0.9, 1.4, 2.2, WARM, 0.7]], wafflecart: [[0, 0.6, 2.8, WARM, 0.95]], koekstall: [[0, 0.7, 3, WARM, 0.9]], firepit: [[0, 0.2, 3.2, RED, 1]],
  flowerstall: [[0, 0.9, 2, WARM, 0.4]], greengrocer: [[0, 0.9, 2.2, WARM, 0.5]], fishstall: [[0, 0.9, 2.2, WARM, 0.55]], lighthouse: [[0, 3.9, 3.2, WARM, 0.9]], xmastree: [[0, 1.4, 2.4, WARM, 0.7]],
  candle: [[0, 0.4, 0.8, WARM, 0.5]], star: [[0, 0.2, 0.7, WARM, 0.35]], lantern: [[0, 0.2, 1.1, WARM, 0.6]], "door-open": [[0, 0.5, 1.5, WARM, 0.7]], "shutters-open": [[0, 0.4, 1.3, WARM, 0.6]],
  fountain: [[0, 0.6, 2.2, MOON, 0.45]], trawler: [[1, 1.2, 2.2, WARM, 0.6]], boat: [[0.4, 0.8, 1.8, WARM, 0.5]], buoybig: [[0, 1.1, 1.3, RED, 0.6]], van: [[0, -0.6, 2.4, WARM, 0.8]],
};
export const lightsOf = (name) => LIGHTS[name] || (name.endsWith("-open") && LIGHTS[name.split("-")[0] + "-open"]) || LIGHTS[name.split("-")[0]] || [];

/** What to find comes in more than one colour or pose. */
export const VARIANTS = {
  duck: ["duck", "duck-back"], clog: ["clog", "clog-red", "clog-up"], letter: ["letter", "letter-kraft", "letter-lean"], key: ["key", "key-iron", "key-up"], teapot: ["teapot", "teapot-clay"], cat: ["cat", "cat-grey", "cat-black"],
  starfish: ["starfish", "starfish-pink", "starfish-sand"], bottle: ["bottle", "bottle-blue"], crab: ["crab", "crab-blue"], anchor: ["anchor", "anchor-red"], star: ["star", "star-pink", "star-blue"], owl: ["owl", "owl-white"],
  candle: ["candle", "candle-red"], egg: ["egg", "egg-pink", "egg-yellow"], hen: ["hen", "hen-white", "hen-black"], mushroom: ["mushroom", "mushroom-brown"], bell: ["bell", "bell-silver"], mitten: ["mitten", "mitten-red"],
  ginger: ["ginger", "ginger-up"], bauble: ["bauble", "bauble-blue", "bauble-gold"], robin: ["robin", "robin-back"],
  book: ["book"], mug: ["mug"], fish: ["fish"], carrot: ["carrot"], can: ["can"], football: ["football"],
};
/** The two who are in every scene, and not in the tray. */
export const SECRETS = ["nook", "cranny"];
