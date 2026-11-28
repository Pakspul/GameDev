// The computer drivers. Each looks a little way ahead on the track's racing line (further the faster it
// goes), steers for that point and brakes for the line's target speed ahead. To overtake, or to miss a
// wreck or a mine, it moves to a lane beside the line. Its style says how often it shoots, rams and drops
// mines; its skill how close to the limit it drives and how steady its hands are.
// There is no catch-up: a driver's pace never depends on where you are in the race.
import { CONFIG } from "../config.js";
import { clamp, wrapAngle } from "../rng.js";

/** A driver's own state, kept on car.ai. skill 0..1, style one of CONFIG.ai.styles. */
export function driver(skill, style = "clean", extra = {}) {
  return {
    skill, style, pace: 0.82 + 0.17 * skill, lane: 0, laneTarget: 0, laneHold: 0,
    stuckT: 0, backT: 0, think: 0, fireT: 0, wobble: 0, grudge: null, target: null, ...extra,
  };
}

const IDLE = { steer: 0, throttle: 0, brake: 0, handbrake: false, fire: false, mine: false, oil: false, turbo: false };

export function aiInput(race, car, dt) {
  const d = car.ai, tr = race.track, A = CONFIG.ai, rand = race.rand;
  if (race.state === "countdown" || car.wrecked) return IDLE;
  const out = { steer: 0, throttle: 1, brake: 0, handbrake: false, fire: false, mine: false, oil: false, turbo: false };
  const speed = Math.hypot(car.vx, car.vy), i = Math.max(0, car.seg);
  const style = A.styles[d.style] || A.styles.clean;

  // Where to aim: a point ahead on the racing line, moved sideways by the lane.
  d.lane += (d.laneTarget - d.lane) * Math.min(1, 2.2 * dt);
  const look = A.lookBase + speed * A.lookTime;
  const j = tr.idx(i + Math.round(look / tr.step));
  const lim = tr.W[j] - 1.8;
  const off = clamp(tr.O[j] + d.lane, -lim, lim);
  const tx = tr.X[j] + tr.NX[j] * off, ty = tr.Y[j] + tr.NY[j] * off;
  const diff = wrapAngle(Math.atan2(ty - car.y, tx - car.x) - car.h);
  d.wobble += (rand() - 0.5) * dt * 6 - d.wobble * dt * 2;
  out.steer = clamp(diff * A.steerGain + d.wobble * (1 - d.skill) * 0.5, -1, 1);

  // How fast: the slowest point of the line in the next stretch, scaled to this car's grip and the driver's pace.
  const ahead = Math.round((speed * A.speedLook + 5) / tr.step);
  let vT = Infinity;
  for (let k = 0; k <= ahead; k += 2) vT = Math.min(vT, tr.V[tr.idx(i + k)]);
  vT *= Math.sqrt(car.spec.grip / A.refGrip) * d.pace * (race.gentle && !car.player ? A.gentle : 1) * (car.finished ? 0.7 : 1);
  if (speed > vT + 0.8) { out.throttle = 0; out.brake = clamp((speed - vT) / 5, 0.25, 1); }
  else if (Math.abs(diff) > 0.8 && speed > 12) out.throttle = 0.4;

  // Stuck against something, or facing the wrong way: back up with the wheels the other way.
  if (d.backT > 0) {
    d.backT -= dt;
    out.throttle = 0; out.brake = 1; out.steer = -Math.sign(diff) || 1;
    return out;
  }
  if (speed < 1.5 && race.t > 1.5) d.stuckT += dt; else d.stuckT = Math.max(0, d.stuckT - dt * 2);
  if (d.stuckT > A.stuckTime || (Math.abs(diff) > 2.1 && speed < 5 && race.t > 1.5)) { d.stuckT = 0; d.backT = A.backTime; }

  // A few times a second: look around (lanes, targets, weapons).
  d.think -= dt;
  if (d.fireT > 0) { d.fireT -= dt; out.fire = true; }
  if (d.think > 0) return out;
  d.think = 0.2 + rand() * 0.1;
  const myLat = car.lat, L = tr.length;
  let block = null, behind = null, front = null;
  for (const o of race.cars) {
    if (o === car) continue;
    let ds = o.s - car.s;
    if (ds > L / 2) ds -= L; else if (ds < -L / 2) ds += L;
    const dl = o.lat - myLat;
    if (ds > 0 && ds < 18 + speed * 0.3 && Math.abs(dl) < 3 && (o.wrecked || Math.hypot(o.vx, o.vy) < speed + 1)) {
      if (!block || ds < block.ds) block = { o, ds, dl };
    }
    if (ds < -3 && ds > -24 && Math.abs(dl) < 3 && !o.wrecked) behind = o;
    if (!o.wrecked) {
      const a = Math.abs(wrapAngle(Math.atan2(o.y - car.y, o.x - car.x) - car.h)), dist = Math.hypot(o.x - car.x, o.y - car.y);
      if (a < A.fireCone + 1.2 / Math.max(6, dist) && dist < A.fireRange && (!front || dist < front.dist)) front = { o, dist };
    }
  }
  // Mines ahead are obstacles too.
  for (const m of race.arms.mines) {
    if (m.owner === car.id && m.t < CONFIG.mine.arm * 4) continue;
    const p = tr.locate(m.x, m.y, car.seg, {});
    let ds = p.s - car.s; if (ds < -L / 2) ds += L;
    if (ds > 0 && ds < 22 && Math.abs(p.lat - myLat) < 2.6 && (!block || ds < block.ds)) block = { ds, dl: p.lat - myLat, mine: true };
  }
  const lineHere = tr.O[i];
  if (block) {
    const room = tr.W[i] - 2;
    const left = myLat + block.dl - 3.6, right = myLat + block.dl + 3.6;
    const pick = Math.abs(left) > room ? right : Math.abs(right) > room ? left : (Math.abs(left - myLat) < Math.abs(right - myLat) ? left : right);
    d.laneTarget = clamp(pick, -room, room) - lineHere;
    d.laneHold = 1.2;
  } else if (d.laneHold > 0) d.laneHold -= 0.25;
  else d.laneTarget *= 0.5;

  // A target: the car this driver has a grudge against, or for a bully whoever is just ahead.
  const grudge = d.grudge && race.cars.find((o) => o.id === d.grudge && !o.wrecked);
  if (style.ram > 0 && !block) {
    const t = grudge || (front && front.o);
    if (t) {
      let ds = t.s - car.s; if (ds > L / 2) ds -= L; else if (ds < -L / 2) ds += L;
      if (ds > 0 && ds < 25) d.laneTarget = (t.lat - lineHere) * style.ram;
    }
  }
  // Shooting: a car in the sights, and the style's willingness (always at a grudge).
  if (front && car.stock.ammo > 0) {
    const want = front.o.id === d.grudge ? 1 : style.aim;
    if (rand() < want * (0.15 + 0.15 * d.skill)) d.fireT = 0.25 + rand() * 0.3;
  }
  // Mines and oil for whoever is right behind; a sneaky driver also leaves them on the line in bends.
  if (behind && rand() < style.mine * 0.08) { if (car.stock.mines > 0) out.mine = true; else if (car.stock.oil > 0) out.oil = true; }
  else if (style.line && rand() < 0.08 && Math.abs(tr.K[tr.idx(i + 10)]) > 0.015 && race.cars.some((o) => o !== car && !o.wrecked && o.dist < car.dist && car.dist - o.dist < 45)) {
    if (car.stock.mines > 0) out.mine = true; else if (car.stock.oil > 0) out.oil = true;
  }
  // Turbo on a straight that stays fast for a while.
  if (car.stock.turbo > 0 && car.turboT <= 0 && speed > 14 && speed < car.spec.top * 0.85 && rand() < 0.25) {
    let fast = true;
    for (let k = 0; k < 60 / tr.step; k += 3) if (tr.V[tr.idx(i + k)] < car.spec.top) { fast = false; break; }
    if (fast) out.turbo = true;
  }
  return out;
}
