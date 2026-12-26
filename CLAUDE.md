# Notes for Claude

## Where knowledge goes

- Keep all project knowledge in this repo. Don't use Claude's local memory: the user works on more than one computer, and only the repo travels.
- Notes, guides and plans go in [docs/](docs/) as markdown, named `UPPERCASE-NAME.md` like the existing ones. Don't create Claude Docs documents or other files outside the repo.
- Overview of the games and the code: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Working from the road

Most work happens in Claude Code cloud sessions, from a phone: Claude codes, tests and pushes, and the user tests later on the phone through Azure (a PR preview URL, or the live site after a merge into `main`). So test in the cloud before pushing, keep developer tools usable on a phone, and commit everything. The loop is in [docs/CLOUD-WORKFLOW.md](docs/CLOUD-WORKFLOW.md).

## Blender for Unscrew models

Unscrew's 3D models are made in Blender, by a Python build script per model in `blender/unscrew/`, and loaded by the game as `.glb` files. In a cloud session Claude runs Blender without a screen (`bpy`); on a computer it can also control Blender through MCP, which has to be set up on each one. Steps, workflow and troubleshooting are in [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md).

**Every new Unscrew model has to meet the standard in [docs/UNSCREW-MODEL-QUALITY.md](docs/UNSCREW-MODEL-QUALITY.md#the-standard)**: a small, complete world with a story, finished on every side and inside, at the level of the harbour crane, the airport, the pit stop, the funfair and the train station. Read it before designing one, and go through its checklist before you push.
