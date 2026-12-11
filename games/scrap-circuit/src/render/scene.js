// The 3D view (three.js r186): renderer, light and fog per theme, the track, the cars, the effects and the
// camera. game.js calls frame() while racing; behind the menus it draws one still frame and stops.
import { THREE } from "./geo.js";
import { TrackView } from "./track.js";
import { CarViews } from "./cars.js";
import { carEnvironment } from "./models.js";
import { Fx } from "./fx.js";
import { FollowCamera } from "./camera.js";
import { CONFIG } from "../config.js";

export class View {
  constructor(canvas) {
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.scene = new THREE.Scene();
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1.5);
    this.sun = new THREE.DirectionalLight(0xffffff, 2);
    this.sun.position.set(-60, 120, -40);
    this.scene.add(this.hemi, this.sun);
    this.fx = new Fx(this.scene);
    this.cars = new CarViews(this.scene, this.fx);
    this.cars.env = carEnvironment(this.renderer);
    this.camera = new FollowCamera(1);
    this.trackView = null;
    this.dpr = 1.5;
  }

  setTrack(track) {
    if (this.trackView && this.trackView.track === track) return;
    if (this.trackView) this.trackView.dispose();
    this.trackView = new TrackView(this.scene, track);
    const th = this.trackView.theme;
    this.scene.background = new THREE.Color(th.sky);
    this.scene.fog = new THREE.Fog(th.sky, th.fog[0], th.fog[1]);
    this.hemi.color.set(th.hemi[0]); this.hemi.groundColor.set(th.hemi[1]); this.hemi.intensity = th.hemi[2];
    this.sun.color.set(th.sun[0]); this.sun.intensity = th.sun[1];
    this.cars.envLevel = Math.min(1, th.sun[1] / 2.2);     // the cars' reflections are dimmer at night
  }

  setRace(race, entrants) {
    this.setTrack(race.track);
    this.cars.set(race.cars, entrants);
    this.fx.reset(race);
    this.camera.snap(race.player || race.cars[0]);
  }

  /** No race: clear the cars and look at the start line from a little higher up. */
  still(track) {
    this.setTrack(track);
    this.cars.clear();
    this.fx.reset(null);
    const p = track.at(40);
    this.camera.x = p.x; this.camera.y = p.y; this.camera.ax = 0; this.camera.ay = 0; this.camera.lift = 18;
    this.camera.place(0);
    this.render();
  }

  frame(dt, race, events, follow) {
    if (events && events.length) {
      this.fx.events(events, race.cars);
      for (const e of events) {
        if ((e.type === "boom" || e.type === "wreck") && follow && Math.hypot(e.x - follow.x, e.y - follow.y) < 30) this.camera.shake(e.type === "wreck" ? 1.6 : 1);
        else if (e.type === "ram" && follow && (e.a === follow.id || e.b === follow.id) && e.power > 8) this.camera.shake(0.5);
      }
    }
    this.cars.update(dt, race.t);
    this.fx.update(dt, race, race.t);
    this.camera.update(dt, follow);
    this.render();
  }

  render() { this.renderer.render(this.scene, this.camera.cam); }

  resize(w, h, dpr) {
    this.dpr = dpr;
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(w, h, false);
    const cam = this.camera.cam;
    cam.aspect = w / h;
    // In portrait (a phone held upright on the menus) see more from further up.
    cam.fov = CONFIG.camera.fov * (cam.aspect < 1 ? 1.5 : 1);
    cam.updateProjectionMatrix();
    this.fx.setScale(h * dpr / (2 * Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2)));
  }
}
