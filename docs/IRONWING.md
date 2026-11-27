# Ironwing

*Working title.* A vertical scrolling shooter for phones, played in portrait. You fly one ship through short levels full of enemy waves, ground turrets and a boss at the end. Between levels you spend what you earned in a shop and build up your ship: guns at the front and back, side pods, a generator that powers it all, a shield.

**Status: M0 and M1 built, playable as an experimental game** (in `npm run dev`, left out of release builds). The first sector has six levels with a route choice, three bosses and a mini-boss, the hangar with every slot, energy and shields, all drawn in code. See [What's built](#whats-built) for what's done and what's next. Its genre is the 90s PC shoot 'em up with a ship shop between levels, of which Tyrian (1995/2000) is the best-known example. That is a reference for the genre only. The name, ships, weapons, enemies, levels, story, art and music are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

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
| Levels | `src/levels/` | sector 1 (the desert): Dustline, Salt Flats, Glass Canyon, then Red Mesa (harder, pays more) or Old River (easier), then The Furnace |
| The ground | `src/render/background.js` | desert drawn in code from each level's `map.features` (road, river, canyon, base, salt flats, mesa) and its seed, in cached strips of 256 units |
| Sprites | `src/render/sprites.js` | every ship, enemy, bullet and pickup drawn in code once per screen size, with a soft ground shadow for anything that flies |
| Autopilot | `src/bot.js` | a careful beginner (a thumb's speed, a reaction time); the tests use it |
| Shell | `game.js` | lobby with difficulty and the sector map, the level, result, hangar; lift to pause, double tap or the button for the special; a performance overlay and a 500-bullet stress test in the menu |

**Credits:** every credit you pick up is kept, whether you finish the level, lose your hull or leave early. Finished levels can be flown again for more. There is no `economy.js`: ship parts are permanent purchases with their own prices in `config.js`, not paid help (see [ECONOMY.md](ECONOMY.md)).

**Stars** follow the share of enemies destroyed: 50%, 75% and 92%.

**Tests:** `npm run test:ironwing` (rules in Node: level scripts, the damage curve, damage per energy, the shop's sums under 2,000 random actions, energy and shield, power-ups, formations, boss armour, pools, and the autopilot winning level 1 with the starting ship) and `tests/ironwing/e2e.mjs` (a phone browser: real drags, lift to pause, the special, a level to the result, the hangar, saving).

**Next:**
- Check 60 fps with 500 bullets on a real mid-range phone (the performance overlay and the stress test are in the menu).
- Playtest the balance: the autopilot is a careful player and is rarely hit before level 3.
- M2: sprites from Blender (`blender/ironwing/`), explosions as sprite animations, the sector map as a picture.
- M3: three more sectors, arcade and daily, music.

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

- **Campaign:** 4 sectors of 4–5 levels each, every sector with its own place (desert, sea, city, space station) and its own enemies. A simple map between levels, with a choice of route in some places (a harder level with better pay, or an easier one).
- **Arcade:** one long run through random levels with the shop in between and no retries. Best score per difficulty.
- **Daily:** one level from the date's seed with a fixed ship, the same for everyone that day. Best score stored locally.
- **Difficulty:** three settings that change enemy bullet speed and number, not enemy health. An assist option for a smaller hitbox and slower bullets.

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

Under `ironwing.v1`: campaign progress, credits, the ship (parts and levels), arcade best scores, daily results, settings. Saved at the start of every level and in the hangar.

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
| **M2** | **The first sector** | five levels with maps and scripts, a mini-boss and a boss, sprites from Blender, explosions, sounds, the map, saving | five levels you want to finish, with a ship you are proud of |
| **M3** | **Campaign and polish** | four sectors, arcade and daily, difficulty and assist settings, music, menus in the game's own style, balance from playtests; on the hub as **Prototype** | testers finish the campaign and play arcade afterwards |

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

## Decision log

| Date | Decision |
|---|---|
| 2026-11-27 | Idea stored: a vertical scrolling shooter in portrait on plain 2D canvas, with a ship shop between levels (front and rear guns, side pods, a generator that powers everything, a shield). Sprites rendered in Blender later; shapes in code first. Nothing built; M0 (grey box) is the first step when work starts. |
| 2026-11-27 | M0 and M1 built: the engine, six levels of sector 1 with a route choice, three bosses, all parts and the hangar, sounds, saving, tests. Experimental (left out of release builds) until M3. Credits picked up are always kept, also when the hull is destroyed, so a player who is stuck can always buy their way forward. The ground is drawn in code from a few features per level and the seed, not from tile maps; tile maps can come with the Blender art. Music stays open. |
