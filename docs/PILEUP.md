# Pileup

*Working title.* A crash-junction game for phones, played in landscape. Each level is a busy junction. You get a short run-up, hit the boost and slam into the traffic at full speed. Then you steer the wreck in slow motion into as many cars as you can, set off one last blast, and watch the score add up.

**Status: idea, nothing built yet.** This plan stores the idea so we can pick it up later. Its genre is the crash junction mode of the Burnout series (Burnout 3: Takedown, Burnout Revenge). That is a reference for the genre only. The name, cars, junctions, scoring and look are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

A small car, a long straight road, and a junction full of trucks, buses and tankers ahead. You set off slowly, wait for the right moment, then hit the boost. The impact is the reward: metal crumples, doors and bumpers fly off, glass scatters, and time slows down. While the wreck is still tumbling you nudge it towards the bus in the next lane, and the tanker behind it. When it stops, you set off the blast to push it one more time. Every junction is a small physics puzzle: when do you go, which lane, what do you hit first?

## Pillars

1. **The crash is the reward.** Every impact must look and feel spectacular on a phone: slow motion, camera cuts, parts flying, sparks and glass, a deep crunch, haptics.
2. **A puzzle, not luck.** Traffic comes from a seed, the same on every try. The best score comes from reading the junction and trying again, not from random chance.
3. **Short and instant.** One try is 20–40 seconds. Try again with one tap, no loading.
4. **Simple controls.** Steer, boost and blast, nothing more.
5. **Honest.** No ads, no purchases, nothing that stops you playing (see [MISSION.md](../MISSION.md)).

## How a try plays

| Phase | Time | What happens | Controls |
|---|---|---|---|
| **1. Run-up** | 5–10 s | The car drives towards the junction at a normal speed. You can pick a lane and steer a little. The boost meter is full. | steer |
| **2. Boost** | 1–3 s | You hit the boost: a sudden burst of speed, the camera pulls back, the sound and the field of view change. Boost too early and you arrive before the traffic. Boost too late and you hit at a lower speed. | steer, boost |
| **3. Impact** | – | The first hit triggers slow motion (about 0.25× speed for about a second), a camera cut and damage. From here the score counts. | – |
| **4. Steering the wreck** | 3–6 s | The wreck tumbles in slow motion. Steering pushes it sideways a little (a small force, not real driving) so you can aim it at more cars. Hit cars can hit others: chain reactions. | steer |
| **5. Blast** | – | Once the wreck has slowed down (or after enough damage to charge it), you can set it off once. It sends the wreck and the cars around it flying for a last chance at more hits. | blast |
| **6. Tally** | 3–5 s | The camera circles the junction. Every wrecked car shows its value, then the multipliers, then the total and the stars. | Retry / Next |

## Scoring

- **Every car has a value** by type: hatchback < van < bus < truck < tanker. A wreck counts its value once, even if it is hit many times.
- **Damage percentage** on top: a car hit lightly is worth less than a crushed one.
- **Multipliers:** chain reactions (cars wrecked by other cars, not by you), hitting while still boosting, a total wreck of a heavy vehicle.
- **Level goals** for the stars, for example "wreck 15 cars", "reach 500,000", "wreck both tankers".
- **Bonus pickups** on some junctions, placed in the scene: an extra multiplier, a bigger blast, extra boost.

Exact numbers go in `config.js`. Coins, if the game has any, follow [ECONOMY.md](ECONOMY.md).

## Junctions and traffic

- **A junction is data:** road layout, lanes, run-up length, traffic timetable, pickups and goals. A few hand-tuned junctions first. A generator from a seed may come later.
- **Traffic is a timetable:** each car has a type, a lane, a start time and a speed. The same junction always plays the same way.
- **Traffic drives on rails until something hits it.** Before contact each car is a kinematic body moving along its lane. That is cheap and fully predictable. On the first contact it becomes a full dynamic body. This keeps the number of active physics bodies low until the crash starts.
- **Kinds of junction:** a crossroads, a roundabout, a motorway exit, a bridge, a level crossing, a narrow street with parked cars, a petrol station (more things to blow up).

## The crash, technically

Real metal deformation is too heavy for a phone. Three cheaper tricks together get close:

1. **Damage shapes made in Blender.** Each car has 2–3 crushed versions as shape keys (morph targets in glTF): front, left/right side, rear, perhaps the roof. On impact the game blends towards the shape for that side, by how hard the hit was. This costs almost nothing per frame.
2. **Parts that come off.** Bumpers, hood, boot lid, doors and wheels are separate meshes in the `.glb`. In the game each part is its own Rapier body, held on by a joint. When the impact force on a part (from `ContactForceEvents`) is high enough, the joint is removed and the part flies off on its own.
3. **Effects:** slow motion, camera cuts and shake, sparks (instanced particles), glass shards, smoke and fire on heavy wrecks, skid marks, haptics.

**Driving:** Rapier's `DynamicRayCastVehicleController` (in the vendored 0.19.3) for the player's car. The run-up is short and mostly straight, so the handling only has to be good, not a full driving model. After the impact the car is a plain rigid body with steering as a small sideways force.

## Cars from Blender

The same workflow as Unscrew's realism mode ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)): a Python build script per car in `blender/pileup/`, a `.blend` and an exported `.glb`, with checks before export.

- **Look:** clean and slightly stylised low-poly, flat colours and a few textures (lights, number plates, windows). It runs better on a phone, keeps all cars consistent, and crashes read better than with photo-realism.
- **No people.** Cars have tinted windows and no visible drivers, nobody is ever hurt, and wrecks never show people. This keeps the game a toy-like physics game.
- **Rules per car** (checked by the export script and a test):
  - part names: `body`, `bumper_front`, `bumper_rear`, `hood`, `boot`, `door_fl/fr/rl/rr`, `wheel_fl/fr/rl/rr` (a bus or truck has more wheels, or a trailer)
  - shape keys on `body`: `crush_front`, `crush_rear`, `crush_left`, `crush_right`
  - a simple collision shape per part (a box or a convex hull with few points), not the visible mesh
  - triangle budget: player car ≤ 8,000, traffic ≤ 4,000 per car, a second, simpler version for far away
  - real-world size in metres, origin on the ground in the middle
- **First cars:** the player's hatchback, then traffic: city car, estate, van, bus, box truck, articulated truck with trailer, tanker. Later: a player car garage (looks only, or slightly different weight and boost).
- **Mesh compression** (meshopt or Draco) from the start, as Unscrew's `.glb` files turned out large.

## Sound

The other games make every sound in code (WebAudio). Engines, wind and the boost can be made that way too. **Crunching metal, breaking glass and explosions are hard to synthesise.** So this would be the first game to ship a small set of sound files: CC0 recordings (for example from freesound.org, CC0 only), short, compressed, a few hundred KB in total. Layered and pitched at random for variety.

## How it would be built

### Technology

- **three.js r186 as ES modules**, from `shared/vendor/three-r186/`, like Emberholm. Landscape, with Emberholm's full-screen, orientation and "turn your phone" handling.
- **Rapier 0.19.3** from `shared/vendor/rapier/`, like Coin Dozer. It has the vehicle controller, joints and contact force events this game needs.
- **Fixed-step physics at 60 Hz**, rendering at 30 or 60 fps. Slow motion means smaller steps, not fewer frames. Nothing runs in menus, while paused or in the background.
- **Rules apart from drawing:** scoring, multipliers, goals and the junction timetable run without the DOM, so Node tests can check them.
- **Replays later:** with a fixed seed and fixed steps a try can be stored as the steering input only. Check how far Rapier is deterministic across devices first.

### Performance budget (to check on a real phone in M0)

| | Budget |
|---|---|
| Cars in a junction | 30–60 |
| Dynamic physics bodies at the peak of a crash | ≤ 300 (cars plus loose parts) |
| Draw calls | ≤ 150 (traffic instanced per type before contact) |
| Triangles on screen | ≤ 250,000 |
| Physics + logic per frame | ≤ 8 ms on a mid-range phone |
| Download | the game folder ≤ 5 MB including cars and sounds |

### Folder layout (proposal)

```
games/pileup/
  index.html, style.css, strings.js, game.js   the shell: loop, screens, saving
  src/config.js        every number: speeds, boost, slow motion, values, multipliers
  src/junctions/       one file per junction (layout, timetable, goals), plus index.js for the order
  src/sim/             car.js (the vehicle), traffic.js (rails, then dynamic), damage.js (joints, shape keys), score.js
  src/render/          scene.js, cars.js (loads the .glb files), fx.js (sparks, glass, smoke), camera.js (cuts, slow motion)
  src/ui/              controls.js (touch, keys, gamepad), hud.js, tally.js
  src/audio.js
  cars/                the .glb files
  sounds/              the CC0 sound files, with their sources listed
blender/pileup/        build scripts and .blend files per car
tests/pileup/          rules tests in Node, e2e in a phone browser in landscape
```

### Saving

Under `pileup.v1`: per junction the best score and stars, unlocked junctions, settings. Small, saved after every try.

### Tests

- **Node:** scoring and multipliers, goals and stars, every junction's timetable is valid (no two cars spawning inside each other), every car `.glb` follows the part rules.
- **Phone browser, landscape:** the game starts, a try runs from the run-up to the tally, Retry works, saving and loading work, no errors. Both languages.

## Controls (landscape)

- **Steer:** left thumb, a slider or the left and right half of the left side. Tilt the phone as an option.
- **Boost:** a big button on the right.
- **Blast:** the same button once it is charged (it changes look), so there are only two inputs.
- **Keyboard and gamepad:** arrows or A/D, space for boost and blast.

## How it fits the mission

| The mission says | Here that means |
|---|---|
| No ads, no pay-to-win | Every junction and car is earned by playing. Nothing is for sale. |
| No dark patterns | Unlimited tries, no energy, no timers outside a try. |
| Works offline | Cars, sounds and junctions all ship with the app. |
| Age rating | Cars only, no people, nobody hurt. The IARC questionnaire will probably still ask about violence (vehicle destruction), so this game may get a higher rating than the puzzle games. Answer it honestly and check the result before a store release. |

## Milestones

Each milestone ends with something to play on the phone and a clear question. If the answer is no, fix it or stop before building the next one.

| # | Milestone | What gets built | Done when |
|---|---|---|---|
| **M0** | **Grey box** | one crossroads, boxes for cars, the player car with the vehicle controller, boost, traffic on rails that turns dynamic on contact, slow motion, steering the wreck, the blast, a simple score, the debug overlay | **it is already fun with boxes**, and it holds 30 fps on your phone at the peak of a crash |
| **M1** | **The crash** | one Blender car with parts, joints and shape keys; sparks, glass and smoke; camera cuts; the first sounds; haptics | **one crash makes you want to see it again** |
| **M2** | **Traffic and junctions** | 6–8 traffic types from Blender, 5 junctions, values, multipliers, goals and stars, the tally, the lobby with levels | five junctions you want to replay for a better score |
| **M3** | **Polish** | more junctions (15–20), pickups, a garage of player cars, menus in the game's own style, balance, playtest feedback; on the hub as **Prototype** | testers finish all junctions and ask for more |

## Risks

| Risk | What we do about it |
|---|---|
| **The crash looks cheap** | M1 is only about this; shape keys, loose parts and effects together, compared on a real phone |
| **Too heavy for phones** at the peak of a crash | traffic on rails until hit, simple collision shapes, a cap on loose parts (old ones freeze or fade), measured in M0 |
| **It isn't fun** without good tuning | M0 with boxes first; every number in `config.js`, with a debug panel to tune boost, slow motion and the force when steering the wreck |
| **Rapier differs between devices** | not a problem for normal play (each try runs on one device); only matters for replays or shared scores, so check before building those |
| **Car models take a long time** | one car first (M1), then traffic types one by one; build scripts so changes are cheap |
| **Looks like a copy** of the game it's inspired by | our own name, cars, junctions, scoring words and look; no names, logos or terms from that series |

## Open questions

- **The name.** "Pileup" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Landscape or portrait?** Landscape shows more of the junction and matches Emberholm. Portrait would suit one-handed play, but shows less road.
- **Coins and a shop?** Perhaps only for looks (car colours, garage), or no economy at all.
- **Tilt to steer** as the default, or only as an option?
- **A generator for junctions** from a seed, or only hand-made ones?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-27 | Idea stored: a crash-junction game in landscape on three.js r186 + Rapier, cars from Blender with breakable parts and damage shape keys, CC0 crash sounds. Nothing built; M0 (grey box) is the first step when work starts. |
