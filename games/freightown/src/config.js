// Freightown: every number, and all content as data (docs/FREIGHTOWN.md). Money is dollars, time is seconds of
// game time (at speed ×1 that's real time), distance is units (a house stands on 4 × 6), cargo is counted in loads (one crate).
//
// The flow: raw material is MADE on the land, turned into products by factories, and USED UP by shops, offices, building
// sites and export. Every load that's used up pays. To add a chain: a good, a recipe, a colour, a name in strings.js.
// What stands along a road, and how big it is, is in LOTS (town.js).

export const CONFIG = {
  map: { x: 400, z: 300, parcel: 100, core: [-400, -100, -100, 100] },   // the land goes from -x to x and -z to z; it's sold in squares; the core (x0, z0, x1, z1) is yours
  land: { price: 9000, step: 1.13, from: 150 },   // the first piece; each next one costs this × more; from this many residents
  start: 15000,                   // dollars to begin with

  // ---- Goods: base price a load, and how many loads a minute the outside world takes before its price drops
  goods: {
    wood: { price: 45, depth: 14, tier: 0, color: "#a9713c" },
    grain: { price: 40, depth: 14, tier: 0, color: "#e8c24a" },
    ore: { price: 55, depth: 14, tier: 0, color: "#b5523b" },
    oil: { price: 65, depth: 14, tier: 0, color: "#3b3f4a" },
    planks: { price: 130, depth: 10, tier: 1, color: "#d9a866" },
    food: { price: 120, depth: 10, tier: 1, color: "#e5663a" },
    steel: { price: 165, depth: 10, tier: 1, color: "#7f93a8" },
    plastic: { price: 185, depth: 10, tier: 1, color: "#f29ac0" },
    stone: { price: 45, depth: 14, tier: 0, color: "#a9a9a4" },
    sand: { price: 45, depth: 14, tier: 0, color: "#ecd9a0" },
    concrete: { price: 135, depth: 10, tier: 1, color: "#cfd2d4" },
    glass: { price: 160, depth: 10, tier: 1, color: "#8fd8e8" },
    furniture: { price: 350, depth: 8, tier: 2, color: "#8a5bc7" },
    electronics: { price: 480, depth: 8, tier: 2, color: "#2fb4a8" },
    cars: { price: 980, depth: 7, tier: 3, color: "#e2463c" },
  },

  // ---- What the ground gives. A mine, well, quarry or sand pit stands on its own ground; fields and woods grow anywhere,
  // but bring in only `poor` of it off the right ground
  ground: {
    forest: { kind: "lumber", good: "wood" },
    fertile: { kind: "farm", good: "grain" },
    ore: { kind: "mine", good: "ore" },
    oil: { kind: "well", good: "oil" },
    stone: { kind: "quarry", good: "stone" },
    sand: { kind: "sandpit", good: "sand" },
  },
  raw: { rate: 6, area: 80, poor: 0.4 },   // loads a minute a farm or lumber camp makes at most; square units of good land for one load a minute

  // ---- Factories. `in` and `out` in loads per cycle, `time` seconds a cycle
  recipes: {
    planks: { kind: "sawmill", in: { wood: 2 }, out: "planks", time: 12 },
    food: { kind: "foodworks", in: { grain: 2 }, out: "food", time: 12 },
    steel: { kind: "steelworks", in: { ore: 2 }, out: "steel", time: 12 },
    plastic: { kind: "chemworks", in: { oil: 2 }, out: "plastic", time: 12 },
    concrete: { kind: "cementworks", in: { stone: 2 }, out: "concrete", time: 12 },
    glass: { kind: "glassworks", in: { sand: 2 }, out: "glass", time: 12 },
    furniture: { kind: "furnifab", in: { planks: 1, steel: 1 }, out: "furniture", time: 15 },
    electronics: { kind: "elecfab", in: { steel: 1, plastic: 1 }, out: "electronics", time: 15 },
    cars: { kind: "carworks", in: { steel: 1, plastic: 1, glass: 1 }, out: "cars", time: 18 },
  },

  // ---- Homes, shops and offices grow by themselves, in these steps (kinds in LOTS). The first step up changes the building;
  // the big ones (8.6 × 8.6) take the lot next door as well, and what stands behind. A skyscraper wants metro nearby
  family: { home: ["home", "flats", "tower", "sky"], shop: ["shop", "shop2", "mall"], office: ["office", "office2", "office3", "office4"] },
  home: {
    grow: 0.08,                   // people a second that move into one home
    needs: [null, { planks: 1 }, { planks: 2, steel: 3 }, { concrete: 8, steel: 6, glass: 6 }],   // what the builders want before a home goes up a level
    happy: [0, 52, 64, 70],       // how happy the people there must be for it
    pop: [0, 60, 320, 1200],      // and how big the town
    pay: 1.35,                    // builders pay this × the base price
    work: 0.55,                   // part of the people that works
  },
  shop: {
    rate: [2, 5, 30],             // loads a minute it can sell
    needs: [null, { planks: 1 }, { planks: 2, steel: 3 }],
    pop: [0, 120, 420],
    pay: 1.4,                     // residents pay this × the base price
  },
  office: {
    rate: [0.15, 0.35, 1.2, 3],   // loads of each a minute it wears out
    needs: [null, { planks: 1, steel: 1 }, { steel: 3, concrete: 4 }, { concrete: 8, steel: 8, glass: 10 }],
    pop: [0, 550, 800, 1300],
    pay: 1.45,                    // a company pays this × the base price
    rent: 1.5,                    // dollars a job a minute with everything they need; half without
  },
  // What a hundred residents want, loads a minute
  wants: { food: 2.2, furniture: 0.8, electronics: 0.6, cars: 0.25 },
  buyers: { all: 800, then: 0.3 },   // past this many residents, only this part of the rest shops with you (big cities buy from everywhere)
  tax: 0.9,                       // dollars a resident a minute

  // ---- Happiness of a home: starts at base; the rest is added (or taken) at most this much
  happy: { base: 52, parks: 22, food: 16, furniture: 10, electronics: 6, cars: 4, metro: 10, school: 7, clinic: 7, noShops: -8, pollution: -46, noWork: -18, jam: -10, big: -20, bigFrom: 700, bigTo: 5000 },
  // Smoke and dirt: how much, by what the building looks like, and how far it drifts
  pollution: { reach: 22, sawmill: 10, foodworks: 7, steelworks: 26, chemworks: 28, furnifab: 9, elecfab: 5, mine: 12, well: 14, airport: 16, lumber: 2, quarry: 12, sandpit: 7, cementworks: 18, glassworks: 12, carworks: 8, port: 9 },
  park: { reach: 22, power: 9 }, school: { reach: 44 }, clinic: { reach: 52 },

  // ---- What it costs to lay, a unit of length, and to keep, a minute. A bridge costs `up` times more a level, a tunnel `down`.
  // Elevated metro and the subway have it in their price
  ways: {
    street: { cost: 5, keep: 0.1 }, avenue: { cost: 17, keep: 0.3 }, highway: { cost: 36, keep: 0.5 }, ramp: { cost: 14, keep: 0.2 }, rail: { cost: 11, keep: 0.15 },
    metro: { cost: 45, keep: 0.25, flat: true }, subway: { cost: 95, keep: 0.4, flat: true }, lane: { cost: 14, keep: 0.15 }, mid: { cost: 20, keep: 0.15 },   // lane and mid: metro in the road, on top of the road
    up: 1.5, down: 2.5,
  },
  metro: { fare: 1.6, train: 30, stop: 25, reach: 30, park: 0.7, colors: ["#e8433a", "#2f7fe0", "#ffb300", "#2fae5a", "#9a4fd0", "#f07820", "#12a5a5", "#e0559a"] },   // dollars a ride; upkeep of a train and a stop; how far people walk to it; how many of those who could take it leave the car at home
  train: { keep: 25, fare: 5 },   // upkeep of a train a minute; what a passenger pays
  railPay: 1.25,                  // export by train pays this × the export price
  sea: { pay: 1.5, press: 0.5 },  // export by ship pays this ×, and a load presses the price only this much: the world over the sea is big
  airport: { plane: 8, takes: { electronics: 2.1, furniture: 1.8, food: 1.5 }, tourists: 1.35 },
  exportFloor: 0.4,               // the export price never drops below this part

  // ---- What stands on a lot. cost: once, all of it back when you clear it. keep: dollars a minute. Fields and woods by the 100 square units
  build: {
    home: { cost: 80 }, shop: { cost: 160 }, office: { cost: 320 }, factory: { cost: 1200, keep: 30 }, depot: { cost: 600, keep: 5 }, port: { cost: 24000, keep: 200 },
    farm: { cost: 450, keep: 12 }, lumber: { cost: 450, keep: 12 }, mine: { cost: 700, keep: 12 }, well: { cost: 700, keep: 12 }, quarry: { cost: 700, keep: 12 }, sandpit: { cost: 700, keep: 12 }, field: { cost: 30 }, wood: { cost: 30 },
    park: { cost: 220, keep: 2 }, school: { cost: 5000, keep: 60 }, clinic: { cost: 11000, keep: 110 }, airport: { cost: 26000, keep: 220 },
    station: { cost: 2500, keep: 30 }, halt: { cost: 3500, keep: 40 }, track: { cost: 900 }, yard: { cost: 500 }, stop: { cost: 3000 }, tramstop: { cost: 900 }, substop: { cost: 6000 },
  },
  // The town's size that opens a tool, a kind of ground or a recipe. The game keeps unfolding.
  unlock: { park: 30, depot: 75, ore: 90, mine: 90, steel: 90, avenue: 130, furniture: 160, rail: 230, station: 230, school: 280, oil: 360, well: 360, plastic: 360, electronics: 400, stone: 450, quarry: 450, concrete: 450, highway: 500, ramp: 500, office: 520, airport: 600, streetm: 640, avenuem: 640, halt: 640, clinic: 680, sand: 750, sandpit: 750, glass: 750, metro: 850, port: 700, stop: 640, subway: 1100, cars: 1400 },
  titles: [0, 40, 120, 300, 600, 1000, 2000, 4000, 8000],   // hamlet, village, town, …

  // ---- Goals, one at a time: what the card at the top asks, and what it pays
  goals: [
    { id: "road", need: 60, pay: 500 },
    { id: "raw", need: 2, pay: 800 },
    { id: "homes", need: 16, pay: 800 },
    { id: "export", need: 6, pay: 800 },
    { id: "factory", need: 4, pay: 1000 },
    { id: "food", need: 4, pay: 1200 },
    { id: "shops", need: 5, pay: 1500 },
    { id: "level2", need: 4, pay: 2000 },
    { id: "steel", need: 6, pay: 2500 },
    { id: "furniture", need: 5, pay: 3000 },
    { id: "rail", need: 24, pay: 5000 },
    { id: "electronics", need: 5, pay: 6000 },
    { id: "tower", need: 1, pay: 6000 },
    { id: "land", need: 1, pay: 6000 },
    { id: "concrete", need: 8, pay: 6000 },
    { id: "flights", need: 5, pay: 10000 },
    { id: "office", need: 4, pay: 8000 },
    { id: "city", need: 900, pay: 20000 },
    { id: "metro", need: 300, pay: 25000 },
    { id: "glass", need: 10, pay: 12000 },
    { id: "ships", need: 2, pay: 20000 },
    { id: "sky", need: 1, pay: 30000 },
    { id: "subway", need: 100, pay: 25000 },
    { id: "cars", need: 10, pay: 30000 },
    { id: "skyline", need: 8, pay: 60000 },
    { id: "metropolis", need: 5000, pay: 100000 },
  ],
};

export const GOODS = Object.keys(CONFIG.goods);
/** Which family a kind of lot belongs to, and at what level: { flats: ["home", 1], … } */
export const LEVELS = Object.fromEntries(Object.entries(CONFIG.family).flatMap(([z, list]) => list.map((k, i) => [k, [z, i]])));
