# Roadmap, tips and game ideas

## Next steps

The concrete, tickable list lives in **[TODO.md](../TODO.md)**, and what has been done per day is in **[HISTORY.md](../HISTORY.md)**. In short: play it on your phone, make the few permanent decisions (app ID, licence; the name can wait, see [NAMING.md](NAMING.md)), recruit 12 testers early, then follow the [Android guide](ANDROID.md).

## Tips

**Process**
- **Run `npm test` before every commit.** It takes seconds, and GitHub runs it again on every push. The screenshots are a quick visual diff between versions.
- **Small commits, one idea each.** Git is your undo button across days, not just minutes.
- **Write a few lines in [HISTORY.md](../HISTORY.md) at the end of each session.** Play Console asks "what's new" on every release, and you'll already have the answer.
- **Back up the signing key** the day you create it.
- **Bump the save version on purpose.** Each game stores progress under a versioned key (`unscrew.v2`, `jade-pavilion-v1`…). If you change level generation, migrate or bump deliberately; never break players' progress by accident.

**Design**
- **Watch someone else play without helping.** Five minutes of watching shows more than any amount of playing yourself.
- **Your games don't need a server, so keep it that way.** Levels come from seeds and the daily puzzle from the date (already how all four work), so there are no servers to pay for and nothing to shut down.
- **Feedback without tracking:** a "Send feedback" link (email or GitHub issue) in the hub instead of analytics.
- **Accessibility is a feature:** colour-blind players need more than colour. Nuts & Bolts already puts icons on nuts; consider the same for Unscrew's screws and boxes. Also respect "reduce motion" (most games already do) and large font sizes.
- **Battery:** stop the render loop when nothing moves or when the app is in the background. Mobile players notice a warm phone.

**Technical**
- Stay on three.js r128 for these four games (see [ARCHITECTURE.md](ARCHITECTURE.md)); start new games on modern three.js + Vite.
- New game? Copy the structure: `games/<slug>/index.html, style.css, levels.js, game.js, fonts/`, add a card to the hub, and `npm test` picks it up automatically.
- Fonts: put the Google Fonts URL in `games/<slug>/fonts/google-fonts.txt` and run `npm run fonts`.

## Game ideas

The ideas below are sorted into a pick-list of ten puzzle games plus a chaotic single-player action game in **[BACKLOG.md](BACKLOG.md)**.

**New: Lie Low** (working title), hidden movement against the police, with the mechanic of the board game *Letters from Whitechapel*. Four nights: break in, then get back to your hideout past officers who ask along the way whether you were there. A town of 156 spots with a map you can zoom, false clues, and two break-ins in night 3. They only know where you've been, so your route is your lie, and an eye shows what they think. It replaced a first version, a manhunt across a country, that is [shelved](LIE-LOW-MANHUNT.md). Playable prototype; next is a playtest. See [LIE-LOW.md](LIE-LOW.md).

**New: Freightown** (working title), a city builder that runs on freight: draw free roads, rails and metro on eight levels, zone the land beside them, and the city grows by itself. Raw materials are made, driven, worked in factories and used up in shops, by builders and in export, and each load that's used up pays. Trucks find their own way and jam for real. Since 24 December 2026 the money game runs on the free roads of the demo city, and there's one version. Next is a playtest: is the logistics fun? See [FREIGHTOWN.md](FREIGHTOWN.md).

**New: Nook & Cranny** (working title), a calm hidden-object game in portrait: busy scenes to pan and zoom, a tray with what to find, no timer. The scenes are built from a kit of objects rendered in Blender with ink lines, not from paintings. After a good first playtest it grew into a small whole: seven places on a map that gets its colours as you play (canal, harbour and mill, all three by night too, and the canal in winter), three puzzles in each, boxes and doors that open, keys, people who have lost something, everything hidden again after you finish, and a round a day. Needs a playtest: is it smooth, is a round of 45 things right, is the third puzzle in the same place still fun? See [HIDDEN-OBJECTS.md](HIDDEN-OBJECTS.md).

**New: Goldseam**, a jigsaw in the round: a pot fell and broke; turn it, compare the painting and the edges, and drag every shard back. Each crack that closes fills with flowing gold (kintsugi). Later some shards lie turned, some are lost (gold fills the gap) and some are borrowed from another pot. 36 pots with a story each, then endless ones, a daily, and a shelf with everything you mended. Complete; needs a playtest on a real phone. See [GOLDSEAM.md](GOLDSEAM.md).

**New: Idle Miner** (working title), an idle game from the player's own concept: you run a mining company. Choose where to dig, put workers and later excavators on the sites, and the pits grow deeper and wider, as steep as the rock allows; pits that meet are one. Haulers drive on their own to the wash plants, which you move when they block a hole. Deeper layers pay more, and the site keeps working while the game is closed. 3D, with every model built in Blender. Third concept (the second became a waiting game fast). After about 12 hours of play to 127 m (19 December 2026) the ground remembers its depth: dig targets that widen, mothballing, groundwater and pumps, orders and land to buy. Needs a playtest on a real phone. See [IDLE-MINER.md](IDLE-MINER.md).

**New: Gates** (working title), a sliding-block puzzle in a wooden toy tray: drag blocks out through the gate of their colour; some are in the way, some only slide one way, some are frozen until others have left. 200 levels and a daily, each built backwards so it can be solved, par from a solver; the board's art and the hub card are rendered in Blender. Playable prototype; needs a playtest on a real phone. See [GATES.md](GATES.md).

**New: Lasso** (working title), a connect-the-dots puzzle: drag through dots of one colour to clear them. Close the line into a loop and it lassoes: every dot of its colour clears, and so does everything inside it, including the fireflies that wander between the dots (they fly into a square of one colour near them). Levels with goals and a move limit set by an autoplayer, and a daily. Playable prototype; needs a playtest on a real phone. See [LASSO.md](LASSO.md).

**New: Patience Parlour**, solitaire in five games: Klondike (draw 1 or 3), FreeCell, Spider (1, 2 or 4 suits), Pyramid and TriPeaks, each with a daily deal. Tap or drag; undo and hints are free. Every deal was won by a solver before it was put in the game, so none is lost from the start. Playable; needs a playtest on a real phone. See [PATIENCE-PARLOUR.md](PATIENCE-PARLOUR.md).

**New: Block Party**, drag blocks onto an 8×8 board and fill rows and columns to make them burst. Classic (endless, for a high score) and Gems (levels where you collect rubies, sapphires, emeralds and topazes from the lines you clear), plus a daily gem board. Being stuck asks you whether to use help instead of ending at once. Playable; needs a playtest on a real phone. See [BLOCK-PARTY.md](BLOCK-PARTY.md).

**New: Driftlight** (working title), an idle game about expansion in space, after a talk about what makes idle games fun ([IDLE-IDEAS.md](IDLE-IDEAS.md)). Mine and build on the worlds round a stranded ship, research, send the scout on expeditions into the fog, and claim one star after another. No logistics, no prestige, no dark patterns. Part one (about an hour) is a playable prototype with everything drawn in code. A second expansion followed a playtest ("the middle is buy the cheapest and wait, expeditions have no interaction"): expeditions you steer, finds (exotic matter, relics, crew, blueprints), specialisations, foremen, projects, events, and part two across the Rift. Next is a playtest of that. See [DRIFTLIGHT.md](DRIFTLIGHT.md).

**New: Skyloop** (working title), a merge game in portrait: drag two planes together for a better one, the best ones fly a loop round the apron and earn coins. 30 planes from glider to starliner, seven airfields, no ads and no notifications; away time pays half for up to 8 hours. Playable prototype with planes drawn in code, to be replaced by Blender renders; published for playtesting on a phone. After a first full playthrough (18 December 2026) it got an end game: seasons with stars, perks and weather, plus balloons, flight orders and merge chains to do while the planes fly. See [SKYLOOP.md](SKYLOOP.md).

**New: Tenfold**, ten of a kind merge into one of the next number, as Chips (coin sort: columns and a Deal button) and Honeycomb (Hexa Sort: stacks on a hex board). Endless runs, a daily, levels, sprint and past days, with hold, orders, wild and frozen pieces. Playable; needs a playtest on a real phone for balance. See [TENFOLD.md](TENFOLD.md).

**Planned: Emberholm**, a single-player open-world RPG for phones in landscape (quests, levels, loot, crafting, survival in a Nordic world). Plan and milestones in [EMBERHOLM.md](EMBERHOLM.md).

**Idea stored: Pileup**, a crash-junction game in landscape: a short run-up, a boost into busy traffic, then steering the wreck in slow motion for chain reactions. three.js r186 + Rapier, cars from Blender with breakable parts. Nothing built yet; plan in [PILEUP.md](PILEUP.md).

**In progress: Ironwing**, a vertical scrolling shooter in portrait with a ship shop between levels (a front gun and a secondary one, side pods, a generator that powers them, a shield). Plain 2D canvas. Milestones M0 and M1 are built: sector 1 with six levels, the hangar, energy and shields, all drawn in code; public as a prototype since 2026-12-03. Sprites from Blender are next. Plan and status in [IRONWING.md](IRONWING.md).

**In progress: Scrap Circuit**, a top-down combat racer in landscape: four cars with guns and mines, prize money, a garage and a ranking of rivals over a season. three.js r186 with its own 2D car physics. A full season is playable, public as a prototype since 2026-12-10: six tracks, fifteen rivals and a champion, six car classes, three control schemes to compare. The first car made in Blender is in (the Tin Can, after a Peugeot 208). Next: drive it with a thumb on a real phone, playtest the balance, the other cars from Blender. Plan and status in [SCRAP-CIRCUIT.md](SCRAP-CIRCUIT.md).

**Done: Graphite** (the logic grid collection): Sudoku, Nonogram, Star Battle, Calcudoku and Takuzu share one board, input, hint, undo, timer and daily engine. A new grid puzzle type is now mostly a generator in `games/graphite/levels/` plus a draw function. Candidates for the next types, all with free-to-use rules and generatable with exactly one solution:

| Puzzle | Note |
|---|---|
| **Kakuro** | Sudoku's maths cousin; reuses Calcudoku's cage-tuple solver. |
| **Hashi (bridges)**, **Slitherlink**, **Nurikabe** | Nikoli classics. The rules are free, but check each name for trademarks before using it in the store. |
| **Killer Sudoku**, **Jigsaw Sudoku** | Sudoku variants: Calcudoku's cages, or irregular boxes from Star Battle's region grower. |

**Naming and copyright, in short:** game rules can't be copyrighted, so a puzzle our own generator makes is ours. Names can be trademarks: "Sudoku" is a Nikoli trademark in Japan (generic elsewhere), "KenKen" and LinkedIn's "Queens"/"Tango" are brand names, which is why Graphite says Calcudoku, Star Battle and Takuzu. Never copy puzzles from books, newspapers or other apps. Not legal advice; check before a store release.

**Later, more original: a whodunit logic grid.** Murdoku (a branded puzzle series of books and an app) made "place the suspects in the rooms, find the murderer" popular. The name, its puzzles, characters and art are off-limits, but the idea is free. Our own version would need its own name and setting, a clue generator plus a solver that checks the clues are enough for one answer, and some writing and art. It's a bigger, more creative project than another grid type.

### More ideas

Good candidates share three traits: **the store versions are notoriously ad-heavy** (so your version makes a point), **levels can be generated from a seed** (endless content, no server), and they **reuse what you already built**.

| Idea | Why it fits | Reuses |
|---|---|---|
| **Solitaire collection** (Klondike, FreeCell, Spider) | Done (12 December 2026) as Patience Parlour, with Pyramid and TriPeaks too, see [PATIENCE-PARLOUR.md](PATIENCE-PARLOUR.md) | Block Party's shell and seeded RNG |
| **Triple tile match** (pick tiles into a 7-slot tray, match three) | Huge, ad-heavy genre | Jade's 3D tile stack, faces and free-tile logic |
| **Sliding-car parking puzzle** (slide blocks to free the exit) | Same "free the right piece first" logic as Outbound, and just as ad-heavy in the stores | Outbound's solver approach; Unscrew's 3D toy look |
| **Minesweeper on 3D shapes** | Classic logic, fresh twist | Outbound's surface generator (cube and shape surfaces with neighbours) |
| **Pipe / flow connect** | Calm, generated, great on touch | Outbound's grid and path partitioning (`partition`, `step`) |
| **Water / ball sort** | Water is done (1 December 2026) as a variant of Sortery, see [SORTERY.md](SORTERY.md). Ball sort could be the next variant | Sortery's `core.js` |
| **Nonograms (picross)**, also as a 3D carving variant | Endless generated puzzles, satisfying reveal | Seeded RNG, Unscrew's 3D object shapes as pictures |
| **Untangle** (drag points until no lines cross) | Pure touch, tiny code | Touch input and tweens |
| **Hexa stack sort** | Done (2 December 2026) as Honeycomb, a variant of Tenfold, see [TENFOLD.md](TENFOLD.md) | Nuts & Bolts' stacking logic in a hex grid |
| **Block puzzle** (place three shapes, clear lines) | Done (12 December 2026) as Block Party, see [BLOCK-PARTY.md](BLOCK-PARTY.md) | Tenfold's shell and seeded RNG |
| **Coin sort** (merge-sort columns) | Done (2 December 2026) as Chips, the other variant of Tenfold | Tenfold's `src/core.js` |
| **Word game in Dutch and English** | Few good ad-free Dutch word games exist | Needs open word lists; daily seed like the others |

**For the whole collection**
- A **"Today" row** on the hub: the daily puzzle of every game in one place, with a calm streak (the mission says streaks reward, never punish).
- A **"Continue"** button on the hub that resumes the last game played.
- An **offline stats page**: total levels cleared and time played, stored on the device only.
