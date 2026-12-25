# To do

The concrete next steps, roughly in order. Tick a box when it's done (`- [x]`), and mention it in that day's entry in [HISTORY.md](HISTORY.md). Background and the "why" are in [docs/ROADMAP.md](docs/ROADMAP.md).

## Now

- [ ] Merge the restructure branch into `main`
- [ ] Turn on GitHub Pages: *repo Settings → Pages → Source: GitHub Actions*
- [ ] Azure Static Web Apps: create the app (deployment source *Other*) and save its deployment token as the repo secret `AZURE_STATIC_WEB_APPS_API_TOKEN` (see `.github/workflows/azure-static-web-apps.yml`)
- [ ] Play every game on the phone (`npm run dev`, or the Pages link) and write any bugs down under **Bugs & notes** below
- [ ] Choose a licence (GPL-3.0 or MIT, see the roadmap) and add a `LICENSE` file

## Decisions (no rush, but before the deadline in brackets)

- [ ] **App ID**, e.g. `io.github.pakspul.arcade` *(before the first Play Console upload; can never change)*
- [x] **Language:** every game in English and Dutch, picked on the hub (English by default)
- [ ] **Name of the collection:** see [docs/NAMING.md](docs/NAMING.md) *(before going public; can still change later)*
- [ ] **Developer name** in the store, e.g. "Pakspul" *(when creating the Play account)*

## Games

- [x] "Back to arcade" button in four games: see **Release issues**, item 1 (now in every game: back top left, menu top right, issue H-1)
- [x] Language work for Unscrew, per the decision above
- [ ] Freightown: try the levels, the subway and Fine-tune on a phone (is it clear where a ramp can start?)
- [ ] Freightown: tap roads and rails on a phone and change them (level, one way, metro in the road): is the panel easy with a thumb, do you see enough of the road?
- [ ] Freightown: playtest the money game on the free roads on a phone (are prices clear while you draw, are fields and woodland clear, is the logistics fun, is the metro worth building, do you find out what a skyscraper needs, drawing with one finger, the pace, frame rate in a big city; questions in [docs/FREIGHTOWN.md](docs/FREIGHTOWN.md))
- [ ] Lie Low: playtest on a phone (is a detour fun, do you use the eye, is the officers' turn too slow, is zooming handy and are the spots easy to tap, do you use false clues, is night 3 with two break-ins exciting; questions in [docs/LIE-LOW.md](docs/LIE-LOW.md#what-to-find-out-by-playing))
- [ ] The first Lie Low, a manhunt across a country: think about what would make it fun ([docs/LIE-LOW-MANHUNT.md](docs/LIE-LOW-MANHUNT.md))
- [ ] Nook & Cranny: playtest the 21 puzzles on a phone (is the third one in a place still fun, smooth and not too warm, is 45 things right, is opening and the keys clear, is the night too dark; questions in [docs/HIDDEN-OBJECTS.md](docs/HIDDEN-OBJECTS.md#what-to-look-at-in-the-next-playtest))
- [ ] Goldseam: playtest on a phone (dragging, how forgiving a drop is, turned shards from pot 13, frame rate; see [docs/GOLDSEAM.md](docs/GOLDSEAM.md))
- [ ] Colour-blind check: can Unscrew's screws and boxes be told apart without colour?
- [x] Loopline: Easy / Medium / Hard tracks, Depot as a bus stop with looping pixels, a pixel-art look
- [ ] Loopline: playtest both modes and all three difficulties on the phone and tune `params()` (`games/loopline/src/levels.js`, see [docs/LOOPLINE.md](docs/LOOPLINE.md)); Critters Medium may be too easy
- [ ] Loopline: colour-blind check (a symbol per colour on movers and cells?)
- [x] Loopline: Orbit, Critters in 3D with voxel sculptures of 1,000+ blocks
- [ ] Loopline: playtest Orbit on a phone (frame rate on Hard, readability of the sides, critters per level)
- [ ] Loopline V2: Depot in 3D (Diorama)
- [ ] Unscrew: more 3D models, one category at a time (issue U-1; catalogue and recipe in [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md)). Vehicles and industry first
- [ ] Unscrew: older models silently lose parts (issue U-2)
- [ ] Unscrew: move the 3D models to realism, one by one, until the 3D view can go (issue U-3; list and rules in [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md#moving-to-realism)). Bedroom, arcade cabinet, space shuttle (was the rocket), harbour crane, windmill, water tower, castle, steam train, cottage, villa, fire engine, canal houses, camper van, kitchen, wind turbine, pagoda, layer cake and robot dog are made, and all are gone from the 3D view, which has 6 models left; next: the robot, then the lighthouse, giraffe, turtle, burger and Mars rover. When no 3D models are left: remove the 3D view and rename realism to "3D"
- [ ] Battery: pause rendering when nothing moves or the app is in the background
- [ ] Optional cleanup: remove the `window.claude` leftovers from the artifact days
- [ ] Graphite: play every type and tier on the phone. Are the tiers well spaced? Is Star Battle Expert (10×10, 2 stars) quick enough to generate on an older phone?
- [ ] Graphite: is the name a keeper? (Same checks as in [docs/NAMING.md](docs/NAMING.md).)
- [x] Graphite: a next puzzle type: **Nonogram** (27 November 2026), second in the tabs; Takuzu moved to the end
- [ ] Graphite: playtest Nonogram on the phone. Are cells on Expert (12×12) big enough to tap? Is drag-to-paint along a line comfortable? Is Easy (5×5) too easy?
- [ ] Graphite: a next puzzle type after that (ideas in the roadmap: Kakuro, …)
- [ ] Pick the next game from [docs/BACKLOG.md](docs/BACKLOG.md)
- [x] Action game: choose a concept (**Camper Crew**) and build a grey-box prototype
- [ ] Camper Crew: playtest on the phone (landscape and portrait) and with someone else; answer the questions in [docs/BACKLOG.md](docs/BACKLOG.md#prototype-status)
- [ ] Camper Crew: tune or cut based on the playtest, *then* decide on art, sound and more troubles
- [x] Emberholm (open-world RPG): a game plan in [docs/EMBERHOLM.md](docs/EMBERHOLM.md)
- [x] Emberholm: M0, walk: terrain, chunks, camera and touch controls in landscape
- [ ] Emberholm: playtest M0 on the phone with "Show performance" on: 30 fps on Medium? Camera angle, stick feel, walking for five minutes
- [ ] Emberholm: M1, fight: Attack and Parry, dodge, stamina, wolves and a raider (see [docs/EMBERHOLM.md](docs/EMBERHOLM.md#milestones))
- [ ] Emberholm: minify three.js r186 before it goes into release builds
- [ ] Coin Dozer: 5 e2e checks time out in the cloud test container (also before Emberholm); find out why
- [ ] Inkfield: playtest on the phone (speed, zoom, controls, match length); answer the open questions in [docs/INKFIELD.md](docs/INKFIELD.md)
- [ ] Inkfield: pick the first add-ons (ideas in [docs/INKFIELD.md](docs/INKFIELD.md#ideas-for-later-add-ons)) and decide on the final name
- [ ] Starflip: playtest on the phone (table speed, mission clock, is the wormhole too easy or hard, are banner and arrows enough without "How to play"); see [docs/STARFLIP.md](docs/STARFLIP.md#open-questions)
- [ ] Starflip: decide on the final name, and when to drop the hub card's "New" tag
- [ ] Coin Dozer: 4 checks in `tests/coin-dozer/e2e.mjs` fail (an overlay intercepts clicks)

## Release issues

Found while writing the [release guide](docs/RELEASE.md) (4 November 2026). Each item says which release needs it. All four can be done by Claude in a session: just ask for the item by number.

1. [x] **No way back to the hub in four games.** *(Done 6 November 2026: every game has a back button top left and a menu with "Back to arcade" top right, see issue H-1 in [docs/ISSUES.md](docs/ISSUES.md).)* Jade Pavilion, Nuts & Bolts, Outbound and Unscrew have no button that calls `Platform.home()` (Graphite and Camper Crew do). On Android the back button covers it; on iPhone a player is stuck in the game until they kill the app, and Apple rejects that. Add a "Back to arcade" button to each game's own menu, styled per game, with the label in English and Dutch in its `strings.js`.
   *Needed for: iPhone (required). Nice for Android and the browser.*
2. [ ] **Outbound vibrates through `navigator.vibrate` directly** (`games/outbound/game.js`). That doesn't exist on iPhone and skips the native Haptics plugin on Android. Replace it with `Platform.haptic(60)`.
   *Needed for: iPhone. Better on Android.*
3. [ ] **Progress is only in `localStorage`.** Inside an iPhone app, iOS may clear that when the phone runs low on space, and players lose all progress. Mirror every write to `@capacitor/preferences` in `shared/js/platform.js` and restore missing keys at start-up, so the games don't need changes (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).
   *Needed for: iPhone. Extra safety on Android.*
4. [ ] **The privacy policy is out of date.** [PRIVACY.md](PRIVACY.md) lists only four games (Graphite is missing) and only the Android app. Name every game in the app, and the iPhone app once it exists; update the date.
   *Needed for: Android (before the store listing), iPhone.*

## Crystal Reels (slots)

- [ ] Play on a real phone: 60 fps during spins and big wins, spin-to-movement latency under 100 ms, start-up under 3 s (see "Not verified here" in [docs/SLOTS.md](docs/SLOTS.md))
- [ ] Listen to the synthesised music loops and feel the haptics; tune or replace them
- [ ] Decide on final theme and art for the first machine (symbols are drawn in code in `games/crystal-reels/src/ui/art.js`)
- [ ] Before releasing a changed machine config: `npm run slots:verify` (10 million spins per machine)
- [ ] Store listing: play-money statement and the "simulated gambling" content rating (text in [docs/SLOTS.md](docs/SLOTS.md))
- [ ] Add the new game to [PRIVACY.md](PRIVACY.md)'s list once the app is built (it stores progress locally and nothing else)
- [ ] Check the taller reels and the new controls on a real phone (5 reels at up to 1.5× tall cells, the three pills under the bet)
- [ ] Optional: a cooldown on the free refill (`refill.cooldownMinutes` in `games/crystal-reels/data/game.json`; the specification default is 10)

## Wallbreaker (see [docs/WALLBREAKER.md](docs/WALLBREAKER.md))

- [ ] **Feel gate:** play on a real mid-range phone (`npm run dev`, phone on the same Wi-Fi). Is the ball speed right, does the relative drag feel right, are the edges forgiving enough? Tune `physics` in `games/wallbreaker/src/config.js`
- [ ] Measure on that phone: 60 fps with 200 bricks and 12 balls, and touch-to-paddle latency under 50 ms
- [ ] **Pacing gate:** a playtest with a few people; compare with `npm run wallbreaker:sim`, then tune prices and rewards in the config
- [ ] Play all 30 Puzzle walls and the 8 Time Attack walls: are they fun, in a good order, and are the medal times fair?
- [ ] Decide the open items: Daily leaderboard (local or online), sound (synthesised, original or licensed), Descent's four power-ups, checkpoints every 5th level, name check

## Coin Dozer (see [docs/COIN-DOZER.md](docs/COIN-DOZER.md))

- [ ] **Feel gate:** watch and play it on a real mid-range phone. Does the push feel heavy enough, do stacks tip and cascade, are the gutters fair? Tune `physics` and `board` in `games/coin-dozer/src/config.js`, then check `npm run coin-dozer:sim` (cascade rate today: about 1 in 4, target 1 in 6)
- [ ] Measure on that phone: 60 fps with 250 coins, above 30 fps in a coin shower, load within 3 s, memory under 150 MB
- [ ] Listen to the synthesised sounds and tune or replace them (new: the clink of coins on the pin wall's pins)
- [ ] Look at the new look on the phone: are the coins readable at that size, is the pin wall worth the screen height it takes, and does it hold 60 fps?
- [ ] The test "AC4 + AC7: a squeezed pile…" fails now and then (about 2 runs in 3 here, also before the new look): its machine has a random seed, and sometimes anti-stall's free coin lands in the jammed pile and is pressed under the pusher. Decide: fix the physics or seed the test
- [ ] The end-to-end test fails 5 checks (Workshop, collection, settings, reload, offline), also before the new view: in the headless browser's software GPU the board draws far slower than the frame rate, so anything that reads pixels back (a thumbnail, a screenshot) waits seconds for the queue, past the test's 8 s click timeout. Decide: pause the board's drawing in the test, lower the test's resolution, or raise its timeouts
- [ ] The test "AC11: a lucky coin starts a coin shower" also fails now and then (seen 1 run in 4), like AC4 + AC7 above
- [ ] Look at the new view on the phone: is the perspective right, are the gutters and the payout edge clear, is the pin wall still readable at the top?
- [ ] Decide: final name (Coin Dozer?), and whether the hazard modifier (bomb tokens, built but off) becomes a setting

## Android app, priority 1 (see [docs/RELEASE.md](docs/RELEASE.md), chapter 1)

- [ ] Install Node.js 22+ and Android Studio
- [ ] Add Capacitor (`@capacitor/core`, `cli`, `android`, `app`, `haptics`) and commit the `android/` folder
- [ ] Debug build on my own phone; go through the manual test checklist
- [ ] Final app icon (1024×1024 PNG) and splash screen
- [ ] Create the signing key, **and back it up** (password manager + offline copy)

## Google Play (see [docs/RELEASE.md](docs/RELEASE.md), chapter 1)

- [ ] Developer account (US$25 one-time + ID verification)
- [ ] **Find 12 testers early.** The closed test takes 14 days.
- [ ] Privacy policy online at a public URL (the text now names all seven games in the app)
- [ ] Store listing: short and full description (with the mission), 9:16 screenshots, 1024×500 feature graphic
- [ ] Forms: privacy policy URL, ads = no, data safety = nothing collected, content rating, target audience
- [ ] Internal test → closed test (12 testers × 14 days) → apply for production → release 🎉

## Later

- [ ] iPhone release, on hold because of the US$99/year fee (see [docs/RELEASE.md](docs/RELEASE.md), chapter 2). Release issues 1–3 come first and cost nothing.
- [ ] Also publish on itch.io and/or F-Droid
- [ ] Hub extras: "Continue" button, a "Today" row with every daily puzzle (Graphite already has one for its five types)
- [x] A fifth game: **Graphite** (Sudoku, Takuzu, Star Battle, Calcudoku)

## Bugs & notes

_Write down anything you notice while playing: game, what happened, on which phone._ Anything that needs more than a line goes into [docs/ISSUES.md](docs/ISSUES.md), per game.

-
