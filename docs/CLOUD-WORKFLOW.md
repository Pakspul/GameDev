# Working from the road

How this repository is worked on most of the time: from a phone, with **Claude Code on the web** (a cloud session at claude.ai/code), and tested later on the phone through **Azure**. This holds for every game in the repo, and it is the main way TBD is developed.

## The loop

```
 you (phone): ask Claude ──▶ cloud session: code, npm test, commit ──▶ push to the session's claude/… branch
                                                                                 │
          ┌──────────────────────────────────────────────────────────────────────┘
          ▼
 pull request into main ──▶ Azure posts a preview URL on the PR ──▶ you test on the phone
          │
          ▼ merge
 main ──▶ Azure Static Web Apps (and GitHub Pages) publish the live site ──▶ you play it, also from the home screen
```

1. **Ask.** Describe what you want in the cloud session. Claude works in a fresh container with this repository cloned in it.
2. **Claude builds and tests in the cloud.** `npm test` (or a game's own tests, such as `npm run test:tbd` and `node tests/tbd/e2e.mjs`) runs in the container, with a headless phone-sized Chromium. Claude also looks at screenshots of what it changed before it commits.
3. **Commit and push.** Each cloud session has its own branch, `claude/<name>`. Claude commits there and pushes. Nothing is kept in the container: it is thrown away after the session, so everything worth keeping is committed.
4. **To your phone:**
   - **Preview:** a pull request from the branch into `main` gets its own Azure URL, posted as a comment on the PR by [azure-static-web-apps.yml](../.github/workflows/azure-static-web-apps.yml). Open it on the phone. The preview is removed when the PR is closed or merged.
   - **Live:** merging into `main` publishes the site to Azure Static Web Apps and to GitHub Pages ([pages.yml](../.github/workflows/pages.yml)).
   - Claude opens a pull request or pushes to `main` only when you ask for it in the session ("open a PR", "merge it").
5. **Test later, on the phone.** Write what you find down in the next session, or in [TODO.md](../TODO.md) under *Bugs & notes*.

CI ([ci.yml](../.github/workflows/ci.yml)) runs `npm test` on every push and attaches screenshots of every game to the run (*Artifacts* → `screenshots`), so you can look without a computer.

## What this means for the code

- **Everything must work in the browser build.** What you test is `dist/` as Azure serves it, not a local dev server. Tools for the developer that you want on the phone (such as TBD's dev mode) ship in the build, switched off, and are switched on from the address bar.
- **Knowledge lives in the repo.** The container forgets everything, and you work from more than one device. Decisions, plans and notes go in `docs/` (see [CLAUDE.md](../CLAUDE.md)).
- **Saves are per browser.** The preview URL and the live URL are different sites, so each has its own saves (localStorage). A game that changes its save format starts over on the site where you open the new version.

## Developer switches on the phone

| Game | Switch | What it does |
|---|---|---|
| TBD | `?dev` after `index.html`, or tap the logo on the start screen five times; `?dev=0` switches it off | A DEV button: jump to "after 20 minutes", "after 1 hour" or "after 2 hours" of play, teleport (also to each base), lights on, 5× speed, the rings on the map, fill the battery, give 30 of everything, finish research. See [games/tbd/DESIGN.md](games/tbd/DESIGN.md#dev-mode). |
| Unscrew | `?models` | The model inspector (left out of release builds). |
| Freightown | `?dev` after `index.html` | Buttons in play: +$50k, unlock every tool, ×12 speed, bot +5 min (the autoplayer builds on), +¼ day, all land. See [FREIGHTOWN.md](FREIGHTOWN.md#developer-switch-on-the-phone). |
| Freightown | `?fps` after `index.html` or `demo.html`, or **Show frame rate** in the menu | Frames per second and what they cost. See [FREIGHTOWN.md](FREIGHTOWN.md#frame-rate). |
| Lie Low | `?dev` after `index.html` | What the hunters believe (red) and every car, while you play. See [LIE-LOW.md](LIE-LOW.md#code). |
| Idle Miner | `?dev` after `index.html`; `?dev=0` switches it off | Four buttons in play: +$ (at least $1,000, or double your cash), ×1 / ×5 / ×20 speed, +1h of time away, +20 m (a site 20 m deeper at once). See [IDLE-MINER.md](IDLE-MINER.md#developer-switch-on-the-phone). |
| Nook & Cranny | `?dev` after `index.html` | Every place open, and in the menu *Show everything* (a ring round every item still hidden, red when too little of it shows) and *Edit this place*. See [HIDDEN-OBJECTS.md](HIDDEN-OBJECTS.md). |
| Nook & Cranny | `?editor`, or `?editor&scene=mill` | Move, add and remove things with your finger; *Copy* gives lines to paste to Claude. See [HIDDEN-OBJECTS.md](HIDDEN-OBJECTS.md#the-editor-changing-a-place-on-your-phone). |
| Skyloop | `?dev` after `index.html`; `?dev=0` switches it off | Buttons in play: +$ (×10 coins), ×1 / ×5 / ×20 time, +★50 (opens the Flight School), +tier (a plane above your best), +1h of time away. See [SKYLOOP.md](SKYLOOP.md#code). |

## One-time setup (already done or on the list)

- The Azure Static Web App and its token as the repository secret `AZURE_STATIC_WEB_APPS_API_TOKEN`: see [TODO.md](../TODO.md).
- GitHub Pages: *Settings → Pages → Source: GitHub Actions*.
