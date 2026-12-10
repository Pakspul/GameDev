// The cars: a class made in Blender uses its model (models.js), the others are low-poly shapes made in code
// here, one per class, with wheels, lights and a gun on the nose. Either way a car is one mesh in the driver's
// colour with a soft shadow under it; your car has a ring. Damage darkens the paint; smoke, fire, turbo flames,
// skid marks and muzzle flashes come from src/render/fx.js.
import { THREE, part, merge, box, cyl, taper, canvasTexture } from "./geo.js";
import { carModel, modelGeometry, disposeModelGeometry } from "./models.js";
import { CONFIG } from "../config.js";

const DARK = "#1b1c1f", GLASS = "#1d2a33", TYRE = "#151515", LIGHT = "#fff3c4", REAR = "#c3302a", GUN = "#3a3d42";

function shade(hex, k) { const c = new THREE.Color(hex); c.multiplyScalar(k); return "#" + c.getHexString(); }

/** A car's geometry, facing +x, wheels on y = 0. */
export function carGeometry(cls, color, trim) {
  const C = CONFIG.cars[cls] || CONFIG.cars.tincan, L = C.length, W = C.width;
  const body = color, low = shade(color, 0.7), stripe = trim || shade(color, 1.35);
  const parts = [];
  const add = (g, c, t) => parts.push(part(g, c, t));
  // Wheels and the dark underside, the same on every car.
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(cyl(0.38, 0.38, 0.32, 10), TYRE, { x: sx * (L / 2 - 0.72), y: 0.38, z: sz * (W / 2 - 0.08), rx: Math.PI / 2 });
  add(box(L * 0.92, 0.3, W * 0.86), DARK, { y: 0.4 });
  const lights = (x, y, z) => { add(box(0.08, 0.14, 0.3), LIGHT, { x, y, z }); add(box(0.08, 0.14, 0.3), LIGHT, { x, y, z: -z }); };
  const rears = (x, y, z) => { add(box(0.08, 0.12, 0.32), REAR, { x, y, z }); add(box(0.08, 0.12, 0.32), REAR, { x, y, z: -z }); };
  const gun = (x, y) => { add(cyl(0.07, 0.07, 0.9, 6), GUN, { x: x + 0.3, y, rz: Math.PI / 2 }); add(box(0.4, 0.22, 0.3), GUN, { x: x - 0.1, y }); };
  switch (cls) {
    case "mule":
      add(box(L, 0.75, W), body, { y: 0.85 });
      add(box(L * 0.42, 0.72, W * 0.92), body, { x: L * 0.12, y: 1.58 });
      add(box(0.06, 0.5, W * 0.84), GLASS, { x: L * 0.12 + L * 0.21 + 0.01, y: 1.62 });
      add(box(L * 0.42, 0.06, W * 0.94), stripe, { x: L * 0.12, y: 1.95 });
      add(box(L * 0.4, 0.3, 0.08), low, { x: -L * 0.28, y: 1.35, z: W / 2 - 0.05 });
      add(box(L * 0.4, 0.3, 0.08), low, { x: -L * 0.28, y: 1.35, z: -W / 2 + 0.05 });
      lights(L / 2, 0.95, W / 2 - 0.3); rears(-L / 2, 0.95, W / 2 - 0.25); gun(L * 0.25, 2.1);
      break;
    case "hornet":
      add(taper(L, 0.55, W, 0.96, 0.9), body, { y: 0.72 });
      add(taper(L * 0.38, 0.42, W * 0.74, 0.7, 0.8), GLASS, { x: -L * 0.06, y: 1.2 });
      add(box(L * 0.98, 0.04, 0.3), stripe, { y: 1.0, z: 0.25 }); add(box(L * 0.98, 0.04, 0.3), stripe, { y: 1.0, z: -0.25 });
      add(box(0.3, 0.07, W * 1.02), low, { x: -L / 2 + 0.25, y: 1.28 });
      add(box(0.1, 0.3, 0.1), low, { x: -L / 2 + 0.25, y: 1.1, z: W / 2 - 0.25 }); add(box(0.1, 0.3, 0.1), low, { x: -L / 2 + 0.25, y: 1.1, z: -W / 2 + 0.25 });
      lights(L / 2, 0.75, W / 2 - 0.3); rears(-L / 2, 0.8, W / 2 - 0.25); gun(L * 0.35, 1.05);
      break;
    case "brute":
      add(box(L, 0.85, W), body, { y: 0.9 });
      add(box(L * 0.44, 0.58, W * 0.86), body, { x: -L * 0.05, y: 1.62 });
      add(box(0.06, 0.38, W * 0.78), GLASS, { x: -L * 0.05 + L * 0.22 + 0.01, y: 1.66 });
      add(box(0.22, 0.62, W * 1.04), DARK, { x: L / 2 + 0.08, y: 0.75 });
      add(box(L * 0.7, 0.42, 0.08), low, { y: 0.95, z: W / 2 + 0.02 }); add(box(L * 0.7, 0.42, 0.08), low, { y: 0.95, z: -W / 2 - 0.02 });
      add(box(L * 0.3, 0.05, W * 0.9), stripe, { x: L * 0.3, y: 1.33 });
      lights(L / 2, 1.05, W / 2 - 0.3); rears(-L / 2, 1.05, W / 2 - 0.25); gun(L * 0.18, 2.05);
      break;
    case "viper":
      add(taper(L, 0.45, W, 0.92, 0.86), body, { y: 0.62 });
      add(taper(L * 0.3, 0.3, W * 0.8, 0.6, 0.9), body, { x: L * 0.28, y: 0.95 });
      add(taper(L * 0.32, 0.38, W * 0.66, 0.6, 0.8), GLASS, { x: -L * 0.12, y: 1.02 });
      add(box(L * 0.98, 0.03, 0.22), stripe, { y: 0.86 });
      add(box(0.5, 0.42, 0.06), low, { x: -L / 2 + 0.35, y: 1.05, z: W / 2 - 0.2 }); add(box(0.5, 0.42, 0.06), low, { x: -L / 2 + 0.35, y: 1.05, z: -W / 2 + 0.2 });
      lights(L / 2, 0.62, W / 2 - 0.3); rears(-L / 2, 0.68, W / 2 - 0.25); gun(L * 0.38, 1.0);
      break;
    case "juggernaut":
      add(box(L, 1.0, W), body, { y: 0.95 });
      add(taper(L * 0.55, 0.6, W * 0.9, 0.85, 0.85), shade(color, 0.85), { x: -L * 0.08, y: 1.75 });
      add(box(0.05, 0.14, W * 0.6), GLASS, { x: -L * 0.08 + L * 0.24, y: 1.8 });
      for (const k of [-1, 0, 1]) add(box(0.9, 0.7, 0.1), low, { x: k * 1.25, y: 1.0, z: W / 2 + 0.02 });
      for (const k of [-1, 0, 1]) add(box(0.9, 0.7, 0.1), low, { x: k * 1.25, y: 1.0, z: -W / 2 - 0.02 });
      add(taper(0.6, 0.7, W * 1.05, 0.3, 1), DARK, { x: L / 2 + 0.25, y: 0.75, rz: -Math.PI / 2 });
      add(box(L * 0.5, 0.05, W * 0.3), stripe, { x: L * 0.2, y: 1.46 });
      lights(L / 2, 1.15, W / 2 - 0.3); rears(-L / 2, 1.15, W / 2 - 0.25);
      add(cyl(0.35, 0.4, 0.3, 8), GUN, { y: 2.2 }); add(cyl(0.08, 0.08, 1.2, 6), GUN, { x: 0.6, y: 2.25, rz: Math.PI / 2 });
      break;
    default: // tincan: small, round-shouldered
      add(taper(L * 0.96, 0.62, W * 0.96, 0.96, 0.92), body, { y: 0.78 });
      add(taper(L * 0.52, 0.55, W * 0.86, 0.75, 0.82), body, { x: -L * 0.06, y: 1.36 });
      add(taper(L * 0.5, 0.4, W * 0.88, 0.75, 0.82), GLASS, { x: -L * 0.06, y: 1.34, sx: 1.01 });
      add(box(L * 0.2, 0.04, W * 0.6), stripe, { x: L * 0.32, y: 1.1 });
      lights(L / 2 - 0.02, 0.85, W / 2 - 0.28); rears(-L / 2 + 0.02, 0.85, W / 2 - 0.25); gun(L * 0.3, 1.2);
  }
  return merge(parts);
}

let shadowTex = null;
function shadowTexture() {
  if (!shadowTex) shadowTex = canvasTexture(64, 64, (ctx, w, h) => {
    const g = ctx.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, w / 2);
    g.addColorStop(0, "rgba(0,0,0,0.55)"); g.addColorStop(0.6, "rgba(0,0,0,0.35)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  });
  return shadowTex;
}

export class CarViews {
  constructor(scene, fx) {
    this.scene = scene; this.fx = fx;
    this.env = null;             // what the Blender cars' paint and glass reflect (set by the View)
    this.envLevel = 1;           // and how much: less at night
    this.views = [];
    this.group = new THREE.Group();
    scene.add(this.group);
  }

  set(cars, entrants) {
    this.clear();
    const sMat = new THREE.MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false });
    for (const c of cars) {
      const e = entrants.find((x) => x.id === c.id) || {};
      const model = carModel(c.spec.cls);
      let mesh, mat, lit = null;
      if (model) {
        // A Blender car: one mesh, four materials (body, glass, lamps, rear lights) in one geometry's groups.
        const { geometry, scale } = modelGeometry(model, c.color || "#888888", c.spec.length);
        const env = { envMap: this.env, envMapIntensity: this.envLevel };
        mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42, metalness: 0.15, ...env });
        lit = {
          glass: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.08, metalness: 0.2, ...env }),
          lamp: new THREE.MeshBasicMaterial({ vertexColors: true }),
          tail: new THREE.MeshBasicMaterial({ vertexColors: true }),
        };
        mesh = new THREE.Mesh(geometry, [mat, lit.glass, lit.lamp, lit.tail]);
        mesh.scale.setScalar(scale);
      } else {
        mat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
        mesh = new THREE.Mesh(carGeometry(c.spec.cls, c.color || "#888888", e.trim), mat);
      }
      const shadow = new THREE.Mesh(new THREE.PlaneGeometry(c.spec.length * 1.35, c.spec.width * 1.7), sMat);
      shadow.rotation.x = -Math.PI / 2;
      const root = new THREE.Group();
      root.add(mesh);
      this.group.add(shadow, root);
      let ring = null;
      if (c.player) {
        ring = new THREE.Mesh(new THREE.RingGeometry(c.spec.length * 0.62, c.spec.length * 0.7, 32), new THREE.MeshBasicMaterial({ color: 0xffa040, transparent: true, opacity: 0.7, depthWrite: false }));
        ring.rotation.x = -Math.PI / 2;
        this.group.add(ring);
      }
      this.views.push({ car: c, root, mesh, mat, lit, shadow, ring, roll: 0, pitch: 0, skidAt: [0, 0], smokeT: 0, lastHp: c.hp });
    }
  }

  clear() {
    if (this.views.length) this.views[0].shadow.material.dispose();   // one shared by all the shadows
    for (const v of this.views) {
      if (v.mesh.geometry.userData.shared) disposeModelGeometry(v.mesh.geometry); else v.mesh.geometry.dispose();
      v.mat.dispose(); v.shadow.geometry.dispose();
      if (v.lit) for (const m of Object.values(v.lit)) m.dispose();
      if (v.ring) { v.ring.geometry.dispose(); v.ring.material.dispose(); }
    }
    this.group.clear();
    this.views = [];
  }

  update(dt, time) {
    const fx = this.fx, D = CONFIG.damage;
    for (const v of this.views) {
      const c = v.car, ch = Math.cos(c.h), sh = Math.sin(c.h);
      // Lean into bends and dip when braking (looks only).
      const lean = Math.max(-0.13, Math.min(0.13, -c.w * c.speed * 0.0045));
      v.roll += (lean - v.roll) * Math.min(1, dt * 8);
      const dip = c.braking ? 0.045 : c.speed > 2 && c.turboT > 0 ? -0.04 : 0;
      v.pitch += (dip - v.pitch) * Math.min(1, dt * 6);
      v.root.position.set(c.x, c.hop, c.y);
      v.root.rotation.set(0, -c.h, 0);
      v.mesh.rotation.set(v.roll, 0, -v.pitch + (c.wrecked ? 0.06 : 0));
      v.shadow.position.set(c.x, 0.04, c.y);
      v.shadow.rotation.z = -c.h;
      if (v.ring) {
        v.ring.position.set(c.x, 0.05, c.y);
        v.ring.material.opacity = c.wrecked ? 0 : 0.45 + Math.sin(time * 5) * 0.2;
      }
      // Paint darkens with damage; a wreck is burnt black.
      const k = c.wrecked ? 0.22 : 0.55 + 0.45 * Math.min(1, c.health / 0.7);
      v.mat.color.setScalar(k);
      if (v.lit) {
        // Lights go out in a wreck; the rear lights glow brighter while braking.
        v.lit.lamp.color.setScalar(c.wrecked ? 0.25 : 1);
        v.lit.tail.color.setScalar(c.wrecked ? 0.2 : c.braking ? 1.6 : 0.62);
      }
      // Smoke and fire.
      const h = c.health;
      v.smokeT -= dt;
      if (v.smokeT <= 0 && (h < D.smokeAt || c.wrecked)) {
        const heavy = c.wrecked ? 1 : 1 - h / D.smokeAt;
        v.smokeT = c.wrecked ? 0.06 : 0.16 - heavy * 0.1;
        fx.smoke(c.x - ch * c.hl * 0.2, 1.2 + c.hop, c.y - sh * c.hl * 0.2, c.vx, c.vy, 0.4 + heavy * 0.8, c.wrecked ? 0.08 : 0.28 - heavy * 0.18);
        if (h < D.fireAt || (c.wrecked && time - c.wreckT < 6)) fx.fire(c.x, 1.0 + c.hop, c.y, 0.8);
      }
      if (c.turboT > 0) fx.flame(c.x - ch * (c.hl + 0.2), 0.6, c.y - sh * (c.hl + 0.2), -ch, -sh);
      if (c.firing) fx.muzzle(c.x + ch * (c.hl + 0.5), 1.1, c.y + sh * (c.hl + 0.5));
      // Skid marks behind both rear wheels.
      if (c.skid && !c.wrecked && c.hop < 0.05) {
        for (const side of [-1, 1]) {
          const wx = c.x - ch * (c.hl - 0.7) - sh * side * (c.hw - 0.15), wy = c.y - sh * (c.hl - 0.7) + ch * side * (c.hw - 0.15);
          fx.skid(c.id + side, wx, wy, c.h);
        }
        if (Math.random() < dt * 14) fx.dust(c.x - ch * c.hl, c.y - sh * c.hl, c.vx, c.vy);
      }
    }
  }
}
