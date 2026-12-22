# Freightown

A city builder that runs on freight (working title, prototype of 22 December 2026). You zone the land and lay the roads, rails and an airport; the city builds itself, and every load of cargo in it is made, driven, worked and used up for real. It answers the question in the request: *does logistics work as the heart of a SimCity / Pocket City kind of game?* Play it, then change the numbers.

It is a separate game from Idle Miner. [IDLE-CITY.md](IDLE-CITY.md) grows a mine into a town step by step; Freightown starts at the city, so ideas can be tried here first.

## The game in one minute

1. **Zone.** Homes, shops, a factory, raw materials. Something goes up by itself when the lot has a road to the trade depot and the town wants it (the bars H, S and W at the top left).
2. **The ground decides** what a raw materials lot gives: forest → wood, good soil → grain, red ground → iron ore, dark ground → oil.
3. **Cargo drives itself.** Nobody draws routes. You build the network.
4. **Every load that's used up pays**: in shops (1.4 × the base price), by builders (1.35 ×), at the trade depot (the export price), by train to the north edge (1.25 × export), by plane (1.5 to 2.1 ×).
5. **The town grows**: happy homes order planks for level 2 and planks + steel for a tower. New tools open as the town grows.

## The flow: made → worked → used up

| Raw (made) | Factory | Product | Used up by |
|---|---|---|---|
| Wood | Sawmill | Planks | Builders, furniture, export |
| Grain | Food factory | Food | Shops, export |
| Iron ore | Steelworks | Steel | Builders, furniture, electronics, export |
| Oil | Plastics plant | Plastic | Electronics, export |
| Planks + steel | Furniture factory | Furniture | Shops of level 2 and up, export |
| Steel + plastic | Electronics factory | Electronics | Shops of level 3, export |

A factory picks a recipe itself, from what's made nearby; tap it to choose another. The **Cargo** sheet shows per good what's made a minute and where it goes, the price now, and a switch that stops its export (to keep planks for your own builders). The export price of a good drops the more you send and recovers with time, down to 40%.

## Logistics

- Every raw lot has 2 trucks, a factory 3, a station 4. A truck is busy for as long as it drives, **also back empty**. So distance and jams cost output, not just time.
- Each building with a load ready and a truck at home picks the best buyer: how much it wants the load, what it pays, and how long the drive is *in the traffic of now*. Routes avoid jams, so a second road really helps.
- Traffic queues for real: vehicles keep their distance, crossroads let one through at a time, a level crossing closes for a train. Avenues have two lanes, are faster, and their crossroads take more than twice as much.
- **Rail**: a station needs a road on one side and rail on another. If a line makes the trip quicker, cargo goes by itself to the station, by train (3 wagons, 8 loads each), and the other station's trucks bring it to the door. A line to the track at the north edge exports.
- **The airport** (4 × 4) flies out electronics, furniture and food, and brings visitors to the shops.
- The layers button shows traffic, happy homes and smoke, or the ground.

## People

Happiness of a home starts at 52. Parks (up to +22), food (+16), furniture (+10) and electronics (+6) in the shops add to it; smoke (−46), no work (−18), no shops (−8) and a jam at the door (−10) take from it. Above 52 it can become level 2, above 64 a tower. A home's panel shows the sum. Too few workers slows everything down.

## Choices that follow from [MISSION.md](MISSION.md)

- Clearing gives back every dollar, so trying a layout costs nothing and you can't get stuck.
- No timers to wait for, no currency to buy. The city stands still while the game is closed: nothing goes wrong, nothing is missed.
- One goal at a time (15 of them), with how to do it. They can be ignored.

## Where things are

| File | What |
|---|---|
| `games/freightown/src/config.js` | Every number, the goods, recipes, unlocks and goals as data. **Start here to change the balance.** |
| `src/map.js` | The land from a seed: river, forest, soil, ore and oil |
| `src/sim.js` | The rules (no browser): `plan` / `build` / `undo` / `clear`, `step`, dispatch, traffic, trains, growth, saving |
| `src/bot.js` | The autoplayer: builds a whole city with the player's own calls |
| `src/kit.js`, `src/render.js` | Reading the models; roads, rails and land in code; the 3D view |
| `game.js`, `strings.js`, `style.css` | Touches, toolbar, panels, texts, the road-sign look |
| `blender/freightown/models.py` | All 44 models → `models/town.glb` (`npm run freightown:models`) |

**A new good or factory**: add the good and the recipe in `config.js`, the names in `strings.js` (`good.…`, `kind.…`, `unlock.…`), a model with the recipe's `kind` as its name in `models.py`, and that name in `render.js` (`names`, `PAINT`). Trucks, panels and the Cargo sheet follow.

**Models**: one tile is 4 units and a building's front is Blender's −Y. A material called `paint` takes a colour per copy, `window` glows at night, `lamp` and `fire` glow.

The hub's card is a still from the game: `npm run freightown:cover`.

## Developer switch on the phone

Add `?dev` after `index.html`. Buttons at the left: **+$50k**, **unlock** (every tool), **×12** speed, **bot +5 min** (the autoplayer builds on in your city; best in an empty one), **+¼ day** (see it at night).

## Pace

`tests/freightown/rules.test.mjs` holds the autoplayer to bands on two maps. It never hesitates, so a person takes a good deal longer.

| Autoplayer | 3 min | 10 min | 16 to 18 min | 30 min |
|---|---|---|---|---|
| Residents | 140–170 | 300–1,000 (band) | all goals done | 1,250–1,460 |

After the last goal money piles up ($225,000 to $350,000 at 30 minutes): there's nothing big left to spend it on yet.

A city of 25 minutes costs about 0.04 ms of rules a frame on the test machine and draws about 950,000 triangles with shadows (550,000 without; shadows are redrawn every other frame). A phone that can't keep up gets fewer pixels. The frame rate on a real phone is **not measured yet**.

## Known limits of this first version

- Trains on one line don't see each other: they pass through a train that waits.
- No power, water, schools, police or public transport. Residents' cars are for show and to fill the roads; they aren't tied to a home and a job.
- One map size (48 × 48), one airport kind, no one-way roads, tunnels or motorways.
- Cargo on the road goes back to its origin when a game is loaded.

## To find out by playing

1. **Is the logistics fun or a chore?** Trucks find their own way now. If you want more grip: truck counts per building, priorities, or lines you draw yourself.
2. Is it clear *why* something stands still? (The signs over buildings, the panel.)
3. Is drawing with one finger and moving with two comfortable?
4. The pace: does it unfold too fast, or drag before the railway?
5. What should money be for in the end: landmarks, a second map, more land?
6. The name.

## Ideas for next steps

- Orders: a ship, a festival or a neighbouring town asks for 40 furniture in 10 minutes.
- More chains (glass, bricks, bread, cars), and warehouses as a buffer and a hub.
- Bus and tram, so residents take the road less.
- Power: burning wood or oil, later wind, as another way to use up cargo.
- Buying neighbouring land with other ground.
