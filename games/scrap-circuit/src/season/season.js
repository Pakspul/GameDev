// The season: the ranking, the three races on offer before each race day, and what a race pays.
//
// Every race day three rivals race you. Of the others, about one in three (CONFIG.season.otherRaces) races
// elsewhere and gets a result worked out from their skill and car, with some luck, in the band they belong
// to (ranked 1–5: hard races, 6–10: medium, 11–15: easy). So the ranking moves, but a driver who keeps
// winning can catch the leaders. Points for a place are CONFIG.placePoints × the tier's points. Once you're number one,
// the champion challenges you instead of the hard race; win that and the season is yours. The next season
// pays more and every rival drives better; you keep your car and your cash.
import { CONFIG } from "../config.js";
import { RIVALS, CHAMPION, PLAYER_ID, rivalById } from "./rivals.js";
import { TRACK_IDS, track } from "../tracks/index.js";
import { specOf } from "../sim/car.js";
import { rng, hash, clamp } from "../rng.js";
import { raceStock } from "./garage.js";

export const TIERS = ["easy", "medium", "hard"];
const S = CONFIG.season;

export function newSeason(n = 1) {
  const points = { [PLAYER_ID]: 0 };
  RIVALS.forEach((r, k) => { points[r.id] = S.startPoints(k + 1); });
  return { n, day: 1, points, grudges: {}, offers: null, won: false };
}

/** A rival as they drive this season: one car class up and a little more skill every season. */
export function rivalNow(id, n) {
  const r = rivalById(id), order = CONFIG.carOrder, up = r.lv;
  const cls = order[Math.min(order.length - 1, order.indexOf(r.cls) + (n - 1))];
  return {
    ...r, cls, skill: Math.min(1.15, r.skill + S.skillUp * (n - 1)),
    up: { engine: up, tyres: up, armour: up, gun: up },
  };
}

/** Everyone in the ranking, best first. On equal points you stand behind the rival. */
export function standings(season) {
  const list = [{ id: PLAYER_ID, points: season.points[PLAYER_ID] || 0, player: true }]
    .concat(RIVALS.map((r) => ({ id: r.id, points: season.points[r.id] || 0, player: false })));
  const base = (id) => (id === PLAYER_ID ? 99 : RIVALS.findIndex((r) => r.id === id));
  return list.sort((a, b) => b.points - a.points || base(a.id) - base(b.id));
}
export const rankOf = (season, id = PLAYER_ID) => standings(season).findIndex((s) => s.id === id) + 1;

/** The rivals in the ranking's order, without you, split in the three bands. */
function bands(season) {
  const rivals = standings(season).filter((s) => !s.player).map((s) => s.id), B = S.band;
  return { hard: rivals.slice(0, B), medium: rivals.slice(B, B * 2), easy: rivals.slice(B * 2) };
}

/** Prize money for this season (later seasons pay more). */
export function prizeOf(tier, n) {
  const T = CONFIG.tiers[tier], k = 1 + S.prizeUp * (n - 1), r = (v) => Math.round(v * k / 10) * 10;
  return { prize: T.prize.map(r), wreck: r(T.wreck), cash: r(T.cash), points: T.points };
}

/** The three races to choose from today. The same every time for the same season and day. */
export function offers(season) {
  if (season.offers) return season.offers;
  const rand = rng(hash(`offers:${season.n}:${season.day}`)), b = bands(season);
  const tracks = rand.shuffle(TRACK_IDS);
  const list = TIERS.map((tier, k) => ({
    tier, track: tracks[k], laps: track(tracks[k]).laps,
    rivals: rand.shuffle(b[tier]).slice(0, 3),
    seed: (rand() * 4294967296) >>> 0,
  }));
  if (rankOf(season) === 1) {
    list[2] = { tier: "champion", track: tracks[3], laps: track(tracks[3]).laps, rivals: [CHAMPION.id, ...b.hard.slice(0, 2)], seed: (rand() * 4294967296) >>> 0 };
  }
  season.offers = list;
  return list;
}

/** Rivals carry more into harder races. */
const RIVAL_STOCK = {
  easy: { ammo: 30, mines: 1, oil: 0, turbo: 1 },
  medium: { ammo: 50, mines: 2, oil: 1, turbo: 1 },
  hard: { ammo: 80, mines: 3, oil: 1, turbo: 2 },
  champion: { ammo: 120, mines: 4, oil: 2, turbo: 3 },
};

/** The four cars for an offer, in grid order: the better ranked start in front. */
export function entrants(save, offer, name) {
  const season = save.season, ranked = standings(season).map((s) => s.id);
  const pos = (id) => (id === CHAMPION.id ? -1 : ranked.indexOf(id));
  const ids = [...offer.rivals, PLAYER_ID].sort((a, b) => pos(a) - pos(b));
  return ids.map((id) => {
    if (id === PLAYER_ID) {
      const c = save.car;
      return { id, name, color: save.color || "#ff7a1a", cls: c.cls, up: c.up, ram: c.ram, hp: c.hp, stock: raceStock(c), player: true };
    }
    const r = rivalNow(id, season.n), cap = CONFIG.cars[r.cls], st = RIVAL_STOCK[offer.tier];
    return {
      id, name: r.name, color: r.color, trim: r.trim, cls: r.cls, up: r.up, ram: !!r.ram, hp: 1,
      stock: { ammo: Math.min(cap.ammo, st.ammo), mines: Math.min(cap.mines, st.mines), oil: Math.min(cap.oil, st.oil), turbo: Math.min(cap.turbo, st.turbo) },
      ai: { skill: r.skill, style: r.style, grudge: season.grudges[id] || null },
    };
  });
}

/** How strong a rival is on paper: skill, and how fast and tough the car is. */
function power(id, n) {
  const r = rivalNow(id, n), s = specOf(r.cls, r.up, r.ram);
  return r.skill * 0.7 + (s.top / 45) * 0.2 + (s.hp / 250) * 0.1;
}

/**
 * A race is over: pay out, give points to everyone (also the rivals in other races), note grudges,
 * move to the next day. results: Race.results() (in finishing order). Returns what the result screen shows.
 */
export function finishDay(save, offer, results) {
  const season = save.season, n = season.n, P = prizeOf(offer.tier, n), rand = rng(hash(`day:${n}:${season.day}`));
  const me = results.find((r) => r.player);
  const rankBefore = rankOf(season);
  const prize = me.wrecked ? 0 : P.prize[me.place - 1] || 0;
  const wreckBonus = me.wrecks.length * P.wreck;
  const cash = me.cash * P.cash;
  const total = prize + wreckBonus + cash;
  save.cash += total;
  // Points for the four in this race (a wreck scores nothing).
  const gained = {};
  for (const r of results) {
    const pts = r.wrecked ? 0 : CONFIG.placePoints[r.place - 1] * P.points;
    gained[r.id] = pts;
    if (r.id !== CHAMPION.id) season.points[r.id] = (season.points[r.id] || 0) + pts;
  }
  // Grudges: a wrecked rival remembers who did it.
  for (const r of results) if (!r.player) for (const victim of r.wrecks) season.grudges[victim] = r.id;
  for (const victim of me.wrecks) season.grudges[victim] = PLAYER_ID;
  // Some of the others raced elsewhere, in their own band.
  const b = bands(season), inRace = new Set(results.map((r) => r.id));
  for (const tier of TIERS) {
    const band = b[tier], avg = band.reduce((a, id) => a + power(id, n), 0) / band.length;
    for (const id of band) {
      if (inRace.has(id) || rand() > S.otherRaces) continue;
      const mine = power(id, n) + rand.gauss() * S.noise;
      let place = 1;
      for (let k = 0; k < 3; k++) if (avg + rand.gauss() * S.noise > mine) place++;
      const pts = CONFIG.placePoints[place - 1] * CONFIG.tiers[tier].points;
      season.points[id] += pts;
      gained[id] = pts;
    }
  }
  // Your car comes back as it finished.
  save.car.hp = clamp(me.hp, 0.05, 1);
  for (const k of Object.keys(save.car.stock)) save.car.stock[k] = clamp(me.stock[k] | 0, 0, CONFIG.cars[save.car.cls][k]);
  const champWon = offer.tier === "champion" && me.place === 1 && !me.wrecked;
  if (champWon) season.won = true;
  season.day++;
  season.offers = null;
  save.stats.races++;
  if (me.place === 1 && !me.wrecked) save.stats.wins++;
  save.stats.wrecks += me.wrecks.length;
  return { place: me.place, wrecked: me.wrecked, retired: !!me.retired, prize, wreckBonus, cash, total, points: gained[PLAYER_ID], gained, rankBefore, rankAfter: rankOf(season), champWon, wrecks: me.wrecks.length, pickups: me.cash };
}

/** The champion is beaten: a new season, with harder rivals. */
export function nextSeason(save) {
  save.season = newSeason(save.season.n + 1);
}
