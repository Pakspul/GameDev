# Scrap Circuit

*Working title.* A top-down combat racing game for phones, played in landscape. Four cars race on short tracks, with guns at the front and mines at the back. You win prize money, fix up your car in the garage and buy better ones, and climb a ranking of rivals until you can take on the champion.

**Status: M0 and M1 built, and most of M2 and M3: public as a prototype** (in release builds since 2026-12-10; before that it was experimental, in `npm run dev` only). The choice of three control schemes and the testing switches in the menu drawer (the performance counter and the handling panel) stay for now: they were meant for the experimental phase, and trimming them is a separate decision. A full season: six tracks, fifteen rivals and a champion, the garage, six car classes, saving, both languages. Cars and props are made in code; the Blender cars are next. See [What's built](#whats-built). Its genre is the top-down combat racer with a season and a garage between races, of which Death Rally (1996) is the best-known example. That is a reference for the genre only. The name, cars, drivers, tracks, story, art and music are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

Seen from above, four cars sit on the start line of a short track through a scrapyard. The lights go green. You take the first bend sideways, a rival rams you into the wall, and you answer with a burst from the front gun. A mine behind you takes out the car in your mirror. Cash and repair kits lie on the track. After four laps you finish second, earn a prize and an extra bonus for the car you wrecked. In the garage you weigh the choices: repair the car, buy better tyres, more armour, more ammo, or save up for a faster car? Every race moves you up or down the ranking.

## Pillars

1. **Racing with teeth.** Driving well wins races, but guns, mines and ramming change them. A race is never just about the racing line.
2. **The season is the game.** The garage between races, the prize money and the ranking make you want to play "one more race".
3. **Short races.** One race takes 2–3 minutes. A season can be stopped and picked up between any two races.
4. **Feels good on a touchscreen.** Steering on glass is hard, so the controls and the handling are built for it from day one.
5. **Honest.** No ads, no purchases, nothing that stops you playing (see [MISSION.md](../MISSION.md)).

## What's built

| Part | Where | Notes |
|---|---|---|
| Every number | `src/config.js` | handling, the six car classes, upgrades, weapons, damage, pickups, computer drivers, prizes, prices, the season, the camera |
| Tracks | `src/tracks/` | six tracks as control points (`rustyard`, `harbour`, `dustdevil`, `neonmile`, `foundry`, `icebreak`); `build.js` makes the spline, the road's width, the racing line with a target speed per point, the grid and the pickup spots |
| A car | `src/sim/car.js` | the arcade tyre model; full lock turns no faster than the grip holds at that speed (see the decision log) |
| Hits | `src/sim/collide.js` | the road as a corridor around the centre line (walls can't be tunnelled through); cars as two circles each, with spin, damage shared by mass, ram plates |
| Weapons | `src/sim/weapons.js` | front gun (rays per step), mines, oil, turbo |
| Computer drivers | `src/sim/ai.js` | racing line with look-ahead, lanes to overtake and dodge, four styles, backing out when stuck; no catch-up |
| A race | `src/sim/race.js` | countdown, laps, places, pickups, wrecks and who caused them, the end, `runOut()` to skip, `retire()` to drop out |
| The season | `src/season/` | the rivals as data, the three races a day, pay-outs and points, the champion, the next season (`season.js`); the garage's sums (`garage.js`) |
| Drawing | `src/render/` | three.js r186: the track's meshes, props per kind of place (instanced), cars made in code, particles, skid marks, mines and oil, the follow camera, the minimap |
| Controls | `src/ui/controls.js` | two zones, stick and tilt, plus keyboard and gamepad; weapon buttons; auto-fire |
| Screens | `game.js`, `src/ui/` | lobby with practice, race list, garage, ranking, result, champion; the pause drawer with every setting; a handling panel with sliders (`?debug`) |
| Sound | `src/audio.js` | engine, tyres, guns, hits, explosions, pickups and the lights, made in code |

**Performance:** 18–27 draw calls and 22–45k triangles on screen on every track, against a budget of 100 and 150k. Physics and computer drivers take well under a millisecond a frame; a whole race simulates in about 0.1 s in Node.

**Tests:** `npm run test:scrap-circuit` (rules in Node: tracks are sound loops with the racing line on the road; the car model is deterministic; a full-lock "thumb" laps within 30% of a smooth driver on every track; computer cars finish every track and a race of four always ends, with about one wreck a race; weapons; 3,000 random garage actions keep the money right; offers, pay-outs, the champion; and the autopilot wins a whole season without running out of money) and `tests/scrap-circuit/e2e.mjs` (a phone browser in landscape: real touches on both zones, braking, a mine, the gun, pausing, a race to the result, the garage, saving across a reload, the ranking, practice, the turn-your-phone screen).

**Next:**
- **M0's real test:** drive it with a thumb on a phone. Compare the three control schemes and pick the default; tune the handling with the panel (`?debug`).
- **Playtest the balance.** The numbers were tuned with the autopilot, which doesn't use its weapons much: in the runs so far it won season 1 somewhere between race days 40 and 50 (a race is 2–2.5 minutes). Real players drive differently, and they shoot.
- **Cars from Blender** (`blender/scrap-circuit/`), as in Unscrew's realism mode.
- **M3:** two or more tracks (8+), shortcuts or jumps, music, a few lines from rivals before and after races.

## The hub's card

*Built 2026-12-10.* Scrap Circuit's card in the hub is a still from the game: `games/scrap-circuit/cover.webp` (1080 × 540, 29 KB). The pack races right along Rustyard with their guns going, and the car just behind yours goes up in a fireball. It sits under two dark gradients so the card's text stays readable, with the yellow-and-black hazard stripe along the bottom as before (`.g-scrap` in the hub's `index.html`).

`npm run scrap:cover` (`scripts/scrap-cover.mjs`) loads the real game in a headless browser, on a 540 × 270 page at 2×, with everything but the 3D view hidden. It starts a practice race and steps it itself: the page's clock is Playwright's and paused, so the game's own frame loop never runs. Each frame is two steps of the real sim and one of the real renderer.

The staging:

- **The drivers.** Your car is a Mule, like most of the practice rivals, so it stays in the pack. Every driver, yours too, drives as a bully (shoots and rams more), and the rivals start with 30% of their hp (`--worn`).
- **The wreck.** At 5 seconds of racing the car just behind yours is wrecked (`--wreck`, `--ahead` for the one in front).
- **The camera.** It sits right over the cars within 16 m of yours, at 22 m up instead of 32 (`--height`), with none of play's look-ahead, lag or shake. The picture is shifted right and a little down (`--shift`, `--down`) so the cars sit right of the card's title and under its play button.

The race has a fixed seed and `Math.random` is seeded, so a run gives the same 48 candidates, 1/15 s apart from 4.5 s into the race, into `test-results/scrap-cover/`, with a `sheet.html`. `--pick <n>` makes candidate n the cover (now 10: the fireball at its brightest, the three cars beside it). `--track`, `--seed` and `--from` try another race.

**Rerun it** when the look of the cars, the tracks or the effects changes (the Blender cars, for one), and look whether 10 is still the best. Check it on the hub at phone width as well as wide, because the card crops the picture's top and bottom and covers its left with the title and blurb.

## The season

1. **Choose a race.** Before every race you pick one of three: an easy one (low prize, weak rivals), a middle one and a hard one (high prize, the strongest rivals). Each shows the track, the rivals and the prize.
2. **Race.** 4 cars, 3–5 laps. Prize money for 1st, 2nd and 3rd place, plus a bonus for every car you wreck and for cash picked up on the track.
3. **Garage.** Repair damage, buy upgrades and weapons, or trade in your car for a better one.
4. **Ranking.** Points for every race, and a ranking of 15 named rivals. Each rival has a car, a style and a place in the ranking.
5. **The champion.** Once you are number one, the champion challenges you to one race. Win it to finish the season. After that, a new season with harder rivals and the cars you have.

**How the numbers work** (all in `src/config.js`):

- **Bands.** The rivals ranked 1–5 race in hard races, 6–10 in medium, 11–15 in easy. Each offer takes three rivals from its band, on a different track, and is the same after a reload (seeded by season and race day).
- **Points** for 1st–4th are 8, 4, 2 and 0, times 1 (easy), 2 (medium), 3 (hard) or 4 (champion). A wreck scores nothing. Rivals start on 60 points (ranked 1) down to 4 (ranked 15); you start on 0.
- **The others race too:** each rival who isn't in your race has about one chance in four to race elsewhere that day, with a result worked out from skill, car and some luck. So the ranking moves, but a driver who keeps winning can catch the leaders.
- **Prize money** for a win: 750 (easy), 1,600 (medium), 3,200 (hard), 8,000 (champion), less for 2nd and 3rd, nothing for 4th or a wreck. A bonus per car you wreck and per cash pickup. Each new season pays 30% more and every rival moves up one car class and drives a little better.
- **Never stuck:** you start with 600 and a free Tin Can; a car below half its hp is patched up to half for free; every race starts with at least 40 rounds.

## Cars, upgrades and weapons

| | What it is |
|---|---|
| **Cars** | 6 classes: Tin Can (free), Mule, Hornet, Brute, Viper, Juggernaut. Each has its own top speed, acceleration, grip, weight, armour and room for ammo, mines, oil and turbos. Each class as bought is about as quick as the one before with two upgrade levels, and goes further. The dealer takes your car in part exchange (60% of its price, half of what you spent on it). |
| **Engine** | Top speed and acceleration, 3 levels to buy. |
| **Tyres** | Grip and sharper steering, 3 levels. |
| **Armour** | More hp and harder rams, 3 levels. Also makes the car heavier. |
| **Front gun** | Fires straight ahead; 3 levels of damage and rate. Ammo is bought in the garage and what you don't use stays in the car. |
| **Rear weapons** | Mines and oil slicks dropped behind you (spikes later). |
| **Turbo** | A short burst of speed. |
| **Ram plate** | Your nose hits do much more damage, and hurt you less. Bought once. |

All numbers live in `src/config.js`. Like Ironwing there is no `economy.js`: cars and upgrades are permanent purchases, and repairs and ammo are running costs, not paid help (see [ECONOMY.md](ECONOMY.md)).

**Damage:** every car has a damage bar. The more damage, the more smoke, and the lower the top speed. At zero the car is wrecked and out of the race: it stops, smokes and is left at the side of the track. You keep the race's cash pickups but get no prize money. Drivers are never shown and nobody is hurt.

**Pickups on the track** appear in fixed places: cash, a repair kit, a few rounds of ammo, a turbo.

## Rivals and the computer drivers

- **Every rival is data:** name, car, colour, upgrades, skill, and a style:
  - *clean:* drives the racing line, rarely shoots
  - *bully:* rams, shoots at whoever is in front
  - *sneaky:* drops mines in the best line
  - *grudge:* goes after whoever wrecked them last time
- **How they drive:** each track has a racing line (points with a target speed). A computer car looks a few points ahead, steers towards that point and brakes for the target speed, with some noise based on its skill. They overtake by moving to a lane beside the line, and avoid wrecks and mines in front of them. Stuck against something, they back out.
- **No hidden catch-up.** Computer cars don't get faster when you lead or slower when you trail. The one help is the *Gentle rivals* setting, which makes every rival 7% slower for the whole race, and says so.

## Tracks

- **A track is data:** control points of a closed centre line (a spline), with a width per point, pickup spots and a seed for the props. Everything else is worked out when it loads: the road and walls as meshes, the racing line (the centre line smoothed as far as the road allows) with a target speed per point, and the grid.
- **Kinds of place:** scrapyard, docks, desert road, city at night, factory, frozen lake (less grip), and a few with shortcuts or jumps.
- **First tracks:** 6–8 hand-made tracks. A track editor (in the game or as a dev tool) may come later.

## How it's built

### Technology

- **three.js r186 as ES modules**, from `shared/vendor/three-r186/`, like Emberholm. Landscape, with Emberholm's full-screen, orientation and "turn your phone" handling.
- **Camera from above, tilted a little** (15–25°), following your car and looking a bit ahead in the direction you drive. Real 3D means cars can turn to any angle and get light and shadow for free, with no need for 32 pre-rendered angles per car.
- **Own 2D physics, no Rapier.** The race happens on a flat plane: each car has a position, heading, speed and angular speed. A simple arcade tyre model (grip at the front and rear, a handbrake that lowers rear grip for drifting) is enough and fully under our control. Hills and jumps are only drawn, plus a short "airborne" state for jumps.
- **Hits:** the road is a corridor: a car's distance from the centre line, and how wide the car is across the road at its angle, says whether it touches a wall. Cars against each other are two circles each; a hit gives a push, a spin and damage based on the speed between them. Bullets are rays, mines and oil are circles.
- **Fixed step at 120 Hz** for the physics, rendering at 30 or 60 fps. Nothing runs in menus, while paused or in the background.
- **Rules apart from drawing:** cars, weapons, damage, laps, AI, prizes and the season run without the DOM, so Node tests can drive whole races.
- **Look:** clean, slightly stylised low-poly cars and tracks, simple lighting per kind of place (the city is at night), a soft shadow under each car, skid marks as a ring of flat quads, sparks, smoke, fire and explosions as particles (two draw calls), props as instanced meshes.
- **Cars from Blender:** a build script per car in `blender/scrap-circuit/`, exported as `.glb`, the same workflow as Unscrew's realism mode ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)). Until then the cars are low-poly shapes made in code (`src/render/cars.js`), one per class. If [Pileup](PILEUP.md) is built too, the two games can share a style and part of the car pipeline, but each keeps its own cars.

### Performance budget (measured in a desktop browser, see [What's built](#whats-built); still to check on a real phone)

| | Budget |
|---|---|
| Cars | 4 (later perhaps 6) |
| Bullets, mines and pickups | ≤ 200 |
| Draw calls | ≤ 100 (props instanced) |
| Triangles on screen | ≤ 150,000 |
| Physics + AI per frame | ≤ 3 ms on a mid-range phone |
| Download | the game folder ≤ 5 MB including cars and sounds |

### Folder layout

```
games/scrap-circuit/
  index.html, style.css, strings.js, game.js   the shell: loop, screens, HUD, saving, settings
  src/config.js        every number: handling, cars, upgrades, weapons, damage, AI, prizes, prices, season, camera
  src/rng.js           seeded random numbers
  src/sim/             car.js (handling), collide.js (walls, cars), weapons.js, ai.js, race.js (laps, places, the end)
  src/season/          rivals.js (data), season.js (offers, ranking, pay-outs, champion), garage.js (buying, repairs)
  src/tracks/          one file per track, index.js, build.js (spline, racing line, grid, pickups)
  src/render/          scene.js, track.js, themes.js, props.js, cars.js, fx.js, camera.js, minimap.js, geo.js
  src/ui/              controls.js (touch, tilt, keys, gamepad), garage.js, season.js (race list, ranking, result), debug.js (handling panel)
  src/audio.js
blender/scrap-circuit/ (later) build scripts and .blend files per car
tests/scrap-circuit/   rules tests in Node, e2e in a phone browser in landscape
```

### Saving

Under `scrap-circuit.v1`: cash; your car (class, upgrades, ram plate, damage, what it carries, what you spent on it); the season (number, race day, everyone's points, grudges, today's three offers so a reload can't reroll them, won); best lap per track; stats; settings. Saved after every race and with every purchase in the garage. You own one car at a time: a new one is a trade-in.

### Tests

- **Node:** every track is a closed loop with enough width and a valid racing line; a computer car finishes every track within a time limit without getting stuck; a race with four computer cars always ends; prizes, prices and repairs keep money right; the car model gives the same result for the same input.
- **Phone browser, landscape:** the game starts, a race runs from the start to the results, the garage works, saving and loading work, no errors. Both languages.

## Controls (landscape)

Steering on a touchscreen is the biggest risk, so M0 tests several schemes and keeps the best as the default:

- **Two zones (the default for now):** hold the left part of the screen to steer left, the right part to steer right. The car accelerates by itself; holding both sides brakes. Fire, mine, oil and turbo buttons sit at the bottom right and never steer.
- **Stick:** a floating stick on the left; the car turns towards the direction you point (easier for beginners, as "up" on the stick is always "up" on the screen).
- **Tilt:** turn the phone like a wheel; the car accelerates by itself and a touch on the left half brakes. Calibrated when a race starts or resumes; iOS asks permission when you pick it.
- **Keyboard and gamepad:** arrows or WASD, Space to fire, Shift for a mine, Q for oil, E for the turbo, X for the handbrake, Esc to pause. Gamepad: left stick and triggers, A fire, B mine, X turbo, Y oil, RB handbrake.
- **Auto-fire** (on by default): the gun fires by itself while a rival is in its sights, so one thumb can steer while the other drops mines.

**What the first test showed.** A simulated thumb that only knows full left, full right or straight, and reacts 0.12 s late, lapped 60% slower than smooth steering and hit the walls 20–30 times a lap: full lock asked the tyres for twice the grip they had, so every press became a slide. Steering that builds up while held didn't help. What did: at speed, full lock turns no faster than the tyres can hold (grip ÷ speed, ×1.2 for a little drift). Holding a side now means "the tightest curve this car can make right now", and the same thumb laps within 2–17% of smooth steering. A test keeps it that way. Whether it *feels* good is for a real thumb on a real phone.

## Sound

Made in code (WebAudio), like the other games: your engine (a note that climbs through a few "gears" and rises with the turbo), squealing tyres, gunfire, hits, crashes, explosions, pickups, the start lights and the flag. Crashes and explosions may later use a small set of CC0 sound files, the same way [PILEUP.md](PILEUP.md) plans it. Music: open question, as for the other action games.

## How it fits the mission

| The mission says | Here that means |
|---|---|
| No ads, no pay-to-win | Every car and upgrade is bought with prize money won by playing. Nothing is for sale. |
| No dark patterns | No energy, no timers. A lost race costs nothing but the repairs; you can never get stuck with no money to race (a free basic car and free basic repairs are always there). |
| Works offline | Cars, tracks and sounds ship with the app. |
| Age rating | Cars only, no people shown, nobody hurt. The IARC questionnaire will ask about violence against vehicles; answer it honestly and check the result before a store release. |

## Milestones

| # | Milestone | What gets built | Done when | Status |
|---|---|---|---|---|
| **M0** | **Grey box** | one track from a spline, box cars, the handling model, three computer cars on the racing line, laps and places, the three control schemes to compare, the debug overlay | **driving feels good with a thumb on your phone**, and computer cars race cleanly at 30 fps | built; the phone test is next |
| **M1** | **Combat** | front gun, mines, turbo, ramming, damage and smoke, wrecks, pickups, the result screen with prize money | **a race is exciting even when you are not in first place** | built, with oil and a ram plate too |
| **M2** | **The season** | the garage, upgrades, three cars from Blender, 15 rivals with styles, the ranking, the three-choice race list, 6 tracks, saving | a full season you want to finish | built, except the Blender cars (made in code for now) |
| **M3** | **Polish** | six car classes, 8+ tracks, the champion race, a second season, sounds and music, menus in the game's own style, balance from playtests; on the hub as **Prototype** | testers finish a season and start the next one | six classes, the champion, later seasons, sounds, menus and the hub card are in; 8+ tracks, music and playtests are not |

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
| 2026-11-27 | Built M0 and M1 and most of M2 and M3 in one go, as an experimental game. This goes against the plan's order ("the season comes after the racing is fun"): the season was built before anyone drove it with a thumb. So the phone test of the controls is still the first thing to do, and may change the handling numbers. |
| 2026-11-27 | **Walls as a corridor**, not line pieces: the distance from the centre line says whether a car touches a wall. Cheaper, can't be tunnelled through, and every track is a closed loop anyway. Needs every bend to be wider than half the road (a test checks it). |
| 2026-11-27 | **Full lock is limited by grip** at speed (`handling.gripTurn`), after a simulated thumb showed that all-or-nothing steering was unusable without it. |
| 2026-11-27 | **The racing line is computed** from the centre line (smoothed inside the road, speeds from its bends and braking), not drawn by hand per track. |
| 2026-11-27 | **Ammo, mines, oil and turbos stay in the car** between races instead of being bought per race: you never lose what you paid for. Every race tops the gun up to 40 rounds for free. **Auto-fire** is on by default. |
| 2026-12-10 | Scrap Circuit is public: taken out of `EXPERIMENTAL` in `scripts/build.mjs`, so it is in release builds (website and app) with its hub card, marked as a prototype, before the phone test of the controls. This also puts three.js r186 (`shared/vendor/three-r186/`, about 2 MB) in release builds. The hub's card is a still from the game (`npm run scrap:cover`, see [The hub's card](#the-hubs-card)). |
| 2026-11-27 | **Balance** tuned with the autopilot playing whole seasons: rivals' cars match their band (Tin Cans in easy, Mules and Hornets higher up), rivals outside your race race about one day in four, points 8/4/2/0 per place. Needs playtests. |
