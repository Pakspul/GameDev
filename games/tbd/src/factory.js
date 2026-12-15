// TBD's factory: machines that turn one item into another, research, and drone hubs that move items between
// buildings. Pure logic, no browser, so Node tests can run it (tests/tbd/factory.test.mjs).
//
// Machines (smelter, press, assembler) run a recipe (RECIPES in config.js): they take its inputs from their input
// buffer (inv), work for recipe.time seconds at full power (slower when their grid is short of power), and put the
// product in their output buffer (out). Miners fill their hopper. Research centers work on the current research
// (RESEARCH), one unit at a time, using the unit's items.
//
// Logistics, after LOGISTICS.md: a drone hub reaches HUB.reach squares around it; hubs whose reach overlaps form one
// network, and every building inside a hub's reach belongs to that network (to its nearest hub). Each hub has its own
// drones. A drone flies hub → source → destination → hub. The hub of the source does the delivery. What is asked:
//   1. machines and research centers ask for their inputs (BUFFER runs' worth), the emptiest first;
//      they get it from producers (miners, machines' output) first, then from storage, nearest first;
//   2. what producers make and nobody asks for goes to the nearest storage with room, once their buffer is half full.
// A storage never supplies another storage. Items are taken from the source when a drone sets off (a reservation),
// and counted as incoming at the destination, so nothing is asked for twice. Drones are simulated one by one: there
// are few of them, and they are what you see. The simulation has no other items in flight.
import { BUILD, RECIPES, RESEARCH, BUFFER, OUT_CAP, HUB, DRONE, SQ } from "./config.js";
import { centreOf } from "./base.js";

const MACHINES = new Set(["smelter", "press", "assembler"]);
export const isMachine = (b) => MACHINES.has(b.type);

// ---- Research -------------------------------------------------------------------------------------------------------

/** How many units the next level of a tech takes. */
export function techUnits(id, level = 0) {
  const r = RESEARCH[id];
  return r.endless ? Math.round(r.units * Math.pow(r.grow, level)) : r.units;
}
/** Can this tech be researched now (its earlier tech done, and not done yet unless endless)? */
export function techOpen(id, levels) {
  const r = RESEARCH[id];
  if (!r.endless && (levels[id] || 0) > 0) return false;
  return !r.after || (levels[r.after] || 0) > 0;
}
/** The multiplier an endless tech gives at its level: (1 + per)^level. */
export const bonus = (levels, id) => Math.pow(1 + RESEARCH[id].per, (levels && levels[id]) || 0);

// ---- Buffers --------------------------------------------------------------------------------------------------------

const add = (o, k, n) => { o[k] = (o[k] || 0) + n; if (o[k] <= 1e-9) delete o[k]; };
const hasAll = (inv, cost) => Object.entries(cost).every(([k, n]) => (inv[k] || 0) >= n);
const take = (inv, cost) => { for (const [k, n] of Object.entries(cost)) add(inv, k, -n); };

/** The product of a machine, and how much of it waits. */
export const productOf = (b) => (b.type === "miner" ? b.ore : b.recipe && RECIPES[b.recipe] ? b.recipe : null);

/** What a building could give a drone of an item right now. */
export function avail(b, item) {
  if (b.type === "miner") return item === b.ore ? Math.floor(b.hopper || 0) : 0;
  if (b.type === "storage") return Math.floor((b.inv && b.inv[item]) || 0);
  if (isMachine(b)) return Math.floor((b.out && b.out[item]) || 0);
  return 0;
}
function remove(b, item, n) {
  if (b.type === "miner") b.hopper -= n;
  else if (b.type === "storage") add(b.inv, item, -n);
  else add(b.out, item, -n);
}
/** What a building asks for: { item: n wanted }, counting what is in its buffer and on its way. */
export function wants(b, research) {
  let unit = null;
  if (isMachine(b) && b.recipe) unit = RECIPES[b.recipe].in;
  else if (b.type === "lab" && research.cur) unit = RESEARCH[research.cur].unit;
  if (!unit) return {};
  const out = {};
  for (const [k, n] of Object.entries(unit)) {
    const target = n * BUFFER, have = ((b.inv && b.inv[k]) || 0) + ((b.incoming && b.incoming[k]) || 0);
    if (have < target) out[k] = { n: target - have, fill: have / target };
  }
  return out;
}
/** Room in a storage, counting what is on its way. */
export const storageRoom = (b) => BUILD.storage.cap - Object.values(b.inv || {}).reduce((a, n) => a + n, 0) - Object.values(b.incoming || {}).reduce((a, n) => a + n, 0);

// ---- The factory ----------------------------------------------------------------------------------------------------

export class Factory {
  /** state: the saved part: { research: { cur, prog: { id: units }, lvl: { id: level } }, made: { item: n }, delivered } */
  constructor(state = {}) {
    const r = state.research || {};
    this.research = { cur: r.cur || null, prog: { ...(r.prog || {}) }, lvl: { ...(r.lvl || {}) } };
    this.made = { ...(state.made || {}) };
    this.delivered = state.delivered || 0;
    this.drones = [];
    this.nets = [];
    this.hubOf = new Map();
    this.buildings = [];
    this.tick = 0;
  }
  toSave() { return { research: this.research, made: this.made, delivered: this.delivered }; }

  /** Get every building ready (buffers) and work out the networks again. Call after building or removing anything. */
  setup(buildings) {
    this.buildings = buildings;
    for (const b of buildings) {
      if (isMachine(b) || b.type === "lab" || b.type === "storage") { b.inv = b.inv || {}; b.out = b.out || {}; b.incoming = b.incoming || {}; }
      if (isMachine(b) && !b.recipe) b.recipe = BUILD[b.type].recipes[0];
      if (b.type === "hub" && b.drones == null) b.drones = HUB.drones;
    }
    const hubs = buildings.filter((b) => b.type === "hub"), r = this.reach() * SQ;
    // Hubs whose reach overlaps are one network.
    const root = new Map(hubs.map((h) => [h, h]));
    const find = (h) => { while (root.get(h) !== h) h = root.get(h); return h; };
    for (let a = 0; a < hubs.length; a++) for (let b = a + 1; b < hubs.length; b++) {
      const A = centreOf(hubs[a]), B = centreOf(hubs[b]);
      if (Math.hypot(A.x - B.x, A.y - B.y) <= 2 * r) root.set(find(hubs[a]), find(hubs[b]));
    }
    const nets = new Map();
    for (const h of hubs) { const k = find(h); if (!nets.has(k)) nets.set(k, { hubs: [], members: [] }); nets.get(k).hubs.push(h); }
    this.hubOf = new Map();
    for (const b of buildings) {
      if (b.type === "hub") continue;
      const c = centreOf(b);
      let best = null, bd = r;
      for (const h of hubs) { const hc = centreOf(h), d = Math.hypot(hc.x - c.x, hc.y - c.y); if (d <= bd) { bd = d; best = h; } }
      if (best) { this.hubOf.set(b, best); nets.get(find(best)).members.push(b); }
    }
    this.nets = [...nets.values()];
    this.netOf = new Map();
    for (const n of this.nets) { for (const h of n.hubs) this.netOf.set(h, n); for (const m of n.members) this.netOf.set(m, n); }
    // Drones: as many as each hub has, kept where they are; the drones of a removed hub are gone.
    const alive = new Set(buildings);
    this.drones = this.drones.filter((d) => alive.has(d.hub));
    for (const h of hubs) {
      const mine = this.drones.filter((d) => d.hub === h);
      const c = centreOf(h);
      for (let k = mine.length; k < h.drones; k++) this.drones.push({ hub: h, x: c.x, y: c.y, job: null, wait: 0, k, face: 0 });
    }
  }
  /** A hub's reach in squares, and the most drones it holds (more after the Logistics research). */
  reach() { return (this.research.lvl.logistics || 0) > 0 ? HUB.reachMore : HUB.reach; }
  maxDrones() { return (this.research.lvl.logistics || 0) > 0 ? HUB.maxMore : HUB.max; }

  /**
   * One step. power: powerNet()'s result (sat: how much power each building has). Returns events:
   * { type: "research", id, level }.
   */
  step(dt, power) {
    const events = [];
    const R = this.research;
    for (const b of this.buildings) {
      const s = power.sat.get(b) || 0;
      if (b.type === "miner") { if (s > 0) b.hopper = Math.min(BUILD.miner.hopper, (b.hopper || 0) + (BUILD.miner.rate / 60) * dt * s); continue; }
      if (isMachine(b) && b.recipe) {
        const r = RECIPES[b.recipe];
        if (!b.busy && hasAll(b.inv, r.in) && (b.out[b.recipe] || 0) + r.out <= OUT_CAP) { take(b.inv, r.in); b.busy = b.recipe; b.prog = 0; }
        if (b.busy && s > 0) {
          b.prog += (dt * s) / RECIPES[b.busy].time;
          if (b.prog >= 1) { add(b.out, b.busy, RECIPES[b.busy].out); add(this.made, b.busy, RECIPES[b.busy].out); b.busy = null; b.prog = 0; }
        }
      } else if (b.type === "lab") {
        if (!b.busy && R.cur && techOpen(R.cur, R.lvl) && hasAll(b.inv, RESEARCH[R.cur].unit)) { take(b.inv, RESEARCH[R.cur].unit); b.busy = R.cur; b.prog = 0; }
        if (b.busy && s > 0) {
          b.prog += (dt * s) / RESEARCH[b.busy].time;
          if (b.prog >= 1) {
            const id = b.busy;
            b.busy = null; b.prog = 0;
            if (techOpen(id, R.lvl)) {
              R.prog[id] = (R.prog[id] || 0) + 1;
              if (R.prog[id] >= techUnits(id, R.lvl[id] || 0)) {
                R.lvl[id] = (R.lvl[id] || 0) + 1; R.prog[id] = 0;
                events.push({ type: "research", id, level: R.lvl[id] });
                if (!RESEARCH[id].endless && R.cur === id) R.cur = null;
                if (id === "logistics") this.setup(this.buildings);
              }
            }
          }
        }
      }
    }
    this.tick -= dt;
    if (this.tick <= 0) { this.tick = 0.3; this.dispatch(); }
    this.fly(dt);
    return events;
  }

  /** Give idle drones work: inputs for machines and research first, then surplus to storage. */
  dispatch() {
    const R = this.research;
    for (const net of this.nets) {
      const idle = new Map();
      for (const d of this.drones) if (!d.job && this.netOf.get(d.hub) === net) { if (!idle.has(d.hub)) idle.set(d.hub, []); idle.get(d.hub).push(d); }
      if (!idle.size) continue;
      const free = (src) => { const l = idle.get(this.hubOf.get(src)); return l && l.length ? l : null; };
      // 1. What machines and research centers ask for, the emptiest first.
      const asks = [];
      for (const m of net.members) for (const [item, w] of Object.entries(wants(m, R))) asks.push({ dst: m, item, n: w.n, fill: w.fill });
      asks.sort((a, b) => a.fill - b.fill);
      for (const a of asks) {
        const dc = centreOf(a.dst);
        const srcs = net.members.filter((s) => s !== a.dst && avail(s, a.item) >= 1)
          .map((s) => { const c = centreOf(s); return { s, k: (s.type === "storage" ? 1e6 : 0) + Math.hypot(c.x - dc.x, c.y - dc.y) }; })
          .sort((p, q) => p.k - q.k);
        for (const { s } of srcs) {
          const l = free(s);
          if (!l) continue;
          const n = Math.min(Math.floor(a.n), avail(s, a.item), this.cargo());
          if (n < 1) break;
          this.send(l.pop(), s, a.dst, a.item, n);
          break;
        }
      }
      // 2. Surplus: producers with their buffer half full send to the nearest storage with room.
      const stores = net.members.filter((s) => s.type === "storage");
      if (!stores.length) continue;
      for (const p of net.members) {
        const item = productOf(p);
        if (!item || p.type === "storage") continue;
        const have = avail(p, item), cap = p.type === "miner" ? BUILD.miner.hopper : OUT_CAP;
        if (have < Math.max(1, cap / 2)) continue;
        const l = free(p);
        if (!l) continue;
        const pc = centreOf(p);
        const st = stores.filter((s) => storageRoom(s) >= 1).sort((a, b) => { const A = centreOf(a), B = centreOf(b); return Math.hypot(A.x - pc.x, A.y - pc.y) - Math.hypot(B.x - pc.x, B.y - pc.y); })[0];
        if (!st) continue;
        this.send(l.pop(), p, st, item, Math.min(have, this.cargo(), Math.floor(storageRoom(st))));
      }
    }
  }
  cargo() { return DRONE.cargo; }
  speed() { return DRONE.speed * bonus(this.research.lvl, "drones"); }

  send(d, src, dst, item, n) {
    remove(src, item, n);
    dst.incoming = dst.incoming || {};
    add(dst.incoming, item, n);
    d.job = { src, dst, item, n, leg: 0 };
    d.wait = 0;
  }

  /** Move the drones along their legs: to the source, to the destination, home. Idle drones circle their hub. */
  fly(dt) {
    const alive = new Set(this.buildings), sp = this.speed();
    for (const d of this.drones) {
      const hc = centreOf(d.hub);
      if (!d.job) {
        // Circle the hub slowly, each at its own place.
        const a = d.k * 2.1 + (d.t = (d.t || 0) + dt) * 0.6, tx = hc.x + Math.cos(a) * 26, ty = hc.y + Math.sin(a) * 20 - 6;
        d.x += (tx - d.x) * Math.min(1, dt * 3); d.y += (ty - d.y) * Math.min(1, dt * 3);
        continue;
      }
      const j = d.job;
      if (j.leg === 0 && !alive.has(j.src)) { if (alive.has(j.dst)) add(j.dst.incoming, j.item, -j.n); j.leg = 2; j.n = 0; }
      if (j.leg === 1 && !alive.has(j.dst)) {
        // The destination is gone: take it to a storage of the network with room, or it is lost.
        const net = this.netOf.get(d.hub), st = net && net.members.find((s) => s.type === "storage" && alive.has(s) && storageRoom(s) >= j.n);
        if (st) { j.dst = st; add(st.incoming, j.item, j.n); } else { j.leg = 2; j.n = 0; }
      }
      if (d.wait > 0) { d.wait -= dt; continue; }
      const t = j.leg === 0 ? centreOf(j.src) : j.leg === 1 ? centreOf(j.dst) : hc;
      const dx = t.x - d.x, dy = t.y - d.y, dist = Math.hypot(dx, dy), step = sp * dt;
      if (dist > step) { d.x += (dx / dist) * step; d.y += (dy / dist) * step; d.face = Math.atan2(dy, dx); continue; }
      d.x = t.x; d.y = t.y;
      if (j.leg === 0) { j.leg = 1; d.wait = DRONE.handle; }
      else if (j.leg === 1) {
        add(j.dst.incoming, j.item, -j.n);
        add(j.dst.inv, j.item, j.n);
        this.delivered += j.n;
        j.leg = 2; j.n = 0; d.wait = DRONE.handle;
      } else d.job = null;
    }
  }

  /** What drones carry to each building right now (for saving: it is counted as delivered). Map building → { item: n }. */
  inFlight() {
    const out = new Map();
    for (const d of this.drones) if (d.job && d.job.n > 0 && d.job.leg < 2) {
      if (!out.has(d.job.dst)) out.set(d.job.dst, {});
      add(out.get(d.job.dst), d.job.item, d.job.n);
    }
    return out;
  }
  /** Drones with cargo, for drawing: { x, y, face, item } (item null when flying empty). */
  get flying() { return this.drones; }
}
