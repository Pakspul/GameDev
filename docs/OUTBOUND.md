# Outbound

Notes on Outbound (`games/outbound/`): every arrow leaves the way it points, and you find the order that clears the board. Flat boards, boxes and 3D shapes; the overview is in [ARCHITECTURE.md](ARCHITECTURE.md), prices in [ECONOMY.md](ECONOMY.md).

## The hub's card

*Built 2026-12-05.* Outbound's card in the hub is a still from a 3D level: `games/outbound/cover.webp` (1080 × 540, 26 KB), the arch of Shapes · hard · level 10 on the right, with arrows sliding out of it, one of them straight through the arch. It sits under two light gradients so the card's dark text stays readable (`.g-out` in the hub's `index.html`).

`npm run outbound:cover` (`scripts/outbound-cover.mjs`) loads the real game in a headless browser and opens the level with the game's own way back into a level after a reload (`window.claude.hot`), with the bars hidden and the board in the right 60% of a 540 × 270 page at 2×. The game keeps everything in one closure, so the script serves `game.js` with one line added at its end that hands it the `Game` object; nothing else changes. The shape is turned a little from the game's starting view (`--yaw`, `--pitch`) and brought in to 1.1 of its fit (`--zoom`). A shape level starts with few free arrows, so free arrows on the hidden faces are cleared first without a show, as a player would, until four are free on the faces turned to the camera; those slide out 45 ms apart. The page's clock is Playwright's (paused, and stepped), so a run gives the same 30 candidates, 16 ms apart, into `test-results/outbound-cover/` with a `sheet.html`; `--pick <n>` makes candidate n the cover (now 15). `--tier` and `--level` try another level, e.g. the cross (`--tier s-insane --level 12`), which looks good but whose arrows get thin on a phone.

**Rerun it** when the look of the 3D board changes (arrows, the shape's faces, the light), and look whether 15 is still the best. A change to the shape generator moves the level: then look through the sheet again, or pick another level.
