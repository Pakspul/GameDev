# Ironwing

*Working title.* A vertical scrolling shooter for phones, played in portrait. You fly one ship through short levels full of enemy waves, ground turrets and a boss at the end. Between levels you spend what you earned in a shop and build up your ship: guns at the front and back, side pods, a generator that powers it all, a shield.

**Status: M0 and M1 built, Earth playable, public as a prototype** (in release builds since 2026-12-03; before that it was experimental, in `npm run dev` only). The level selector and the open Intel pages stay on for now: they were meant for the experimental phase, and switching them off (Intel step I2) is a separate decision. Earth has four endless regions: the Sahara (six hand-made levels, then generated ones), Europe, the Mountains and the North Pole, each with its own ground, enemies, a boss of its own, a hand-made mission and two blueprint parts. Every level has a threat and your ship a power; SAM sites fire missiles; army bases have aircraft, fuel tanks, a radar and secrets. A level selector flies any level, or a region's bare ground, as a test flight. See [What's built](#whats-built) for what's done and what's next. Its genre is the 90s PC shoot 'em up with a ship shop between levels, of which Tyrian (1995/2000) is the best-known example. That is a reference for the genre only. The name, ships, weapons, enemies, levels, story, art and music are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

The screen scrolls slowly over a planet surface: canyons, bases, rivers, a city. Enemy fighters come in formations from the top and the sides. Turrets on the ground track you. Your ship fires all the time, and you drag it around the screen with your thumb to dodge. Shot-down enemies drop credits and sometimes a weapon power-up. At the end a large boss fills half the screen. Back in the hangar you weigh the choices: a stronger front gun, or a bigger generator so the guns you have fire faster? A secondary weapon for more firepower ahead, or a better shield?

## Pillars

1. **Build your own ship.** The shop between levels is half of the game. Every choice changes how the next level plays.
2. **Easy to read.** On a small screen you must always see your ship, its hitbox and the enemy bullets. Enemy bullets have their own colours and shapes, and never look like scenery or your own shots.
3. **Short levels.** One level takes 3–5 minutes. Quit at any time and pick up again at the start of that level.
4. **One thumb.** Drag to fly, firing is automatic. Only the special weapon needs a second input.
5. **Honest.** No ads, no purchases, no energy timers (see [MISSION.md](../MISSION.md)).

## What's built

Milestones M0 (grey box) and M1 (the ship) are done, with most of M2 (the Sahara's levels, sounds and saving) and steps W1–W9 of [Worlds and regions](#worlds-and-regions-plan): Earth is complete. Shapes are still drawn in code, except the Su-57 (the Dart), the F-35A (the jet fighter, with its cannon's tracers), the J-20 (the Wasp, with its PL-10 missiles), the Shahed-136 (the Drone), the F-22 (the Diver), the AH-64 Apache and the AH-6 Little Bird (with their Hydra rockets), the AC-130 (the Brute, with its tracers) and the Mi-26 (the Warden): the first units made in Blender (step I3, started), with the style sheet the others will follow. Earth's aircraft carry [real aircraft names](#earths-aircraft-real-ones-plan), and so do its vehicles since 2026-12-04 ([Earth's vehicles](#earths-vehicles-real-ones)): the M1A2 Abrams, the 9K33 Osa, the armoured train, the Shmel gunboat, the Leopard 2A4, the gondola, the Griffon hovercraft and the Project 23550 icebreaker, all made in Blender, their turrets turning on their own. Its buildings too, since 2026-12-04 ([Earth's buildings](#earths-buildings-real-ones)): the ZU-23-2 gun nest, the bunker with its BTR-80 turret, the SAM sites, the P-37 radar, the fuel tank, the hardened aircraft shelter and the radar post. Bosses are still drawn in code.

| Part | Where | Notes |
|---|---|---|
| The world | `src/engine.js` | fixed 60 Hz, pools for shots, bullets, enemies, pickups, sparks and smoke; hits via a uniform grid; formations, ground enemies that move with the map, bosses with parts and phases (also bosses that surface or sit on the ground); SAM sites that warn, then launch missiles; army bases (fuel-tank blasts, a radar that guides its SAM sites, aircraft taking off, secrets); trains on rails, boats at sea, icebreakers on open water, tanks out of tunnels, gondolas on cables; wrecks and craters (`world.decals`) |
| Every number | `src/config.js` | parts with levels up to 50 (`MAX_LV`; the tables for 1–10 grow ×1.22 a level after that), enemies, bullet patterns, bosses, missiles, difficulty, and the threat curve (`THREAT`). Guns are tuned against one damage curve (`CURVE`): a gun's `mult` says where it sits |
| Guns and specials | `src/weapons.js` | needle, fan, lance, seekers, arc (front); wing guns, rockets, flak (secondary, also firing ahead); gun, hunter and guard pods; pulse, sunbeam and swarm specials |
| Bullet patterns | `src/patterns.js` | aimed, burst, fan, ring, spiral, wall with a gap, broadside (the zeppelin's); a level's `fire` makes its enemies fire more often |
| Paths | `src/paths.js` | Catmull-Rom curves flown at a constant speed, compiled to tables; every `…L` path has an `…R` twin |
| The hangar | `src/shop.js`, `src/ui/hangar.js` | buy, swap, upgrade, one level down, sell for every credit spent; the energy budget (what the guns use against what the generator makes) and the ship's power (`shipPower`) at the top; levels past 10 show as a number next to the pips |
| Levels | `src/levels/` | worlds → regions → levels in `index.js` (Earth, Space, the Unknown), with level ids, threat per level, progress, opening regions and earned blueprints. The Sahara's hand-made levels: Dustline, Salt Flats, Glass Canyon, then Red Mesa (harder, pays more) or Old River (easier), then The Furnace. After that `generate.js` builds levels from the hand-made pieces in `blocks.js` (ids like `sahara-6`, `europe-1`); `missions/` holds the hand-made missions that take the place of one generated level; `bases.js` turns one base line into a whole army base; `ground.js` makes each region's map from a seed; `track.js` and `ice.js` say where rails, the sea and open water run |
| The ground | `src/render/background.js`, `src/render/regions/`, `src/render/decals.js` | cached strips of 256 units; one painter per region (the Sahara: sand, dunes, roads, rivers, canyons, bases, salt flats, mesas; Europe: fields, hedges, woods, villages, rivers with bridges, a railway, the coast; the Mountains: relief with snow, pines, hairpin roads, tunnels, cableways, frozen lakes, a dam; the North Pole: ice, leads of open water, cracks, ridges, floes, icebergs, a research station, falling snow); army bases drawn by a shared painter; wrecks and craters painted into the strips |
| Sprites | `src/render/sprites.js`, `sprites/`, `blender/ironwing/` | every ship, enemy, bullet and pickup drawn in code once per screen size, with a soft ground shadow for anything that flies; a unit made in Blender uses its rendered PNG instead (`ART`; see [Units from Blender](#units-from-blender)) |
| Autopilot | `src/bot.js` | a careful beginner (a thumb's speed, a reaction time); the tests use it |
| Intel | `src/intel.js`, `src/render/specimen.js`, `demoLevel` in `src/levels/generate.js`; `src/armoury.js`, `src/render/range.js` | the unit manual: 27 units in chapters per region, each page with its picture moving (close up, or at real size on any region's ground), stats, where it's found, and Watch it fly (see [Intel](#intel-the-unit-manual)); and Weapons: every gun, pod and special in a live firing range at any level, with its numbers and costs per level and Fly it (see [Intel: weapons](#intel-weapons)) |
| Shell | `game.js` | lobby with difficulty, the open regions (the next one shown locked), the next level with its threat against your ship's power, and the region's endless map; the level, result (next level), hangar; lift to pause, double tap or the button for the special; a performance overlay and a 500-bullet stress test in the menu; the level selector (see [below](#the-level-selector)) |

**Credits:** every credit you pick up is kept, whether you finish the level, lose your hull or leave early. Finished levels can be flown again for more. There is no `economy.js`: ship parts are permanent purchases with their own prices in `config.js`, not paid help (see [ECONOMY.md](ECONOMY.md)).

**Stars** follow the share of enemies destroyed: 50%, 75% and 92%. A generated level counts as cleared (and opens the next one) only with at least one star; just surviving isn't enough there. The hand-made levels count as cleared when you survive.

**Tests:** `npm run test:ironwing` (rules in Node: level scripts, the damage curve, damage per energy, the shop's sums under 2,000 random actions, energy and shield, power-ups, formations, boss armour, pools, the autopilot winning level 1 with the starting ship, worlds and regions, the generated ground, the full ship and a ship that can't be hit; `regions.test.mjs`: ground makers and painters; `generate.test.mjs`: blocks, generated levels, bosses, threat, the bullet cap, power, autopilot calibration, opening regions, saves; `sam.test.mjs`: warnings, missiles, smoke, decals; `intel.test.mjs`: Intel's pages, texts, stats and demo flights; `armoury.test.mjs`: Intel's weapons, their numbers per level, the range's ship and level, and every weapon doing more in the range at level 10 than at 1) and `tests/ironwing/e2e.mjs` (a phone browser: real drags, lift to pause, the special, a level to the result, the hangar, saving, the level selector, a test flight that saves nothing, a link into a test flight, Europe's ground, SAM sites, a generated level, The Furnace opening Europe, power in the hangar, Intel's list, pages and Watch it fly, Intel's weapons with the range changing level on the spot, Fly it, the hangar's Try it). Balance tool: `node scripts/ironwing-calibrate.mjs` flies the autopilot at different threats against different ships.

**Next:**
- Check 60 fps with 500 bullets on a real mid-range phone (the performance overlay and the stress test are in the menu).
- Playtest the balance: the autopilot is a careful player and is rarely hit before level 3.
- Playtest threat and power on a phone: how deep the Sahara goes with an ordinary ship, how hard Europe 1 feels after The Furnace, and the start threats of the later regions (see [As built](#as-built-w3w5)).
- Playtest Earth from start to finish: Europe, the Mountains and the North Pole on a phone, and whether each region's start feels like a step, not a wall.
- [Worlds and regions](#worlds-and-regions-plan), step W10: Space.
- [Intel](#intel-the-unit-manual) I3: the first Blender units (the style sheet, the SAM site, the tank, the hangar), checked in Intel.
- Art (any time, also from a cloud session): sprites from Blender (`blender/ironwing/`), explosions as sprite animations, the map as a picture.
- M6: arcade and daily, music.

## How a level plays

| Part | Time | What happens |
|---|---|---|
| **Fly-in** | 5 s | The ship flies into the screen, the level name shows. |
| **Waves** | 2–4 min | Waves of enemies follow a script tied to the scroll position: formations in the air, turrets and tanks on the ground, sometimes a mini-boss. Pickups: credits, weapon power-ups, shield repairs. |
| **Boss** | 30–90 s | Scrolling stops. A large enemy with parts you can destroy one by one (turrets, armour, a core), and attack patterns that change as it loses health. |
| **Result** | 5 s | Credits earned, percentage of enemies destroyed, secrets found. Then the hangar. |

When the hull reaches zero you can retry the level with the ship as it was at the start of that level. You never lose credits or upgrades you already bought.

## The ship

The ship is a set of slots. Each part is bought in the shop and can be upgraded in levels (1–10).

| Slot | What it does |
|---|---|
| **Front gun** | The main weapon. Each gun has its own pattern, which grows with each level: more streams, wider, faster. |
| **Secondary** | A second, lighter gun that also fires ahead (about half a front gun): wing guns (streams from the wing tips), rockets (few, heavy hits that speed up) or flak (shells that burst and hurt a group). Until 2026-12-04 this was a rear gun; see the decision log. |
| **Side pods (left/right)** | Small extra guns that fly next to the ship. Some fire forward, some aim themselves, some act as a small shield. |
| **Generator** | Makes energy. Every shot costs energy. A small generator with big guns means the guns fire slower. This is the main trade-off in the shop. |
| **Shield** | Takes hits first and recharges from the generator's energy when you aren't firing much. |
| **Hull** | The ship's real health. Repaired in the hangar for free. |
| **Special** | One special weapon with a charge time: a screen-wide blast, a short beam, a burst of seeking missiles. |

**First weapons (our own):** needle gun (one fast stream), fan cannon (spread), lance (a slow piercing beam), seekers (homing missiles), arc gun (a beam that jumps between enemies), flak (secondary, shells ahead that burst on a hit or a timer). Each one is data in `config.js`: energy per shot, damage, rate and the pattern per level.

**Power-ups during a level** raise the front gun by one level until the end of the level, so the shop decides the base and the level gives you a bit extra.

## Campaign and modes

- **Campaign:** three worlds (Earth, Space, the Unknown), each split into regions with their own scenery and a few enemies of their own. The desert is the first region of Earth: six levels made by hand, then it goes on without end. Every region is endless and gets harder the further you go; you switch between the regions you have opened whenever you like. See [Worlds and regions](#worlds-and-regions-plan).
- **Arcade:** one long run through random levels with the shop in between and no retries. Best score per difficulty.
- **Daily:** one level from the date's seed with a fixed ship, the same for everyone that day. Best score stored locally.
- **Difficulty:** three settings that change enemy bullet speed and number, not enemy health. An assist option for a smaller hitbox and slower bullets.

## Worlds and regions (plan)

*Planned 2026-11-28. Steps W1–W9 are built: Earth is complete (see [As built](#as-built-w3w5) and [Earth as built](#earth-as-built-w6w9)); Space and the rest are a plan.* The campaign grows from one sector into three worlds. Each world has regions, each region has its own ground, its own weather, a few enemies of its own and a boss. The rules, the ship and the shop stay the same everywhere.

### The worlds

| World | Regions | What makes it different |
|---|---|---|
| **1. Earth** | Sahara (built: the six desert levels), Europe, Mountains, North Pole; later maybe Ocean, Jungle, City | Ground below you with shadows, roads, rivers and bases. Ground enemies: turrets, tanks, SAM sites, trains, ships. |
| **2. Space** | Low orbit, the Moon, the Asteroid belt; later maybe Mars | No ground but a starfield in layers, with a large planet or moon drifting slowly below. "Ground" enemies sit on stations, asteroids and the Moon's surface, and move with that layer. |
| **3. The Unknown** | later | Outer space, where anything goes: living ships, nebulae, gravity that bends shots, gates. Not planned in detail until Earth and Space are done. |

A short level joins Earth to Space: **the climb**. The ground falls away, the sky goes from blue to black and the clouds thin out, while the enemies change from planes to space craft.

### Endless regions

*Decided 2026-11-28, built in W3–W4; the numbers are in [As built](#as-built-w3w5).* Each region is a ladder of levels without an end. You climb it as far as your ship allows, and you can switch to another open region at any time.

- **The start:** the desert's six hand-made levels (depths 1–5: 1, 2, 3, 4A or 4B, 5) teach the game. Beating The Furnace (Sahara 5) opens Sahara 6 and up (made by the generator) and Europe.
- **Threat and power.** Every level has a **threat** number: the region's start threat plus a bit for every level you go deeper. Your ship has a **power** number, worked out from its parts (damage per second along the damage curve, shield, hull). The map shows both, for example "North Pole 1 · threat 12 · your ship 3". Flying into a region far above your power is allowed. You may last two seconds, but you knew it beforehand.
- **Opening regions:** a region opens when you beat its **gate boss** in the region before it (The Furnace → Europe; level 10 of every other region → the next region). After that every open region stays open.
- **Start threat per region:** set by the gate boss. The power you need to beat the gate boss is about where the next region starts, plus a bit: its first levels can be finished, but to clear the region you have to grow your ship first, by playing on there or elsewhere. Losing costs nothing but the try, so dying there isn't a punishment. First guesses: Sahara 1, Europe 4, Mountains 7, North Pole 10, Space higher again.
- **The threat curve:** threat keeps rising without end, slowly at first and faster deeper down (it grows by a share per level, not by a fixed step). Your ship's power grows more steadily with what you buy. So deep in a region you always fall behind in the end, and the shallower levels of a newer region become the better place to earn. Finding the balance (the growth per level, pay against prices) is the main work of W4 and the playtests after it.
- **Checkpoints:** every fifth level has a boss. Once it's beaten you can start from there, so you never have to fly 40 levels again to get back to level 41.
- **Pay grows with threat,** so replaying easy levels isn't worth it and the game pulls you towards your own edge. Every credit picked up is still kept, also when you lose.
- **Each region has a goal of its own:** its bosses (and only bosses) drop **blueprints** for parts that only exist there (for example a generator from the North Pole, a lance from the Mountains). That is the reason to go back to a region, not only bigger numbers.
- **Hand-made missions** stay, as special levels at set depths in a region, with a set piece and a story line: the army base raid, the dam, the submarine. They count as that depth's level.
- **The bullet cap.** The number of enemy bullets can't keep growing: past a certain threat the screen gets unreadable (pillar 2) and the phone slow (500 bullets). Past that point enemies get more hit points and their bullets do more damage, but there aren't more of them.
- **Difficulty settings** stay as they are (bullet speed and number); threat comes on top.
- **Arcade and daily** can become: a run through random regions and depths with no retries, and the day's level from the date's seed.

### Endless levels: made from blocks

Nobody can write endless levels by hand, so levels past the hand-made ones come from a **generator**:

- **Blocks** are small pieces of a level made by hand: a formation, a turret line, a SAM nest, an army base, a gunship with escorts, a mini-boss. Each block has a cost and says which regions it fits and from which threat it may appear.
- **A level** is built from the region, the level number and a seed: its ground features first, then blocks along the scroll until the threat's budget is spent, with quiet moments in between, and a boss every fifth level.
- **The same every time:** level 23 of Europe is always the same level, for everyone, so it can be learned, tested and shared.
- **New enemies come with depth:** deeper in a region its own enemies show up more, and new types appear.
- **Against levels that all feel the same:** many small blocks, varied ground, the hand-made missions in between, and the bosses.
- **Tests:** every generated level up to some depth is valid; the autopilot with a ship of power P wins most levels of threat P and loses most of threat P + 3.

### As built (W3–W5)

**Levels from blocks.** `src/levels/blocks.js` holds 37 hand-made pieces taken from the desert levels: 20 air (swoops, loops, crossings, dives, drones, wasps, divers, brutes), 11 ground (turret pairs, rows and lines, tanks, bunkers, a nest, and 4 SAM blocks), a warden halfway, 3 endings and a quiet stretch. A block is `{ id, kind, cost, len, min (threat), regions?, group?, spacing?, events }` with events at relative positions. `generateLevel(region, n, threat)` in `src/levels/generate.js` takes the ground from the region's maker, then mixes blocks (at most two air blocks in a row, a quiet stretch now and then, at most one warden) until the threat's budget is spent; 29–53 events a level, 4,400–5,400 units long. Every fifth level ends with a boss (sentry, hive and crawler in turn: Sahara 10, 15, …; 5, 10, … elsewhere), the others with an ending block. The generator adds power-ups (about every 1,100 units), shields (about every 2,000) and a hull repair before the end. The seed is `hash32(region, n)`, so a level is the same every time.

**Threat** (`THREAT` in `config.js`): the Sahara's hand-made levels keep their old multipliers (1 to 2.3); after that threat grows ×1.08 a level. A region starts at 1.25 × the threat of the gate boss before it: Europe 2.9, Mountains 7.2, North Pole 17.9, Low orbit 45, the Moon 112, the Asteroid belt 280. Threat sets:

| | Formula |
|---|---|
| Enemy hit points | × threat |
| How often enemies fire | 1 + 0.42 × (threat − 1), capped at 2 (reached at threat 3.4): the bullet cap |
| Damage per hit | × max(1, threat ÷ 3.4): past the cap, hits hurt more instead |
| Pay | × threat^0.7, so pay grows slower than threat |
| A level's budget of blocks | 36 × threat^0.3, at most 60 |

**Power** (`shipPower` in `shop.js`): the square root of (attack ÷ the start ship's attack) × (defence ÷ the start ship's defence). Attack is the damage per second of every gun, slowed down when the generator can't keep up, plus the special; defence is hull, shield and its recharge, and guard pods. The start ship is exactly 1; its parts at level 3 make 1.5, at level 6 2.4; a full ship at level 10 is 6.7. Measured with the autopilot (`scripts/ironwing-calibrate.mjs`): at threat = power it wins every time and destroys 65–86% (about two stars); at 2 × its power it wins about half; at 3 × it mostly loses.

**Parts** go up to level 50. From level 10 on an upgrade costs up × level × 1.3^(level − 9), so prices rise faster than power.

**Progress** is worked out from the finished levels in the save (`done`, keyed by level id), so old saves keep working: how deep you got per region, which regions are open, what can be flown. Every finished level can be flown again from the region's map, so you can always start from any level you reached, also after a boss; there is no separate checkpoint button. The lobby remembers the region you chose (`save.region`).

**SAM sites** (`config.js`): `sam` (20 hp, fires every 3.4 s), `sam2` (30 hp, two missiles splayed apart every 4.2 s), `samtruck` (18 hp, drives like a tank). Before every launch the launcher turns to the ship, shows a red ring and a blinking light and beeps, for at least 0.8 s; it only counts down while it's ahead of the ship. The missile (2 hp, shot down for a small credit, never counted for stars) starts at speed 70, speeds up to 215 and turns at most 1.55 rad/s; after 3.6 s it runs out of fuel and pops. Its contact damage is 12, × the level's damage per hit. Smoke has its own pool of 300 puffs, drawn under the air enemies and the bullets; the launch dust takes the region's colour. SAM sites first appear in Glass Canyon (with a tip), then in Red Mesa and The Furnace, and in generated levels from threat 1.6–2.6.

**Wrecks and craters**: a destroyed ground enemy leaves a scorch mark with a crater, concrete chunks or a burnt wreck where it stood, painted into the ground strips (`render/decals.js`), for the rest of the level.

### Earth as built (W6–W9)

**Army bases** (`levels/bases.js`): one script line `{ at, base: "army", x, w, len, sam, heli, jets }` becomes an `armybase` map feature (fence and gate, runway, helipad, taxiways, pads; drawn by `paintArmyBase` in `regions/common.js` for every Earth region) plus its parts: 2 gate turrets, 3 fuel tanks, a radar, hangars and parked planes, and 0–2 SAM sites, helicopters and planes. Fuel tanks (6 hp) blow up what stands within 46 units, so they set each other off. While a base's radar stands (22 hp; dashed lines show what it guides), its SAM sites fire ×0.7 as far apart and their missiles turn ×1.3 faster; the 0.8 s warning stays. Planes roll down the runway and take off, helicopters rise and hover facing you. Hangars and parked planes are **secrets**: worth credits, counted on the result screen ("2 of 3 secrets found"), not for the stars. A base takes away the ground features it lies on, except roads and railways. Generated levels get a base from threat 1.8 (a heavy one from 3); The Furnace has one.

**Missions** (`levels/missions/`): a hand-made level at a set depth of a region. It keeps that depth's generated id, so saving doesn't change, and the region's threat there sets its hit points, fire, damage and pay. Its own name shows in the lobby, the banner and the result.

| Region | Mission | Depth | Boss |
|---|---|---|---|
| Europe | Harbour Raid: a coast with gunboats, two trains, a harbour base | 7 | the Bulwark, a twin-hulled gunship |
| Mountains | The Dam: two tunnels with tanks, cableways, radar posts | 10 (gate to the North Pole) | the dam, a boss on the ground that comes into view with the map |
| North Pole | Under the Ice: leads with icebreakers, hovercraft, a station | 5 | the Ice Breacher, a submarine that surfaces through the ice |

**Bosses of a region's own** (`regions: [...]` in `BOSSES`) come first in that region's boss levels, then the shared ones from the biggest down.

**Blueprints**: a part with `bp: "<region>"` can't be bought until you have its blueprint. Every boss level beaten for the first time hands out the next blueprint of that region (in the order of `PARTS`), until you have them all; test flights hand out nothing. Your blueprints are worked out from the levels you finished, so old saves get theirs (`save.bp`). The hangar shows a locked part striped, with where to find it.

| Region | Blueprint parts |
|---|---|
| Europe | Twin cannon (front gun, pairs of barrels that meet ahead), Tide dynamo (generator: more per second than a sun core, stores less) |
| Mountains | Torrent turbine (generator), Glacier shield |
| North Pole | Frost core (generator that stores a lot), Rime shield (thin, back almost at once) |

**Region enemies**:

| Enemy | Where | What it does |
|---|---|---|
| Armoured train (`loco`, `gunwagon`, `armorwagon`) | Europe | drives down the railway towards you, car by car; each car pays on its own |
| Gunboat | Europe | sails up the sea of a coast; gone when the sea runs out |
| Zeppelin | Europe | drifts slowly down the screen, firing broadsides out of both flanks (see [The zeppelin](#the-zeppelin)) |
| Tunnel tank | Mountains | drives out of a tunnel's lower mouth |
| Radar post | Mountains | on a summit; calls 4 drones down on where you are, up to 3 times: shoot it first |
| Gondola | Mountains | rides a cableway across the map and fires down |
| Hovercraft | North Pole | slides across ice and water, turns back at the edges |
| Icebreaker | North Pole | sails up a lead of open water with two guns |

Anything that needs a piece of map (rails, sea, open water, a tunnel, a cable, a summit) is only placed where that piece is, also after an army base has taken ground away (`sailOnWater` and `anchored` in `generate.js`). Blocks can bring their own piece of map (`features`), keep clear of others (`avoid`), need one (`needs`) and be picked more often (`weight`).

**Weather**: a region's painter can name a weather (`Painter.WEATHER`); the North Pole has snow, 64 soft flakes drawn below the enemy bullets (28, slower, with reduce motion).

**Paint time per ground strip** (desktop Chromium, median): the Sahara about 1.3 ms, Europe 1.4–7.5 ms, the Mountains 5 ms, the North Pole 3 ms; the slowest strips reach 11–16 ms. If that stutters on a phone, paint strips ahead of time when the phone is idle.

### The ship grows further

With endless regions the ship needs to keep growing too:

- **Part levels past 10,** with prices that keep rising, so there's always a next thing to save for.
- **Tiers:** a Mk II and Mk III of a part, from blueprints found in the regions; they start higher and go further.
- **More ships, later:** hulls with their own slot layout, speed, hull and generator room (a light one with two pods, a heavy one with an extra front slot). The hitbox stays the same small dot on every ship, so dodging stays fair.
- **Selling** still gives back every credit spent, so trying a part or a ship is never a mistake.

### The regions of Earth

| Region | Ground and features | Its own enemies and set pieces |
|---|---|---|
| **Sahara** (built) | sand, dunes, rocks, roads, salt flats, canyons, mesas, a river | turrets, tanks, bunkers, SAM sites; three bosses |
| **Europe** (built) | a patchwork of fields, hedges, woods, villages with red roofs, rivers with bridges, a railway, a coast | an armoured train on the railway, gunboats on the sea; the Bulwark (boss); the mission Harbour Raid at Europe 7 |
| **Mountains** (built) | ridges and peaks with snow, valleys with pines, hairpin roads, tunnels, cableways, a frozen lake, a dam | tanks that drive out of tunnels, radar posts on the summits that call drones down on you, gondolas on the cables; the dam as a boss in the mission The Dam at Mountains 10 |
| **North Pole** (built) | an ice sheet with cracks and pressure ridges, leads of open water, floes, icebergs, a research station; snow falling over the screen | hovercraft, icebreakers on the open water; the Ice Breacher, a submarine that breaks up through the ice, in the mission Under the Ice at North Pole 5 |

Region names are working names. No real cities, landmarks, flags or armies: the enemy is one made-up army of machines, the same in every region, with no people shown (see [How it fits the mission](#how-it-fits-the-mission)).

### SAM sites and missiles

*Built (W5); numbers in [As built](#as-built-w3w5).* A new ground enemy that launches missiles. It has to be fair and easy to read (pillar 2):

1. **Warning.** The launcher turns towards you and a light on it blinks for about 0.8 s.
2. **Launch.** A flash and a ring of dust puffs at the base, in the colour of the ground (sand, earth, snow).
3. **Flight.** The missile speeds up, turns towards you at a limited rate (so a sharp turn always dodges it) and leaves a trail of smoke puffs that grow and fade over about a second. After a few seconds it runs out of fuel and pops.
4. **You can shoot it down.** It has 1–3 hit points and drops a small credit.

The missile is white with a red tip, a different shape from every enemy bullet; the smoke is soft and grey, below the enemy bullets, so it never looks like a bullet. Variants: a single launcher, a double one (two missiles at a time), and a truck that drives along a road. Smoke and dust get their own pool (about 300 puffs) so they don't take sparks from explosions.

### Army bases

*Built (W6); numbers in [Earth as built](#earth-as-built-w6w9).* A base is a set piece in the level file, one line that sets out both the drawing and the enemies on it, for example `{ at: 1200, base: "army", x: 40, w: 280, len: 420 }`. It holds a fence, hangars, a helipad, a runway, fuel tanks, a radar dish that turns, SAM sites and turrets:

- **Things happen there:** helicopters take off from the helipad and planes from the runway as air enemies.
- **Things are linked:** fuel tanks blow up the tanks next to them, and while the radar stands, the SAM sites aim better.
- **Things are worth finding:** parked planes and hangars drop credits, which counts towards "secrets found".
- **Things stay broken** (built in W5 for every ground enemy): whatever is destroyed leaves a wreck, a crater or a scorch mark on the ground for the rest of the level (painted into the ground strips, so it costs nothing per frame).

### Does this need Blender?

No. Everything above can be built now, drawn in code like the desert. Every enemy and building already has a shape name, and the sprite sheet is made by name. Blender renders later replace the code-drawn picture with the same name, so the art is a skin over a game that already works. The ground itself stays drawn in code (made from the seed, cheap, endless), with Blender maybe for single buildings on it. Blender also runs without a screen in a cloud session ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)), so the art can be made from a phone.

### The level selector

*Built (W1).* For seeing and testing a region without playing up to it. "Level select" in the menu drawer (in the main menu, and in the pause menu during a test flight), while the game is experimental:

- **Pick** a world, a region and a level (the Sahara's hand-made ones as tiles, any generated level with a −10 / − / + / +10 stepper), or "just the ground" for a region: a ground made from the region's mix of features and a seed, about 18 minutes long, so a new region can be judged before any level exists. Regions whose ground isn't built yet show as "not built yet" and can't be flown.
- **Ship:** your own, or the full ship (every slot filled, keeping your own guns; the best generator and shield; at level 10, or as high as the level's threat asks).
- **Damage:** take hits, or can't be hit.
- **Enemies:** on, or off (scenery only: no script and no boss).
- **Speed** of the scroll: ×1, ×2, ×4, also from the chip next to "Lv" while flying. Lift your finger to pause and look.
- **A link** opens a test flight straight away: `?level=dustline` or `?ground=sahara`, with `ship=max`, `god=1` (can't be hit), `enemies=off` and `speed=2` or `4`.

Test flights save nothing: no credits, no results, no stars. Only the selector's own choices are kept (under `test` in the save).

### How the code changes

- **Levels:** `world` and `region` replace `sector` in the level files; `levels/index.js` lists worlds → regions → levels. The level ids stay the same, so saved progress keeps working.
- **The ground** (built in W2): `render/background.js` keeps the strips; each region has a painter in `render/regions/` with its colours, base ground, scatter (dunes, trees, ice floes), the features it can draw and its weather layer (sand haze, snow). The desert moves there first without looking any different.
- **Space** draws a starfield in layers and a large planet instead of ground strips; the layer that "ground" enemies sit on is then a station or asteroid layer.
- **Levels from the generator** (built in W3): `src/levels/blocks.js` for the blocks and `src/levels/generate.js` that builds a level as the same kind of data as a hand-made level file, so the engine doesn't change.
- **Threat and power** (built in W4): `config.js` has the threat curve (enemy hit points, damage, bullets up to the cap, pay) and `shop.js` the power of a ship; progress per region is worked out from the finished levels in the save.
- **Credits and prices:** the parts now run out over six levels. Endless regions need open-ended prices and pay; the autopilot tests check that the start stays easy and the shop keeps giving choices.

### Steps

Each step is about one session and ends with something to see on the phone.

| Step | What | Done when |
|---|---|---|
| **W1** ✓ | Worlds and regions in the level files; the level selector with "just the ground", ship, enemies and speed options | you open Sahara from the selector and fly over it with enemies off (built 2026-11-28) |
| **W2** ✓ | Regions in the ground renderer; the desert moved over; Europe's ground (fields, hedges, woods, villages, rivers, railway, coast) | "Europe, just the ground" looks like Europe from above (built 2026-11-28) |
| **W3** ✓ | The level generator with the first blocks (made from what the desert levels already do); the desert goes on after level 6 | Sahara 6, 7, 8… play like real levels, and the same every time (built 2026-11-28) |
| **W4** ✓ | Threat and power on the map, pay by threat, part levels past 10, a boss every fifth level, checkpoints, opening regions | you feel your ship outgrow a depth and the next one push back (built 2026-11-28; to playtest) |
| **W5** ✓ | SAM sites and missiles with warning, dust, smoke and shooting down; wrecks and craters that stay | dodging a missile feels fair and looks good (built 2026-11-28) |
| **W6** ✓ | Army bases with their parts and links | a base is a fun place to fly over and hunt for credits (built 2026-11-28) |
| **W7** ✓ | Europe: its blocks, the armoured train, bosses, a hand-made mission, its blueprints | Europe is worth going to after the desert (built 2026-11-28) |
| **W8** ✓ | Mountains: ground, blocks, enemies, the dam mission | built 2026-11-28 |
| **W9** ✓ | North Pole: ground, snow, blocks, enemies, the submarine mission | Earth is done (built 2026-11-28) |
| **W10** | Space: starfield and planet layer, the climb, Low orbit, the Moon, the Asteroid belt | Space can be played after Earth |
| **W11** | Tiers (Mk II, Mk III) and more ships | |
| **Art** | Blender sprites, any time and in any order, in a cloud session | |
| **Later** | The Unknown | |

## Enemies and levels as data

- **A level is a script:** a list of events tied to the scroll position: "at 1,200 px: five fighters in a V from the left on path `swoopL`, firing pattern `aimed3`". Enemies, paths and bullet patterns are named and shared by all levels.
- **Paths** are curves (Bézier or a few points with easing), so a formation is one line of data.
- **Bullet patterns** are small functions with parameters: aimed, ring, spiral, wall with a gap. The boss uses the same patterns in phases.
- **Ground and air:** ground enemies sit on the scrolling map and move with it. Your shots hit both.
- **The map** is made of tile layers: a ground layer, a layer with objects (buildings, trees), and clouds above everything that scroll a bit faster (parallax). Each level is a small tile map in a data file, drawn into large cached strips as it comes in.

## Intel: the unit manual

*Planned 2026-11-28; step I1 is built.* A manual in the game, like the booklet that came with an old shooter: every enemy, vehicle and building with a picture that moves, what it does, how to beat it, and a button that shows it in a real flight. It's for players, and it's also where new art gets checked. When an agent makes a model in Blender ("make the SAM site more interesting"), the result shows up in Intel at once, close up and at the size it really has on a phone, and in the game with one tap. No links or URL parameters needed.

**Where:** "Intel" in the lobby (next to the hangar) and in the menu drawer, in the menu and in the hangar.

**Chapters by region.** Sahara, Europe, Mountains, North Pole (Space later). A unit sits in the chapter of the region where you first meet it, in one of three groups: **aircraft**, **vehicles** (anything that drives, sails or rides a cable) and **buildings** (anything that stands: gun nests, SAM sites, radars, hangars). Bosses get their own chapter later (step I4).

**A unit's page:**
- **The picture**, moving: rotors turn, dishes turn, guns follow a target, a SAM site warns and fires. Two views: **close up** (large, on a blueprint grid) and **real size** (exactly as many pixels as in the game, on the ground of any region, with your ship next to it for scale). Real size is the honest check: a model that looks great large can turn to mush at 30 pixels.
- **What it does** and how to beat it, in a few lines.
- **Armour** and **pay** as bars (against the other units), how it fires, and where you meet it (the hand-made levels by name, the regions whose generated levels have it).
- **Watch it fly:** a short live flight in the real engine, in the region you picked (or the unit's own region where it can't be elsewhere: a train needs Europe's railway). The level is made from the generator's blocks that hold this unit (`demoLevel` in `levels/generate.js`), so it stands where it really stands: trains on rails, boats at sea, tanks in tunnels. Your ship is the full ship and can't be hit; nothing is saved. Back (or the end of the flight) returns to the page.
- Previous and next, through the whole chapter.

**Rules (later, step I2).** The data is there from I1; the rules are switched off while Ironwing is experimental, so everything can always be looked at:
- A chapter opens with its region (a region you haven't reached shows locked, with what opens it).
- A unit you haven't met yet shows as a dark shape with "Not met yet" and no text. You've met a unit once it has come into play in a campaign level (`save.seen`, recorded from I1 on; test flights don't count).
- Maybe later: the stats only after you've shot a few down.

**Code:** `src/intel.js` (the entries, their groups, stats, where they're found and the rules; no drawing), `src/render/specimen.js` (draws one unit, moving, with the same drawing code as the game: the renderer's `drawGround` and `drawAir`), the screen in `game.js`. Texts are `intel.<id>` and `intel.<id>.what` in `strings.js`.

### Steps

| Step | What | |
|---|---|---|
| **I1** | The Intel screen with the code drawings: chapters, pages, close up and real size, Watch it fly; `save.seen` recorded | built |
| **I2** | The rules: chapters per region, units you haven't met as shapes. On when Ironwing leaves experimental | |
| **I3** | The first Blender units (see [Units from Blender](#units-from-blender)): the style sheet, then the SAM site, the tank and the hangar | started: the style sheet, the PNG loading, the switch, the jet fighter and the Su-57 (the Dart) are built |
| **I4** | The other units in batches; then a bosses chapter, with their parts (armour, turrets, core) and how they break apart | |

## Intel: weapons

*Built 2026-12-04.* For working on the weapons: every gun, pod and special in one place, how it looks and what each upgrade does to it. Intel has two parts, **Enemy units** (the chapters per region above) and **Weapons**. Also from the menu drawer ("Weapons (Intel)", in the menu and the hangar) and from the hangar: **Try it** on the part in an open slot.

**The list:** front guns, secondary weapons, side pods and specials (`WEAPONS` in `src/armoury.js`: every part of those slots, in the order of `PARTS`), each with its strength at level 1 and 10; the one on your ship and the blueprint parts are marked.

**A weapon's page:**
- **The firing range** (`render/range.js`): the real engine and the game's own renderer in a canvas on the page. The ship carries only this weapon (both pods for a pod; `rangeShip`), can't be hit, and flies itself into reach of the nearest target (`rangeAim`: below it, as every gun fires ahead). Drag in the picture to fly it yourself. Targets come in rounds of about 32 s from every side (`rangeLevel`: formations, a dive, one that holds still, the AC-130, a swarm, divers from behind, tanks and gun nests). Ramming is off, so only the weapon does damage; credits don't drop. A special goes off every 4 s instead of waiting for its charge. Under the picture, the damage per second that really lands (averaged over 5 s) and what's been shot down; for a guard pod, the bullets blocked.
- **The level**, 1–50: −10, −, +, +10, a slider, and "Your ship: Lv n". Changing it keeps the flight going and changes the guns on the spot, so you see an upgrade happen.
- **Options:** the targets' armour (the same at every level, so a higher level kills faster; or as tough as that level meets: hit points × `ref(L) / ref(1)`), whether the targets fire back (always for a guard pod), energy (unlimited, or your own generator, to see a gun starve), and the ground.
- **The numbers** at level 1, now and next (with what the next level adds): damage per second, on one big target, volleys a second, streams, damage a hit, spread, blast, energy; for a special its charge and damage a use; strength as × level 1, and where a gun sits against the damage curve (`CURVE`). Then its price, everything spent to reach this level, and the next upgrade.
- **Fly it:** the range as a test flight over the chosen ground, with only this weapon at this level: can't be hit, nothing saved, the special on its normal charge; back (or the end) returns to the page.
- **Strength per level:** a bar a level on a log scale (×10, ×100, … lines); tap or drag to pick a level. Levels past 10 are paler: they grow ×1.22 a level along the curve.
- **The upgrade path:** levels 1–10 and every fifth to 50, with strength, × level 1, streams, rate, energy and the total cost; tap a row to pick that level.

**Code:** `src/armoury.js` (the list, the numbers per level, costs, the range's ship, level, aim and options; no drawing; tested in Node), `src/render/range.js` (a `Renderer` sized to its canvas that runs a `World` with its own frame loop while the page is open), the page in `game.js` (`armsList`, `armsPage`, `fillArms`). Texts: the hangar's `part.<id>` and `arms.*` in `strings.js`.

## Look

The style of the 90s shooters: ships and enemies that look like small rendered 3D models, seen from straight above, with clear shapes and strong light.

### Units from Blender

*Plan (step I3).* Units and buildings come first, before bosses and the player's ship: there are many of them, they're small, and they make every level look better.

1. **A style sheet first**, as a scene in `blender/ironwing/kit.py`: a camera straight above (orthographic), light from the top left (as the code drawings have it), a dark outline, the colours of the enemy army (sand and olive, gunmetal, a red marking), and the size of each unit from its hit radius `r` in `config.js`, so a model is never bigger than what can be hit.
2. **Three test models** that cover the hard cases:
   - the **SAM site**: a launcher that turns on a pad that doesn't, with a loaded and an empty rack
   - the **tank**: a hull that drives and a turret with a barrel that turns on its own
   - the **hangar**: a building that gets hit, so it needs a burnt-out look too
3. **Moving parts as separate sprites:** the pad and the rack, the hull and the barrel, the radar and its dish, the helicopter and its rotor. The game keeps turning them as it does now. That's how `sprites.js` already splits them (`sam` + `samrack`, `tank` + `barrel`, `radar` + `dish`, `heli` + `rotor`).
4. **Rendered at 4× the game's size** (so the close up in Intel stays sharp) into `games/ironwing/sprites/<name>.png`, with the same names as the code drawings. `sprites.js` uses the PNG where there is one and the code drawing where there isn't, so the art can come one unit at a time and nothing breaks in between. A switch in the menu drawer (code drawings / Blender) shows both, for comparing in Intel.
5. **The check, by the agent and by you:** the agent opens Intel in a phone-sized browser (Playwright is in the repo), takes screenshots of the close up, the real size on every region's ground and a Watch it fly, looks at them, and fixes what doesn't read. Then you look at the same pages on your phone.
6. Once the three look right, the other units follow in batches, also from a cloud session (Blender runs without a screen there, see [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)).

#### As built (2026-11-28): the style sheet and the jet fighter

The jet fighter came first (before the SAM site, the tank and the hangar), as the first iteration of the style.

| File | What it is |
|---|---|
| `blender/ironwing/kit.py` | The style sheet as helpers: 1 Blender unit = 1 field unit; an orthographic camera straight above with the top of the picture at +Y (aircraft nose to -Y, down the screen); a sun from the top left and a soft sky; the enemy palette (`PALETTE`: khaki, olive, gunmetal, red, amber glass); `loft` (a body from cross sections), `slab` (a flat outline with a thickness: wings, tails), `cyl`, `ellipsoid`, `mirror_x`, `camo` (two-tone camouflage). `render_sprite` renders with Cycles on the CPU at `PX` = 20 pixels per field unit on a clear background, then adds the dark outline (`OUTLINE`, 0.8 units) in Python. `render_preview` renders a three-quarter view to look at the model itself |
| `blender/ironwing/f35a.py`, `f35a.blend` | The jet fighter as an F-35A: one round nozzle, a chunky body widest at the bumped intakes, a frameless gold canopy, trapezoid wings and tailplanes, two tails leaning out, the GAU-22/A cannon in a bump on the left shoulder; grey; renders `sprites/jet.png`, 26 × 30 units (also the parked planes). It took the place of the first, made-up jet (`jet.py`, `jet.blend`; removed 2026-11-29, in git history) |
| `blender/ironwing/su57.py`, `su57.blend` | The Dart as a Su-57 (see [Earth's aircraft](#earths-aircraft-real-ones-plan)); renders `sprites/dart.png`, 22 × 24 units |
| `blender/ironwing/j20.py`, `j20.blend` | The Wasp as a J-20: canards ahead of and above a cranked delta wing, no tailplanes, caret intakes, outward-leaning tails, gold canopy, dark grey camouflage; renders `sprites/wasp.png`, 30 × 27 units (as wide as the code drawing) |
| `blender/ironwing/f22.py`, `f22.blend` | The Diver as an F-22: a diamond wing with clipped tips, diamond tailplanes just behind it, big tails leaning out, caret intakes, flat square nozzles, a frameless gold canopy, two greys in big blobs; renders `sprites/diver.png`, 20 × 26 units (the game turns it nose up as it climbs from behind) |
| `blender/ironwing/shahed.py`, `shahed.blend` | The Drone as a Shahed-136: a cropped delta wing almost the whole length of a slim body, fins at the wingtips, the warhead (red) in the nose, the engine in the tail; renders `sprites/drone.png`, 18 × 18 units. Its pusher propeller is drawn in code (`prop`) |
| `blender/ironwing/ah64.py`, `ah64.blend` | The Helicopter as an AH-64 Apache: the nose sensor, two cockpits one behind the other, engine nacelles with their exhausts turned out, stub wings with a rocket pod and four Hellfires each, the stabilator, fin and edge-on tail rotor; olive drab; renders `sprites/heli.png`, 24 × 42 units (the rotor drawn by the game) |
| `blender/ironwing/ah6.py`, `ah6.blend` | The Little Bird as an AH-6: the egg cabin with its glass nose, skids, the weapons plank with a minigun and a rocket pod each side, the tail plane with red end fins; black; renders `sprites/littlebird.png`, 16 × 26 units |
| `blender/ironwing/ac130.py`, `ac130.blend` | The Brute as an AC-130J: a long straight wing with four turboprops, a fat body with a blunt nose, a wide tailplane and big fin, the 30 mm and 105 mm guns out of its left side; grey; renders `sprites/brute.png`, 48 × 44 units. Its propellers are drawn in code (`props`) |
| `blender/ironwing/mi26.py`, `mi26.blend` | The Warden as a Mi-26: a huge long body with a glazed nose, two engines on top, sponsons, the army's stub wings with a gun pod and a rocket pod each side, a long boom with tailplane, fin and edge-on tail rotor; khaki and olive; renders `sprites/warden.png`, 64 × 70 units, mast in the middle (the eight-blade rotor drawn by the game, `rotor8`) |
| `blender/ironwing/hydra.py`, `hydra.blend` | What both helicopters fire: a Hydra 70 rocket, nose up, olive warhead with its yellow band; renders `sprites/hydra.png`, 4 × 10 units |
| `blender/ironwing/pl10.py`, `pl10.blend` | What the J-20 fires: a PL-10 missile, nose up; renders `sprites/pl10.png`, 6 × 14 units (far bigger than to scale, so it reads) |
| `blender/ironwing/s8.py`, `s8.blend` | What the Mi-26's rocket pods fire: an S-8 80 mm rocket, nose up, grey-green with the army's red band, its long fins open; renders `sprites/s8.png`, 4 × 11 units (see [Ammunition](#ammunition-real-ones-experiment)) |
| `blender/ironwing/9m33.py`, `9m33.blend` | What the SAM sites and the Osa launch: a 9M33 missile, nose down, white with canards, big tail wings and a red band; renders `sprites/emissile.png`, 10 × 22 units |
| `blender/ironwing/seeker.py`, `seeker.blend` | What your seekers and the swarm fire: a heat-seeking missile after the AIM-9, nose up, white with the ship's orange band; renders `sprites/missile.png`, 5 × 15 units (the swarm draws it at 0.7) |
| `blender/ironwing/rocket.py`, `rocket.blend` | What your rockets fire: an unguided 70 mm rocket after the CRV7, nose up, light grey with a steel-blue warhead and the ship's orange band; renders `sprites/rocket.png`, 4 × 12 units |
| `blender/ironwing/abrams.py`, `leopard2.py`, `osa.py`, `train.py`, `shmel.py`, `gondola.py`, `griffon.py`, `papanin.py` | Earth's vehicles, each with a `.blend` (the train one per car): see [Earth's vehicles](#earths-vehicles-real-ones) |
| `blender/ironwing/zu23.py`, `bunker.py`, `sam.py`, `p37.py`, `fueltank.py`, `shelter.py`, `radarpost.py` | Earth's buildings, each with a `.blend` (`sam.py` makes `sam.blend` and `sam2.blend`): see [Earth's buildings](#earths-buildings-real-ones) |
| `blender/ironwing/ground.py`, `basedecor.py` | The ground's textures and stamps: see [The ground in the units' style](#the-ground-in-the-units-style-plan) |
| `games/ironwing/sprites/<name>.png` | The rendered sprites the game loads (the ground's in `sprites/ground/`) |

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow   # once
.blender-venv/bin/python blender/ironwing/f35a.py preview.png                   # f35a.blend, sprites/jet.png and a 3/4 view
```

A render takes about 8 seconds (the preview about 15 more). With Pillow in the venv, `render_sprite` stores the PNG with a palette of 256 colours (since 2026-12-04: no visible difference, a ninth of the bytes); the aircraft before that are full colour.

**In the game:** `ART` in `src/render/sprites.js` lists the units that have a PNG. `loadArt()` loads them before the first picture (game.js waits for it, at most 2.5 s); a PNG that doesn't load leaves the code drawing. `Sprites.make` draws the PNG into the sprite's box where there is one, so everything else (turning to the heading, the shadow from the shape, the dark shape for units not met, the list's small pictures) works unchanged. **Blender sprites** in the menu drawer (on by default, saved as `save.art`) switches back to the code drawings, to compare the two in Intel.

**Adding the next unit:** write a script in `blender/ironwing/` with the kit (named after the unit, or after the real aircraft it becomes: `su57.py` renders `dart.png`), in the box of its `DEFS` entry in `sprites.js` and the same way up as the code drawing; add the name to `ART`; check it in Intel, close up and at real size on every region's ground. Moving parts stay separate sprites (`tank` + `tankT`). For a vehicle, build what turns inside `with K.part('turret', pivot) as T:` and render it with `K.render_part` (its ring in the middle of its sprite), the hull with `K.render_sprite(..., hide=T.names)`; then add the turret's place to `TURRETS` in `render.js`.

**What the jet taught:** the camouflage needs big blobs (small ones turn to noise at the 2 to 3 pixels per unit of the game); at real size the outline must be about as thick as the code drawings' or the unit fades into the ground; white missiles read well at any size.

- **Sprites made in Blender.** A Python script per ship in `blender/ironwing/` builds the model, renders it with an orthographic camera from above and writes a sprite sheet (PNG). The player's ship gets extra frames for banking left and right. This uses the Blender MCP setup from [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md).
- **M0 draws everything in code** (shapes on canvas), so the game can be tested before any art exists.
- **Tiles** for the ground: drawn in code or rendered in Blender, in one atlas per sector.
- **Effects:** explosions as sprite animations plus particles, a short flash when hit, screen shake for big explosions (off with "reduce motion").

### Earth's aircraft: real ones (plan)

*Planned 2026-11-28; the Su-57 is built. Every aircraft named 2026-11-29.* Earth's units should look like units from Earth: real aircraft from above, made in Blender one at a time, each taking the place of a made-up shape. The enemy type keeps its id (`dart`, `wasp`, …), its numbers and how it fights, so levels, saves and tests don't change; what changes is the picture and the name in Intel (`intel.<id>` in `strings.js`, the same in both languages). Everything wears the enemy army's markings (red chevrons and tail tips), never a real air force's insignia.

Every aircraft in Intel has its real name now; the pictures follow one by one. Names: the designation for planes and drones, the designation and the name for helicopters (AH-64 Apache, AH-6 Little Bird).

| Unit (id) | Becomes | Why this one | Model |
|---|---|---|---|
| Dart (`dart`) | **Su-57** | the first, light formation fighter | built: `blender/ironwing/su57.py`, grey-blue camouflage |
| Wasp (`wasp`) | **J-20** | a long, heavy canard fighter for the one that fires spreads (the code drawing already has canards) | built: `blender/ironwing/j20.py`, dark grey camouflage; fires PL-10 missiles (`pl10.py`) |
| Drone (`drone`) | **Shahed-136** | a small one-way attack drone that comes in swarms and flies into you; radar posts call them in | built: `blender/ironwing/shahed.py`, light grey with a red warhead; points where it flies (it no longer spins), a blurred pusher propeller behind it |
| Diver (`diver`) | **F-22** | fast, comes from behind | built: `blender/ironwing/f22.py`, two greys |
| Brute (`brute`) | **AC-130** | the slow, heavy gunship; the code drawing already has four engines | built: `blender/ironwing/ac130.py`, grey; its rings are 30 mm tracers, four propellers turning |
| Warden (`warden`) | **Mi-26** | the mini-boss: the biggest helicopter there is, armed (the code drawing has eight pods in a ring, like the Mi-26's eight-blade rotor) | built: `blender/ironwing/mi26.py`, khaki and olive, with gun and rocket pods on stub wings; it no longer spins: it faces you (also when it backs away) under its turning eight-blade rotor |
| Jet fighter (`jet`, `parked`) | **F-35A** | takes off from a runway (the A is the one that does) | built: `blender/ironwing/f35a.py`, grey; fires 25 mm tracers from its cannon |
| Helicopter (`heli`) | **AH-64 Apache** | the base's gunship | built: `blender/ironwing/ah64.py`, olive drab; fires Hydra 70 rockets (`hydra.py`) three at a time |
| Little Bird (`littlebird`), new | **AH-6 Little Bird** with rocket pods | small and light, always in pairs; fires quick bursts | built: `blender/ironwing/ah6.py`, black; fires Hydra 70 rockets in quick bursts, a five-blade rotor |
| later regions, harder levels | **F-47** and **GCAP** (sixth generation) | the next step up: new units, or the stronger versions of the fighters above | |

**The Little Bird** (`littlebird`, 2026-11-29) is a unit of its own: 4 hp, r 9, 9 credits, `burst3`, and `rotor: 0.62, blades: 5` in `ENEMIES`. Two air blocks in `blocks.js` bring it, in every region: `littlebirds` (three pairs sweeping across, from threat 0.6) and `littlebird-hold` (two pairs that come down and hover, from 1.2). Not in the hand-made levels or on army bases. Three pairs rather than two: with two, the generated levels got a little easier and the calibration test (the autopilot clears at most one of three levels at three times its power) failed.

**What a unit fires can look real too** (2026-11-29, the J-20 first, then the helicopters). A unit's `shot` in `ENEMIES` is what its bullets look like: `newGun(name, delay, look)` in `patterns.js` keeps the pattern with that look on the gun (made once), and every bullet it fires carries `look` beside its `kind`. The size and damage stay the pattern's bullet's (`kind`, CONFIG.bullet), so a shot changes nothing in the fight, only the look. The J-20 has no gun, so `wasp` has `shot: "pl10"`: its spreads of three are PL-10 missiles. The Apache (`heli`) and the Little Bird have `shot: "hydra"`: Hydra 70 rockets, the Apache's in its spreads of three (an orb's hit box), the Little Bird's in its quick bursts (a dart's). The renderer (`drawRocket` in `render.js`, the looks in `LOOKS`: the sprite, its size, where its nozzle is) turns each along its flight and draws, all from sprites: a red-pink glow under it (so it reads as an enemy bullet on any ground, as the orbs do), the motor's flame and a white smoke trail that grows as it gets going (`rocketfire`, drawn in code), and the body itself (`pl10.png`, `hydra.png` from Blender, or their code drawings). A new look: a Blender sprite nose up, a code drawing in `sprites.js` and a line in `LOOKS`. The AC-130 (`brute`) has `shot: "gau23"`: its rings are 30 mm tracers. The F-35A (`jet`) has `shot: "gau22"`, the only one of these with a real gun: its single aimed shots are 25 mm tracer rounds (a `tracer` look, `drawTracer`: one glowing streak drawn in code, a white-hot head on an orange streak in the red-pink glow; light needs no Blender model).

**Propellers and rotors**: a unit's `props` in `ENEMIES` are its propellers, `[x, y, size]` on its sprite (nose down), drawn edge on as a blurred bar (sprite `prop`, drawn in code), flickering: the Shahed's one behind its tail, the AC-130's four in front of its engines. A helicopter's `rotor` is the size of its main rotor (of the 34-unit sprite), drawn on top and turning, with `blades: 5` or `8` the `rotor5` or `rotor8`, else the four-blade `rotor`, a big rotor turning slower than a small one (both drawn in code: tapered blades, each with a fainter blur behind it). A unit with `facing: "down"` always faces down the screen, at you, also when it backs away up the screen (the Mi-26: a body that big mustn't flip round in a frame). A helicopter's sprite has its rotor mast in the middle, the point it turns around, so its long tail needs a tall box (the Apache's is 24 × 42).

Every aircraft of Earth is a real one now. Not decided yet: the bosses (there's an idea for those). Open: whether the jet fighter should fly more (now it only takes off from army bases).

How each one is made: the steps in [Units from Blender](#units-from-blender). A script per aircraft named after it (`su57.py`) renders the sprite of its unit (`dart.png`). Proportions from the real aircraft's length and span, scaled so its length is about twice the hit radius `r`. From above, a type is told apart by its outline, so that's what each model gets right first: the wings, the tails, the engines and the nose.

**Before a store release:** real aircraft names and shapes can be protected by their makers (trademarks, and some license their aircraft to games). Check that before Ironwing leaves experimental, or keep the shapes and give them made-up names (only `intel.<id>` in `strings.js` changes).

### Earth's vehicles: real ones

*Built 2026-12-04.* After the aircraft, every vehicle of Earth became a real one, made in Blender with the same style sheet. As with the aircraft the enemy type keeps its id, numbers and behaviour; only the picture and the name in Intel change. Everything wears the army's markings (a red chevron), never a real army's.

| Unit (id) | Becomes | Script | Sprites | Notes |
|---|---|---|---|---|
| Tank (`tank`) | **M1A2 Abrams** | `abrams.py` | `tank` 28 × 26, `tankT` 40 × 16 | desert tan; the turret's cheeks, the bustle rack, the cupola's .50 and the CITV |
| SAM truck (`samtruck`) | **9K33 Osa** | `osa.py` | `samtruck` 30 × 22, `samtruckR`/`samtruckRE` 30 × 14 | the swimming 6 × 6; its turret carries four missiles (three just after a launch), the tracking and search radars |
| Armoured train (`loco`, `gunwagon`, `armorwagon`) | an armoured train after the Russian ones | `train.py` | `loco` 36 × 20 + `locoT` 26 × 12, `gunwagon` 32 × 18 + `gunwagonT` 30 × 12, `armorwagon` 32 × 18 | a shunter under armour plate with a ZU-23-2 on its hood, a flatcar with a BMP-2 turret behind an armoured wall, an armoured boxcar with gun slits; as wide as real cars on Europe's track (rails 5.4 units apart: 3.45 units a metre), short enough for the 34 units between cars |
| Gunboat (`gunboat`) | **Project 1204 Shmel** | `shmel.py` | `gunboat` 46 × 14 (was 34 × 16), `gunboatT` 28 × 10 | the river gunboat with a PT-76 tank turret on its bow; long and slim, so its box grew; the wake follows the sprite's length |
| Tunnel tank (`tunneltank`) | **Leopard 2A4** with a dozer blade | `leopard2.py` | `ttank` 32 × 26, `ttankT` 40 × 16 | NATO green in big blobs; the boxy turret, the blade's striped edge |
| Armed gondola (`gondola`) | an eight-seat cabin of a gondola lift | `gondola.py` | `gondola` 22 × 26 | the grip on the cable at the top of the sprite, as the code drawing has it; its gun stays the game's barrel |
| Hovercraft (`hover`) | **Griffon 2000TD** | `griffon.py` | `hover` 32 × 24, `hoverT` 20 × 10 | arctic grey-blue (white vanishes on the ice), the big ducted propeller across the back, a heavy machine gun on the cabin |
| Icebreaker (`icebreaker`) | **Project 23550** (Ivan Papanin class) | `papanin.py` | `icebreaker` 72 × 26, `icebreakerT` 30 × 10 (drawn twice) | red hull, white superstructure, helicopter deck; its two gun mounts drawn twice their real size, or they wouldn't show |

**Turrets turn on their own.** A vehicle's gun used to be the small `barrel` sprite over a ring in the hull drawing. Now each vehicle with a gun has a turret sprite (`<shape>T`, the Osa's launcher `samtruckR`), its ring in the middle of the picture: the whole turret turns to the ship, gun and all. `TURRETS` in `render.js` says where each ring is (units ahead of the hull's middle, along its heading; two for the icebreaker), matching the models; `vehicle()` and `turret()` draw them. The code drawings were split the same way (`turretOf` in `sprites.js`), so they look as before with the Blender switch off. Vehicles and turrets have a soft shadow just below and to the right (`drop()`), which sets them on the ground and lifts a turret off its hull.

**Scale.** Each vehicle has its own scale (the tanks 3.3 units a metre, the train 3.45, the gunboat 1.6, the icebreaker 0.62), so every one fills about the box of its code drawing and its hit radius; within one picture the proportions are real.

The note on real names before a store release ([Earth's aircraft](#earths-aircraft-real-ones-plan)) holds for the vehicles too: only `intel.<id>` in `strings.js` would change.

**What the vehicles taught:** a desert-tan tank on sand reads by its outline and the shadow, not its colour; flat-shaded ends on cylinders (hatches, cupolas) — smooth ones look like balls from above (`cyl` in kit.py now does this); a white machine vanishes on the North Pole's ice, so arctic grey-blue; small guns on big ships have to be drawn larger than real.

### Earth's buildings: real ones

*Built 2026-12-04.* After the aircraft and the vehicles, every building of Earth was made in Blender with the same style sheet, after real ones where there is a real type. As before the enemy type keeps its id, numbers and behaviour; only the picture changes, and the name in Intel where the building is a real type (the ZU-23-2, the P-37). Wrecks and craters stay drawn in code (`decals.js`).

| Unit (id) | Becomes | Script | Sprites | Notes |
|---|---|---|---|---|
| Gun nest (`turret`) | **ZU-23-2** in a ring of sandbags | `zu23.py` | `turret` 30 × 30, `turretT` 40 × 14 | two courses of sandbags with a way in at the back, the gun's three-legged carriage, crates; what turns: the twin barrels, ammunition boxes, seats and sight. The gun is drawn 1.4 times its real size or its barrels would be a few pixels |
| Bunker (`bunker`) | a concrete pillbox with a **BTR-80** turret | `bunker.py` | `bunker` 38 × 38, `bunkerT` 36 × 14 | thick chamfered roof with a loophole in each wall, earth banked against it, the blast wall before the door; the turret (cone, KPVT and PKT, sight) drawn 1.4 times its size. Armies put old armoured-car turrets on concrete like this along their borders |
| SAM site (`sam`), double SAM site (`sam2`) | fixed launch positions for the army's **9M33** | `sam.py` | `sam` 30 × 30, `sam2` 32 × 32, `samrack`/`samrackE` 26 × 10, `samrack2`/`samrack2E` 26 × 16 | a round pad in sandbags, and a square pad behind precast walls with yellow corners; the launcher turns on a pedestal, the missiles half again their real size, as on the Osa |
| Base radar (`radar`) | **P-37** surveillance radar | `p37.py` | `radar` 26 × 26, `dish` 30 × 14 | the wide mesh reflector curved across and leaning back, its truss, the feed horns with the red light; under it the turntable, cabinets, a generator and their cables |
| Fuel tank (`fueltank`) | a jet-fuel storage tank | `fueltank.py` | `fueltank` 22 × 22 | low cone roof with its seams, yellow handrail, the stair up the side, the red band; pale grey so it is easy to find |
| Hangar (`hangar`) | a **hardened aircraft shelter** | `shelter.py` | `hangar` 38 × 42 | a concrete arch cast in sections, in big blobs of camouflage; the headwall, two sliding doors and the striped sill at the doors' end (the bottom of the sprite, as before), the exhaust vent and its blast deflector at the back; no marking |
| Radar post (`radarpost`) | a mountain-top radar station | `radarpost.py` | `radarpost` 30 × 30, `radardish` 30 × 26 | an eight-sided platform with its railing, the equipment hut with a warning light, the stair down; a deep round dish tilted to the sky on its arm, the feed on three struts |

**The gun nest and the bunker turn like the vehicles.** Their guns used to be the `barrel` sprite stamped over the building; now each has a turret sprite, its pivot in the middle, in `TURRETS` in `render.js` (`turret: ["turretT", 0]`, `bunker: ["bunkerT", 0]`) and drawn by `turret()`, with its small shadow. The code drawings were split the same way (`turretOf`), so they look as before with the Blender switch off. `MUZZLES` has the muzzles measured on the new guns. Their rounds got looks of their own: `zu23n` (the ZU-23-2's tracers, hidden for the first 14 units, the length of the drawn-larger barrels) and `kpvt` (the BTR-80's 14.5 mm), in `shot` in `ENEMIES`; only the look changes.

**The SAM launchers** keep the game's way of turning them: the sprite's middle is 3 units ahead of the pad's middle (`drawSam`), so `sam.py` builds the launcher with its pivot 3 units behind the middle of its sprite (`BACK`).

**Kit:** `sandbag()` (a soft brick, flat on top and round at the edges: the first try with a subdivided cube looked like a ring of eggs) and `sandbag_ring()`.

**What the buildings taught:** everything inside a ring of sandbags needs a floor, or the outline is drawn round the inside of the ring too; spots on concrete must be large and faint, or the roof turns to noise; a radar's feed must be smaller and darker than its reflector, or the feed is what you see; a building's parts must stay inside its sprite's box with the outline (0.8 units) around them, so a stair or a pipe that runs off the edge gets cut straight.

### The zeppelin

*Built 2026-12-04.* Europe's own aircraft: a rigid airship that drifts slowly down the screen and keeps firing broadsides from the cannons along its flanks. Made in Blender like the other units, but not after one real type: the hull is after the big rigid airships of the 1930s (6 to 1), armed as the army's.

| What | Where | Notes |
|---|---|---|
| The model | `blender/ironwing/zeppelin.py`, `zeppelin.blend` | 138 units long, 24 across: a 28-sided hull (the girders), the rings showing faintly through warm grey fabric, a cross of fins at the tail (red tips), a gun deck along each flank with four casemates whose cannons point straight out, two engine cars on struts aft, a machine-gun platform on top of the nose, the army's red chevron and a red band. Renders `sprites/zeppelin.png`, 54 × 146 units, at 10 pixels a unit instead of 20 (Intel's close up never needs more for a unit this big): 50 KB. Its two pusher propellers are the game's (`props`) |
| The unit | `ENEMIES.zeppelin` in `config.js` | 130 hp, 95 credits, `facing: "down"` (always nose down, as the Mi-26), guns `broadside` (40 mm tracers, look `l70`) and `aimed` (look `pkm`) |
| Its hit box | `long` in `ENEMIES`, `dist2` in `engine.js` | a capsule: `r` 13 round a line 56 units either side of its middle, so its nose and tail can be hit and the air beside them can't. Shots, ramming, flak, the bot's caution and the targets on the screen all use it |
| Where its guns are | `from` in `ENEMIES` | a gun can fire from a place on the sprite (nose down) instead of the middle: the machine gun from its nose platform |
| Broadsides | `PATTERNS.broadside`, type `broadside` in `patterns.js` | the four `ports` (units along the hull from the middle, bow first) fire one after the other, 0.11 s apart, each one shot out of both flanks (`side`: 19 units out, where the model's muzzles are), angled 0.3 rad down, swung ± 0.12 from one volley to the next; every 2.6 s (a level's `fire` makes it more often). Easy fires three ports. Straight below it you're safe from them, not from the machine gun |
| Its path | `drift` in `paths.js` | 32 units a second (about as fast as the ground goes by), drifting 36 units sideways: about 25 s on the screen, coming in and going out with its whole length off it |
| Blocks | `zeppelin`, `zeppelin-escort` (from threat 4, with Little Birds and Darts) in `blocks.js` | Europe only, in the air; about half of Europe's generated levels have one (21 of the first 40; the first at Europe 2) |
| Drawing | `drawAir` and `broadside` in `render.js` | muzzle flashes at the port that fired, out of both flanks; a hit lights up the whole hull, softly; the health bar over its tail. The code drawing (`zeppelin` in `sprites.js`) with the Blender switch off |
| Going down | `killEnemy` in `engine.js` | five explosions along its length |
| Intel | `intel.js`, `strings.js` | Europe's first aircraft; Intel now builds sprites up to 150 units (`BIG` in `specimen.js`), and the close up draws a long unit's hit box as a capsule |

**Balance:** the autopilot, with a ship as strong as the level, cleared ten of Europe's levels with zeppelins twice each, as it does without them, and shot down 25 of the 28; it was hit about 1.3 times a level instead of 0.2. A real danger, not a wall. Because some of Europe's budget now goes to zeppelins, a train or gunboats show up in 19 of the first 39 generated levels instead of 20; `europe.test.mjs` now asks for at least 17 with a train or boats and 25 with any of Europe's own (29 have one).

**Test:** `zeppelin.test.mjs`: Europe only and in the air, the capsule, broadsides from the ports out of both flanks, bow to stern, the machine gun from the nose, the drift (in with its whole length above the screen, out below, about 25 s), five explosions and its pay.

**Open:** "Zeppelin" is a name of a real maker too: check it with the other real names before a store release ([Earth's aircraft](#earths-aircraft-real-ones-plan)), or call it an airship. Playtest on a phone whether its broadsides read against Europe's fields and how it feels to slip past it.

### Ammunition: real ones (experiment)

*Built 2026-12-04, as an experiment.* The bullets and rockets were drawn before the units came from Blender: every enemy fired the same pink orbs and violet darts, and your ship fired cyan dashes and pellets. Now that the units are real, what they fire follows the real weapon. As with the units, only the look changes: every bullet keeps its pattern's hit box and damage (`kind`), and the engine makes no new random draws, so levels, the autopilot and every test play out exactly as before.

**Enemy fire.** Every armed unit of Earth has a `shot` in `ENEMIES` (a list for a unit whose guns differ), drawn by `LOOKS` in `render.js`:

| Unit | Real weapon | Look |
|---|---|---|
| Su-57 (`dart`) | GSh-30-1, 30 mm | `gsh30`: cannon tracer, muzzle flash at the nose |
| Mi-26 (`warden`) | 23 mm gun pods (its spiral), S-8 rockets (its aimed spreads) | `gsh23` tracers, `s8` rockets (Blender) |
| M1A2 Abrams (`tank`), Leopard 2A4 (`tunneltank`) | 120 mm smoothbore | `m256`, `rh120`: a long white-hot streak, a big muzzle flash with side jets |
| Shmel (`gunboat`), Project 23550 (`icebreaker`) | 76 mm (PT-76's D-56T, AK-176MA) | `d56t`, `ak176`: a fat bright shell tracer |
| Armoured train: loco, gun wagon | ZU-23-2, the BMP-2's 2A42 30 mm | `zu23`, `2a42`: cannon tracers |
| Gun turret (`turret`), bunker, gondola | 23 mm cannon, machine guns | `zu23`, `pkm` |
| Griffon (`hover`) | 12.7 mm machine gun | `m2`: a thin short tracer |
| F-35A, AC-130, J-20, Apache, Little Bird | (unchanged) | `gau22`, `gau23`, `pl10`, `hydra` |
| SAM sites, Osa | 9M33 | the missile itself (`emissile`) now from Blender |

Tracers come in four calibres, all drawn in code (`tracerOf` in `sprites.js`; light needs no model): `tracerS` (machine guns), `tracer` (23 to 30 mm), `tracerM` (76 mm), `tracerL` (120 mm). Each has a red-pink glow **and a dark rim** like the orbs, because without the rim the first try faded into the Sahara's sand (pillar 2). A look's `hide` leaves the first units of a round's flight undrawn: bullets start at the vehicle's middle, and a tank's gun is 19 units long, so without it the round would show over the turret.

**Muzzle flashes.** A gun remembers when it last fired (`g.shot` in `patterns.js`, the world's time; nothing else reads it). For 0.07 s after a volley the renderer draws a flash (`muzzle`: a white core, a tongue of flame and two side jets) at the gun's muzzle: `MUZZLES` in `render.js` says how far that is from a turret's ring (measured on the Blender turret sprites) and how big the flash is; aircraft give a point on their sprite instead.

**Your ship's fire.** Your ship is our own design, so its weapons are generic real ones in its own colours (white, steel, its orange band), and they never glow red-pink, so they can't be taken for enemy fire:

- **Rounds** (needle, fan, twin, wing guns, gun pod, hunter pod): a white head on a pale cool streak, every one turned along its flight (the fan's and the hunter's were round pellets).
- **Seekers and the swarm**: a heat-seeking missile from Blender (`seeker.py`), the swarm's drawn at 0.7, with the motor's flame and a smoke trail that grows as it speeds up (`SHOTS` and `drawOwnRocket` in `render.js`).
- **Rockets**: an unguided 70 mm rocket from Blender (`rocket.py`), with flame and smoke.
- **Flak**: the shell is a warm spark on a pale streak (its fuse); the burst is a short fireball (fx kind 3) and three black puffs that hang a moment and drift (`flakBurst` in `engine.js`, placed without the world's dice).

All smoke (explosions too) is now a soft puff (sprite `puff`) instead of a flat disc.

**Still open:** the bosses' fire (they're still made-up machines), the lance, arc gun and specials (energy weapons, not ammunition), and whether the experiment stays: compare it on a phone, especially that enemy fire still reads on every region's ground with many bullets on the screen.

### The ground in the units' style (plan)

*Planned 2026-12-04.* Every unit and building now looks like a small rendered model, but the ground under them is still flat vector drawing, and next to the units that shows. The Mountains already fit (shaded from a height field with the units' light); the Sahara, the army bases and the North Pole don't yet: the sand's 16-unit tiles show as a checkerboard, dunes are outlined arcs that look like ripples on water, and a base is a grey rectangle with a grid on it, its buildings standing on it like stickers.

**What it may cost.** The ground is painted once per 256-unit strip into a cached canvas (`render/background.js`), and a frame only draws about three strips. So a richer ground costs nothing per frame; it costs a little more once every few seconds, when a strip is painted (the next one ahead of time). The limits:

1. **Download:** the game is about 2.6 MB of its 3 MB budget (sprites 1.9 MB). No big painted pictures: small tileable textures and small stamps only, about 0.3–0.5 MB for all of Earth.
2. **Paint time per strip:** measured before and after (`?ground=…` in a phone-sized browser), so a strip never causes a hitch.
3. **Readability first** (pillar 2): the ground stays calmer than what you shoot and what shoots at you: muted colours, low contrast, detail smaller than a bullet. The enemies on a base must still be the first thing you see.

**Three tools, from cheap to rich:**

- **A. Better painting in code** (0 KB): dunes shaded from a height field like the Mountains, the sand's tiles broken up by noise, a canyon with depth.
- **B. Textures from Blender** (about 20–60 KB each): a few tileable materials rendered with the units' light at 4 pixels a unit (concrete, asphalt, gravel; later sand, snow, ice), used as pattern fills by the painters instead of flat colours.
- **C. Stamps from Blender:** small props rendered from above with their shadow baked in, drawn into the strip once: decoration, not enemies, so they cost nothing per frame and can't be shot. Rocks, palms and wrecks; on bases barriers, watchtowers, trucks, containers, tents.

The Blender switch in the menu drawer covers the ground too: off, the ground is the code drawing as before (also what's drawn when a texture fails to load).

**Steps:**

1. **The army base in the Sahara**, with B and C: textured concrete, asphalt and gravel instead of flat fills and grid lines; sand drifting over its edges, so it lies in the desert; HESCO barriers with watchtowers at the corners and a gatehouse instead of the thin fence; earth walls around the fuel tanks; life on the apron as decoration (trucks, a fuel bowser, containers, tents, barracks, a control tower and windsock by the runway); runway lights. Everything placed from `baseLayout()`, so bases still differ and the pads and the things on them line up. Screenshots before and after against the same level (The Furnace).
2. **The Sahara's ground** (A, then B): dunes, sand, rocks and scrub as stamps, the canyon and mesas with depth.
3. **The North Pole** (B: snow and ice), then Europe and the Mountains only where they look out of place next to the others.

#### As built (2026-12-04): the army base

Step 1 is built. The base got a layout of its own besides the new art. It used to be one big square of concrete with a grid on it and the units scattered over it. Now it's laid out like a real air base: concrete only where aircraft move (a band along the runway, a lane to each hangar's doors, the radar's pad), everything else packed gravel with roads, and the barracks, tents, motor pool and stores standing on the gravel along the roads.

| File | What it is |
|---|---|
| `blender/ironwing/ground.py` | The textures: `concrete` (128 units, slabs of 32 with faint joints, blotches, stains, a few hairline cracks), `asphalt` (64: fine aggregate, patches, sealed cracks), `gravel` (64: dust with 380 small stones that cast tiny shadows). The noises come from `tile_noise` in kit.py: the field position put on a flat torus in four dimensions, so they repeat without a seam; slabs and stones at a tile's edge are built again one tile over. WebP, 2–5 KB each |
| `blender/ironwing/basedecor.py`, `basedecor.blend` | The stamps, rendered at `GPX` = 4 pixels a unit with their shadow: `hescoH`/`hescoV` (four HESCO baskets, along an end and along a side), `tower` (watchtower), `gatehouse`, `berm` (the earth wall round the fuel tanks, open towards the gate), `truck` (after the Ural-4320), `bowser`, `jeep` (after the UAZ-469), `contR`/`contS` (containers), `tent`, `barracks`, `ctower` (control tower), `windsock`, `crates`, `net` (a lorry under a camouflage net). PNG with a palette, 1–4 KB each. About 2 units a metre |
| `blender/ironwing/kit.py` | New for the ground: `tile_noise`, node helpers (`math_node`, `ramp_node`, `mix_node`, `toned` with `obj_color`: one material, a different shade per slab or stone), `render_texture` and `render_stamp`. A stamp is rendered twice, alone and over a shadow catcher; the shadow is taken from the second, made dark brown at `STAMP_SHADOW` (0.55, about the units' drop shadows) and put under the first, without the catcher's faint haze. No outline: the ground's things stay calmer than the units |
| `games/ironwing/sprites/ground/` | What they render, 84 KB in all. Listed in `GROUND_ART` in `sprites.js`, loaded with the units' sprites; `groundArt(name)` gives a picture while the Blender switch is on |
| `src/render/regions/armybase.js` | The base with the art. `plan()` works out once per base where everything goes, from `baseLayout()`: the concrete, the roads, and every stamp, each kept off the runway, the taxiway and the roads and clear of everything that stands on the base (`CLEAR`, by type), and of each other. Candidates are tried in order, so a small base gets fewer things, never things on top of each other. The painter fills with the textures as patterns lined up with the map (so they join across strips), paints the markings, runway lights (green at the near end, red at the far one) and the region's ground drifting over the edges, then the stamps, far ones first |

**The Blender switch** covers the ground: off (or while the textures haven't loaded) the base is the code drawing as before (`paintArmyBase` in common.js). `Terrain` repaints its strips when the switch changes or a picture comes in late (`artVersion()`). The Sahara's small `base` feature gets the concrete texture and stamps for its buildings too.

**Cost:** a base strip still takes about 10 ms to paint with the CPU slowed four times (11 ms before); nothing per frame. The game grew by 84 KB.

**Each region** passes its own ground's colour for the drift (`paintArmyBase(..., drift)`). The gravel, the baskets and the earth walls are the desert's in every region for now: in Europe that passes, on the North Pole's ice it looks out of place. Snowy versions belong to step 3.

**Test:** `bases.test.mjs` places the decoration on 144 shapes of base (every width, length, side and number of things on it) and checks that nothing lands on the runway, a road or a unit, that the tanks are inside their wall and the gate is open, and that even the smallest base has its gatehouse, control tower, barracks, lorries, tents and a watchtower.

**What the base taught:** a joint between slabs has to be almost the slab's colour, or the apron turns into a grid again; a large plain area needs a layout more than it needs detail (the gravel and the roads did more than any prop); the shadow catcher leaves a faint haze over the whole picture, which shows as a box on the ground unless it's taken out.

### The hub's card

*Built 2026-12-04.* Ironwing's card in the hub is a still from the game: `games/ironwing/cover.webp` (1080 × 540, 50 KB), under two dark gradients so the card's text stays readable (`.g-iron` in the hub's `index.html`). It shows the whole width of the field, 360 × 180 units, so a phone sees it about as big as in the game.

`npm run ironwing:cover` (`scripts/ironwing-cover.mjs`) stages the scene in a headless browser with the real engine and renderer: Europe 13's army base on its own, a zeppelin timed to drift over it, more Little Birds and Darts than the level has, and a ship with seekers, rockets, hunter pods and the swarm. The staging is the only thing made up: the zeppelin is kept alive and its hull not lit up by every hit, the ship is held beside its nose, a SAM missile comes in from off the picture every 1.1 s, the swarm goes off every 2.4 s, and coins are left out. The world's seed is fixed and the scene is stepped frame by frame, so a run gives the same pictures every time. It writes 48 candidates, 0.1 s apart, cropped round the zeppelin, into `test-results/ironwing-cover/` with a `sheet.html` to look through; `--pick <n>` makes candidate n the cover (now 45: the swarm fanning out, both broadsides, helicopters, a missile trailing smoke, jets on the apron).

**Rerun it** when the art changes (new sprites, the ground, the zeppelin), and look whether 45 is still the best. A change to the engine, the bot or the level generator moves the scene: then look through the sheet again.

## Sound and music

Sound effects are made in code with WebAudio, like the other games. Music is an open question: a small music generator in code (a pattern player with a few synth voices) fits the 90s style and the repo, or a few short CC0 or self-made tracks as files.

## How it would be built

### Technology

- **Plain 2D canvas, no three.js.** The same setup as Wallbreaker and Starflip: ES modules, a fixed-step engine, and the drawing kept apart from the rules.
- **Portrait**, with a fixed logical playfield (for example 360 × 640 units) scaled to the screen. On wider screens the edges show the hangar frame, not more playfield, so everyone sees the same field.
- **Fixed step at 60 Hz** for movement, firing and hits. Rendering follows the screen up to 60 fps. Nothing runs in menus, while paused or in the background.
- **Object pools** for bullets, enemies and particles. No new objects per frame.
- **Hits:** circles against circles, with a uniform grid so every bullet checks only nearby enemies. The player's hitbox is a small dot in the middle of the ship, shown as a dot on screen.
- **Drawing:** `drawImage` from one sprite atlas per sector, background strips cached. If canvas 2D turns out too slow on a mid-range phone with many bullets, switch only the renderer to WebGL with instanced quads. The rules stay the same.
- **Seeds:** arcade levels and the daily come from a seed (its own seeded random function, frozen once released).

### Performance budget (to check on a real phone in M0)

| | Budget |
|---|---|
| Bullets on screen | 500 |
| Enemies on screen | 80 |
| Particles | 400 |
| Simulation per frame | ≤ 4 ms on a mid-range phone |
| Frame rate | 60 fps; never below 30 |
| Download | the game folder ≤ 3 MB including sprites |

### Folder layout (proposal)

```
games/ironwing/
  index.html, style.css, strings.js, game.js   the shell: loop, screens, saving
  src/config.js        every number: weapons per level, generator, shield, prices, difficulty
  src/engine.js        the fixed-step world: ship, enemies, bullets, pickups, hits
  src/weapons.js       weapon patterns per level
  src/patterns.js      enemy bullet patterns
  src/paths.js         movement paths for formations
  src/levels/          one file per level (map + wave script), plus index.js for the campaign order
  src/shop.js          buying, selling, upgrading
  src/render/          sprites.js (atlas), background.js (tiles, parallax), fx.js, hud.js
  src/ui/              controls.js (drag, keys, gamepad), hangar.js, map.js
  src/audio.js
  sprites/             the sprite sheets
blender/ironwing/      build and render scripts per ship
tests/ironwing/        rules tests in Node, e2e in a phone browser in portrait
```

### Saving

Under `ironwing.v1`: campaign progress, credits, the ship (parts and levels), arcade best scores, daily results, settings, the level selector's choices. Saved at the start of every level and in the hangar.

### Tests

- **Node:** every level script is valid (known enemies, paths and patterns, events in order); every weapon's damage per second stays within the curve for its price; buying and selling keeps credits right; a simple autopilot finishes the first level with the starting ship, so the start is never too hard.
- **Phone browser, portrait:** the game starts, a level runs to the boss, the hangar works, saving and loading work, no errors. Both languages.

## Controls (portrait)

- **Fly:** drag anywhere on the screen. The ship moves by the same distance as your finger (relative, with a setting for speed), so your thumb never has to cover the ship.
- **Fire:** automatic.
- **Special:** a button in a bottom corner, or a double tap.
- **Lift your finger:** the game pauses (a setting, on by default).
- **Keyboard and gamepad:** arrows or WASD to fly, space for the special, Esc to pause.

## How it fits the mission

| The mission says | Here that means |
|---|---|
| No ads, no pay-to-win | Every part is bought with credits earned by playing. Nothing is for sale. |
| No dark patterns | No energy, no timers, no lives that refill over time. Retry a level as often as you like. Selling a part gives back its full price, so a wrong choice is never permanent. |
| Works offline | Levels, sprites and sounds ship with the app. The daily comes from the date. |
| Age rating | Ships and machines only, no people shown. Cartoon violence against vehicles; answer the IARC questionnaire honestly. |

## Milestones

| # | Milestone | What gets built | Done when |
|---|---|---|---|
| **M0** | **Grey box** | one level with shapes in code, drag controls, one front gun, three enemy types, two bullet patterns, ground turrets, a simple boss, hits and hull, the debug overlay | **dodging and shooting is already fun with shapes**, and it holds 60 fps with 500 bullets on your phone |
| **M1** | **The ship** | all slots, the generator and energy, the shield, six weapons with levels, the hangar shop, credits, power-ups | **choosing in the shop makes the next level play differently** |
| **M2** | **The first region (Sahara)** | five levels with maps and scripts, a mini-boss and a boss, explosions, sounds, the map, saving (built; the Blender sprites moved to the Art track) | five levels you want to finish, with a ship you are proud of |
| **M3** | **Worlds and endless regions** | steps W1–W4: worlds and regions, the level selector, regions in the ground renderer, Europe's ground, the level generator, threat and power, checkpoints | you can pick any region, and the desert goes on without end |
| **M4** | **Earth** | steps W5–W9: SAM sites, army bases, Europe, Mountains, North Pole | Earth is a campaign of its own |
| **M5** | **Space** | steps W10–W11: the climb, Low orbit, the Moon, the Asteroid belt; tiers and more ships | Space plays differently from Earth, with a ship that kept growing |
| **M6** | **Campaign and polish** | arcade and daily, difficulty and assist settings, music, menus in the game's own style, balance from playtests; on the hub as **Prototype** | testers finish the campaign and play arcade afterwards |
| **Art** | **Sprites** | Blender sprites for ships, enemies and buildings, any time alongside the others | the game looks like small rendered models |
| **Later** | **The Unknown** | the third world | |

## Risks

| Risk | What we do about it |
|---|---|
| **Your thumb covers the action** | relative dragging; tested on a real phone in M0 |
| **Bullets are hard to read** on a small screen | enemy bullets in their own colours with a dark outline, never the same colours as the background; the player's shots kept faint |
| **Canvas 2D too slow** with many bullets | object pools and an atlas from the start; renderer can move to WebGL without touching the rules |
| **The shop is unbalanced** (one weapon is always best) | every weapon in `config.js`, damage per second per energy checked by a test, playtests in M1 |
| **Art takes a long time** | shapes in code until M2; Blender scripts so new ships are quick to make |
| **Looks like a copy** of the game it's inspired by | our own name, ships, weapons, enemies, story and look; no names, terms or designs from that game |

## Open questions

- **The name.** "Ironwing" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Music:** made in code or as files?
- **Story:** a short story between sectors (text and pictures), or none at all?
- **Pause when the finger is lifted:** on by default, or slow motion instead?
- **Two players** on one device (two thumbs, two ships)? Probably not on a phone.
- **The numbers of the threat curve:** first numbers are in (×1.08 a level, regions start at 1.25 × their gate boss, pay at threat^0.7); they need playtests on a phone. The later regions start very high (North Pole 18, Low orbit 45): fine while parts go to level 50, but check that the jump from one region to the next doesn't feel like a wall.
- **One star to clear a generated level:** without it, surviving alone would open the next level at any threat. Keep it, or count a level as cleared when you survive, like the hand-made ones?
- **Checkpoints:** every finished level can be replayed from the map, so there's no separate checkpoint button. Enough, or should the map jump to the last boss?
- **Snow and your own shots:** the snowflakes are small and white, like the needle gun's shots. Enemy bullets stay clear, but check on a phone that your own fire still reads.
- **The level selector for players:** a test tool only, or later a "free flight" mode for regions you have reached?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-27 | Idea stored: a vertical scrolling shooter in portrait on plain 2D canvas, with a ship shop between levels (front and rear guns, side pods, a generator that powers everything, a shield). Sprites rendered in Blender later; shapes in code first. Nothing built; M0 (grey box) is the first step when work starts. |
| 2026-11-27 | M0 and M1 built: the engine, six levels of sector 1 with a route choice, three bosses, all parts and the hangar, sounds, saving, tests. Experimental (left out of release builds) until M3. Credits picked up are always kept, also when the hull is destroyed, so a player who is stuck can always buy their way forward. The ground is drawn in code from a few features per level and the seed, not from tile maps; tile maps can come with the Blender art. Music stays open. |
| 2026-11-28 | Plan for three worlds instead of four sectors: Earth (Sahara, Europe, Mountains, North Pole), Space (Low orbit, the Moon, the Asteroid belt) and the Unknown (later). New: SAM sites with missiles and smoke, army bases as set pieces, a level selector for testing. All of it is drawn in code first; the Blender sprites are a separate track that can happen any time, also from a cloud session. |
| 2026-11-28 | Regions are endless (proposal): after the six hand-made desert levels, levels come from a generator made of hand-made blocks, the same for a given region, number and seed. Each region starts at its own threat and gets harder the deeper you go; the ship's power and the level's threat show on the map; pay grows with threat; a boss and a checkpoint every fifth level; blueprints that only drop in one region; part levels past 10, tiers and more ships later; enemy bullets capped for readability. Steps W1–W11. |
| 2026-11-28 | A region opens by beating its gate boss in the region before; the next region starts a bit above the power that boss needs, so finishing it takes growing the ship. Blueprints drop from bosses only. Threat rises without end and faster deeper down, so you fall behind deep in a region and move on; the balance is tuned in W4. |
| 2026-11-28 | W2–W5 built (by three builders in parallel, then merged): a ground painter per region and Europe's ground; levels generated from 37 hand-made blocks, the Sahara endless after The Furnace and Europe playable; threat ×1.08 a level, regions starting at 1.25 × their gate boss, a bullet cap at threat 3.4 with harder hits past it, pay at threat^0.7; ship power with the start ship at 1; parts up to level 50; a generated level needs one star to count as cleared; SAM sites and missiles; wrecks and craters that stay. |
| 2026-11-28 | W6–W9 built (four builders in parallel, then merged): army bases, Europe's train, gunboats and the Bulwark, the Mountains with tunnels, cableways, radar posts and the dam, the North Pole with ice, snow, icebreakers and the submarine; missions take the place of one generated level and keep its id; a region's own bosses come first; blueprints, one per boss level beaten for the first time. Earth is complete. |
| 2026-12-03 | Ironwing is public: taken out of `EXPERIMENTAL` in `scripts/build.mjs`, so it is in release builds (website and app) with its hub card, marked as a prototype. This is earlier than the planned M3. The level selector and Intel without rules stay for now. Still to do before a store release: check the real aircraft names and shapes, and the name. |
| 2026-11-28 | W1 built: levels carry `world` and `region` instead of `sector`; the level selector and test flights (saving nothing), with "can't be hit" as its own option next to the full ship; links straight into a test flight. |
| 2026-11-28 | Earth's aircraft become real aircraft, one at a time (see [the plan](#earths-aircraft-real-ones-plan)): fifth generation (Su-57, J-20, F-22, F-35A), sixth (F-47, GCAP) and two helicopters (AH-64 Apache, AH-6 Little Bird with rocket pods). The Dart is the first: now a Su-57, in grey-blue camouflage with the army's red chevrons. Bosses stay as they are for now. |
| 2026-11-28 | The first Blender unit: the jet fighter, with the style sheet (`blender/ironwing/kit.py`) and the PNG loading in `sprites.js`. It came before the SAM site, the tank and the hangar. A switch in the menu drawer shows the code drawings again, for comparing in Intel. Markings are the army's own (red chevrons), no real national insignia. |
| 2026-11-28 | Intel, a unit manual in the game (buttons, no URL parameters): chapters per region, a page per unit with a moving picture close up and at real size, and Watch it fly, a live flight with only that unit. It's for players, and it's where new Blender art gets checked. Rules (chapters open with their region, units you haven't met as shapes) come later; `save.seen` is recorded from the start. Blender art starts with units and buildings: a style sheet, then the SAM site, the tank and the hangar. |
| 2026-11-29 | Every aircraft gets its real name in Intel: J-20 (Wasp), Shahed-136 (Drone), F-22 (Diver), AC-130 (Brute), Mi-26 (Warden), F-35A (jet fighter), AH-64 Apache (helicopter), next to the Su-57. The Little Bird (AH-6) is a new unit, in pairs, drawn in code until its Blender model. Ids stay, so levels and saves don't change. |
| 2026-11-29 | The J-20 made in Blender (`j20.py`, `sprites/wasp.png`), and what it fires: PL-10 missiles (`pl10.py`) with a flame, a smoke trail and a red glow, instead of round bullets. A unit's `shot` in config.js sets its bullet's look; the hit box and damage stay an orb's. |
| 2026-11-29 | The Shahed-136 made in Blender (`shahed.py`, `sprites/drone.png`). The Drone stops spinning and points where it flies, with a blurred pusher propeller behind it (`prop` in config.js). |
| 2026-11-29 | The F-22 made in Blender (`f22.py`, `sprites/diver.png`). The Diver fires nothing, so there's no projectile to go with it. |
| 2026-11-29 | The AH-64 Apache and the AH-6 Little Bird made in Blender (`ah64.py`, `ah6.py`), and what they fire: Hydra 70 rockets (`hydra.py`). A unit's `shot` is now only the look of its bullets (`look`), the hit box stays its pattern's. Rotors drawn with tapered, blurred blades; the Little Bird's has five. |
| 2026-11-29 | The F-35A made in Blender (`f35a.py`, `sprites/jet.png`), in the place of the made-up jet (`jet.py` removed). Its single shots are now 25 mm cannon tracers (`shot: "gau22"`, drawn in code). |
| 2026-11-29 | The AC-130 and the Mi-26 made in Blender (`ac130.py`, `mi26.py`): every aircraft of Earth is a real one. The AC-130's rings are 30 mm tracers and its four propellers turn (`props`, which replaces the Shahed's `prop`). The Mi-26 stops spinning: it faces you under its own eight-blade rotor (`facing: "down"`, `rotor8`). |
| 2026-12-04 | Intel gets a second part, Weapons: every gun, pod and special with a live firing range (the real engine, only that weapon, any level 1–50, the level changing in the same flight), its numbers and costs per level, a chart of its strength per level, and Fly it. For working on the weapons: what an upgrade adds, seen and measured. Also from the hangar (Try it) and the menu drawer. |
| 2026-12-04 | Earth's vehicles made in Blender after real ones: the M1A2 Abrams (tank), 9K33 Osa (SAM truck), an armoured train (shunter, BMP-2 gun car, armoured boxcar), the Shmel gunboat, the Leopard 2A4 with a dozer blade (tunnel tank), a gondola-lift cabin, the Griffon 2000TD (hovercraft) and the Project 23550 icebreaker. Turrets are sprites of their own that turn with the gun (`TURRETS` in render.js); vehicles get a small drop shadow. Intel names the real ones. |
| 2026-12-04 | The rear gun becomes a secondary weapon that fires ahead: little ever came from behind, so a rear gun rarely had anything to shoot. The slot is `second` (was `rear`); its guns are wing guns (was the tail gun), rockets (was the side sweep) and flak, now bursting ahead. Prices and levels stay, so an old save's rear gun turns into its new one at the same worth (`cleanShip`). Each is still about half a front gun on one target. Flak's bursts hit groups, so the ship's power counts flak × 2 (`splash`), or generated levels would be too easy for a flak ship (the calibration test caught this). Divers still come from behind; once past you, every gun reaches them. |
| 2026-12-04 | Ammunition after the real weapons (an experiment, see [Ammunition](#ammunition-real-ones-experiment)): every armed unit of Earth fires its real weapon's rounds (tracers by calibre, 76 mm and 120 mm shells, the Mi-26's S-8 rockets) with muzzle flashes at the barrel; the 9M33, your missiles and your rockets made in Blender; your rounds turned along their flight; flak bursts as a fireball and black puffs. Only the look changes: hit boxes, damage and the world's dice stay, so every test plays out as before. |
| 2026-12-04 | The ground in the units' style (plan, see [the section](#the-ground-in-the-units-style-plan)): textures and stamps from Blender, painted into the ground's strips once, so nothing costs more per frame; the ground stays calmer than the units. The army base first: concrete only where aircraft move and gravel with roads elsewhere, a HESCO wall with watchtowers, an earth wall round the fuel tanks, barracks, tents, a motor pool, stores and a control tower as decoration. Then the Sahara's ground, then the North Pole. |
| 2026-12-04 | Earth's buildings made in Blender after real ones: a ZU-23-2 in sandbags (gun nest), a concrete pillbox with a BTR-80 turret (bunker), fixed 9M33 launch positions (both SAM sites), the P-37 (base radar), a fuel tank, a hardened aircraft shelter (hangar) and a mountain radar post. The gun nest's and the bunker's guns are turret sprites now (`TURRETS`), with their own tracer looks (`zu23n`, `kpvt`); Intel names the ZU-23-2 and the P-37. Wrecks stay drawn in code. |
