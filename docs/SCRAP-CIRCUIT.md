# Scrap Circuit

*Working title.* A top-down combat racing game for phones, played in landscape. Four cars race on short tracks, with guns at the front and mines at the back. You win prize money, fix up your car in the garage and buy better ones, and climb a ranking of rivals until you can take on the champion.

**Status: idea, nothing built yet.** This plan stores the idea so we can pick it up later. Its genre is the top-down combat racer with a season and a garage between races, of which Death Rally (1996) is the best-known example. That is a reference for the genre only. The name, cars, drivers, tracks, story, art and music are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

Seen from above, four cars sit on the start line of a short track through a scrapyard. The lights go green. You take the first bend sideways, a rival rams you into the wall, and you answer with a burst from the front gun. A mine behind you takes out the car in your mirror. Cash and repair kits lie on the track. After four laps you finish second, earn a prize and an extra bonus for the car you wrecked. In the garage you weigh the choices: repair the car, buy better tyres, more armour, more ammo, or save up for a faster car? Every race moves you up or down the ranking.

## Pillars

1. **Racing with teeth.** Driving well wins races, but guns, mines and ramming change them. A race is never just about the racing line.
2. **The season is the game.** The garage between races, the prize money and the ranking make you want to play "one more race".
3. **Short races.** One race takes 2–3 minutes. A season can be stopped and picked up between any two races.
4. **Feels good on a touchscreen.** Steering on glass is hard, so the controls and the handling are built for it from day one.
5. **Honest.** No ads, no purchases, nothing that stops you playing (see [MISSION.md](../MISSION.md)).

## The season

1. **Choose a race.** Before every race you pick one of three: an easy one (low prize, weak rivals), a middle one and a hard one (high prize, the strongest rivals). Each shows the track, the rivals and the prize.
2. **Race.** 4 cars, 3–5 laps. Prize money for 1st, 2nd and 3rd place, plus a bonus for every car you wreck and for cash picked up on the track.
3. **Garage.** Repair damage, buy upgrades and weapons, or trade in your car for a better one.
4. **Ranking.** Points for every race, and a ranking of 15–20 named rivals. Each rival has a car, a style and a place in the ranking.
5. **The champion.** Once you are number one, the champion challenges you to one race. Win it to finish the season. After that, a new season with harder rivals and the cars you have.

## Cars, upgrades and weapons

| | What it is |
|---|---|
| **Cars** | 6 classes, from a cheap small car to a fast armoured one. Each has its own top speed, acceleration, grip, weight and armour, and a number of upgrade slots. |
| **Engine** | Top speed and acceleration, 4 levels per car. |
| **Tyres** | Grip and drift, 4 levels. |
| **Armour** | Damage taken, and harder rams, 4 levels. Also makes the car heavier. |
| **Front gun** | Fires straight ahead. Ammo is bought per race. |
| **Rear weapon** | Mines, oil or spikes dropped behind you. Bought per race. |
| **Turbo** | A short burst of speed, a few per race. |
| **Ram plate** | Extra damage when you hit a car at the front. |

All numbers live in `config.js`. Prize money and prices follow [ECONOMY.md](ECONOMY.md) where the shared rules apply.

**Damage:** every car has a damage bar. The more damage, the more smoke, and the lower the top speed. At zero the car is wrecked and out of the race: it stops, smokes and is left at the side of the track. You keep the race's cash pickups but get no prize money. Drivers are never shown and nobody is hurt.

**Pickups on the track** appear in fixed places: cash, a repair kit, a few rounds of ammo, a turbo.

## Rivals and the computer drivers

- **Every rival is data:** name, car, colour, upgrades, skill, and a style:
  - *clean:* drives the racing line, rarely shoots
  - *bully:* rams, shoots at whoever is in front
  - *sneaky:* drops mines in the best line
  - *grudge:* goes after whoever wrecked them last time
- **How they drive:** each track has a racing line (points with a target speed). A computer car looks a few points ahead, steers towards that point and brakes for the target speed, with some noise based on its skill. They overtake by moving to a second line next to it, and avoid wrecks and mines in front of them.
- **No hidden catch-up.** Computer cars don't get faster when you lead or slower when you trail, except on the easiest setting, where it is stated in the settings.

## Tracks

- **A track is data:** a closed centre line (a spline), a width per point, walls on both sides, the racing line, start places, pickup spots and decoration. The road and walls are built as meshes from that data when the track loads.
- **Kinds of place:** scrapyard, docks, desert road, city at night, factory, frozen lake (less grip), and a few with shortcuts or jumps.
- **First tracks:** 6–8 hand-made tracks. A track editor (in the game or as a dev tool) may come later.

## How it would be built

### Technology

- **three.js r186 as ES modules**, from `shared/vendor/three-r186/`, like Emberholm. Landscape, with Emberholm's full-screen, orientation and "turn your phone" handling.
- **Camera from above, tilted a little** (15–25°), following your car and looking a bit ahead in the direction you drive. Real 3D means cars can turn to any angle and get light and shadow for free, with no need for 32 pre-rendered angles per car.
- **Own 2D physics, no Rapier.** The race happens on a flat plane: each car has a position, heading, speed and angular speed. A simple arcade tyre model (grip at the front and rear, a handbrake that lowers rear grip for drifting) is enough and fully under our control. Hills and jumps are only drawn, plus a short "airborne" state for jumps.
- **Hits:** cars as rotated boxes, walls as line pieces; car against car gives a push and damage based on the speed between them. Bullets are rays, mines are circles.
- **Fixed step at 120 Hz** for the physics, rendering at 30 or 60 fps. Nothing runs in menus, while paused or in the background.
- **Rules apart from drawing:** cars, weapons, damage, laps, AI, prizes and the season run without the DOM, so Node tests can drive whole races.
- **Look:** clean, slightly stylised low-poly cars and tracks, baked lighting, a blob or simple shadow under each car, skid marks drawn into a texture, sparks, smoke and explosions as instanced particles.
- **Cars from Blender:** a build script per car in `blender/scrap-circuit/`, exported as `.glb`, the same workflow as Unscrew's realism mode ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)). M0 uses boxes. If [Pileup](PILEUP.md) is built too, the two games can share a style and part of the car pipeline, but each keeps its own cars.

### Performance budget (to check on a real phone in M0)

| | Budget |
|---|---|
| Cars | 4 (later perhaps 6) |
| Bullets, mines and pickups | ≤ 200 |
| Draw calls | ≤ 100 (props instanced) |
| Triangles on screen | ≤ 150,000 |
| Physics + AI per frame | ≤ 3 ms on a mid-range phone |
| Download | the game folder ≤ 5 MB including cars and sounds |

### Folder layout (proposal)

```
games/scrap-circuit/
  index.html, style.css, strings.js, game.js   the shell: loop, screens, saving
  src/config.js        every number: cars, upgrades, weapons, damage, prizes, prices
  src/sim/             car.js (handling), collide.js, weapons.js, race.js (laps, places), ai.js
  src/season/          rivals.js (data), ranking.js, garage.js (buying, repairs), races.js (the three-choice list)
  src/tracks/          one file per track, plus build.js (road and walls from the spline)
  src/render/          scene.js, cars.js (loads the .glb files), track.js, fx.js, camera.js
  src/ui/              controls.js (touch, tilt, keys, gamepad), hud.js, garage.js, results.js
  src/audio.js
  cars/                the .glb files
blender/scrap-circuit/ build scripts and .blend files per car
tests/scrap-circuit/   rules tests in Node, e2e in a phone browser in landscape
```

### Saving

Under `scrap-circuit.v1`: the season (ranking, race number), money, cars owned with their upgrades and damage, settings, best lap per track. Saved after every race and in the garage.

### Tests

- **Node:** every track is a closed loop with enough width and a valid racing line; a computer car finishes every track within a time limit without getting stuck; a race with four computer cars always ends; prizes, prices and repairs keep money right; the car model gives the same result for the same input.
- **Phone browser, landscape:** the game starts, a race runs from the start to the results, the garage works, saving and loading work, no errors. Both languages.

## Controls (landscape)

Steering on a touchscreen is the biggest risk, so M0 tests several schemes and keeps the best as the default:

- **Two zones (default candidate):** hold the left part of the screen to steer left, the right part to steer right. The car accelerates by itself; holding both sides brakes. Fire and mine buttons sit at the bottom right.
- **Stick:** a virtual stick on the left; the car turns towards the direction you point (easier for beginners, as "up" on the stick is always "up" on the screen).
- **Tilt:** tilt the phone to steer, as an option.
- **Keyboard and gamepad:** arrows or WASD, space to fire, shift for mines, a key for turbo.

## Sound

Engines, gunfire, turbo and pickups are made in code (WebAudio), like the other games. Crashes and explosions may use a small set of CC0 sound files, the same way [PILEUP.md](PILEUP.md) plans it. Music: open question, as for the other action games.

## How it fits the mission

| The mission says | Here that means |
|---|---|
| No ads, no pay-to-win | Every car and upgrade is bought with prize money won by playing. Nothing is for sale. |
| No dark patterns | No energy, no timers. A lost race costs nothing but the repairs; you can never get stuck with no money to race (a free basic car and free basic repairs are always there). |
| Works offline | Cars, tracks and sounds ship with the app. |
| Age rating | Cars only, no people shown, nobody hurt. The IARC questionnaire will ask about violence against vehicles; answer it honestly and check the result before a store release. |

## Milestones

| # | Milestone | What gets built | Done when |
|---|---|---|---|
| **M0** | **Grey box** | one track from a spline, box cars, the handling model, three computer cars on the racing line, laps and places, the three control schemes to compare, the debug overlay | **driving feels good with a thumb on your phone**, and computer cars race cleanly at 30 fps |
| **M1** | **Combat** | front gun, mines, turbo, ramming, damage and smoke, wrecks, pickups, the result screen with prize money | **a race is exciting even when you are not in first place** |
| **M2** | **The season** | the garage, upgrades, three cars from Blender, 15 rivals with styles, the ranking, the three-choice race list, 6 tracks, saving | a full season you want to finish |
| **M3** | **Polish** | six car classes, 8+ tracks, the champion race, a second season, sounds and music, menus in the game's own style, balance from playtests; on the hub as **Prototype** | testers finish a season and start the next one |

## Risks

| Risk | What we do about it |
|---|---|
| **Steering on glass feels bad** | three schemes compared in M0 on a real phone, before anything else is built; every handling number in `config.js` with a debug panel |
| **Computer cars are dumb or unfair** | racing line with target speeds per track, styles as data, a Node test that drives every track; no hidden catch-up |
| **The economy drifts** (too rich or stuck poor) | prices and prizes in `config.js`, a test that simulates a season of average results |
| **Scope**: a season, a garage, rivals and tracks is a lot | M0 and M1 are only about one race; the season comes after the racing is fun |
| **Car models take time** | boxes until M2; build scripts so new cars are quick; perhaps a shared pipeline with Pileup |
| **Looks like a copy** of the game it's inspired by | our own name, cars, drivers, tracks, story and look; no names, characters or terms from that game |

## Open questions

- **The name.** "Scrap Circuit" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Which control scheme is the default?** Decided after M0.
- **Four or six cars** per race?
- **A story** around the season (a few lines from rivals before and after races), or only the ranking?
- **Landscape only**, or portrait with the camera looking far ahead?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-27 | Idea stored: a top-down combat racer in landscape on three.js r186 with its own 2D car physics (no Rapier), a season with a garage, rivals and a ranking. Cars from Blender later; boxes first. Nothing built; M0 (grey box with three control schemes) is the first step when work starts. |
