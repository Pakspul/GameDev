# Jade Pavilion

Notes on Jade Pavilion (`games/jade-pavilion/`): mahjong solitaire on a lantern-lit 3D table. You clear it by matching pairs of free tiles. Every level is generated from its tier and number and dealt so it can be cleared. The overview is in [ARCHITECTURE.md](ARCHITECTURE.md), and hints and shuffles per tier in [ECONOMY.md](ECONOMY.md).

## The hub's card

*Built 2026-12-05.* Jade Pavilion's card in the hub is a still from the game: `games/jade-pavilion/cover.webp` (1080 × 540, 43 KB). It shows Dragon level 6, seen lower and more from the side than in play, with a golden pair (two 四萬) lifting off the top of the stack just right of the card's title. It sits under two dark gradients so the card's text stays readable (`.g-jade` in the hub's `index.html`).

`npm run jade:cover` (`scripts/jade-cover.mjs`) loads the real game in a headless browser with the bars hidden, on a 540 × 270 page at 2×. It opens the level through the game's own way back into a table after a reload (`window.claude.hot`): the table the game deals for that tier and number on a wide screen. The game keeps everything in one closure, so the script serves `game.js` with one line added at its end that hands it the state, the camera and `match`; nothing else changes.

The script also does the staging:

- **The camera.** It is fitted to the whole table (the game's own fit leaves room for its bars, which take up all of a page this low), then turned (`--yaw`, `--pitch`) and brought in to 0.84 of that fit (`--zoom`).
- **The pair.** Two free tiles with the same face are picked, as high and as central as they come, and made the level's golden pair. The level's own golden pair becomes plain.
- **Placing the pair.** The table is moved with a view offset so the pair lands up and to the right of the picture (`--aim-x`, `--aim-y`). That spot is where the card has room: the title and blurb take the bottom left and, on a phone, the whole width under the title.
- **The match.** The first tile of the pair is picked up, then the pair is matched. Halfway through, another tile is picked up.

The page's clock is Playwright's, paused and stepped. Sparkles from before the pause are cleared and `Math.random` is seeded again before the staging. A run gives the same 48 candidates, 16 ms apart, into `test-results/jade-cover/`, with a `sheet.html`. `--pick <n>` makes candidate n the cover (now 9: both tiles just off the stack, gold backs showing). `--diff` and `--level` try another table.

**Rerun it** when the look of the table changes (tiles, faces, felt, light), and look whether 9 is still the best. Check it on the hub at phone width as well as wide, because the card crops the picture's top and bottom. A change to the level generator moves the table: then look through the sheet again, or pick another level.
