# Wildpost

**Working title.** Everybody has one letter for the same lighthouse, and there's no road. Couriers cross woods, water and rock with a team of animals, and the team gets better on the way: a deck-building race for 2 to 4, you against the computer.

The wish was a game like the board game *The Quest for El Dorado*, which we like. Racing over hexes with cards you collect is a mechanic, and generally free to use; that game's name, theme, cards, map tiles, texts and art are not. So Wildpost has its own of everything, nothing in the game refers to the board game, and several rules are different on purpose (below).

**Status: playable prototype, on the hub as Prototype.** Numbers come from the autoplayer (`npm run wildpost:sim`), not yet from many people playing.

## How it plays

In the lobby you choose the length of the route (3 to 10 tiles), 2 to 4 players and how good the computer players are. There's also a route of the day.

- **Your hand is 5 animals.** Each works once a turn: it **pulls** you over its own kind of land, or it **forages** for berries. What you don't use stays in your hand; at the end of your turn you draw back up to 5.
- **The number on a spot** is the strength it takes. Animals of the same kind add up, also over several spots, and strength you have over lasts until your turn ends. A meadow, a hut or ice takes 1 of any animal.
- **Trails.** Once somebody has walked over a spot (pale stones show it), it costs 1 less for everybody (never below 1). Whoever leads makes the road for the others.
- **The weather** changes every 2 rounds, and the next is always shown. Frost: any animal crosses lakes for 1. Harvest sun: 1 berry more per animal. Rain, storm and fog: water, rock or woods cost 1 more.
- **The camp.** Five animals wait there. One a turn can join you for berries; it goes to your resting pile, so you see it once your team has gone round. After every round the first in line walks on. That one is 1 berry cheaper. You can keep 3 berries.
- **Huts** give a rest: send one animal from your hand home for good. A team never gets smaller than 5.
- **Parcels** go to whoever gets there first, for one use: jam (3 berries), whistle (draw 2), rope (2 strength anywhere), letter home (a rest). You can see what's in them.
- You can't stand where somebody else stands, or on a peak.
- **The end.** When somebody reaches the lighthouse, the round is finished, so everybody has had as many turns. More than one there: most parcels found wins, then whoever went later in the round.

| Animals | Strength | Berries they cost |
|---|---|---|
| Hare, duckling, kid, squirrel | 1 (squirrel: meadows only, but 2 berries) | your first team: 3, 2, 2 and 2 of them |
| Fox, otter, goat | 2 in woods, water, rock | 2 |
| Badger, beaver, lynx | 3 | 4 |
| Elk, swan, ibex | 5 | 7 |
| Pony, sheepdog | 1 or 2 on any land | 3, 5 |
| Hedgehog, bear | good foragers: 3 and 4 berries | 3, 5 |
| Magpie, owl | draw 2; draw 1 and a rest | 4 |
| Eagle | flies you 2 spots over anything, once | 5 |

## On the phone

- Lit spots are where you can go. Tap one: the game picks the fewest animals that get you there and shows the path. Tap again, or **Go**.
- Tap animals first to say who may pull, or to let them forage. **Send home** shows up when you have a rest.
- The arrow takes back your last moves this turn, as long as you haven't drawn an animal since.
- The others' moves are acted out one by one with a line of text. **Skip ahead** jumps to your turn; *Fast rivals* in the menu makes them twice as quick.
- The line on top shows how far everybody is. Everybody also has a mark (circle, triangle, square, star), so you don't need the colours.

## The look

A board of toy tiles in the sea, seen from 40 degrees off straight above. (The first version was flat, drawn on a 2D canvas. 55 degrees was tried too: far spots got small and trees hid what was behind them.) Everything on the board is a model from Blender, and the game shows them in 3D (three.js r186), so things can move:

- **The land says what it costs.** Woods have 3, 6 or 10 trees, rock 1 to 3 tops, water 1 to 3 waves. A trail makes a spot lighter, so trees go. The number is always on top, red when the weather makes it worse.
- **Your animals come along.** Tap them and they stand ready next to you. On the way the ones that suit the land go in front, swimmers swim, and the eagle carries you. They nibble when they forage, and an animal that joins, or goes home, shows up as well. The others' animals do the same.
- **The weather is there to see.** Frost brings snow and turns lakes to ice, rain falls, fog drifts by, a storm bends the trees, and the sun is warm.
- **Nothing gets lost behind a tree or a peak.** The rings round spots where you can go, couriers and animals show through faintly.

| File | What |
|---|---|
| `src/camera.js` | The camera's sums, without three.js: map to screen and back, zooming, dragging, what fits |
| `src/world.js` | The 3D world. Tiles of one kind are drawn in one go (instancing); shadows are drawn anew only when something moved. `SKY` has the light, colours and what falls per kind of weather |
| `src/render.js` | Puts the two layers together, and draws the top one: numbers, what's in a parcel, berries found |
| `src/models.js` | Reads `models/wild.glb` |
| `blender/wildpost/` | `land.py` (tiles, hut, lighthouse, parcel, couriers), `animals.py`, `kit.py` (pieces, baked shading, packing) |

**Changing a model:** edit its function, run `npm run wildpost:models` (about 20 seconds; needs `.blender-venv`, see the top of `blender/wildpost/models.py`), and then `npm run wildpost:cover`. A new animal needs a function in `animals.py` with the name it has in `config.js`; a test checks that every one is there. Look at it on the map, at phone size: it's about as big as a fingernail.

**On slow phones.** Water, trees and weather move at 30 frames a second to spare the battery, moves at full speed. When frames take too long the game steps back by itself within a second or so: fewer pixels, then no shadows, and at last nothing moves by itself. With *reduce motion* on, the picture stands still. The lobby doesn't wait for the 3D part (1.3 MB of models, and three.js). If that can't load, or the phone can't do 3D, the spots are flat colours and the game plays the same.

## The route

`src/map.js`. Tiles of 19 hexes in a winding line, at most about four tiles wide. Two tiles only touch when they follow each other. Every tile has a landscape (forest, lake, crags, shore, highland, fjord), never the same twice in a row. For each, 24 versions are made and the best is kept: it should cost what's right for its place (later is steeper), and more than one kind of animal should get you across. After that these hold for every route, and the tests check them:

- no single spot shuts the route when somebody stands on it;
- next to every start every spot costs 1, and one is a meadow or hut, so your first turn always gets you somewhere;
- a hut on every other tile, and a parcel on every tile but the first, just off the cheapest way.

## The computer players

`src/bot.js`. They see what you see: never your hand, or the order of anybody's cards. They think in turns: how many turns from here to the lighthouse with this team? A step is worth the turns it saves, and so is an animal that could join. They go through every way to split their hand over pulling and foraging. A level sets how far off their judgement is (`BOTS` in `src/config.js`).

What the simulation says (25 races a line):

| Route | Players | Rounds | Second place, in strength still to go |
|---|---|---|---|
| 3 tiles | 3 | 6 (4 to 8) | 2 |
| 5 tiles | 3 | 9 (6 to 12) | 5 |
| 8 tiles | 3 | 13 (9 to 17) | 6 |
| 10 tiles | 4 | 14 (11 to 17) | 6 |

Never letting an animal join wins about 3% of races against two hard players (200 races), so the camp matters. Going first gives no clear advantage.

## Code and tests

A race is its seed, settings and a list of moves; playing the list again gives the same race. That's how it's saved (`wildpost.v1` in localStorage) and how a move is taken back. **Changing the rules, the numbers or the map maker breaks races in progress and changes the daily**: a saved race that no longer fits is dropped.

- `npm run test:wildpost`: the rules, the camera and the model file, in Node.
- `node tests/wildpost/e2e.mjs [--src]`: a phone browser, real taps, both languages on a small phone.
- `npm run wildpost:sim [-- 40 --levels]`: lengths, seats and levels.
- `npm run wildpost:cover`: the hub card.

## Ideas for later

- People against each other on one phone, passing it round.
- Special tiles: a river you drift down, a tunnel, a bridge that only holds once.
- A series of races where one animal comes along to the next.
