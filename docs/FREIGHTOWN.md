# Freightown

A city builder that runs on freight (working title, prototype of 22 December 2026, expanded the same day with skyscrapers, a metro over and under the ground, new industry and four times the land). You zone the land and lay the roads, rails, metro and an airport; the city builds itself, and every load of cargo in it is made, driven, worked and used up for real. It answers the question in the request: *does logistics work as the heart of a SimCity / Pocket City kind of game?* Play it, then change the numbers.

It is a separate game from Idle Miner. [IDLE-CITY.md](IDLE-CITY.md) grows a mine into a town step by step; Freightown starts at the city, so ideas can be tried here first.

## The demo city: where the look is going

After the first version the verdict was: nice, but childish and blocky. Decided on 23 December 2026:

1. **Free roads.** Curves, any angle, their real width, slopes and flyovers. Lots line up along the road instead of on a grid. Old cities may be lost when this reaches the real game.
2. **Trains drive themselves.** You lay track and build yards; that's enough work.
3. **Toy-like, but in proportion.** Less detail is fine (and faster), wrong sizes aren't.

`demo.html` ("Demo city" in Freightown's menu) shows all of that in one finished town to look round and build in. It always starts from the same city, everything is free, and **it never saves**: it doesn't touch `localStorage`, nor the city of the real game. The real game still runs on the old grid.

What was wrong, measured in the old game, and what the demo does:

| | Grid version | Demo |
|---|---|---|
| Street | 81% of a 4-unit tile, asphalt as wide as 5 cars | 2.84 with pavements, asphalt as wide as 3 cars |
| Avenue | 96% of a tile, so nearly the same as a street | 4.84, two lanes each way, trees in the middle |
| Motorway | None | 2 + 2 lanes, no houses along it, ramps on the right side only |
| Rail | Has to touch a station's edge | Runs *through* the station: an end on both sides, a track per train |
| Station storage | A number, at most 24 crates drawn | Containers, logs, heaps, tanks and silos, each as full as what's stored |
| Trains | Drive through each other | Reserve the track ahead, wait for each other, an engine at both ends |
| Metro | Square corners, cars that snap round them | Every corner becomes a bend; each car stands on two points of the track |
| Height | Metro over the streets or in a tunnel | Eight levels, from bridges at +2 to subways at −5 (see [below](#levels)) |

**The city** (24 December 2026: bigger, to push the limits). 800 × 600 units, about 2,900 buildings and 31,000 residents, with roughly 630 vehicles, 19 trains, 16 metro trains, 15 subway trains and 5 metro trains in the road on the move:

| Where | What | How it's connected |
|---|---|---|
| Centre | Towers inside a ring of avenues, paved from wall to wall | A metro ring, and a second line that climbs over it twice; Central station |
| West | The garden city: homes along streets in rings | Metro, motorway exit, its own passenger station |
| North, east | More suburbs, and Eastbank over the river | Avenues, metro; north of the centre a metro in the middle of the avenue, and two one-way streets across it |
| South | City industry and warehouses along one avenue | Motorway exit, a freight station with four tracks |
| South-east | **The Works**: 24 factories with warehouses | **Rail only.** No road leads there |
| South-west, far east | Forest and quarries; farms, mines and oil | A freight station each |
| Under the ground | Two subway lines with 15 stops, north to south on level −3 and west to east on −4; a street below the river; the freight line below the motorway in the east | |

**The Works** is the test of the railway. Raw goods come in at one freight station ("Works: in"), products leave from another ("Works: out"), and the 1,376 people who work there come by passenger train. With nobody there a factory runs at a quarter of its speed, so cut that line and output falls. After seven minutes about 60 to 70% of the jobs are taken.

**How it works for the player**

- *Roads*: draw with one finger, the road follows the bow. Start on a road to branch off, end on one to join. Tap a street with the avenue tool to widen it, and the other way round; or tap it with empty hands to [change more](#changing-whats-there). The arrows at the right choose the [level](#levels) you build on. Junctions with an avenue get traffic lights, with a green of its own for every side.
- *Zones* line up along a road when you drag beside it. *Farms* and *lumber camps* stand at a road; the fields and woods you drag next to them set how much they make.
- *Stations*: a tap opens the panel with what's stored, **+ Track** (more trains at once) and **+ Storage**. Raw goods go by train to the station nearest the factories, products go to the world over the line in the west.
- *Passenger stations* are a tool of their own (Rail). Put one near homes and one near work, join them with rail, and people travel: they walk to the platform, wait, ride, walk to work, and go home after their shift, changing trains where they have to. Only passenger trains (yellow and blue) go there. A tap shows who waits and where they're going. Places a road reaches get only some of their people by train; places no road reaches get all of them that way.
- *Freight stations* can be set to bring and collect, only bring, or only collect.
- *Metro*: draw it as you like. Corners become bends as wide as the buildings and stops allow, and a line that closes becomes a ring. At the ends trains change track past the last stop.
- *Subway*: a tunnel of its own, with trains that go at full speed from stop to stop (16 units a second; elevated metro does 9). **Metro stop** puts a stop in it, and the stairs come up in the pavement of the nearest street.
- The map button walks past twelve sights; the layers button opens a small menu with the traffic and the levels.
- **Show frame rate** in the menu puts a meter on the screen (see [below](#frame-rate)).

### Levels

Asked for on 24 December 2026: roads under the ground, a subway, and more control over where things go exactly. A level is 2.75 units high.

| Level | What can be there |
|---|---|
| +2, +1 | Roads and rails on bridges, elevated metro |
| 0 | The ground: roads, rails, everything you build along them |
| −1, −2 | Roads and rails in tunnels |
| −3, −4, −5 | Subways only |

- **You build on the level you look at.** The arrows (▲ ▼, or Page Up and Page Down) show up with a tool that can use them, or through the layers button. Choosing a tool goes to the nearest level it can work on.
- **Below the ground** your level is solid. The levels right above and below it are glass, warm for above and blue for below, and the floor shows the blocks of the city so you know where you are. On the ground, tunnels shine through while you hold a tool that needs them.
- **A ramp is one stroke**: start on what you see one level up or down, and end on your own level. An end joins another level only at a loose end, so passing over something never joins it by accident.
- A way down runs through an open cutting to the mouth of its tunnel. The cutting needs free, dry ground; the tunnel behind it goes under houses and water, and houses can be built on top.
- Two ways pass with one level between them, and join only on the same level. Tracks and streets cross only on the ground.
- **Subways never cross, join or branch on one level**; to pass another line, go a level deeper. Bends are wide too. So nothing ever slows a subway down but its stops.
- **Clear** and tapping touch only what's on your level.

**Exactly as you want it**

- While you draw, the bar says how long it is, how steep, and how sharp the bend. Too steep? Then it says how long it would have to be. A mark on the map shows where a plan goes wrong.
- **Straight** draws at angles of 15° to what you start from, in whole units.
- **Fine-tune** keeps what you draw on the map as a plan. Drag its ends and its middle, set the level of each end, and then **Build** or **Cancel**. One finger next to the grips moves the map.

### Changing what's there

Asked for on 24 December 2026: more control over roads, rails and metro after they're built, one-way roads, and roads with metro in them. Tap a road, rail, metro or subway track with no tool in hand. The stretch lights up and a panel opens:

| Choice | Roads | Rail | Metro, subway |
|---|---|---|---|
| **This piece** or **Whole road**: from junction to junction, or straight on over the junctions. Tap further along to take a longer stretch | yes | yes | yes |
| **Level** ▲ ▼ | −2 to +2 | −2 to +2 | +1, +2; −3 to −5 |
| **Kind**: street, avenue, motorway | yes | | |
| **Direction**: both ways, one way, turn round | yes | yes | |
| **Metro in the road**: none, in the lanes, in the middle | street, avenue | | |
| **Undo**, **Clear** | yes | yes | yes |

- **Levels**: the slopes come by themselves, inside the stretch, so the ends stay joined. A stretch that's too short for its slopes is refused, and the message says how long it has to be. Side streets are cut loose; two that face each other become one street over or under it.
- **All or nothing.** What doesn't fit changes nothing: the message says why, and the map moves to a red mark at the spot. Buildings move along with a wider road when there's room. If a building loses its road, a message says so.
- **One way**: all lanes go in the direction of the arrows, and traffic finds another way round. Trains keep to one-way rail too. **One way** is also a switch while you draw.
- **Metro in the road** has two forms. *In the lanes* shares the lane with the cars: it needs no extra room, and waits in the same queue. *In the middle* (avenues only; a street becomes one) has its own strip and leaves cars one lane each way. On a one-way road the metro still runs both ways. **Street + metro** and **Avenue + metro** in the Roads menu draw it in one go. The stops go on with **Metro stop**, on the pavement at both sides; only on the ground, on a straight part.
- **At a junction the metro goes first.** It closes the crossing, waits until its rails are clear, and passes. Cars that drive along beside it go on; cars that cross its rails wait. Nobody drives onto such a crossing without room to leave it: without that rule cars and trains waited for each other, and the whole avenue stood still after three minutes.
- A tap with a road tool changes only the kind: direction and metro stay (a street has no room for a strip in the middle, so there it goes into the lanes).

### The code

**Where it is**: `games/freightown/demo/`. `net.js` (curves, junctions, what may join what; `KINDS` says which levels each kind can use), `traffic.js` (lanes, paths over junctions, lights, routes, who waits for a metro in the road), `trains.js` (track reservations), `town.js` (lots, land, stations, storage, metro, cargo; the sizes and rates are at the top), `city.js` (the fixed city, laid with the same calls as your finger; `lost` lists what didn't fit and has to stay empty), `draw.js` (roads, rails, cuttings, tunnels, fields and land as geometry), `props.js` (simple models in code), `view.js` (the 3D view; the ground opens over a cutting through the stencil buffer, and the view of a level draws the same geometry with other materials), `app.js` (touches and panels), `strings.js`. None of the rules need a browser.

**Changes** go through `town.rebuild(net, list, { kind, one, tram })`, `town.relevel(net, list, level)` and `town.remove(net, list)`; `net.run(e, whole)` gives the list. They answer `{ ok, list, left }`, or `{ ok: false, why, x, z }` with everything as it was. A changed edge is a new edge with a new id, so nothing keeps old shapes. A metro in the road is ordinary metro track whose edges point to their road (`e.road`), so lines, stops and trains work the same.

**Tests**: `demo.test.mjs` in `npm test` (the city fits and hangs together, the Works gets its people and sends out its products, metro trains never jump or touch), `demo-levels.test.mjs` (which kind goes where, tunnels under houses and water, subways that never meet), `demo-control.test.mjs` (changing stretches, one way, metro in the road, refusals that change nothing, no jams on its crossings), and `demo-e2e.mjs`, `demo-levels-e2e.mjs` and `demo-control-e2e.mjs` with real touches on a phone-sized screen.

**Not in the demo**: money, happiness, unlocks, buying land, a cargo sheet, saving. Buildings don't take cargo to be built.

**Next, if this is the direction**: move the real game onto the free roads (money, growth and orders on top of `town.js`), give farms and factories more kinds of buildings and yards, and fill the insides of the blocks in the centre.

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

## Frame rate

**Show frame rate** in the menu, in the game and in the demo city, or `?fps` in the address. The game remembers the switch; the demo doesn't. It shows frames per second, a bar for every frame (green is 50 a second or better, yellow 28 or better), the average and the slowest frames, how much time the rules and the drawing took, triangles, draw calls, pixels, and how much is on the move. A percentage behind the pixels means the phone couldn't keep up and the game lowered the resolution by itself. The code is `src/perf.js`.

"Rules" and "Drawing" are the time JavaScript takes. When both are low and the frame is still slow, the graphics chip is the limit: look at triangles and pixels.

What keeps the demo city affordable: what stands still is kept per square of 32 units and only squares in sight are sent; land, roads and rails are cut into pieces for the same reason; buildings lose their small parts from about 140 units, and become a few coloured blocks when you zoom out past 380 (made in code from the model, `blocks()` in `view.js`). The rules run 20 times a second and the view draws between two steps, so movement stays smooth at any frame rate. Roads and rails keep their geometry per piece, so that laying one makes only that one anew (`Parts` in `draw.js`); a new thing that changes how a road looks has to be in its key there.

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
- One airport kind, no one-way roads, road tunnels or motorways (the demo city has all three kinds of road).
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
