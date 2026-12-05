# Driftlight

*Working title.* An idle game about expansion, in space, played in portrait. A survey ship is stranded at the edge of a dark galaxy. You mine and build on the worlds around you, research new machines, send your scout into the unknown, and claim one star after another. Planets, star systems, a star map with fog and, at its edge, a black hole: the Rift.

**Status: prototype, playable (5 December 2026), part one of the story.** Part one runs from the first tap on Mine to the archive at Gloam, which points at the Rift: about an hour to an hour and a half. After that your worlds keep working and every building keeps growing, but there's nothing new yet. Everything is drawn in code, ready for Blender (see [Visuals](#visuals-and-blender)). It's in release builds as a Prototype, next to Skyloop, so it can be played on a phone.

Why it's built the way it is: [IDLE-IDEAS.md](IDLE-IDEAS.md), the notes on what makes idle games fun and which dark patterns to avoid. Direction A from there ("base camp and expeditions", the Candy Box / A Dark Room line), set in space.

## The pillars

1. **The game unfolds.** At first there's one world, one resource and one button. A moon shows up, then a refinery, power, a lab, research, the scout, the star map. The HUD only shows resources you've found, and the tabs appear one by one. Something new about every 3–6 minutes.
2. **A horizon you can see.** Worlds you'll reach later are a faint "?" on their orbit. The next research shows as locked. Unknown stars on the map are "???". Beyond them, faint stars too far for anything you can build, and the Rift, a black hole that later starts to pulse with the signal.
3. **Automation is a promotion.** Tapping Mine becomes mining drones. Scanning anomalies by hand becomes Auto-scan. Flying routes yourself becomes survey drones flying every charted route (you see them move on the map).
4. **Several resources, so spending is a choice.** Ore, ice, alloy, fuel, data, plus power as a budget. Converters (refinery, fuel cracker) take from the same stock as everything else.
5. **An active part that spends idle income.** Expeditions cost fuel. The scout's upgrades cost alloy. They bring back what idling can't: new places, data, story.
6. **Expansion, not reset.** No prestige. A claimed system keeps working forever, and everything it makes joins the one stock.

## No logistics (the player's wish)

The player likes automation (Dyson Sphere Program) but dislikes placing logistics: "this belongs here because I can build that later." So:

- **Nothing to place.** Every world holds **one of each building that suits it** (a mine on rock, a drill on ice, a skimmer on a gas giant), and you grow it level by level. There are no slots, so no early building can ever be in the way of a later one. (The first version had slots. The autoplayer filled them with mines before the refinery was found, which is exactly the trap the player described. They were removed.)
- **No belts, no routes to draw.** Everything every building makes goes into one shared stock, and every building takes from it.
- **Power is a budget, not a network.** Solar arrays make it, refineries and labs use it. When there's too little, everything that needs power slows down by the same share, and the panel says so plainly.
- **A converter waits for its input**, and says what it's waiting for. A converter can be switched off, so it stops eating your ore.

The choices that remain: what to grow, which world (a belt gives ore ×1.5, a blue giant makes solar ×2.5), what to research, when to fly.

## How it plays

| Part | What happens |
|---|---|
| **The stock** | Ore, ice, alloy, fuel, data. The HUD shows each one once you've found it, with what it does per second. |
| **Worlds** | Tap a world on the canvas, or its chip in the panel. Its buildings: what each makes and uses, its next level, its price. Levels 10, 25, 50 and 100 double a building's output. |
| **Buildings** | Mining drones (rock, belts), ice drill (ice), solar array (power), refinery (ore → alloy), lab (data), fuel cracker (ice → fuel), gas skimmer (gas giant → fuel). |
| **Research** | Paid with data (some also with alloy). Opens buildings (fuel cracker, gas skimmer), worlds (the Scatter, Vastra, Hush), doubles (deep drills, thin-film arrays, foundry), automation (Auto-scan, survey drones) and the route to Gloam (long-range scanner). |
| **The scout** | Repaired with alloy and ore. Upgrades: hull, shield, laser, cargo, engines. |
| **Expeditions** | Pick a star on the map and launch (costs fuel). The scout flies right past encounters: **debris** (picked up), **anomalies** (tap Scan while close, or they're gone), **derelicts** (stop: salvage for alloy or study for data, no timer), **rock swarms** (damage; **Brace** takes 65% off for 4 s), **Builder drones** (the scout stops and fights; Brace helps), and on a route's first run a **message** from long ago. Hull at 0: home with half the cargo. **Turn back** any time and keep it all. |
| **Charting and outposts** | Arriving charts the route (a data bonus). Then build an **outpost** there and the system's worlds are yours. A charted route can be flown again for what lies along it, different every time. |
| **The story** | A beacon at Kestrel ("do not follow the signal"), Builder plating at Pyre, the archive at Gloam: a map with something at the centre that swallows light. That's the end of part one. |

### The places

| System | Star | What's special | Worlds |
|---|---|---|---|
| Wren (home) | yellow | — | Cinder (rock), Rime (Cinder's ice moon), the Scatter (belt, ore ×1.5), Vastra (gas giant, ringed), Hush (far ice world, ice ×1.5) |
| Kestrel | red dwarf | ice ×1.5, solar ×0.6 | Tarn (ice), Flint (rock, ore ×1.2) |
| Pyre | blue giant | ore ×1.3, solar ×2.5 | Glass (rock), Ash Belt (belt, ore ×2) |
| Gloam | violet | data ×2, Builder ruins | Veil (rock), the Spire (ruin) |

## Honest, in an idle genre

- **Time away:** while the game is closed or in the background, everything works at **half speed, for up to a day** (`CONFIG.away`). One visit a day loses nothing, and there's no reason to come back every hour. On return a card shows what came in. No doubling, no notifications, no reminders.
- **An expedition waits for you** while you're away. Nothing is lost by closing the game mid-flight.
- **A derelict's choice has no timer.** Nothing in the game hurries you.
- **Everything is shown:** what a building makes and uses, what its next level adds, when it doubles, why something is slow (power, input).
- The resources are the game's own and never leave it, so Driftlight has no `economy.js` and [ECONOMY.md](ECONOMY.md)'s rules don't apply (like Skyloop).

## The numbers

Every number and every piece of content is in `src/config.js` (texts in `strings.js`). `npm run driftlight:sim` lets the autoplayer (`src/bot.js`) play a fresh game, looking every 2 s and every 30 s, and prints when each step was first reached:

| Step | Every 2 s | Every 30 s |
|---|---|---|
| First mining drones | 0:04 | 0:30 |
| Refinery | 0:50 | 1:30 |
| Research opens | 2:20 | 3:30 |
| Scout repaired | 10:26 | 6:00 |
| Kestrel charted | 12:26 | 13:00 |
| Kestrel claimed | 25 min | 26 min |
| Pyre claimed | 34 min | 34 min |
| Gloam: the end of part one | 49 min | 49 min |

The bot is quick and never hesitates, so real players should take about 1 to 1½ hours. Looking only every 30 seconds costs almost nothing.

Why these shapes:

- **A building's output grows linearly with its level and doubles at milestones; its price grows ×1.38–1.45 a level.** Levels stay readable (10–30 in part one) and the numbers stay in the thousands, not 1e57.
- **Goals (research, the scout, outposts) are fixed prices** that get much bigger step by step, so each one needs the economy to have grown, not just time to pass.
- `tests/driftlight/rules.test.mjs` holds the autoplayer to bands for each step (first drones within a minute, Kestrel charted in 6–22 min, the end of part one in 35–90 min), so a change to a number can't quietly break the pace.

## Code

| File | What |
|---|---|
| `src/config.js` | Every number and all content: resources, buildings, systems and their worlds, research and its effects, the scout, routes, encounters |
| `src/core.js` | The rules (`World`): the stock, buildings and levels, power, converters, research, the story unfolding (`UNFOLD`), the scout, launching and ending expeditions, outposts, `tick(dt)` and `away(seconds)`; events for the screen. Pure, runs in Node |
| `src/expedition.js` | One expedition (`Expedition`): encounters from a seed (`generate`), flying, Brace, Scan, derelicts, fights, cargo, wrecks |
| `src/bot.js` | The autoplayer, for the simulation and the tests |
| `src/render.js` | The canvas: the system view (planets drawn from a seed and lit by their star, belts, buildings as lights circling their world), the star map (lanes, survey drones, fog, the Rift) and the expedition from the side; floating numbers |
| `src/audio.js` | Synthesised sounds (WebAudio) |
| `src/rng.js` | Seeded randomness (a copy of Skyloop's) |
| `game.js` | The shell: HUD, tabs, the panels (system, map, research, scout, expedition), cards, the ship's log, lobby, drawer, saving, time away |
| `strings.js` | English and Dutch |
| `scripts/driftlight-sim.mjs` | `npm run driftlight:sim` |
| `tests/driftlight/` | `rules.test.mjs` (Node) and `e2e.mjs` (phone browser: Mine, building, Rime, tabs, research, the scout, a whole expedition, an outpost, reload, time away) |

Saves under `driftlight.v1`: the world (`World.toJSON()`, an expedition under way included), when it was saved, what you were looking at, sound switches, tips shown and the ship's log (as text keys, so it follows the language).

The frame loop runs at most 30 frames a second while the page is visible, and stops when it's hidden.

## Visuals and Blender

Everything is drawn in code so the game could be built and balanced first: planets get their surface from a seed (craters on rock, streaks on ice, bands on gas giants, glowing lines on ruins), cached per size, and a shadow from their star each frame. Later, Blender renders can replace them one at a time, like Skyloop's planes and Ironwing's units:

- **Planets**: a square picture per world, the whole disc, unlit or with a soft even light (the game adds the star's shadow). About 256 × 256.
- **The scout** seen from the side, nose right; **derelicts**, **drones**, **rocks**.
- **Stations**: a small model per building, to replace the coloured lights circling a world.
- **The Rift**: a proper black hole with a lensed accretion disc, the showpiece of part two.

Blender sources would go in `blender/driftlight/`, with a style sheet like `blender/ironwing/kit.py`.

## Next

The game is endless by design: new parts add places and rules, not bigger numbers on the same thing.

- **A playtest on a real phone**: is the first ten minutes clear, are expeditions fun to steer, is the pace right? Do the five-minute visits always have a decision waiting?
- **Part two: the Rift.** Exotic matter (only from expeditions), the Rift drive, and the galaxy beyond: a bigger map in sectors, generated from a seed, with hand-made story beats.
- **Megastructures**: a Dyson swarm round a star as a long project that changes a whole system (the Dyson Sphere Program feeling, without logistics).
- **Black holes** as places: stellar black holes to harness (accretion power), dangerous routes past them.
- **More automation as promotion**: drones that grow the cheapest building for you (a switch, off by default), auto-launching survey runs, colony ships that build outposts.
- **Later layers**: other galaxies through the central black hole. Old galaxies keep working: expansion, never reset.
- **Blender art**, starting with the worlds of Wren and the scout.
