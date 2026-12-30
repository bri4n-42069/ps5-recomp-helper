# PS5 Recomp Helper

> **Unofficial.** Not made by, or affiliated with, RecompStore or the authors of any recomp it installs. It contains no games, no keys and no copyrighted files: it only sends **your own** disc images, ROMs and game folders to the places each recomp expects.

A local helper (Python 3, standard library only) that sets up PS5 game recompilations from RecompStore with as few steps as possible.

    python3 run.py              # opens http://127.0.0.1:8765/
    python3 run.py scan         # read-only list of what is on your PS5 and how far each game is set up
    python3 run.py scan 192.168.1.50 --json
    python3 -m unittest discover -s tests

- Per-game recipes live in `ps5helper/games.py`: which disc or ROM it takes, what else it needs, where it goes, and how to tell from the console that it is really set up.
- Installed state always comes from real files on the console, never from a store record.
- It never writes to the console except through a flow you start, and it never overwrites an app that is already there.
- Disc images are identified by their contents (Xbox 360, original Xbox, GameCube, Wii, PS2, PS1, PS3, N64, SNES), not by file name.

## Development tips

- `python3 run.py --offline` (or `PS5H_OFFLINE=1`) never contacts recompstore.com: it uses the catalog and artwork already on disk. Without it, a catalog copy younger than 6 hours is also used as it is, so restarting the helper does not ask the store again.
- `python3 run.py tested` lists the games seen working on your console. Community reports live in `compat/` (see `compat/README.md`).

## Screenshots

| | |
|---|---|
| ![Browse the store](docs/screenshots/browse-store.png) | ![A game page](docs/screenshots/game-page.png) |
| Every game in the catalog, with the ones that have a setup recipe marked. | What a recipe needs from you, in plain words. |
| ![Guided steps](docs/screenshots/guided-steps.png) | ![Compatibility tab](docs/screenshots/compatibility.png) |
| Games that need preparation on a computer show the exact steps. | What has worked on your own console, with firmware and the file used. |

Screenshots were taken from a copy of the helper that is not connected to a console. Game artwork belongs to its owners and comes from RecompStore's public catalog.

## What it does

- Finds your PS5 on the network and lists the recomps from RecompStore's public catalog.
- Installs an app from its GitHub release, then takes your own game files (disc image, ROM, game folder or package), checks they are the right game, and sends them to the folder that recomp reads.
- Reads the console afterwards to confirm the game is really set up, and keeps a private list of what has worked on your PS5 (the **Compatibility** tab). You can export a report with no address, file names or accounts in it and share it: see `compat/README.md`.
- 279 recipes cover every installable game in the catalog. Some are fully automatic; the rest show exact, step-by-step instructions for what you need to prepare on a computer first. Most recipes are **untested on a real console**: `TESTING.md` lists which, and the Compatibility tab shows what has worked for you.

## Requirements

- A PS5 that already runs homebrew with an FTP server (the helper does not jailbreak anything).
- Python 3.10 or newer on your computer. No other packages.

## Contributing

Recipes are plain data in `ps5helper/games.py`. Compatibility reports go in `compat/reports/` (see `compat/README.md`). Please never include game files, keys, console addresses or account details in an issue or pull request.

## License

MIT, see `LICENSE`.
