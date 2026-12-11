# Driftlight

*Working title.* An idle game about expansion, in space, played in portrait. A survey ship is stranded at the edge of a dark galaxy. You mine and build on the worlds around you, research new machines, send your scout into the unknown, and claim one star after another. Planets, star systems, a star map with fog and, at its edge, a black hole: the Rift.

**Status: prototype, playable (5 December 2026), parts one and two.** Part one runs from the first tap on Mine to the archive at Gloam, which points at the Rift: about an hour to an hour and a half. Part two crosses the Rift into generated sectors of unknown space, one far shore after another, with no end.

**The second expansion (5 December 2026)** came from a playtest: *"after a while the game was only about maxing each building and waiting"*, the middle became *"buy the cheapest and continue"*, and the expeditions had *"zero interaction"*. So four things were built at once:

- **A. Expeditions you steer.** You fly the scout up and down through the encounters yourself.
- **B. Finds.** Exotic matter, relics, crew and blueprints, all from out there, not from idling.
- **C. A mid-game with choices.** Specialisations at levels 10 and 25, foremen, projects and events.
- **D. Part two, the Rift.** A route map of places you choose your way through, leading to generated star systems. Everything is drawn in code, ready for Blender (see [Visuals](#visuals-and-blender)). It's in release builds as a Prototype, next to Skyloop, so it can be played on a phone.

Why it's built the way it is: [IDLE-IDEAS.md](IDLE-IDEAS.md), the notes on what makes idle games fun and which dark patterns to avoid. Direction A from there ("base camp and expeditions", the Candy Box / A Dark Room line), set in space.

## The pillars

1. **The game unfolds.** At first there's one world, one resource and one button. A moon shows up, then a refinery, power, a lab, research, the scout, the star map. The HUD only shows resources you've found, and the tabs appear one by one. Something new about every 3–6 minutes.
2. **A horizon you can see.** Worlds you'll reach later are a faint "?" on their orbit. The next research shows as locked. Unknown stars on the map are "???". Beyond them, faint stars too far for anything you can build, and the Rift, a black hole that later starts to pulse with the signal.
3. **Automation is a promotion.** Tapping Mine becomes mining drones. Growing the cheapest building by hand becomes foremen (a switch per world). Flying routes yourself becomes survey drones flying every charted route (you see them move on the map).
4. **Several resources, so spending is a choice.** Ore, ice, alloy, fuel, data, plus power as a budget. Converters (refinery, fuel cracker) take from the same stock as everything else.
5. **An active part that spends idle income.** Expeditions cost fuel. The scout's upgrades cost alloy. You steer it yourself, and it brings back what idling can't: new places, exotic matter, relics, crew, blueprints, story.
6. **Expansion, not reset.** No prestige. A claimed system keeps working forever, and everything it makes joins the one stock.
7. **Choices, not just bigger numbers.** At levels 10 and 25 a building asks how it should grow. Relics and crew change one world each, and you decide which. Projects and events ask "this or that?". None of it is permanent, so nothing can be chosen wrong.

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
| **Research** | Paid with data (some also with alloy or exotic matter). Opens buildings (fuel cracker, gas skimmer), worlds (the Scatter, Vastra, Hush), doubles (deep drills, thin-film arrays, foundry), automation (Auto-scan, survey drones, foremen), modules (ship modules, modular frame), the route to Gloam (long-range scanner), and after the finale the Rift drive and what lies beyond it. |
| **The scout** | Repaired with alloy and ore. Upgrades: hull, shield, laser, cargo, engines. **Modules** go in its slots before a launch (see below). |
| **Expeditions** | Pick a star on the map and launch (costs fuel), then **steer**: drag up and down on space (or use the arrow keys or W/S). See [Expeditions](#expeditions-you-steer). Hull at 0: home with half the cargo, and every find kept. **Turn back** any time and keep it all. |
| **Charting and outposts** | Arriving charts the route (a data bonus). Then build an **outpost** there and the system's worlds are yours. A charted route can be flown again for what lies along it, different every time. |
| **The story** | A beacon at Kestrel ("do not follow the signal"), Builder plating at Pyre, the archive at Gloam: a map with something at the centre that swallows light. That's the end of part one; the Rift drive opens part two. |
| **Specialisations** | At levels 10 and 25 every building asks how it should grow, from two options. For example, a mine can take **Deep core** (×1.5 ore) or **Sifter** (also makes alloy). A refinery can take **Smelter** (×1.5 out and in) or **Recycler** (uses 40% less ore). Switch any time, for free. |
| **Foremen** | A research. A switch per world, off by default: that world grows its own cheapest building every 2 s, but never spends more than 20% of any stock. "Buy the cheapest" becomes a promotion instead of the game. |
| **Projects** | A tab of long builds, stage by stage, each stage a fixed price and a lasting effect. The **orbital shipyard** (Wren) raises the upgrade cap, adds a module slot and doubles survey drones. The **space elevator** (Wren) makes growing in Wren cheaper. The **Dyson swarm** (Pyre, 5 stages) adds ×1.5 solar per stage, and at the end ×1.5 on everything Pyre makes. The **Builder lens** (Gloam) gives ×1.5 to every lab per stage. |
| **Events** | Once an outpost stands, every 5–9 minutes of play something turns up and **waits** for you, with no timer: a comet to mine or study, a wreck to strip or drain, a trader swapping a surplus for what you lack, a cryo pod (fetch it for fuel and gain a crew member), or a rumour of an exotic cache on a route (it's there on your next run). The amounts follow your income. |

## Expeditions you steer

The scout flies right on its own. You steer it up and down: drag on space, or use the arrow keys or W/S. Everything along the way asks for a move:

| Encounter | What you do |
|---|---|
| **Debris** | Fly through it (a ring shows the reach). The magnet module pulls it in from further away. |
| **Anomaly** | A drifting signal with a purple beam. Hold the ship inside the beam until the ring fills. There's no button: once researched, Auto-scan widens the beam and scans faster. |
| **Rock swarm** | Real rocks at real heights: weave between them. **Brace** takes 65% off for 4 s, and the deflector halves the damage. |
| **Builder drone** | It holds ahead of you and fires bolts (three at a time on dangerous routes). The laser only hits when you're lined up with it, so line up, dodge the bolts and Brace. The turret module aims wider and still hits when you're off. |
| **Derelict** | The scout stops. **Salvage** (alloy), **study** (data), or **explore**: a find, but sometimes a guard drone wakes up holding it. No timer. |
| **Cache** | A glowing diamond of exotic matter. Fly through it. |

**Push deeper.** On a charted route, arriving offers a fork: home, or a further leg that's longer, more dangerous and richer, with more caches. You can go up to 5 legs deep. Turning back keeps everything; being wrecked costs half the cargo but none of the finds.

**Modules** change how a run goes, not how big the numbers are. They're fitted in the Scout tab: 2 slots from the Ship modules research, +1 from the Modular frame, +1 from the shipyard. There are six: **magnet**, **deflector** (both from the research), and **wide scanner**, **drill arm**, **turret** and **cargo pod**, which come only as blueprints found out there.

## Finds

What only expeditions bring back. Caches and exploring derelicts turn them up; deeper legs and the Rift find more.

- **Exotic matter**: a new resource and the gate to part two. It pays for the Modular frame, the Rift drive, late project stages and outposts beyond the Rift. Gloam's route holds the most, and so does the Rift.
- **Relics**: Builder artefacts. One sits on a world and changes how it works. **Sunstone** (solar ×2.5), **Cold heart** (no power needed), **Echo lens** (labs ×3), **Hungry seed** (mines, drills and skimmers ×2), **Still engine** (converters use half), **Tide anchor** (everything ×1.5), **Lattice key** (growing costs 40% less), **Whisper coil** (every building also makes data). Move them freely.
- **Crew**: people asleep in derelicts or cryo pods, each with a name. A geologist, glaciologist, metallurgist, chemist or archivist gives ×1.6 of their resource on the world they oversee. An engineer halves that world's power use. Move them freely.
- **Blueprints**: the four modules that can't be researched.

The result card lists the finds, and each one gets a card of its own. Anything not yet placed shows as a dot on the System tab.

## Part two: the Rift

After the archive comes the **Rift drive** (data, alloy and 30 exotic matter). Crossing costs fuel and exotic matter, more for every crossing. A crossing is a **run through a sector**: columns of places linked like a map, and you pick the next one each time.

- **Drift**: debris and anomalies.
- **Rock storm** and **Drone nest**: harder, richer.
- **Wreck field**: derelicts.
- **Haven**: mends half the hull.

The last column is **the far shore**: a new star system made from a seed, with a generated name and worlds. The first crossing always finds a **black hole**, wrapped in a burning disk. On that disk you can build **accretion taps** (a lot of power) and **exotic siphons** (a trickle of exotic matter). Later shores bring white stars (alloy ×1.4), neutron stars (data ×2.5) and binaries (strong solar, ore ×1.6).

An outpost beyond the Rift costs alloy, fuel and exotic matter, rising with each sector. The next crossing opens once every shore so far is claimed. Each sector is longer, harder and richer than the one before, and the far shores show up on the star map's second page, **Beyond the Rift**. Three more research items follow the first crossing: **Rift sense** (see every place of a sector before choosing), **Phase hull** (hull and shield ×1.5) and **Exotic catalysts** (refineries, fuel crackers and siphons twice as fast).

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
- **A derelict's choice has no timer, and neither does a fork, a route map or an event.** An event waits until you answer it; leaving it costs nothing. Nothing in the game hurries you.
- **Choices can be undone.** Specialisations switch for free. Relics and crew move freely. Modules can be swapped before every launch.
- **Finds are kept when the scout is wrecked**: only half the cargo is lost.
- **Foremen are off by default** and never spend more than a fifth of any stock.
- **Everything is shown:** what a building makes and uses, what its next level adds, when it doubles, why something is slow (power, input).
- The resources are the game's own and never leave it, so Driftlight has no `economy.js` and [ECONOMY.md](ECONOMY.md)'s rules don't apply (like Skyloop).

## The numbers

Every number and every piece of content is in `src/config.js` (texts in `strings.js`). `npm run driftlight:sim` lets the autoplayer (`src/bot.js`) play a fresh game, looking every 2 s and every 30 s, and prints when each step was first reached:

| Step | Every 2 s | Every 30 s |
|---|---|---|
| First mining drones | 0:04 | 0:30 |
| Refinery | 0:50 | 1:30 |
| Research opens | 2:20 | 3:30 |
| Scout repaired | 10:16 | 6:00 |
| Kestrel charted (first exotic matter) | 12:22 | 13:06 |
| Kestrel claimed | 23 min | 23 min |
| Pyre claimed | 27 min | 27 min |
| Gloam: the end of part one | 43 min | 43 min |
| First relic | 45 min | 45 min |
| Rift drive | 1 h 10 | 1 h 10 |
| First crossing, the black hole claimed | 1 h 16 | 1 h 17 |
| Second far shore claimed | 2 h 56 | 2 h 46 |
| Third far shore claimed | 4 h 06 | 4 h 07 |

The bot is quick and never hesitates, so real players should take about 1 to 1½ hours for part one. Looking only every 30 seconds costs almost nothing. Part two is paced by exotic matter, which only comes from expeditions, so it moves as fast as you fly. `npm run driftlight:sim -- --until "claimed x3"` plays on into the Rift. The bot steers like a player (`pilot()` in `src/bot.js`): it avoids rocks and bolts, and seeks debris, caches and beams.

Why these shapes:

- **A building's output grows linearly with its level and doubles at milestones; its price grows ×1.38–1.45 a level.** Levels stay readable (10–30 in part one) and the numbers stay in the thousands, not 1e57.
- **Goals (research, the scout, outposts) are fixed prices** that get much bigger step by step, so each one needs the economy to have grown, not just time to pass.
- `tests/driftlight/rules.test.mjs` holds the autoplayer to bands for each step (first drones within a minute, Kestrel charted in 6–22 min, the end of part one in 35–90 min), so a change to a number can't quietly break the pace.

## Code

| File | What |
|---|---|
| `src/config.js` | Every number and all content: resources, buildings, specialisations, systems and their worlds, research and its effects, the scout and its modules, routes, encounters, finds, relics, crew, foremen, projects, events, the Rift |
| `src/core.js` | The rules (`World`): the stock, buildings and levels, specialisations, power, converters, research, the story unfolding (`UNFOLD`), the scout and modules, launching and ending expeditions, finds (relics, crew, blueprints), outposts, foremen, projects, events, crossing the Rift and generating far shores (`makeSystem`), `tick(dt)` and `away(seconds)`; events for the screen. Pure, runs in Node |
| `src/expedition.js` | One expedition (`Expedition`): encounters from a seed (`generate`), steering, debris, anomaly beams, rocks, drones and their bolts, Brace, derelicts (salvage, study, explore), forks and deeper legs, the Rift's sector map (`riftMap`), cargo, finds, wrecks |
| `src/bot.js` | The autoplayer, for the simulation and the tests: `pilot()` steers an expedition, `autoplay()` plays the whole game |
| `src/render.js` | The canvas: the system view (planets drawn from a seed and lit by their star, belts, buildings as lights circling their world), the star map (lanes, survey drones, fog, the Rift) and the expedition from the side, with parallax, rocks, beams, drones, bolts and the ship tilting as it steers; the Rift's sector map; black holes, binaries and the Dyson swarm; floating numbers |
| `src/audio.js` | Synthesised sounds (WebAudio) |
| `src/rng.js` | Seeded randomness (a copy of Skyloop's) |
| `game.js` | The shell: HUD, tabs, the panels (system with events, relics, crew, foremen and specialisations; map with two pages; research; scout with modules and finds; projects; expedition), steering by touch and keys, cards, the ship's log, lobby, drawer, saving, time away |
| `strings.js` | English and Dutch |
| `scripts/driftlight-sim.mjs` | `npm run driftlight:sim` |
| `tests/driftlight/` | `rules.test.mjs` (Node) and `e2e.mjs` (phone browser: Mine, building, Rime, tabs, research, the scout, a whole expedition steered by touch, an outpost, reload, an event and a project, time away) |

Saves under `driftlight.v1`: the world (`World.toJSON()`, an expedition under way included, and the generated systems beyond the Rift as data), when it was saved, what you were looking at, sound switches, tips shown and the ship's log (as text keys, so it follows the language).

Old saves still load. New fields get their defaults, and an expedition from before steering (no `v`) is brought home with its cargo.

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

- **A playtest on a real phone** of the second expansion. Is steering fun with a thumb, and is the beam easy to hold? Does the middle hour now have a decision waiting at each visit? Is part two's pace right, given that exotic matter only comes from flying?
- **Hand-made story beats in the Rift**: what the signal is, and who the Builders were. Sectors are generated now, and the story stops at the far shores' log lines.
- **More automation as promotion**: auto-launching survey runs into the Rift, colony ships that build outposts.
- **Later layers**: other galaxies through the central black hole. Old galaxies keep working: expansion, never reset.
- **Blender art**, starting with the worlds of Wren, the scout and the black hole.
