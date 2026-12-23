// Freightown: every number, and all content as data (docs/FREIGHTOWN.md). Money is dollars, time is seconds of
// game time (at speed ×1 that's real time), distance is tiles, cargo is counted in loads (one crate).
//
// The flow: raw material is MADE on zoned land, turned into products by factories, and USED UP by shops, building
// sites and export. Every load that's used up pays. To add a chain: a good, a recipe, a colour, a name in strings.js.

export const CONFIG = {
  size: 96,                       // the map is size × size tiles
  core: 48,                       // the land you start with: core × core, on the west edge, halfway down
  parcel: 24,                     // the rest is for sale in pieces of this many tiles a side
  land: { price: 12000, step: 1.27, from: 150 },   // the first piece; each next one costs this × more; from this many residents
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

  // ---- What the ground gives: a raw zone on it grows this
  ground: {
    forest: { kind: "lumber", good: "wood" },
    fertile: { kind: "farm", good: "grain" },
    ore: { kind: "mine", good: "ore" },
    oil: { kind: "well", good: "oil" },
    stone: { kind: "quarry", good: "stone" },
    sand: { kind: "sandpit", good: "sand" },
  },
  raw: { rate: 1 / 12, cap: 8, trucks: 2, jobs: 5, upkeep: 12 },   // loads a second on four good tiles; what fits in the yard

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
  factory: { cap: 8, trucks: 3, jobs: 10, upkeep: 30 },

  // ---- Homes, shops and offices, per level (0 = level 1). Level 3 is two by two: four neighbours that grow together.
  // Level 4 is a skyscraper: the same lot, a lot more material, and only where a metro station is within walking distance
  home: {
    cap: [6, 15, 96, 340],
    grow: 0.08,                   // people a second that move into one home
    needs: [null, { planks: 1 }, { planks: 2, steel: 3 }, { concrete: 8, steel: 6, glass: 6 }],   // what the builders want before a home goes up a level
    happy: [0, 52, 64, 70],       // how happy the people there must be for it
    pop: [0, 60, 320, 1200],      // and how big the town
    pay: 1.35,                    // builders pay this × the base price
    work: 0.55,                   // part of the people that works
  },
  shop: {
    sells: [["food"], ["food", "furniture"], ["food", "furniture", "electronics", "cars"]],
    cap: [3, 5, 14],              // loads of each good on the shelves
    rate: [2, 5, 30],             // loads a minute it can sell
    jobs: [3, 7, 40],
    needs: [null, { planks: 1 }, { planks: 2, steel: 3 }],
    pop: [0, 120, 420],
    pay: 1.4,                     // residents pay this × the base price
  },
  office: {
    jobs: [10, 28, 150, 520],
    uses: [["furniture"], ["furniture"], ["furniture", "electronics"], ["furniture", "electronics"]],   // desks, and computers on them
    cap: [2, 3, 8, 16],           // loads of each it keeps
    rate: [0.15, 0.35, 1.2, 3],   // loads of each a minute it wears out
    needs: [null, { planks: 1, steel: 1 }, { steel: 3, concrete: 4 }, { concrete: 8, steel: 8, glass: 10 }],
    pop: [0, 550, 800, 1300],
    pay: 1.45,                    // a company pays this × the base price
    rent: 1.5,                    // dollars a job a minute with everything they need; half without
  },
  // What a hundred residents want, loads a minute
  wants: { food: 3, furniture: 0.8, electronics: 0.6, cars: 0.25 },
  buyers: { all: 800, then: 0.3 },   // past this many residents, only this part of the rest shops with you (big cities buy from everywhere)
  tax: 0.9,                       // dollars a resident a minute

  // ---- Happiness of a home: starts at base; the rest is added (or taken) at most this much
  happy: { base: 52, parks: 22, food: 16, furniture: 10, electronics: 6, cars: 4, metro: 10, school: 7, clinic: 7, noShops: -8, pollution: -46, noWork: -18, jam: -10, big: -20, bigFrom: 700, bigTo: 5000 },
  pollution: { sawmill: 10, foodworks: 7, steelworks: 26, chemworks: 28, furnifab: 9, elecfab: 5, mine: 12, well: 14, airport: 16, station: 5, lumber: 2, farm: 0, quarry: 12, sandpit: 7, cementworks: 18, glassworks: 12, carworks: 8, reach: 5 },
  park: { reach: 5, power: 9 },
  school: { reach: 11, jobs: 14, upkeep: 60 },
  clinic: { reach: 13, jobs: 26, upkeep: 110 },

  // ---- Roads. speed in tiles a second, headway = seconds between two vehicles over a crossroads
  roads: [null,
    { id: "street", cost: 20, upkeep: 0.4, speed: 1.55, lanes: 1, headway: 0.55 },
    { id: "avenue", cost: 70, upkeep: 1.2, speed: 2.3, lanes: 2, headway: 0.22 }],
  bridge: 5,                      // × the cost over water
  traffic: { gap: 0.36, squeeze: 9, trips: 0.022, maxTrips: 6, maxCars: 120, carsPer: 35, carsTop: 240, truck: 2, unload: 1.4, patience: 7 },

  // ---- Rail and air
  rail: { cost: 45, upkeep: 0.6, speed: 5.2, accel: 2.2, wagons: 3, load: 8, wait: 9, handling: 7, trainUpkeep: 25 },
  // ---- The metro: elevated track over roads and water, tunnels under everything, stations of one tile (also on a street).
  // It takes people, not cargo. `needs` is what a station's builders want first
  metro: {
    up: { cost: 180, upkeep: 1 }, down: { cost: 420, upkeep: 1.6 },
    needs: { concrete: 4, steel: 2 }, speed: 3.6, accel: 2.4, dwell: 1.8, cars: 3, load: 120, every: 16, trains: 8,   // a train for every so many tiles of line, there and back
    reach: 7, walk: 0.8, wait: 4, park: 8, like: 1.25,   // people walk this fast, and take the metro when it beats (the drive + parking) × like
     fare: 1.6, room: 160, patience: 75, upkeep: 45, trainUpkeep: 35, jobs: 4,
    colors: ["#e8433a", "#2f7fe0", "#ffb300", "#2fae5a", "#9a4fd0", "#f07820", "#12a5a5", "#e0559a"],
  },
  station: { cost: 2500, upkeep: 30, trucks: 4, cap: 40, jobs: 6 },
  railPay: 1.25,                  // export by train pays this × the export price
  airport: { cost: 26000, upkeep: 220, cap: 24, plane: 8, every: 17, jobs: 40, takes: { electronics: 2.1, furniture: 1.8, food: 1.5 }, tourists: 1.35 },
  exportFloor: 0.4,               // the export price never drops below this part

  // ---- Zones and buildings in the toolbar. size in tiles; cost once, all of it back when you clear it
  tools: {
    home: { size: 1, cost: 80 },
    shop: { size: 1, cost: 160 },
    office: { size: 1, cost: 320 },
    ind: { size: 2, cost: 1200 },
    raw: { size: 2, cost: 600 },
    park: { size: 1, cost: 220, upkeep: 2 },
    school: { size: 2, cost: 5000 },
    clinic: { size: 2, cost: 11000 },
    mstop: { size: 1, cost: 3500 },
    station: { size: 2, cost: 2500 },
    airport: { size: 4, cost: 26000 },
  },
  build: { home: 4, shop: 5, office: 5, ind: 8, raw: 6, park: 0, school: 8, clinic: 9, mstop: 8, station: 6, airport: 12, grow: 4, high: 12 },   // seconds to put up
  // The town's size that opens a tool, a kind of ground or a recipe. The game keeps unfolding.
  unlock: { park: 30, ore: 90, steel: 90, avenue: 130, furniture: 160, rail: 230, station: 230, school: 280, oil: 360, plastic: 360, electronics: 400, stone: 450, concrete: 450, office: 520, airport: 600, clinic: 680, sand: 750, glass: 750, mstop: 850, metro: 850, subway: 1100, cars: 1400 },
  titles: [0, 40, 120, 300, 600, 1000, 2000, 4000, 8000],   // hamlet, village, town, …

  // ---- Goals, one at a time: what the card at the top asks, and what it pays
  goals: [
    { id: "road", need: 6, pay: 500 },
    { id: "raw", need: 2, pay: 500 },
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
    { id: "sky", need: 1, pay: 30000 },
    { id: "subway", need: 12, pay: 25000 },
    { id: "cars", need: 10, pay: 30000 },
    { id: "skyline", need: 8, pay: 60000 },
    { id: "metropolis", need: 5000, pay: 100000 },
  ],
};

// The goals of the first version, for its saves (they kept a number, not a name).
export const GOALS_V1 = ["road", "raw", "homes", "export", "factory", "food", "shops", "level2", "steel", "furniture", "rail", "electronics", "tower", "flights", "city"];
export const GOODS = Object.keys(CONFIG.goods);
export const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];     // north, east, south, west
export const TERRAIN = { grass: 0, water: 1, forest: 2, fertile: 3, ore: 4, oil: 5, stone: 6, sand: 7 };
export const TERRAIN_NAME = ["grass", "water", "forest", "fertile", "ore", "oil", "stone", "sand"];
