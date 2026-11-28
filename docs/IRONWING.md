# Ironwing

*Working title.* A vertical scrolling shooter for phones, played in portrait. You fly one ship through short levels full of enemy waves, ground turrets and a boss at the end. Between levels you spend what you earned in a shop and build up your ship: guns at the front and back, side pods, a generator that powers it all, a shield.

**Status: M0 and M1 built, playable as an experimental game** (in `npm run dev`, left out of release builds). Earth's first region, the Sahara, has six levels with a route choice, three bosses and a mini-boss, the hangar with every slot, energy and shields, all drawn in code. A level selector flies any level, or a region's bare ground, as a test flight. See [What's built](#whats-built) for what's done and what's next. Its genre is the 90s PC shoot 'em up with a ship shop between levels, of which Tyrian (1995/2000) is the best-known example. That is a reference for the genre only. The name, ships, weapons, enemies, levels, story, art and music are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

The screen scrolls slowly over a planet surface: canyons, bases, rivers, a city. Enemy fighters come in formations from the top and the sides. Turrets on the ground track you. Your ship fires all the time, and you drag it around the screen with your thumb to dodge. Shot-down enemies drop credits and sometimes a weapon power-up. At the end a large boss fills half the screen. Back in the hangar you weigh the choices: a stronger front gun, or a bigger generator so the guns you have fire faster? Rear guns for enemies that come from behind, or a better shield?

## Pillars

1. **Build your own ship.** The shop between levels is half of the game. Every choice changes how the next level plays.
2. **Easy to read.** On a small screen you must always see your ship, its hitbox and the enemy bullets. Enemy bullets have their own colours and shapes, and never look like scenery or your own shots.
3. **Short levels.** One level takes 3–5 minutes. Quit at any time and pick up again at the start of that level.
4. **One thumb.** Drag to fly, firing is automatic. Only the special weapon needs a second input.
5. **Honest.** No ads, no purchases, no energy timers (see [MISSION.md](../MISSION.md)).

## What's built

Milestones M0 (grey box) and M1 (the ship) are done, with part of M2 (the first sector's levels, sounds and saving). Shapes are still drawn in code; the Blender sprites are next.

| Part | Where | Notes |
|---|---|---|
| The world | `src/engine.js` | fixed 60 Hz, pools for shots, bullets, enemies, pickups and sparks; hits via a uniform grid; formations, ground enemies that move with the map, bosses with parts and phases |
| Every number | `src/config.js` | parts with ten levels each, enemies, bullet patterns, bosses, difficulty. Guns are tuned against one damage curve (`CURVE`): a gun's `mult` says where it sits |
| Guns and specials | `src/weapons.js` | needle, fan, lance, seekers, arc (front); tail, side sweep, flak (rear); gun, hunter and guard pods; pulse, sunbeam and swarm specials |
| Bullet patterns | `src/patterns.js` | aimed, burst, fan, ring, spiral, wall with a gap; a level's `fire` makes its enemies fire more often |
| Paths | `src/paths.js` | Catmull-Rom curves flown at a constant speed, compiled to tables; every `…L` path has an `…R` twin |
| The hangar | `src/shop.js`, `src/ui/hangar.js` | buy, swap, upgrade, one level down, sell for every credit spent; the energy budget (what the guns use against what the generator makes) at the top |
| Levels | `src/levels/` | worlds → regions → levels in `index.js` (Earth, Space, the Unknown; only the Sahara has levels yet). The Sahara: Dustline, Salt Flats, Glass Canyon, then Red Mesa (harder, pays more) or Old River (easier), then The Furnace. `ground.js` makes a region's "just the ground" level from a seed (only the Sahara's so far) |
| The ground | `src/render/background.js` | desert drawn in code from each level's `map.features` (road, river, canyon, base, salt flats, mesa) and its seed, in cached strips of 256 units |
| Sprites | `src/render/sprites.js` | every ship, enemy, bullet and pickup drawn in code once per screen size, with a soft ground shadow for anything that flies |
| Autopilot | `src/bot.js` | a careful beginner (a thumb's speed, a reaction time); the tests use it |
| Shell | `game.js` | lobby with difficulty and the Sahara's map, the level, result, hangar; lift to pause, double tap or the button for the special; a performance overlay and a 500-bullet stress test in the menu; the level selector (see [below](#the-level-selector)) |

**Credits:** every credit you pick up is kept, whether you finish the level, lose your hull or leave early. Finished levels can be flown again for more. There is no `economy.js`: ship parts are permanent purchases with their own prices in `config.js`, not paid help (see [ECONOMY.md](ECONOMY.md)).

**Stars** follow the share of enemies destroyed: 50%, 75% and 92%.

**Tests:** `npm run test:ironwing` (rules in Node: level scripts, the damage curve, damage per energy, the shop's sums under 2,000 random actions, energy and shield, power-ups, formations, boss armour, pools, the autopilot winning level 1 with the starting ship, worlds and regions, the generated ground, the full ship and a ship that can't be hit) and `tests/ironwing/e2e.mjs` (a phone browser: real drags, lift to pause, the special, a level to the result, the hangar, saving, the level selector, a test flight that saves nothing, a link into a test flight).

**Next:**
- Check 60 fps with 500 bullets on a real mid-range phone (the performance overlay and the stress test are in the menu).
- Playtest the balance: the autopilot is a careful player and is rarely hit before level 3.
- [Worlds and regions](#worlds-and-regions-plan), step W2: regions in the ground renderer and Europe's ground.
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
| **Rear gun** | Fires backwards or to the sides, for enemies that come from behind or from the edges. |
| **Side pods (left/right)** | Small extra guns that fly next to the ship. Some fire forward, some aim themselves, some act as a small shield. |
| **Generator** | Makes energy. Every shot costs energy. A small generator with big guns means the guns fire slower. This is the main trade-off in the shop. |
| **Shield** | Takes hits first and recharges from the generator's energy when you aren't firing much. |
| **Hull** | The ship's real health. Repaired in the hangar for free. |
| **Special** | One special weapon with a charge time: a screen-wide blast, a short beam, a burst of seeking missiles. |

**First weapons (our own):** needle gun (one fast stream), fan cannon (spread), lance (a slow piercing beam), seekers (homing missiles), arc gun (a beam that jumps between enemies), flak (rear, bursts on a timer). Each one is data in `config.js`: energy per shot, damage, rate and the pattern per level.

**Power-ups during a level** raise the front gun by one level until the end of the level, so the shop decides the base and the level gives you a bit extra.

## Campaign and modes

- **Campaign:** three worlds (Earth, Space, the Unknown), each split into regions with their own scenery and a few enemies of their own. The desert is the first region of Earth: six levels made by hand, then it goes on without end. Every region is endless and gets harder the further you go; you switch between the regions you have opened whenever you like. See [Worlds and regions](#worlds-and-regions-plan).
- **Arcade:** one long run through random levels with the shop in between and no retries. Best score per difficulty.
- **Daily:** one level from the date's seed with a fixed ship, the same for everyone that day. Best score stored locally.
- **Difficulty:** three settings that change enemy bullet speed and number, not enemy health. An assist option for a smaller hitbox and slower bullets.

## Worlds and regions (plan)

*Planned 2026-11-28. Step W1 is built; the rest is a plan.* The campaign grows from one sector into three worlds. Each world has regions, each region has its own ground, its own weather, a few enemies of its own and a boss. The rules, the ship and the shop stay the same everywhere.

### The worlds

| World | Regions | What makes it different |
|---|---|---|
| **1. Earth** | Sahara (built: the six desert levels), Europe, Mountains, North Pole; later maybe Ocean, Jungle, City | Ground below you with shadows, roads, rivers and bases. Ground enemies: turrets, tanks, SAM sites, trains, ships. |
| **2. Space** | Low orbit, the Moon, the Asteroid belt; later maybe Mars | No ground but a starfield in layers, with a large planet or moon drifting slowly below. "Ground" enemies sit on stations, asteroids and the Moon's surface, and move with that layer. |
| **3. The Unknown** | later | Outer space, where anything goes: living ships, nebulae, gravity that bends shots, gates. Not planned in detail until Earth and Space are done. |

A short level joins Earth to Space: **the climb**. The ground falls away, the sky goes from blue to black and the clouds thin out, while the enemies change from planes to space craft.

### Endless regions

*Proposal, 2026-11-28.* Each region is a ladder of levels without an end. You climb it as far as your ship allows, and you can switch to another open region at any time.

- **The start:** the desert's six hand-made levels teach the game. Finishing them opens desert level 7 and up (made by the generator) and Europe.
- **Threat and power.** Every level has a **threat** number: the region's start threat plus a bit for every level you go deeper. Your ship has a **power** number, worked out from its parts (damage per second along the damage curve, shield, hull). The map shows both, for example "North Pole 1 · threat 12 · your ship 3". Flying into a region far above your power is allowed. You may last two seconds, but you knew it beforehand.
- **Opening regions:** a region opens when you beat its **gate boss** in the region before it (for example desert level 6 → Europe, Europe level 10 → Mountains). After that every open region stays open.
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

### The ship grows further

With endless regions the ship needs to keep growing too:

- **Part levels past 10,** with prices that keep rising, so there's always a next thing to save for.
- **Tiers:** a Mk II and Mk III of a part, from blueprints found in the regions; they start higher and go further.
- **More ships, later:** hulls with their own slot layout, speed, hull and generator room (a light one with two pods, a heavy one with an extra front slot). The hitbox stays the same small dot on every ship, so dodging stays fair.
- **Selling** still gives back every credit spent, so trying a part or a ship is never a mistake.

### The regions of Earth

| Region | Ground and features | Its own enemies and set pieces |
|---|---|---|
| **Sahara** (built) | sand, dunes, rocks, roads, salt flats, canyons, mesas, a river | turrets, tanks, bunkers; three bosses |
| **Europe** | a patchwork of fields, hedges, woods, villages with red roofs, rivers with bridges, a railway, a coast | an armoured train on the railway, wind turbines as cover, a harbour with gunboats |
| **Mountains** | ridges and peaks with snow, valleys, switchback roads, tunnels, a dam, a frozen lake | tanks that come out of tunnels, radar posts on the peaks, gondolas on cables, the dam as a boss |
| **North Pole** | an ice sheet with cracks, open water, drifting floes, icebergs, a research station; snow falling over the screen | hovercraft, an icebreaker, a submarine that breaks up through the ice as a mini-boss |

Region names are working names. No real cities, landmarks, flags or armies: the enemy is one made-up army of machines, the same in every region, with no people shown (see [How it fits the mission](#how-it-fits-the-mission)).

### SAM sites and missiles

A new ground enemy that launches missiles. It has to be fair and easy to read (pillar 2):

1. **Warning.** The launcher turns towards you and a light on it blinks for about 0.8 s.
2. **Launch.** A flash and a ring of dust puffs at the base, in the colour of the ground (sand, earth, snow).
3. **Flight.** The missile speeds up, turns towards you at a limited rate (so a sharp turn always dodges it) and leaves a trail of smoke puffs that grow and fade over about a second. After a few seconds it runs out of fuel and pops.
4. **You can shoot it down.** It has 1–3 hit points and drops a small credit.

The missile is white with a red tip, a different shape from every enemy bullet; the smoke is soft and grey, below the enemy bullets, so it never looks like a bullet. Variants: a single launcher, a double one (two missiles at a time), and a truck that drives along a road. Smoke and dust get their own pool (about 300 puffs) so they don't take sparks from explosions.

### Army bases

A base is a set piece in the level file, one line that sets out both the drawing and the enemies on it, for example `{ at: 1200, base: "army", x: 40, w: 280, len: 420 }`. It holds a fence, hangars, a helipad, a runway, fuel tanks, a radar dish that turns, SAM sites and turrets:

- **Things happen there:** helicopters take off from the helipad and planes from the runway as air enemies.
- **Things are linked:** fuel tanks blow up the tanks next to them, and while the radar stands, the SAM sites aim better.
- **Things are worth finding:** parked planes and hangars drop credits, which counts towards "secrets found".
- **Things stay broken:** whatever is destroyed leaves a wreck, a crater or a scorch mark on the ground for the rest of the level (painted into the ground strips, so it costs nothing per frame).

### Does this need Blender?

No. Everything above can be built now, drawn in code like the desert. Every enemy and building already has a shape name, and the sprite sheet is made by name. Blender renders later replace the code-drawn picture with the same name, so the art is a skin over a game that already works. The ground itself stays drawn in code (made from the seed, cheap, endless), with Blender maybe for single buildings on it. Blender also runs without a screen in a cloud session ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)), so the art can be made from a phone.

### The level selector

*Built (W1).* For seeing and testing a region without playing up to it. "Level select" in the menu drawer (in the main menu, and in the pause menu during a test flight), while the game is experimental:

- **Pick** a world, a region and a level, or "just the ground" for a region: a ground made from the region's mix of features and a seed, about 18 minutes long, so a new region can be judged before any level exists. Regions whose ground isn't built yet show as "not built yet" and can't be flown.
- **Ship:** your own, or the full ship (every slot filled at level 10, keeping your own guns; the best generator and shield).
- **Damage:** take hits, or can't be hit.
- **Enemies:** on, or off (scenery only: no script and no boss).
- **Speed** of the scroll: ×1, ×2, ×4, also from the chip next to "Lv" while flying. Lift your finger to pause and look.
- **A link** opens a test flight straight away: `?level=dustline` or `?ground=sahara`, with `ship=max`, `god=1` (can't be hit), `enemies=off` and `speed=2` or `4`.

Test flights save nothing: no credits, no results, no stars. Only the selector's own choices are kept (under `test` in the save).

### How the code changes

- **Levels:** `world` and `region` replace `sector` in the level files; `levels/index.js` lists worlds → regions → levels. The level ids stay the same, so saved progress keeps working.
- **The ground:** `render/background.js` keeps the strips and the noise; each region gets a file in `render/regions/` with its colours, base ground, scatter (dunes, trees, ice floes), the features it can draw and its weather layer (sand haze, snow). The desert moves there first without looking any different.
- **Space** draws a starfield in layers and a large planet instead of ground strips; the layer that "ground" enemies sit on is then a station or asteroid layer.
- **Levels from the generator:** `src/levels/blocks/` for the blocks and `src/levels/generate.js` that builds a level as the same kind of data as a hand-made level file, so the engine doesn't change.
- **Threat and power:** `config.js` gets the threat curve (enemy hit points, damage, bullets up to the cap, pay) and the power sum for a ship; the save keeps the deepest level and the checkpoints per region.
- **Credits and prices:** the parts now run out over six levels. Endless regions need open-ended prices and pay; the autopilot tests check that the start stays easy and the shop keeps giving choices.

### Steps

Each step is about one session and ends with something to see on the phone.

| Step | What | Done when |
|---|---|---|
| **W1** ✓ | Worlds and regions in the level files; the level selector with "just the ground", ship, enemies and speed options | you open Sahara from the selector and fly over it with enemies off (built 2026-11-28) |
| **W2** | Regions in the ground renderer; the desert moved over; Europe's ground (fields, hedges, woods, villages, rivers, railway, coast) | "Europe, just the ground" looks like Europe from above |
| **W3** | The level generator with the first blocks (made from what the desert levels already do); the desert goes on after level 6 | desert level 7, 8, 9… play like real levels, and the same every time |
| **W4** | Threat and power on the map, pay by threat, part levels past 10, a boss every fifth level, checkpoints, opening regions | you feel your ship outgrow a depth and the next one push back |
| **W5** | SAM sites and missiles with warning, dust, smoke and shooting down; wrecks and craters that stay | dodging a missile feels fair and looks good |
| **W6** | Army bases with their parts and links | a base is a fun place to fly over and hunt for credits |
| **W7** | Europe: its blocks, the armoured train, bosses, a hand-made mission, its blueprints | Europe is worth going to after the desert |
| **W8** | Mountains: ground, blocks, enemies, the dam mission | |
| **W9** | North Pole: ground, snow, blocks, enemies, the submarine mission | Earth is done |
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

## Look

The style of the 90s shooters: ships and enemies that look like small rendered 3D models, seen from straight above, with clear shapes and strong light.

- **Sprites made in Blender.** A Python script per ship in `blender/ironwing/` builds the model, renders it with an orthographic camera from above and writes a sprite sheet (PNG). The player's ship gets extra frames for banking left and right. This uses the Blender MCP setup from [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md).
- **M0 draws everything in code** (shapes on canvas), so the game can be tested before any art exists.
- **Tiles** for the ground: drawn in code or rendered in Blender, in one atlas per sector.
- **Effects:** explosions as sprite animations plus particles, a short flash when hit, screen shake for big explosions (off with "reduce motion").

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
- **The numbers of the threat curve:** the growth per level, the gate bosses' depths, and pay against prices. To find with the autopilot and playtests in W4.
- **The level selector for players:** a test tool only, or later a "free flight" mode for regions you have reached?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-27 | Idea stored: a vertical scrolling shooter in portrait on plain 2D canvas, with a ship shop between levels (front and rear guns, side pods, a generator that powers everything, a shield). Sprites rendered in Blender later; shapes in code first. Nothing built; M0 (grey box) is the first step when work starts. |
| 2026-11-27 | M0 and M1 built: the engine, six levels of sector 1 with a route choice, three bosses, all parts and the hangar, sounds, saving, tests. Experimental (left out of release builds) until M3. Credits picked up are always kept, also when the hull is destroyed, so a player who is stuck can always buy their way forward. The ground is drawn in code from a few features per level and the seed, not from tile maps; tile maps can come with the Blender art. Music stays open. |
| 2026-11-28 | Plan for three worlds instead of four sectors: Earth (Sahara, Europe, Mountains, North Pole), Space (Low orbit, the Moon, the Asteroid belt) and the Unknown (later). New: SAM sites with missiles and smoke, army bases as set pieces, a level selector for testing. All of it is drawn in code first; the Blender sprites are a separate track that can happen any time, also from a cloud session. |
| 2026-11-28 | Regions are endless (proposal): after the six hand-made desert levels, levels come from a generator made of hand-made blocks, the same for a given region, number and seed. Each region starts at its own threat and gets harder the deeper you go; the ship's power and the level's threat show on the map; pay grows with threat; a boss and a checkpoint every fifth level; blueprints that only drop in one region; part levels past 10, tiers and more ships later; enemy bullets capped for readability. Steps W1–W11. |
| 2026-11-28 | A region opens by beating its gate boss in the region before; the next region starts a bit above the power that boss needs, so finishing it takes growing the ship. Blueprints drop from bosses only. Threat rises without end and faster deeper down, so you fall behind deep in a region and move on; the balance is tuned in W4. |
| 2026-11-28 | W1 built: levels carry `world` and `region` instead of `sector`; the level selector and test flights (saving nothing), with "can't be hit" as its own option next to the full ship; links straight into a test flight. |
