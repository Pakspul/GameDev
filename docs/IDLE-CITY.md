# Idle City (draft)

**Working title, a design draft, nothing built yet.** Idle Miner grows into the first part of a bigger idle game: a region where you buy land and give each plot a purpose. The mine makes the raw materials, factories turn them into better things, and a town grows on what they make. This page collects the discussion of 19 December 2026; it changes as we decide things. The mine itself is in [IDLE-MINER.md](IDLE-MINER.md), the yardstick for idle games in [IDLE-IDEAS.md](IDLE-IDEAS.md).

## Why

- **The mine's late game runs out.** By 4–5 hours the autoplayer's sites run into each other and the fence, and a 1000 m pit takes all the land there is. More land gives more of the same; a new *purpose* for land gives something new to do.
- It follows [IDLE-IDEAS.md](IDLE-IDEAS.md): the game keeps unfolding (a new kind of plot opens), expand instead of resetting (the mine keeps running while you build next to it), more than one resource (copper and iron become things to use, not just dollars), automation is a promotion (the mine runs itself, your attention moves to what's new).
- Idle Miner's own *Next* already pointed here: "one day the buyer of an order becomes your own brickworks or smelter."

## What we decided so far (the player's answers)

| Question | Answer |
|---|---|
| How big? | 10 times the area of today's land (about 950 × 650 m), bought plot by plot |
| What's the land for? | First more digging; later other purposes |
| What else besides mining? | Factories that process ore into higher-grade things |
| A town or numbers? | A town you see developing |
| Free placement? | Not for now: you buy a plot and give it a purpose; the game lays out what's inside |
| Logistics? | Yes, as a way to raise throughput: from road to rail to air |

## The loop

```
mine (ore, stone, clay)  →  factories (ingots, parts, goods)  →  town (grows, wants more)
        ↑                          │                                  │
        └── steel for bigger machines, explosives          workers and money ──┘
```

- The **mine** is today's game: where to dig, crews, haulers, wash plants.
- **Factories** take what the mine digs and make something worth more. Some of it goes back to the mine (steel for bigger trucks and excavators, explosives for blasting), so the mine and the factories need each other.
- The **town** grows on what the factories make, and gives back workers (hiring needs people, not only money) and money.
- The low layers become useful: today topsoil, clay and gravel are only cheap dirt, but bricks and concrete are what the town is built of.

A first idea for the chains, few and short (content is the bottleneck: keep it as data):

| From the mine | Factory | Goes to |
|---|---|---|
| clay, topsoil | brickworks → bricks | houses grow |
| gravel, stone | crusher and cement works → concrete | bigger buildings, roads, rail |
| iron | smelter → steel → machine parts | the mine's machines, trucks, factories |
| copper (+ silver) | smelter → wire → electronics | the town's higher levels, export |
| gold, silver, gems | refinery → jewellery | export by air (light, worth a lot) |

## Logistics without routing

The player's rule from [IDLE-IDEAS.md](IDLE-IDEAS.md): *automation yes, logistics no: no belts, no routing, no free placement.* The player also wants transport to matter: going from road to rail to air raises throughput. The idea that keeps both:

- **What a plot makes is available everywhere**, but only as fast as its transport carries it. There are no routes to draw: every plot ships to the region, and the HUD shows the slowest step of the chain, like today's dig → haul → wash.
- **Transport is a choice of plot purpose and upgrades, not lines you draw.**
  - **Road**: every plot has one from the start; the game lays it out (like the haul roads today). Upgrades add lanes and better trucks. Cheap, slow, carries anything.
  - **Rail**: a *rail yard* is a purpose for a plot. It speeds up everything within its reach (a radius), and the game lays the track to the plots it serves. Best for bulk: ore, stone, bricks.
  - **Air**: an *airfield* is a purpose for a plot, expensive, with a big reach. It carries little by weight, so it pays for light, valuable goods: gold, gems, jewellery, electronics.
- The decision is **where** a rail yard or airfield goes (which plots it reaches) and **what** it carries. Moving one or changing a plot's purpose refunds it fully, so no early choice is wrong for good.
- On screen: trucks on the roads, trains on the track, planes landing. It looks like logistics, but you never route a belt.

> [FREIGHTOWN.md](FREIGHTOWN.md) (22 December 2026) is a separate prototype that starts at the city: zoning, roads, rail, an airport and factories. What works there can come back here.

## The town

- **Housing** is a purpose for a plot. Houses grow in place, level by level (huts, houses, terraces, flats, towers), when the town has what that level needs: bricks first, then concrete, steel, electronics.
- People are workers: the mine and the factories hire from the town, so the town's size caps how big they can get.
- The town wants things (an order board like today's buyer at the gate), and filling them makes it grow.
- Models from Blender, like the mine's.

## The map and the zoom

- One map, about 950 × 650 m, plot by plot. Zoomed out you see the region and its plots (the "city" view); zoomed in you're in a mine or a factory as close as today.
- That needs the technical work first (see the discussion in [IDLE-MINER.md](IDLE-MINER.md) *Next*): the ground in tiles that are only drawn and repainted where needed, less detail when zoomed out (full detail from a certain zoom), a smooth zoom from 15 m to the whole map that zooms where you pinch, a depth grid that only stores ground that was dug.
- Open: is 950 × 650 m enough for a town next to a mine? The sparse depth grid allows a much bigger map if needed.

## The steps

1. **Tiles, less detail when zoomed out, and the new zoom.** Faster, nothing changes for the player. *Done 19 December 2026* ([IDLE-MINER.md](IDLE-MINER.md), *The ground on screen*).
2. **10× the land, plot by plot, for more digging**, and a rebalance so the mine's late game keeps going. A playtest. *Done 19 December 2026, waiting for the playtest*: up to 13 strips a side, about 960 × 664 m in all, priced by area; up to eight plants and 96 haulers; the autoplayer now earns more until about 13 hours instead of stopping at 4 h 45 min, then $30–55B an hour, with 37 of 48 plots bought by 16 hours ([IDLE-MINER.md](IDLE-MINER.md), *Land* and *Pace*).
3. **The first factory and road transport**: a brickworks or smelter on a plot, fed by the mine, with orders. The test: is the game better with it?
4. **Housing and a growing town**, workers from the town.
5. **Rail yards and airfields.**

Each step is played on a phone before the next one starts.

## Open questions

- What does the town give that money doesn't? (Workers, yes; anything else?)
- Does a factory have hands-on detail like the mine (where machines stand), or is it a building that grows by level?
- Does the region end (a finished city, a big project) or go on with new kinds of plots?
- A name of our own for the whole game.
