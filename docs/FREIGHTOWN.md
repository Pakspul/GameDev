# Freightown

A city builder that runs on freight (working title, prototype of 22 December 2026, expanded the same day with skyscrapers, a metro over and under the ground, new industry and four times the land). You zone the land and lay the roads, rails, metro and an airport; the city builds itself, and every load of cargo in it is made, driven, worked and used up for real. It answers the question in the request: *does logistics work as the heart of a SimCity / Pocket City kind of game?* Play it, then change the numbers.

It is a separate game from Idle Miner. [IDLE-CITY.md](IDLE-CITY.md) grows a mine into a town step by step; Freightown starts at the city, so ideas can be tried here first.

## The game in one minute

1. **Zone.** Homes, shops, offices, a factory, raw materials. Something goes up by itself when the lot has a road to the trade depot and the town wants it (the bars H, S and W at the top left).
2. **The ground decides** what a raw materials lot gives: forest → wood, good soil → grain, red → iron ore, dark → oil, grey → stone, pale → sand.
3. **Cargo drives itself.** Nobody draws routes. You build the network.
4. **Every load that's used up pays**: in shops (1.4 × the base price), by builders (1.35 ×), at the trade depot (the export price), by train to the north (1.25 × export), by plane (1.5 to 2.1 ×).
5. **The town grows**: happy homes order planks for level 2, planks + steel for a tower block, and concrete + steel + glass for a skyscraper. New tools open as the town grows.
6. **The city gets big**: buy land, build a metro so people leave the roads to your trucks, and watch the skyline rise around its stations.

## The flow: made → worked → used up

| Raw (made) | Factory | Product | Used up by |
|---|---|---|---|
| Wood | Sawmill | Planks | Builders, furniture, export |
| Grain | Food factory | Food | Shops, export |
| Iron ore | Steelworks | Steel | Builders, furniture, electronics, cars, export |
| Oil | Plastics plant | Plastic | Electronics, cars, export |
| Stone | Concrete plant | Concrete | Builders of metro stations, office towers and skyscrapers, export |
| Sand | Glassworks | Glass | Builders of skyscrapers, cars, export |
| Planks + steel | Furniture factory | Furniture | Shops of level 2 and up, offices, export |
| Steel + plastic | Electronics factory | Electronics | Shops of level 3, big offices, export |
| Steel + plastic + glass | Car factory | Cars | Shops of level 3, export |

A factory picks a recipe itself, from what's made nearby; tap it to choose another. The **Cargo** sheet shows per good what's made a minute and where it goes, the price now, and a switch that stops its export (to keep planks for your own builders). The export price of a good drops the more you send and recovers with time, down to 40%.

Metro stations you've paid for get their concrete and steel before anything else does.

## Logistics

- Every raw lot has 2 trucks, a factory 3, a station 4. A truck is busy for as long as it drives, **also back empty**. So distance and jams cost output, not just time.
- Each building with a load ready and a truck at home picks the best buyer: how much it wants the load, what it pays, and how long the drive is *in the traffic of now*. Routes avoid jams, so a second road really helps.
- Traffic queues for real: vehicles keep their distance, crossroads let one through at a time, a level crossing closes for a train. Avenues have two lanes, are faster, and their crossroads take more than twice as much.
- **Rail**: a station needs a road on one side and rail on another. If a line makes the trip quicker, cargo goes by itself to the station, by train (3 wagons, 8 loads each), and the other station's trucks bring it to the door. A line to the track that comes in from the north exports.
- **The airport** (4 × 4) flies out electronics, furniture and food, and brings visitors to the shops.
- The layers button shows traffic, happy homes and smoke, the metro (with its tunnels), or the ground.

## The metro

- **Stations** are one tile, also on a straight piece of street. **Elevated** track goes over streets, rails and water; a **tunnel** goes under everything, houses too, and costs more than twice as much. Start a tunnel on elevated track and it slopes down by itself.
- Track that joins two stations or more is a line, with its own colour and trains (one for every 16 tiles there and back). Where two lines meet at a station, over or under the ground, people change; a trip has one change at most.
- Every trip from home to work or shop compares: walk + wait + ride against the drive in the traffic of now plus parking. Whoever takes the metro pays a ticket, waits on the platform, and **isn't a car on the road**.
- People walk 7 tiles to a station. Homes within reach are happier (+10), and only there can a tower block or office tower become a **skyscraper**.
- Clear removes what's above the ground. With the metro layer on, it removes tunnels and only those.

## Skyscrapers

| Level | Homes hold | Offices hold | Builders want (home / office) |
|---|---|---|---|
| 1 | 6 people | 10 jobs | nothing |
| 2 | 15 | 28 | 1 planks / 1 planks + 1 steel |
| 3 (tower, four neighbours in a square) | 96 | 150 | 2 planks + 3 steel / 3 steel + 4 concrete |
| 4 (skyscraper, metro in walking distance) | 340 | 520 | 8 concrete + 6 steel + 6 glass / 8 concrete + 8 steel + 10 glass |

One goes up at a time, two from 2,500 residents. Offices use up furniture and, from level 3, electronics; without them they earn half.

## Land

The map is 96 × 96 tiles. You start with the 48 × 48 of the first version; the rest is for sale in pieces of 24 × 24 from 150 residents, next to land you own. Tap it to see what's in the ground. The first costs $12,000, each next one 27% more. Stone and sand mostly lie out there.

## People

Happiness of a home starts at 52. Parks (up to +22), food (+16), furniture (+10), a metro station (+10), a school (+7), a clinic (+7), electronics (+6) and cars (+4) add to it; smoke (−46), no work (−18), a jam at the door (−10) and no shops (−8) take from it, and so does size: from 700 residents people expect more, up to −20 at 5,000. Above 52 a home can become level 2, above 64 a tower block, above 70 a skyscraper. A home's panel shows the sum. Too few workers slows everything down.

## Choices that follow from [MISSION.md](MISSION.md)

- Clearing gives back every dollar, so trying a layout costs nothing and you can't get stuck.
- No timers to wait for, no currency to buy. The city stands still while the game is closed: nothing goes wrong, nothing is missed.
- One goal at a time (25 of them), with how to do it. They can be ignored.

## Where things are

| File | What |
|---|---|
| `games/freightown/src/config.js` | Every number, the goods, recipes, unlocks and goals as data. **Start here to change the balance.** |
| `src/map.js` | The land from a seed: river, forest, soil, ore, oil, stone and sand. The first 48 × 48 are the same as in the first version, so old cities still fit |
| `src/sim.js` | The rules (no browser): `plan` / `build` / `undo` / `clear`, `step`, dispatch, traffic, trains, land, metro lines and trips, growth, saving (`v: 2`; a save of the first version is moved onto the bigger map when it loads) |
| `src/bot.js` | The autoplayer: builds a whole city with the player's own calls |
| `src/kit.js`, `src/render.js` | Reading the models; roads, rails, metro track and land in code; the 3D view, which draws only the cells in sight and simpler buildings from far away |
| `game.js`, `strings.js`, `style.css` | Touches, toolbar, panels, texts, the road-sign look |
| `blender/freightown/` | All 84 models → `models/town.glb` (`npm run freightown:models`): `shapes.py` (walls, windows, roofs, plans), `town.py` (homes, shops, offices, skyscrapers, services), `industry.py`, `transport.py`, and `pack.py`, which stores coordinates as whole numbers so the file is 2.9 MB instead of 6.7 |

**A new good or factory**: add the good and the recipe in `config.js`, the names in `strings.js` (`good.…`, `kind.…`, `unlock.…`), a model with the recipe's `kind` as its name in `blender/freightown/industry.py`, and that name in `render.js` (`names`, `PAINT`). Trucks, panels and the Cargo sheet follow.

**Models**: one tile is 4 units and a building's front is Blender's −Y. A material called `paint` takes a colour per copy, `window` mirrors the sky by day and glows at night, `lamp` and `fire` glow. What's collected in a model's `fine` part (window frames, flower boxes, things on roofs) isn't drawn from far away.

The hub's card is a still from the game: `npm run freightown:cover`.

## Developer switch on the phone

Add `?dev` after `index.html`. Buttons at the left: **+$50k**, **unlock** (every tool), **×12** speed, **bot +5 min** (the autoplayer builds on in your city; best in an empty one), **+¼ day** (see it at night), **all land** (every piece is yours).

## Pace

`tests/freightown/pace-1.test.mjs` and `pace-2.test.mjs` hold the autoplayer to bands on two maps. It never hesitates, so a person takes a good deal longer.

| Autoplayer | 3 min | 10 min | 25 min | 40 min |
|---|---|---|---|---|
| Residents, map 1 | 60–260 (band) | 300–1,000 (band) | about 3,000 | about 5,500, all goals done at 41 min |

On map 1 the metro opens around minute 21 and the first skyscraper stands around minute 28. On maps 2 and 3 the autoplayer gets its metro, but few or no skyscrapers within the hour: it seldom puts four homes in a square there. The game's panel tells a player about that square; the autoplayer doesn't read it.

A city of 4,200 residents costs about 0.3 ms of rules a step on the test machine and draws 640,000 to 940,000 triangles a frame, shadows included, whether you're close by or see the whole map. That's about what the first version drew for a city of 1,300. A phone that can't keep up gets fewer pixels. The frame rate on a real phone is **not measured yet**.

## Known limits

- Freight trains on one line don't see each other: they pass through a train that waits. (Metro trains do keep their distance.)
- No power, water, police or buses. Residents' cars are drawn for part of the trips; they aren't tied to one home and one job.
- The metro has no timetable or line editor: where the track goes is where the train goes. A trip has one change at most.
- One airport kind, no one-way roads, road tunnels or motorways.
- Cargo on the road goes back to its origin when a game is loaded, and people on a metro train go home.

## To find out by playing

1. **Is the logistics fun or a chore?** Trucks find their own way now. If you want more grip: truck counts per building, priorities, or lines you draw yourself.
2. Is it clear *why* something stands still? (The signs over buildings, the panel.)
3. Is drawing with one finger and moving with two comfortable?
4. The pace: does it unfold too fast, or drag before the railway?
5. Is the metro worth building for what it does to the roads, or only for the goal? Is over / under / clear clear with one finger?
6. Do you find out by yourself what a skyscraper needs? And that land is for sale?
7. Does the middle (450 to 1,100 residents: stone, offices, sand, metro) come too fast after each other?
8. The name.

## Ideas for next steps

- Orders: a ship, a festival or a neighbouring town asks for 40 furniture in 10 minutes.
- Landmarks as something big to spend money and cargo on: a stadium, a television tower, a central station.
- Warehouses as a buffer and a hub, and a harbour on the river.
- Tram and bus, for the parts of town where a metro is too much.
- Power: burning wood or oil, later wind, as another way to use up cargo.
