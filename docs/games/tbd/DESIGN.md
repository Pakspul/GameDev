# TBD (no name yet)

*Working title.* A mobile game where automation and an RPG meet. You wake up as a robot on a dark, cold planet with a nearly empty battery. On foot, you explore, fight and gather, and you build a small base to make energy. That base grows into a factory network, and the network grows into a civilization that uses the energy of planets, then stars, then a galaxy. The world goes from dark to lit to alive. You don't know any of this at the start: the game zooms out as you grow.

**Status: design in discussion, prototype at M1.** Milestone M1 (the first 20 minutes) is in `games/tbd/`: wake up on a dark, dead planet, gather, fight crawlers, build a charging dock and your first powered miner on a square build grid. It is worked out in [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md). See [Prototype](#prototype). How the planet is laid out (rings, veins, room to build) is in [The planet's layout](#the-planets-layout). Developed mostly from a phone in Claude Code cloud sessions and tested through Azure: see [CLOUD-WORKFLOW.md](../../CLOUD-WORKFLOW.md). The logistics design is in [LOGISTICS.md](LOGISTICS.md), including review notes. The design review of 2026-12-11 (about the risk that the game gets boring and repetitive) is included below: the four scales, pushback and the rule against grinding. Stage 1 (camps and the Field) was worked out on 2026-12-11: see [Stage 1: camps and the Field](#stage-1-camps-and-the-field).

**Audience:** made first for the developer's own taste. The developer is the main player and decides what is fun. Design risks are judged by "do I enjoy this", not by guesses about other players.

Inspiration (genre, not content): Dyson Sphere Program and Satisfactory for automation (DSP is the favorite), Valheim for exploring, fighting and gathering, World of Warcraft for zones and mobs, No Man's Sky for visiting planets, OGame for sending fleets on missions, Planetary Annihilation for planet killers and attacks that react to your growth.

## Pillars

1. **Automation is the spine.** The core of the game is scale: numbers that grow, more activity and bigger buildings. The RPG half serves this.
2. **The hero opens, bots repeat.** The first time something new happens, the hero must do it in person. After that, it can be automated.
3. **Energy is everything.** The hero runs on a battery, every machine needs power, and progress is measured in total energy output. Every stage is a bigger energy source.
4. **Dark, lit, alive.** Progress is visible on the world itself. Powered land is lit, and terraformed land comes alive and gets color. The goal of the game is to push the dark back with light.
5. **Zoom is gameplay.** Each zoom level shows only what matters at that scale. Zoom levels unlock one by one, so the game literally zooms out as you grow.
6. **Made for a phone.** Sessions of 5 to 15 minutes. One session is one expedition or one build round. The game runs only while you play.
7. **Every scale feeds the others.** Inside a scale, progress gets exponentially harder. The cheap way forward always goes through another scale. No scale becomes obsolete.

## Decisions so far

| Topic | Decision |
|---|---|
| Spine | Automation: scaling, numbers, more activity and bigger buildings. |
| Fun | Expansion, not optimization. The player does not calculate ratios: the game does the math and says what is missing (for example "needs 2 more smelters"). |
| Structure | Four scales: **Field, Planet, System, Galaxy.** See [The four scales](#the-four-scales). |
| Anti-grind | Inside each scale, progress gets exponentially harder. You cannot put 20 hours into one scale and have everything. Output from another scale lowers the wall. |
| Theme | Robotic and space. The hero is a robot. No fire, no food: energy and light. |
| Core resource | Energy, at every scale. Progress follows the Kardashev scale (planet, star, galaxy). |
| Resources | Infinite. Deposits never run out. The limit is the rate, not the amount. |
| View | Top-down 2D, no 3D. "Google Maps"-style navigation for building. |
| Modes | **Field** (on foot) and **Atlas** (the map). |
| Reveal | The player starts with Field only. Atlas, orbit, space and the galaxy unlock one by one, each by building something. Scale is a surprise. |
| First hour | Gathering and hand crafting. Within about an hour: a stable production line with its own power. |
| Building | First around the hero, later from Atlas, remotely, but only inside claimed territory. The same building UI in both. |
| Numbers | DSP-style rates (items per minute), not idle-game exponents. |
| Belts | No belts and no simulated items. Drones are only a visual sign of activity. |
| Hero drops | Multiply, never add. The hero brings back catalysts, modules and blueprints that boost what is already running. 50 ore is worthless late in the game; "+10% for every fusion plant in this system" is worth more as you grow. |
| Enemies | Every scale has its own pushback. Field: WoW-style mobs in camps. Higher scales: attacks triggered by **heat** (your energy output). See [Pushback](#pushback-the-dark-and-heat). |
| Defense | Turtling is a valid way to play. Attacks hit the frontier. A well-defended area goes quiet: raids still come, but they are no longer a problem. |
| Movement | No complex pathfinding. Field mobs stay near their camp. Everything at higher scales moves on a graph (regions, lanes), and battles are resolved as numbers. |
| Time | The factory runs only while you play, also while the hero is in the field. Nothing happens offline. |
| Death | Shutdown: an empty battery or too much damage. You reboot at the charging dock of your active camp (your saved spawn point). |
| Camps | The hero's base of operations is a **camp**, and you leave camps behind as you go. Old camps go **dormant**; you can dismantle one and get all its resources back. See [Stage 1](#stage-1-camps-and-the-field). |
| Storage | **Local per camp.** What to carry is a real choice. The camp's teleporter (portal) is how you move loads between camps quickly in the early game. |
| Survey | Starts as **icons on the map**. No separate survey screen for now. |
| Ruins | Left by the **Forerunners**, an older race. They open the door to other races later. |
| The Deep Dark | Beyond your light, difficulty rises **fast**. It has no edge. |
| Range | The battery limits how far the hero goes, not how long you play. You recharge inside your powered network. |
| World | Seeded (also for other planets). |
| Late game | The player becomes an orchestrator who sends bots and fleets on missions. |
| Story | None for now. Build first. |
| Emberholm | Separate and deprecated. No reuse. |
| Art style | **Dead** is the look of the start of the game (2026-12-12): Frost taken further toward a truly dead world. **Frost** stays in the prototype to compare. Atlas, Pixel and Signal are dropped. |
| Layout | **Rings around the pod**: the crash site, then only veins, then everything else. Lots of empty ground between things: room to build, and a sense of scale. Scaled up on 2026-12-12: the Deep Dark is about 3 minutes from the pod, not 1. See [The planet's layout](#the-planets-layout). |
| Building | **A square build grid** (2026-12-12), fixed to the world, 64 wu squares. Squares a vein runs through take miners only; free squares take everything else; frozen lakes take nothing. See [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md#the-build-grid). |
| First 20 minutes | Gather scrap and the pod's lost solar cell, build a charging dock, make a hand drill, mine, fight crawlers for cores, build a powered miner. A goal card always shows the next step. See [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md). |
| Field combat (first version) | The hero's zapper fires by itself at crawlers in range; you move, it shoots. Crawlers chase on a leash and bite. |
| Veins | **Seams, not points**: long, wandering lines of ore across the ground. |
| Scenery | **Decoration only.** Rocks and pebbles are never in the way, and building over them clears them. |
| Dev mode | `?dev`: scenarios ("after 1 hour"), teleport, lights, speed. Scenarios are code built from the seed, never recorded saves. See [Dev mode](#dev-mode). |

## Two modes: Field and Atlas

| | Field | Atlas |
|---|---|---|
| View | Close top-down, the hero on screen | Zoomable map, from street to galaxy |
| You do | Walk, fight, gather, survey, claim | Place buildings, set policies, read throughput, terraform, send missions and fleets |
| Threat | Yes | Only as attacks on your frontier, which you defend by building |

Both modes use the same game clock, and factories keep running in both. A 10-minute expedition is also 10 minutes of production. That gives a reason to go out.

At the start, only Field exists. You build around the hero with the camera locked to them. When Atlas unlocks, the camera goes free. It is the same building UI, so there is only one building system.

## The four scales

The game has four scales. Each one has its own role for the player, its own enemy, its own wall and its own energy source. Each scale gives something to the others, so there is always a reason to go back.

| | **1. Field** | **2. Planet** | **3. System** | **4. Galaxy** |
|---|---|---|---|---|
| You are | The hero on foot | Builder (Atlas) | Admiral: logistics between planets | Orchestrator: missions |
| Pushes back | WoW-style mobs in camps | The dark: nests that grow back, heat waves at your border | Raider fleets on lanes between planets | Enemy fleets, strongholds, planet killers |
| Exponential wall | Zone level and battery drain rise with distance from the light | Heat: more output means bigger waves | Distance: travel time and transport capacity between planets | Supply lines: distance from home |
| Gives other scales | Catalysts, blueprints, first claims | Hero modules, ships, defenses | Rare materials per planet type | New planet types and biomes, so new field content |
| Energy (Kardashev) | Battery, salvaged solar | Geothermal, then fission, then fusion (**type I**) | Orbital solar, then a star structure (**type II**) | Black hole generators (**type III**) |
| Zoom levels | Close on the hero | Street, district, region, planet | Star system | Galaxy |

Survival, first base and survey were separate stages in an earlier version. They are now the opening of the Planet scale.

### The loop between scales

You play a scale until its wall gets steep. Then you go to another scale, and what you bring back lowers the wall. Examples:

- The Field is too dangerous further out. The Planet makes a better battery module, so the hero goes further.
- The Planet's output is held back. The hero brings a catalyst from the Field that multiplies it.
- The Galaxy finds a new planet type. That planet has new field zones with new drops, so the hero has new reasons to walk.

The hero is never obsolete. What the hero brings back multiplies what already runs, so it is worth more as the empire grows.

### Unlocks: the game zooms out as you grow

The player does not know the scale at the start. Each big step unlocks the next zoom level, and each unlock comes from something you **build**, not from a menu.

| Scale | You build | Unlocks |
|---|---|---|
| Field | charging dock, fabricator, first salvaged solar | Field only, camera close to the hero |
| Planet | first automated machines and a generator | building around the hero, street zoom |
| Planet | a survey or radio tower | **Atlas**: district and region, drones, remote building |
| Planet | a satellite | planet zoom, planet-wide logistics |
| System | a star port and a ship | system zoom, other planets |
| Galaxy | an interstellar drive | galaxy zoom, missions to other systems |
| Galaxy (endgame) | star structures, black hole generators | the endgame |

### The first hour

- You wake up in a dark, cold place with a nearly empty battery.
- You explore, fight and gather to build a first base: a charging dock and a fabricator for hand crafting.
- Early on, crafting needs materials you must go out and get. Your battery limits how far you can go.
- **Hand crafting is the ramp, not the game.** Every item you make by hand soon gets an automated version. After that, making it by hand feels slow.
- **Goal for the first hour:** a stable production line with its own power generation that supports the base.

Stage 1 is worked out in detail in [Stage 1: camps and the Field](#stage-1-camps-and-the-field).

### Hints of what's coming

No story, but small signs that there is more: strange lights in the sky, a broken structure on the horizon, a crashed probe. They make you curious without explaining anything.

## Stage 1: camps and the Field

*Worked out on 2026-12-11.* Stage 1 is the Field scale plus the opening of the Planet scale: you wake up, roam, set up camps and leave them behind, and end with a stable production line and the first zoom out.

### Camps: a base you leave behind

A **camp** is the hero's base of operations. It is not the factory: the camp belongs to the hero and moves with the frontier, while the factory belongs to the planet and grows where the energy is (a geothermal vent, for example).

A camp is built from modules. Each one has its own job and its own clear shape, and each one makes the camp's lit circle a little bigger. A camp looks good because modules are added, not because things are placed freely.

| Module | Job |
|---|---|
| Charging dock | The safe point: recharge, and your spawn point after a shutdown. |
| Storage | Large storage, **local to this camp**. |
| Fabricator | The crafting station. Always shows the next blueprint and what is missing. |
| Teleporter (portal) | Moves the hero, and what the hero carries, to another camp. Unlocks with your second camp, because it needs two ends. |
| Light mast | Makes the lit circle bigger and keeps mobs at a distance. |

**Why you leave a camp behind:** the battery. To go further you need a new charging point further out. Hopping from camp to camp is the core loop of stage 1, and one hop fits a 5 to 15 minute session.

**Choosing a site is the decision.** Sites differ, so placing a camp is a choice and not a chore:
- next to a cold vent: faster charging
- on a ridge: a wider scan
- near a mob camp: risky, but the drops are close

**Old camps go dormant.** Only one camp is active: its dock is your spawn point. When you set up a new one, the old one goes dormant. It keeps its beacon and its storage, stays on the map, and can be a teleport target. You can **dismantle** a dormant camp and get all its resources back. The trail of old camps is your history on the map, and later the seeds of factory regions.

### Carrying is a choice; the portal is the shortcut

Storage is local to each camp, so what you carry matters: the hero's pack is small, and what you leave at a camp stays there. The teleporter solves this in the early game: it moves the hero with a full pack to another camp in an instant. Teleport only goes to **lit camps**, never into the dark. It saves you the walk back, never the walk out, so the battery stays the tension.

This fits the rule that teleporters move the hero and not cargo: the cargo is what the hero carries.

### Surveying: icons on the map

Scanning (a pulse that costs battery) and walking reveal what is around you. What you have found shows as an **icon on the map**. Locked things are promises: the scan says *what* something is, but not yet how to use it ("sealed vault, requires: ???", "deep vein, needs a thermal drill", "mob camp, level 14"). The map icons are the list of things to come back for, and every later stage pays something off from it.

A separate survey screen can come later if the icons are not enough.

### What you find

| Kind | In hour 1 | Pays off later |
|---|---|---|
| Surface scrap | picked up by hand: the first dock and the drill | the hero's upgrades only, never the factory ([SCRAP.md](SCRAP.md)) |
| Veins (iron, copper) | need a tool | the first automated mines |
| Deep nodes | can only be seen | need a building: Planet scale |
| Anomalies, crystals | can only be scanned | need a hero module |
| Cold vents | a charging bonus | your first real energy source |
| Wrecks, a crashed probe | salvage, blueprint fragments | hints of more |
| Dormant machine | can't be fixed yet | repairing it gives your first bot |
| Forerunner ruins | sealed, glyphs that glow faintly | a slow mystery, see below |
| Mob camps | WoW-style, leashed, level shown | drops: catalysts, cores |
| Caves | heavy drain, rich loot | an underground layer later |

**Weather** changes the same ground from session to session: storms raise the drain, the deep cold closes off areas, an aurora might top up your battery in the open.

### The Forerunners

The ruins were left by the **Forerunners**, an older race. There is no story, only clues in the world: you find fragments in hour 1, more on every new planet, and a complete set unlocks something big. They also open the door to **other races** later in the game (as enemies, as allies, or only as ruins: open).

### The Deep Dark

Beyond your light, the land gets darker and the zone level rises with distance. Past a certain distance you are in **the Deep Dark**: the level rises **fast**, the battery drains harder, and the hero's own light shrinks. It has no edge. It is the Field's built-in exponential wall, and it is where the best catalysts drop.

### Pacing inside stage 1

- **Early (0 to 20 minutes):** you wake up next to your crashed pod at 15% battery. You find a salvaged solar cell and build a charging dock. You roam a small circle and learn to scan, gather and fight one kind of mob. Worked out and built (M1): [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md).
- **Middle (20 to 60 minutes):** the first full camp, then leaving it for the first time. The teleporter unlocks with the second camp. You find a cold vent, and the factory starts there.
- **End:** a radio tower unlocks Atlas, and the camera zooms out for the first time. Stage 1 ends with a reveal, not a level-up screen.

**Every session needs a pull.** The fabricator always shows the next blueprint and what is missing, and the scan points roughly where to find it ("copper-bearing signal, north-east"): a direction, not a quest marker.

### Why go back to the Field later

1. **The map icons pay off.** The sealed vault next to where you woke up opens in hour 15.
2. **The world changes.** Terraforming turns your home zone from dark to lit to alive: new creatures, organic resources, different mobs. The place is familiar, but new.
3. **Drops multiply.** Catalysts are worth more as the empire grows.
4. **The hero opens new things first:** a new biome, a new ruin, a new enemy type.
5. **The dark pushes back at the frontier.** Nests regrow out there. Never behind you: cleaning up old ground would be a chore.

### What is new in the Field late in the game

- **A deeper scanner reveals a new layer on old maps:** ruins under the place where you woke up, sealed caves, deep nodes. The same map with new content, for little new art.
- **The hero's verbs change.** Early you walk. Later: a grapple, a short jetpack, a drone companion, a camp dropped from orbit. The first hour on a new planet shrinks to 5 minutes, and then that planet's twist starts.
- **Every planet changes one Field rule.** A tidally locked world where you walk the line between day and night; high gravity, slow and heavy; a world with no scan signal, mapped by walking; a storm world with drain spikes. A new planet is not stage 1 again with new colours; it is stage 1 with a new problem.
- **The Deep Dark** has no edge and the best drops.
- **The Forerunners:** more pieces of the mystery on every planet.
- **Bots take over what you have done before.** Claim crews set up camps for you. The Field you play late in the game is only frontier content.

## The planet's layout

*Worked out on 2026-12-12, after playing M0 on the phone.* M0 showed a lot of different things close to the pod, and the world felt small and busy. The new layout is quiet at the start and opens up as you go out, with much more empty ground between things: room to build later, and a sense of how big the planet is.

### Rings around the pod

What you can find depends on how far you are from the pod. Distances are in world units (wu): the robot is 24 wu (about 1.5 m), so 1 m is about 16 wu, and at full speed the robot covers 1000 wu in 8 seconds. All numbers are in `games/tbd/src/config.js`.

The rings were scaled up on 2026-12-12: the Deep Dark used to start at 7000 wu, about 1 minute from the pod, which left too little room to build.

| Ring | From the pod | What is there |
|---|---|---|
| **Crash site** | 0 to 800 wu | Only your pod, its long skid mark, the wreckage of the landing (10 scrap piles) and the solar cell that broke off. |
| **Veins** | 800 to 3200 wu | Only iron and copper veins, about a dozen. One of each is always in the same place and always long, so every planet starts the same way. |
| **Open land** | 3200 wu to the Deep Dark | Everything: more veins, crystals, scrap, vents, wrecks, probes, ruins, nests, machines, caves. A crawler nest (level 2), the first vent (the future factory site), a wreck and the probe are always in the same place, just past the vein ring. |
| **The Deep Dark** | from 24000 wu (about 3 min 10 s of driving) | As before: the level rises fast. |

Darkness rises quickly at first and then slower, so the land past the vein ring already feels darker. The zone level rises one step every 2500 wu, up to 10 at the Deep Dark.

This follows the first hour: wake up and look around the pod, find the ore you will need, then go further out for energy (the vent) and the first hints of more.

### Veins are seams

A vein is a long, wandering line of ore across the ground (240 to 560 wu, thick in the middle, thin at the ends, sometimes with a branch), not a single point. You find it, and stand next to it, anywhere along its length. On the map it shows as a line.

**Built in M1, on the build grid:** a miner goes on any square the vein runs through, and a longer vein holds more miners. The length of a vein is its capacity. That fits "deposits never run out, the limit is the rate", and it makes choosing where along a vein to build a real choice (close to the vent, or close to the next vein).

### Scenery, solids and building

Rocks were nice to look at but a pain to drive around. So:

- **Scenery is decoration.** Boulders, pebbles, drifts and cracks are painted into the ground and are never solid. There is also much less of it.
- **Only things that mean something are solid:** the pod, wrecks, nests, machines, and later your buildings. They are few and far apart, so driving around them is no chore.
- **Building over scenery clears it**, as in Dyson Sphere Program: place a building and the rocks under it are gone (the chunk is painted again without them). No clearing chores, ever.
- **Blocking terrain (M1, to try):** frozen lakes take no buildings, unless a vein runs through. It is a deliberate rule with its own look (red squares while placing), not rocks in the way. Ridges could cost more later.

The empty ground between the rings' content is where factories go: room around every vein and every vent.

## Energy: the thread through the whole game

### The hero runs on a battery

- **Battery = range.** Walking, attacking, scanning and fabricating cost charge. You recharge inside your powered network. Better batteries and modules let you go further.
- **Harsh zones drain faster.** Deep cold, darkness and storms raise the drain. This is the energy version of WoW level ranges.
- **Shutdown instead of death.** An empty battery or too much damage shuts the hero down. You reboot at your charging dock, which is your saved spawn point.
- **The hero is the first machine.** Later bots are versions of the hero, built by the factory the hero started.

### Light is territory

The powered area is lit, and everything outside it is dark. The world goes through three states:

1. **Dark:** unpowered and unknown.
2. **Lit:** inside your energy network. Safe, and you can recharge there.
3. **Alive:** terraformed. It gets color, life and new resources.

### Energy is the bottleneck at every scale

Every machine needs power, as in DSP. Every scale brings a bigger energy source (examples, not final):

| Scale | Energy source |
|---|---|
| Field | your own battery, salvaged solar cells |
| Planet | geothermal vents and chemical batteries, then fission, then fusion |
| System | orbital solar, then a structure around the star (in the spirit of a Dyson sphere, with its own look) |
| Galaxy | black hole generator |

### Progress is measured in energy

The big number of the game is your **total energy output**. It follows the real Kardashev scale: type I uses the energy of a planet, type II of a star, type III of a galaxy. You can see it as light spreading over the planet, then over stars.

## Pushback: the dark and heat

Expansion is only fun when something pushes back. If the next piece of land or the next planet only waits for you, expanding is busywork.

- **The goal: push the dark back with light.** Your lit area is the front line.
- **Every scale has its own enemy.** See the table in [The four scales](#the-four-scales). Whether it is one faction in a different form per scale, or a different enemy per scale, is still open.
- **Heat triggers attacks.** Your energy output attracts attacks, in waves. If you expand aggressively, the pressure grows. If you turtle, it stays manageable. The player chooses their own difficulty.
- **Attacks hit the frontier, not the core.** A fortified area goes quiet: raids still come, but your defense holds and they are no longer a problem. Danger stays where you are expanding.
- **Planet killers are a player tool first:** a late-game way to wipe out an enemy stronghold. Whether enemies can use them too is open.

### Movement without pathfinding

A rule for the maps and the code: no hours spent debugging pathfinding.

- **Field:** mobs stay leashed to their camp in open terrain. They only need short-range steering, no long paths.
- **Planet, System, Galaxy:** movement runs on a **graph**. Waves travel between regions. Fleets travel along lanes between planets and stars, as in OGame.
- **Battles at higher scales are resolved as numbers.** The visuals show the result. This also keeps the game fast on a phone.

## Exploring is not swiping the map

If Atlas showed the whole world, there would be nothing to explore. Two rules prevent this.

1. **Atlas only shows what the hero has seen.** Unknown land is dark. Land you passed through earlier shows as a sketch (terrain only).
2. **You can only build inside a claim.** The hero walks to a place and plants a beacon or hub in person. After that, you can build anything inside its coverage from Atlas.

The claim is the same thing as hub coverage in the logistics design. Expansion starts with a trip. Density happens on the map.

## Zoom levels (semantic zoom)

Zooming out does not just make things smaller. It changes what you see, and the game hides detail that does not matter at that scale. This keeps the screen readable and the phone fast.

| Scale | Zoom | You see | You manage |
|---|---|---|---|
| Planet | Street | Buildings, drones, the hero | Place and upgrade buildings |
| Planet | District | Clusters as blocks, flows as lines | Factory layout, warehouse policies |
| Planet | Region | Hubs, coverage, throughput numbers, bottleneck markers | Hub placement, capacity |
| Planet | Planet | Regions as nodes, transfers as flow lines (rates) | Inter-regional transfers, terraforming, planetary defense |
| System | System | Planets as nodes, lanes | Ships, fleets, which planet does what |
| Galaxy | Galaxy | Systems as nodes, routes | Missions, fleets, the front line |

## Numbers and growth

- **DSP-style rates.** Production is items per minute. Growth comes from more buildings, better tiers and better logistics, not from exponents.
- **The game does the ratio math.** The player expands; the game says what is missing and can offer to place it.
- **Growth must be visible, not only countable.** Higher tiers make bigger buildings and more activity on screen. The number is not the game. Seeing the factory grow is.
- **Tiers give steps.** Each tier of a building (Mk1, Mk2, Mk3) gives a clear jump in rate. This keeps some of the satisfying feel of an idle game while the logistics stay real.
- **The simulation only uses rates,** never individual items. This scales to thousands of buildings on a phone.

## The field: exploring and enemies

- **Zones have a level range.** Danger rises with distance from your territory. In space, it rises with each new system.
- **The lit area is safe. The dark is wild.** Expanding your energy network pushes the wild back.
- **Mobs live in camps and respawn,** as in WoW. You can farm them.
- **Mobs and ruins drop what the factory can never make:** catalysts, cores, modules and blueprint fragments. These multiply the output of what already runs. They never add raw materials, which would be worthless late in the game.
- **Each planet type has its own field zones and drops,** so new planets bring new reasons to go out on foot.
- **Teleporters move the hero,** not cargo. The hero can drop onto any claimed planet for an expedition, so going back to earlier ground is a real choice.
- **Shutdown:** you reboot at your charging dock. See [Energy](#energy-the-thread-through-the-whole-game).

## Alive: terraforming

- Terraformers (water, atmosphere, soil, seeds) make your coverage area alive first. Life then spreads slowly outward.
- **Life unlocks content.** A dead planet cannot make organic materials. A living planet can. New biomes bring new creatures, plants and resources.
- Industry heals the planet instead of polluting it. Early heavy industry could still be dirty, which gives a reason to clean up later. (Open.)

## The orchestrator: first by hand, then automated

DSP does this for production: you craft by hand first, then assemblers take over. This game does the same for actions.

| Action | Early: the hero does it | Later: automated |
|---|---|---|
| Building | Placed in Atlas, built by construction drones | Blueprints, whole districts at once |
| Exploring | Walking in the field | Scout drones, then survey missions to other systems |
| Claiming | The hero plants a beacon | Claim crews |
| Gathering rares | The hero kills, mines and loots | Expedition squads |
| Combat | The hero fights | Security units clear known zones, fleets fight in space |

**Missions** are the late-game automation layer for actions, as factories are for items. Example: tell a commander to "explore this star system and report back" or "build a factory there". A mission has:
- a goal
- a crew
- a cost
- a duration in game time
- a risk
- a report when it's done

A crew can come back damaged or with nothing, but never with a loss that hurts the player.

The hero stays at the frontier: a new planet, a new enemy type, a new biome or a ruin always needs the hero the first time.

## Space: System and Galaxy

Space is one more zoom level out in Atlas. There are a few planets per system, seeded, and each has a clear role. For example:
- a volcanic world for metals
- an ice world for water and coolant
- a world with ruins for blueprints

Each one starts dark and needs a hero expedition for the first claim. Each new planet type brings new field zones and drops. We avoid endless random planets: they make each planet meaningless and add a lot of scope.

### Ideas for space (proposed, not decided)

- **Star ports** start exploration of the solar system.
- **Fleets, OGame style.** A planet has a fleet capacity. You send fleets on missions: move, attack, defend. Battles are visible on screen, but resolved as numbers. An alternative is one large fleet that you steer, which is a force on its own. (Open.)
- **Planetary defense** protects planets against raids and fleets.
- **Planet killers** destroy enemy strongholds, as in Planetary Annihilation.
- **Teleporters** move the hero between claimed planets.

## Open questions

1. **Art style per zoom level:** how literal is the "Google Maps" look? A clean, flat map at every level, or detailed top-down art that becomes map-like when you zoom out?
2. **Field combat on touch:** controls, and how timing and weight work top-down.
3. **Hero progression:** levels, modules from the factory, or both?
4. **How recipes unlock:** research, blueprints the hero finds, or both? This ties to "the hero unlocks new kinds".
5. **Charging docks:** one active camp at a time, its dock is the spawn point; old camps go dormant (decided). Still open: do you lose anything at a shutdown, and can a dormant camp's dock be reactivated?
6. **Enemies:** one faction with a different form per scale, or a different enemy per scale? Rogue machines, alien creatures, or both? The Forerunners open the door to other races: as enemies, allies, or only ruins?
7. **Loss:** what can you lose to an attack? An outpost, a whole planet, or never anything you built?
8. **The System scale:** what do you *do* in a star system that you cannot do on a planet or in the galaxy? "Rare materials" is a resource, not a feeling. This is the weakest cell in the four-scales table.
9. **Exponential walls:** the exact curve per scale, and how much another scale lowers it.
10. **Energy sources:** the exact list per scale, and how each one changes the gameplay.
11. **Missions and fleets:** what are commanders or bots, how do you get them, how many can run at once? Fleet capacity per planet, or one large steerable fleet?
12. **Technology:** engine and rendering for a zoomable 2D world, from street to galaxy, on a phone.
13. **Name.**
14. **Art style:** Dead is the start of the game (2026-12-12). Still open: how the look changes as land goes from dark to lit to alive. Frost, or something warmer, could be how lit land looks.
15. **Blocking terrain:** frozen lakes take no buildings in M1 (to try on the phone). Should ridges cost more? See [Scenery, solids and building](#scenery-solids-and-building).
16. **The first 20 minutes:** pacing, storage, auto-fire, solar panels on a dark planet, grid size, what a shutdown costs: see [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md#open-points-to-try-on-the-phone).

The logistics questions are in [LOGISTICS.md](LOGISTICS.md) (sections 14 and 16).

## Prototype

### M2: bases, portals and the first factory (built 2026-12-15)

After playing M1 on the phone: far fewer veins (the vent got two short veins of its own), as many charging docks as you like (each starts a base with storage, portals and a quantum fabricator inside its circle), portals between bases that you can name, a power grid with a thermal tap on the vent and pylons, arc smelters, forming presses, an assembler, a research center with endless research (battery from kWh up past a GJ, weapon power, drone speed) and missiles, drone hubs that move items, building panels, dismantling, and a map that zooms like Google Maps with filters. All of it is in [BASES-AND-FACTORY.md](BASES-AND-FACTORY.md). It replaces part of [Camps](#camps-a-base-you-leave-behind): old bases don't go dormant (yet), every dock charges you, and the last one you charged at is home. Save format 4: older saves start over.

### M1: the first 20 minutes (built 2026-12-12)

On top of M0: a battery and a hull, scrap and the pod's lost solar cell to pick up, a hand drill to mine veins, crawlers that chase and bite and drop cores, a square build grid with a charging dock, solar panels and miners, power, a goal card, and a shutdown. Dead is the default style, and the rings are scaled up. All of it is in [FIRST-20-MINUTES.md](FIRST-20-MINUTES.md). Save format 3: older saves start over.

### M0: look around (built 2026-12-11, reworked 2026-12-12)

In `games/tbd/`, in release builds with a Prototype tag on the hub card. Goal: drive around a dark, cold planet and settle the look and the layout. Nothing to gather, build or fight yet.

- **A seeded planet** with no edge, generated in chunks: frost plains, rock fields, frozen lakes, ridges and craters, broader than in the first version.
- **Laid out in rings** (see [The planet's layout](#the-planets-layout)): the crash site with the pod and its skid mark, then only veins, then everything else, with lots of room in between.
- **The things to find from [What you find](#what-you-find):** scrap, iron and copper veins (seams, not points), crystals, cold vents, wrecks, a crashed probe, a dormant machine, Forerunner ruins, mob camps with leashed crawlers, caves. They don't do anything yet.
- **Darkness and light:** the hero's headlamp and a small glow; vents, crystals, ruins and the crashed pod give light too. The further from the pod, the darker. Past 7000 wu you are in **the Deep Dark** (zone level shown at the top).
- **Scan:** a pulse (1000 wu) that puts what is near you on the map as icons, and points at them on screen for a moment.
- **Map:** only what you have seen, with the icons you found, and veins as lines.
- **Two art styles** (the start screen, a button at the top, and the menu). The first version compared four (Frost, Atlas, Pixel, Signal); Frost won on 2026-12-11.
  - **Frost:** painted and shaded, soft light, snow in the air, frost on the rocks.
  - **Dead:** Frost taken further, to compare: pale ash and black glass where the lakes were, almost no colour, broad streaks scoured by the wind, dust blowing past instead of snow falling, deeper darkness. The pod's window, the vents, the ore and the ruins are the only colour left.
- **Rocks are scenery:** nothing but the things themselves is solid.
- **Controls:** drag anywhere to drive (a stick appears under your thumb), pinch or the mouse wheel to zoom, WASD or arrow keys on a computer.
- Saves the planet, position, style, map and icons (`tbd.v1`, format 2; older saves start over on a new planet). "New planet" in the menu starts over with another seed.
- **Dev mode** for testing, also on the phone: see below.

Code: `src/config.js` (every number: rings, grids, veins, scan), `src/world.js` (the seeded world, no browser), `src/styles.js` (Frost and Dead: colours and how each paints the ground), `src/render.js` (chunks, veins, lighting, the hero), `src/dev.js` and `src/scenarios.js` (dev mode), `game.js` (input, HUD, map, saving). Tests: `npm run test:tbd` and `tests/tbd/e2e.mjs`.

### Dev mode

So you don't have to play the start twenty times to see how the game looks an hour in. It ships in release builds, switched off, so it works on the Azure site on the phone.

- **Switch it on:** add `?dev` to the address (`…/games/tbd/index.html?dev`), or tap the TBD logo on the start screen five times. It stays on until `?dev=0` or "Switch dev mode off" in its panel.
- **The DEV button** (above the map button) opens a panel with:
  - **Scenarios:** *Wake up*, *After 20 minutes* (the wreckage picked up, a dock by the pod, the drill, a powered miner on the first iron vein), *After 1 hour* (also a copper miner, the battery module, out to the first vent), *After 2 hours* (a second base at the vent, portals, and the first factory with drone hubs: see [BASES-AND-FACTORY.md](BASES-AND-FACTORY.md#dev-mode)). They use the planet you are on.
  - **Teleport:** to the pod, each of your bases in turn, the nearest thing of each kind, or the edge of each ring.
  - **Show:** lights on (no darkness), fast (5× speed), the rings on the ground and on the map.
  - **Map and pack:** reveal 3000 wu around you, fill the battery and hull, give 30 of everything, finish the current research.

**Scenarios are code, not recorded saves.** A scenario drives a route over the current planet and does what a player would have done on the way: see the land, find what it passes, scan now and then (`src/scenarios.js`). A recorded save breaks whenever the save format or the world changes; a scenario is built again from the seed every time, so it keeps working. As the game grows, each scenario grows with it: since M1 they also pick up the wreckage and build the dock and miners on the grid, and later scenarios add the first production line. Later still, an autoplayer (as in Driftlight and Skyloop) can play the first hour for real, which also tests the pacing.
