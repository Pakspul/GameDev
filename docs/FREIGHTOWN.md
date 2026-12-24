# Freightown

A city builder that runs on freight (working title, prototype since 22 December 2026). You draw the roads, rails and metro and zone the land beside them; the city builds itself, and every load of cargo in it is made, driven, worked and used up for real. It answers the question in the request: *does logistics work as the heart of a SimCity / Pocket City kind of game?* Play it, then change the numbers.

It is a separate game from Idle Miner. [IDLE-CITY.md](IDLE-CITY.md) grows a mine into a town step by step; Freightown starts at the city, so ideas can be tried here first.

## One game, two cities

The first version stood on a grid of square tiles. The verdict: nice, but childish and blocky. A demo city then showed free roads, and since 24 December 2026 **that demo is the game**: its roads, levels, stations and metro carry the money game, and the grid version is gone. The menu has two ways in, with one app and one set of rules:

| | Your city | The finished city |
|---|---|---|
| Starts with | Empty land, a road and a railway to the world, $15,000 | A whole city, always the same one |
| Building | Costs money, on your own land, tools open as the town grows | Free, everywhere, every tool |
| Growth | People decide what comes on the lots you zone | You place the buildings yourself, towers too |
| Saved | Yes | Never |
| In the code | `City` (`src/city.js`) on top of `Town` (`src/town.js`) | `Town` on its own, filled by `src/bigcity.js` |

What was decided for the look, on 23 December 2026: free roads at any angle with their real width; trains that drive themselves, because laying track is enough work; toy-like, but in proportion.

**Old saves.** A city from the grid can't come along. The menu says so once, and there's new land.

## The game in one minute

1. **Draw a street** from the road that comes in from the west. Whatever you sell to the world leaves along it.
2. **Zone.** Drag beside a road for homes, shops, offices or factories. What you draw is a plot with a sign; something is built when the town wants it (the bars H, S and W at the top left).
3. **Work the land.** A farm or lumber camp stands at a road, and the fields or woodland you drag near it set how much it makes. Mines, wells, quarries and sand pits stand on their own kind of ground. With such a tool in hand you see what's in the ground.
4. **Cargo drives itself.** Nobody draws routes. You build the network.
5. **Every load that's used up pays**: in shops (1.4 × the base price), by builders (1.35 ×), by offices (1.45 ×), to the world by road (the export price), by train (1.25 × export), by ship (1.5 × export), by plane (1.5 to 2.1 ×).
6. **The town grows**: happy homes and busy shops ask the builders for planks, then planks and steel, then concrete, steel and glass. New tools open with the number of residents.
7. **The city gets big**: buy land, build a metro so people leave the roads to your trucks, and watch the skyline rise around its stops.

## Money

What you've paid is the worth of what stands there: `worth()` adds up everything on the map, and any change costs the difference. So clearing gives back every dollar, a wider road costs only what's extra, and undo can neither make nor lose money. What a town grew by itself gives back what *you* paid for the plot.

| | Price |
|---|---|
| Street, avenue, motorway, ramp | $5, $17, $36, $14 a unit of length; a house is about 6 deep |
| Rail, metro on pillars, subway | $11, $45, $95 |
| Metro in a road, on top of the road | $14 in the lanes, $20 in the middle |
| A bridge, a tunnel | 1.5 and 2.5 × more per level |
| Plot for a home, shop, office, factory | $80, $160, $320, $1,200 |
| Storage, container terminal | $600, $24,000 |
| Farm or lumber camp, mine and the like | $450, $700; fields and woodland $30 per 10 × 10 |

The hand at the bottom shows the price while you draw, red when you can't pay it. Roads, stations, trains, factories and services cost upkeep each minute; the Cargo sheet shows the sum. Every number is in `config.js`.

## Building

- *Roads*: draw with one finger, the road follows the bow. Start on a road to branch off, end on one to join. Tap a street with the avenue tool to widen it, and the other way round; or tap it with empty hands to [change more](#changing-whats-there). The arrows at the right choose the [level](#levels) you build on. Junctions with an avenue get traffic lights, with a green of its own for every side.
- *Freight stations*: a tap opens the panel with what's stored, **+ Track** (more trains at once) and **+ Storage**, and whether trains bring, collect or both.
- *Passenger stations*: put one near homes and one near work, join them with rail, and people travel: they walk to the platform, wait, ride, walk to work, and go home after their shift, changing trains where they have to.
- *Metro*: draw it as you like. Corners become bends, and a line that closes becomes a ring. **Metro stop** puts the stops on. A line needs two.
- *Two fingers* move, zoom and turn the map, also with a tool in hand.
- The layers button: the levels, the traffic, and in your own city happiness (with smoke) and the ground.

## Levels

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

## Changing what's there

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

## The flow: made → worked → used up

| Raw (made) | Factory | Product | Used up by |
|---|---|---|---|
| Wood | Sawmill | Planks | Builders, furniture, export |
| Grain | Food factory | Food | Shops, export |
| Iron ore | Steelworks | Steel | Builders, furniture, electronics, cars, export |
| Oil | Plastics plant | Plastic | Electronics, cars, export |
| Stone | Concrete plant | Concrete | Builders of office towers and skyscrapers, export |
| Sand | Glassworks | Glass | Builders of skyscrapers, cars, export |
| Planks + steel | Furniture factory | Furniture | Department stores and shopping centres, offices, export |
| Steel + plastic | Electronics factory | Electronics | Shopping centres, big offices, export |
| Steel + plastic + glass | Car factory | Cars | Shopping centres, export |

A factory picks a recipe itself, from what's made nearby; tap it to choose another. The **Cargo** sheet shows per good what's made a minute and where it goes, the price now, and a switch that stops its export (to keep planks for your own builders). The export price of a good drops the more you send and recovers with time, down to 40%.

## Logistics

- A farm, a mine or a factory has 3 trucks, a freight station 5 and 2 more for every storage. A truck is busy for as long as it drives, **also back empty**. So distance and jams cost output, not just time.
- Each building with a load ready and a truck at home picks the best buyer: how much it wants the load, what it pays, and how long the drive is *in the traffic of now*. Routes avoid jams, so a second road really helps.
- Traffic queues for real: vehicles keep their distance, junctions let through who can drive off again, a level crossing closes for a train.
- **Rail**: when a line makes the trip quicker, cargo goes by itself to the station, by train, and the other station's trucks bring it to the door. A line to the track that comes in from the west exports for more.
- **Ships** sell for more than trains: see [the harbour](#storage-and-the-harbour).
- **The airport** flies out electronics, furniture and food, and brings visitors to the shops.
- People walk 30 units to a metro stop. Whoever takes the metro pays a ticket and **isn't a car on the road**.

## Storage and the harbour

Asked for on 24 December 2026: a good-looking port made of different buildings, with storage as a zone, so that you can make a buffer. The container terminal is one building where ships dock; storage and industry you zone around it yourself.

**Storage** (Zones → Storage, from 75 residents) goes along a road like a factory. It has two bays of 24 loads in front, and what you see there is what's stored: containers, logs, a heap, a tank or a silo.

- A good fills **up to half** of its bay before anything goes to the world outside, so there's always something for factories, shops and builders. The other half takes what trains and ships can't.
- It hands goods out by itself when somebody nearby wants them. A terminal gets only what's above half.
- It works for its surroundings: 32 seconds of driving, both ways. Without that limit a load of food crossed the whole city and the number of trucks doubled.
- One good takes one bay. Tap the storage to choose a single good, and it takes both.

**The container terminal** (City → Container terminal, from 700 residents) stands between a road and the river: 30 wide, and as deep as it takes to reach the water, 22 to 33. The bank may bend no more than 7.5 over that width. It has ten places of 24 loads, at most four for one good.

- One ship at a time. It holds 72 loads, and every load is a container you can see. It leaves when it's full, or after 100 seconds with 12 or more; with less it waits.
- A ship pays 1.5 × the export price, once, when it leaves, and presses the price only half as much as a truck or a train.
- **Bridges**: a ship needs a way to the edge of the map, north or south. A bridge on the ground stops it, one a level higher doesn't (no pillars in the middle of the river). Is the other side shut? Then it backs away from the quay, turns round with the tug, and goes back the way it came.
- Trains bring goods to a freight station near a terminal by themselves.
- In your own city ships only take goods away. In the finished city they also bring cars and electronics, as trains do from the world.

## Growing

| Homes hold | Offices hold | Builders want (home / office) | From this many residents (home / office) |
|---|---|---|---|
| 6 people | 10 jobs | nothing | |
| 15 | 28 | 1 planks / 1 planks + 1 steel | 60 / 550 |
| 96 (tower) | 150 | 2 planks + 3 steel / 3 steel + 4 concrete | 320 / 800 |
| 340 (skyscraper) | 500 | 8 concrete + 6 steel + 6 glass / 8 concrete + 8 steel + 10 glass | 1,200 / 1,300 |

- A tower is as wide as two plots and takes the place of small neighbours of its own kind, beside it and behind it. Shut in between factories or a road, it stays small.
- A skyscraper needs a metro stop within walking distance. One goes up at a time, more in a big city.
- Shops go from corner shop to department store (furniture) to shopping centre (electronics and cars).

Happiness of a home starts at 52. Parks (up to +22), food (+16), furniture (+10), a metro stop (+10), a school (+7), a clinic (+7), electronics (+6) and cars (+4) add to it; smoke (−46), no work (−18), a jam at the door (−10) and no shops (−8) take from it, and so does size: from 700 residents people expect more, up to −20 at 5,000. Above 52 a home can grow, above 64 into a tower, above 70 into a skyscraper. A home's panel shows the sum, and what it still needs. Too few workers slows everything down.

## Land

The map is 800 × 600 units. The 300 × 200 in the west is yours, inside the dashed line; what isn't is greyed. The rest is for sale in squares of 100 from 150 residents, next to land you own. The prices stand on the map; tap a square to see what's in the ground. The first costs $9,000, each next one 13% more. Stone and sand lie just outside your border, so concrete and glass start with buying land.

## The finished city

A place to see where it can go, to try every tool, and to test the limits: 800 × 600 units, about 2,900 buildings and 29,000 residents, with hundreds of vehicles, 19 trains and six metro and subway lines. The map button walks past thirteen sights.

| Where | What | How it's connected |
|---|---|---|
| Centre | Towers inside a ring of avenues, paved from wall to wall | A metro ring, and a second line that climbs over it twice; Central station |
| West | The garden city: homes along streets in rings | Metro, motorway exit, its own passenger station |
| North, east | More suburbs, and Eastbank over the river | Avenues, metro; north of the centre a metro in the middle of the avenue, and two one-way streets across it |
| South | City industry and warehouses along one avenue | Motorway exit, a freight station with four tracks |
| South, on the river | **The harbour**: a container terminal with a ship at its quay, storage along the two streets beside it, factories behind them | A street to the farms and the city; ships from the south only, the railway bridge is too low to go on |
| South-east | **The Works**: 24 factories with warehouses | **Rail only.** No road leads there |
| South-west, far east | Forest and quarries; farms, mines and oil | A freight station each |
| Under the ground | Two subway lines with 15 stops, north to south on level −3 and west to east on −4; a street below the river; the freight line below the motorway in the east | |

**The Works** is the test of the railway. Raw goods come in at one freight station ("Works: in"), products leave from another ("Works: out"), and the 1,376 people who work there come by passenger train. With nobody there a factory runs at a quarter of its speed, so cut that line and output falls. After seven minutes about 60 to 70% of the jobs are taken.

## Choices that follow from [MISSION.md](MISSION.md)

- Clearing gives back every dollar, so trying a layout costs nothing and you can't get stuck.
- No timers to wait for, no currency to buy. The city stands still while the game is closed: nothing goes wrong, nothing is missed.
- One goal at a time (26 of them), with how to do it. They can be ignored.

## Where things are

Everything is in `games/freightown/`. The rules run in Node without a browser.

| File | What |
|---|---|
| `src/config.js` | Every number, the goods, recipes, prices, unlocks and goals as data. **Start here to change the balance.** |
| `src/net.js` | Curves, junctions, what may join what; `KINDS` says how wide each kind of way is and which levels it can use |
| `src/town.js` | The town on those ways: lots (`LOTS`), fields, stations, storage, metro, who sends what where. Everything free and allowed |
| `src/city.js` | The money game on top: prices, land, what's in the ground, people, happiness, growth, builders, export, goals, saving (`v: 3`) |
| `src/traffic.js`, `src/trains.js` | Lanes, paths over junctions, lights, routes, who waits for a metro in the road; track that trains reserve ahead |
| `src/ships.js` | The river as a road: where a terminal can stand, which bridges are too low, how ships sail, load and turn |
| `src/map.js`, `src/bigcity.js` | The land from a seed; the finished city, laid with the same calls as your finger (`lost` lists what didn't fit and has to stay empty) |
| `src/bot.js` | The autoplayer: builds a whole city with the player's own calls, and pays for it |
| `src/view.js`, `src/draw.js`, `src/props.js`, `src/kit.js` | The 3D view; roads, rails, tunnels, fields and land as geometry; simple models in code; reading the Blender models |
| `game.js`, `strings.js`, `style.css` | Touches, toolbar, panels, menu; texts; the road-sign look |
| `blender/freightown/` (in the root) | All 99 models → `models/town.glb` (`npm run freightown:models`): `shapes.py`, `town.py`, `industry.py`, `transport.py`, `harbour.py`, and `pack.py`, which stores coordinates as whole numbers so the file stays at 3.3 MB |

**Town and City.** `Town` has hooks that do nothing or allow everything (`free`, `unlocked`, `owned`, `buy`, `priceOf`, `used`, `fare`, `takes`, …); `City` fills them in. A change in how you build goes in `town.js` and works in both cities. A change in money or people goes in `city.js`. `game.js` asks `town.free` where the two differ.

**Changing a stretch** goes through `town.rebuild(net, list, { kind, one, tram })`, `town.relevel(net, list, level)` and `town.remove(net, list)`; `net.run(e, whole)` gives the list. They answer `{ ok, list, left }`, or `{ ok: false, why, x, z }` with everything as it was. A changed edge is a new edge with a new id, so nothing keeps old shapes. A metro in the road is ordinary metro track whose edges point to their road (`e.road`), so lines, stops and trains work the same.

**A new good or factory**: add the good and the recipe in `config.js`, the names in `strings.js` (`good.…`, `kind.…`, `unlock.…`), a model with the recipe's `kind` as its name in `blender/freightown/industry.py`, and its colours in `view.js`. Trucks, panels and the Cargo sheet follow. `texts.test.mjs` says which text is missing.

**Models**: a building's front is Blender's −Y. A material called `paint` takes a colour per copy, `window` mirrors the sky by day and glows at night, `lamp` and `fire` glow. What's collected in a model's `fine` part (window frames, flower boxes, things on roofs) isn't drawn from far away.

The hub's card is a still of the finished city: `npm run freightown:cover`.

**Tests**, all in `npm test`: `rules.test.mjs` (money, land, ground, growth, saving), `pace-*.test.mjs` (the autoplayer), `town.test.mjs` (the finished city fits and hangs together, the Works gets its people), `levels.test.mjs`, `control.test.mjs` (changing stretches, refusals that change nothing, no jams), `harbour.test.mjs` (ships stay in the water, storage loses nothing, bridges, prices, saving), `texts.test.mjs`; with real touches on a phone-sized screen `e2e.mjs` (the money game), `big-e2e.mjs`, `levels-e2e.mjs`, `control-e2e.mjs` and `harbour-e2e.mjs`.

## Frame rate

**Show frame rate** in the menu, or `?fps` in the address. The game remembers the switch. It shows frames per second, a bar for every frame (green is 50 a second or better, yellow 28 or better), the average and the slowest frames, how much time the rules and the drawing took, triangles, draw calls, pixels, and how much is on the move. A percentage behind the pixels means the phone couldn't keep up and the game lowered the resolution by itself. The code is `src/perf.js`.

"Rules" and "Drawing" are the time JavaScript takes. When both are low and the frame is still slow, the graphics chip is the limit: look at triangles and pixels.

What keeps a big city affordable: what stands still is kept per square of 32 units and only squares in sight are sent; land, roads and rails are cut into pieces for the same reason; buildings lose their small parts from about 140 units, and become a few coloured blocks when you zoom out past 380 (made in code from the model, `blocks()` in `view.js`). The rules run 20 times a second and the view draws between two steps, so movement stays smooth at any frame rate. Roads and rails keep their geometry per piece, so that laying one makes only that one anew (`Parts` in `draw.js`); a new thing that changes how a road looks has to be in its key there.

## Developer switch on the phone

Add `?dev` after `index.html`. Buttons at the left: **+$50k**, **unlock** (every tool), **×12** speed, **bot +5 min** (the autoplayer builds on in your city; best in an empty one), **+¼ day** (see it at night), **all land** (every piece is yours).

## Pace

`tests/freightown/pace-*.test.mjs` hold the autoplayer to bands on three maps. It never hesitates, so a person takes a good deal longer.

| Autoplayer's residents | 3 min | 10 min | 25 min | 52 min |
|---|---|---|---|---|
| Band in the tests | 60–260 | 250–1,000 | 900–5,000 | over 2,500 (map 3) |
| Maps 1, 2 and 3 | 142, 144, 178 | 361, 430, 503 | 1,216, 2,141, 2,158 | 5,069, 3,444, 4,065 |

It buys its first land after 18 to 30 minutes, has a railway and a metro line on every map, and gets a skyscraper on map 3. It isn't a clever mayor: within the hour it does 14 or 15 of the 26 goals. It builds no storage and no harbour. The frame rate on a real phone is **not measured yet**.

## Known limits

- No power, water, police or buses.
- The metro has no timetable or line editor: where the track goes is where the train goes.
- The bit of road and rail that comes in at the edge of the map can't be changed or cleared.
- Cargo on the road goes back to its origin when a game is loaded, and people on a train go home.

## To find out by playing

1. **Is the logistics fun or a chore?** Trucks find their own way now. If you want more grip: truck counts per building, priorities, or lines you draw yourself.
2. **Do free roads and money go together?** Is it clear what something costs before you lift your finger, and are the prices of bridges and tunnels fair?
3. Is it clear *why* something stands still? (The signs over buildings, the panel.) And that a zoned plot waits for people?
4. Is dragging fields and woodland next to a farm or camp clear in the first two goals?
5. The pace: does it unfold too fast, or drag before the railway?
6. Is the metro worth building for what it does to the roads, or only for the goal?
7. Do you find out by yourself what a skyscraper needs? And that land is for sale?
8. Does storage make a difference you notice, and is it clear that it keeps half? Is a terminal worth buying land up to the river for, and is it easy to find a place for one?
9. The name.

## Ideas for next steps

- Orders: a ship, a festival or a neighbouring town asks for 40 furniture in 10 minutes.
- More kinds of buildings and yards for farms and factories; fill the insides of the blocks.
- Landmarks as something big to spend money and cargo on: a stadium, a television tower, a central station.
- Order what a ship brings back, for goods your ground doesn't have. A freight station inside the harbour. A dry dock that builds ships from steel, as a big project.
- Power: burning wood or oil, later wind, as another way to use up cargo.
