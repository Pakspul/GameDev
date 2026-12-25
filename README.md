# Honest Arcade

> *Working title: the final name is still open, see [docs/NAMING.md](docs/NAMING.md).*

**Puzzle games that are actually free to play. No ads, no tracking, no pay-to-win. Ever.**

Most "free" mobile games make you watch an ad after every level, until you spend more time on ads than on playing. These games are made the other way round: free because they are free. Read the full [mission](MISSION.md).

| Game | What it is |
|---|---|
| **Jade Pavilion** | Mahjong solitaire on a lantern-lit 3D table |
| **Sortery** *(new)* | Give every colour a home of its own, in two variants: **Nuts & Bolts** (screw nuts from bolt to bolt, in 3D) and **Water** (pour coloured water from bottle to bottle). See [docs/SORTERY.md](docs/SORTERY.md) |
| **Freightown** *(new, prototype)* | A city builder that runs on freight: draw free roads, rails and a metro, zone the land beside them, and get cargo from forest and mine to factory, shop and the builders of your skyscrapers. See [docs/FREIGHTOWN.md](docs/FREIGHTOWN.md). |
| **Wildpost** *(new, prototype)* | A race for 2 to 4 (you and the computer): bring a letter across woods, water and rock with a team of animals you build up on the way. A new route of 3 to 10 tiles every time. See [docs/WILDPOST.md](docs/WILDPOST.md) |
| **Lie Low** *(new, prototype)* | Four nights, four break-ins, one hideout, and the phone as the police. They only find out where you've been, never when, so get home without your route giving it away. See [docs/LIE-LOW.md](docs/LIE-LOW.md) |
| **Nook & Cranny** *(new, prototype)* | A calm hidden-object game: seven busy places in a Dutch neighbourhood, by day, by night and in the snow, with three puzzles each. Open boxes, find keys, give people back what they lost; no timer. See [docs/HIDDEN-OBJECTS.md](docs/HIDDEN-OBJECTS.md) |
| **Goldseam** *(new)* | A jigsaw in the round: put broken pots back together shard by shard, and the cracks fill with gold. See [docs/GOLDSEAM.md](docs/GOLDSEAM.md) |
| **Outbound** | Every arrow leaves the way it points; find the order that clears the board (2D and 3D shapes) |
| **Unscrew** | Take 3D objects apart screw by screw |
| **Graphite** | Pencil-and-paper logic puzzles: Sudoku, Nonogram, Star Battle, Calcudoku and Takuzu, endlessly generated, each with exactly one solution |
| **Crystal Reels** | Two slot machines with play money only: free spins, Hold & Spin, a pick bonus, jackpots, the same odds for everyone. See [docs/SLOTS.md](docs/SLOTS.md) |
| **Wallbreaker** | A brick breaker with seven modes (Classic, Zen, Descent, Run, Daily, Puzzle, Time Attack), endless seeded levels, bosses, and risky capsules you catch or dodge. See [docs/WALLBREAKER.md](docs/WALLBREAKER.md) |
| **Coin Dozer** | A coin pusher with real physics: drop coins, the pusher shoves the pile, win what spills over. Gems and figures to collect in four machine themes. See [docs/COIN-DOZER.md](docs/COIN-DOZER.md) |
| **Starflip** | Space pinball with clear missions: the banner says what to shoot, arrows show where. Finished missions open a wormhole to 30-second bonus tables. See [docs/STARFLIP.md](docs/STARFLIP.md) |
| **Loopline** *(new)* | Clear a pixel picture colour by colour: bring buses to the stop as pixels loop past (Depot), send critters round the loop (Critters), or peel a 3D voxel sculpture of 10,000+ blocks (Orbit), with a gallery of 32 models to turn round and test-play. Easy, Medium and Hard tracks, coins and powers (+1 Bay, Pick, Laser); buddies that leave together; every level is checked solvable. See [docs/LOOPLINE.md](docs/LOOPLINE.md) |
| **Inkfield** *(prototype)* | Draw loops to claim land, cut the others' trails, be the last one on the board (against computer players). See [docs/INKFIELD.md](docs/INKFIELD.md) |
| **Ironwing** *(prototype)* | A vertical shooter in portrait: dodge, shoot, and build your ship between levels (guns, side pods, a generator and a shield) across four endless regions of Earth. See [docs/IRONWING.md](docs/IRONWING.md) |
| **Scrap Circuit** *(prototype)* | Combat racing in landscape, seen from above: four cars with guns and mines on short tracks. Win prize money, fix up your car in the garage and climb a ranking of fifteen rivals to the champion. See [docs/SCRAP-CIRCUIT.md](docs/SCRAP-CIRCUIT.md) |
| **Camper Crew** *(prototype, dev only)* | Action: you're the only crew on a self-driving camper. Steer through bends, refuel, cook and patch leaks to reach camp before sunset |

Jade Pavilion, Sortery's Nuts & Bolts, Outbound, Unscrew, Coin Dozer and Camper Crew are built with [three.js](https://threejs.org) (Coin Dozer adds the [Rapier](https://rapier.rs) physics engine); Graphite, Wallbreaker and Starflip are plain 2D canvas, Loopline is 2D canvas with a three.js view for its 3D mode, and Crystal Reels is plain DOM and SVG with synthesised sound (no libraries, no assets). They all run in any modern browser, work fully offline, and are being packaged as one Android app (iPhone later).

## Quick start

You need [Node.js](https://nodejs.org) 22 or newer.

```bash
npm run dev        # play at http://localhost:8787 — and on your phone via the printed Wi-Fi address
npm install        # once, for the tests
npx playwright install chromium   # once
npm test           # puzzle generators, slot maths and rules, Wallbreaker's rules, build, open every game in a headless phone browser, play the slots, Wallbreaker and Coin Dozer end to end
npm run build      # assemble dist/ (what goes into the app)
```

No build step is needed while developing: edit a file and refresh.

Experimental games (listed in `EXPERIMENTAL` in [scripts/build.mjs](scripts/build.mjs), currently Camper Crew and Emberholm) are playable in `npm run dev` but left out of `dist/`, so they don't reach the website or the app. `npm run build -- --experimental` includes them; `npm test` does that so they stay tested.

## Repository layout

```
index.html          the hub (start screen) linking every game
games/<name>/       one folder per game, with its own style, fonts and code
shared/             what all games share: three.js, the platform layer, icons
scripts/            dev server, build, font downloader, slot simulator and validator, Wallbreaker's puzzle solver and pacing sim, Coin Dozer's physics sim
tests/              smoke test + puzzle generator test
docs/               guides
```

## Documentation

- [MISSION.md](MISSION.md): the promise, and how to check every change against it
- [docs/RELEASE.md](docs/RELEASE.md): how to release, as step tables (who does what, and the state): Android first, iPhone on hold
- [docs/ANDROID.md](docs/ANDROID.md): from browser to Google Play in detail, including how to test on your phone
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how the code is organised and how to improve it safely
- [docs/SLOTS.md](docs/SLOTS.md): Crystal Reels: how it is built, the maths simulator, fairness rules, requirement map
- [docs/WALLBREAKER.md](docs/WALLBREAKER.md): Wallbreaker: the plan, how it is built, and where each acceptance criterion is tested
- [docs/INKFIELD.md](docs/INKFIELD.md): Inkfield: the rules, how it is built, ideas for add-ons
- [docs/LOOPLINE.md](docs/LOOPLINE.md): Loopline: the rules of both modes, difficulty, how levels are made solvable, how it's built, what to playtest, and V2 (3D)
- [docs/FREIGHTOWN.md](docs/FREIGHTOWN.md): Freightown: the flow of cargo, the logistics, the numbers, the models, and what to find out by playing
- [docs/LIE-LOW.md](docs/LIE-LOW.md): Lie Low: the rules, how the officers think, what the simulator taught us, and what to playtest
- [docs/LIE-LOW-MANHUNT.md](docs/LIE-LOW-MANHUNT.md): the first Lie Low, a manhunt across a country, shelved until it has a better idea
- [docs/GOLDSEAM.md](docs/GOLDSEAM.md): Goldseam: the rules, how pots are broken, painted and mended, the Blender art, and what to playtest
- [docs/STARFLIP.md](docs/STARFLIP.md): Starflip: how it plays, the missions and bonus tables, how it's built, and what to playtest
- [docs/COIN-DOZER.md](docs/COIN-DOZER.md): Coin Dozer: the spec, how it is built, where it differs from the spec, and where each acceptance criterion is tested
- [docs/ECONOMY.md](docs/ECONOMY.md): how coins, washers and points work in every game: prices in levels of effort, stars for playing without help
- [TODO.md](TODO.md): what to do next, as a checklist
- [HISTORY.md](HISTORY.md): what was done, per day
- [docs/ROADMAP.md](docs/ROADMAP.md): tips and ideas for new games
- [docs/BACKLOG.md](docs/BACKLOG.md): the next games: ten puzzle games and one chaotic action game
- [docs/HIDDEN-OBJECTS.md](docs/HIDDEN-OBJECTS.md): Nook & Cranny, the hidden-object game: how its scenes are built from a kit of Blender objects, what the first test asks, and the plan
- [docs/ISSUES.md](docs/ISSUES.md): issues and player feedback, per game
- [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md): Unscrew's 3D models by category, ideas for new ones, and what makes one a good puzzle
- [docs/NAMING.md](docs/NAMING.md): notes for choosing the final name ("Honest Arcade" is a working title)
- [PRIVACY.md](PRIVACY.md): privacy policy (short version: we collect nothing)

## Credits

three.js (MIT), Rapier (Apache-2.0), fonts from Google Fonts under the SIL Open Font License; the licence files sit next to the files in `shared/vendor/` and `games/*/fonts/`.
