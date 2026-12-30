# PS5 Recomp Helper

I run a bunch of PS5 recomps, and installing each one is a small project of its own. One wants an ISO in a folder called `dump`, another wants the same game's title update with no file extension, a third wants a folder from a Steam install, and every README spells it differently. After the fifth one I stopped wanting to read READMEs and wrote this instead.

**It's a small app that runs on your own computer.** You pick the game, point it at your own disc image, ROM or game folder, and it does the fiddly part: installs the app from its GitHub release, checks that you picked the right game, sends the files to the folder that recomp actually reads, and then looks at the console to confirm the game really is set up.

> **Unofficial.** Not made by, or affiliated with, RecompStore or the authors of any recomp it installs. It contains no games, no keys and no copyrighted files. It only moves **your own** dumps around.

![Browse the store](docs/screenshots/browse-store.png)

## How it works

1. Start it: `python3 run.py` (Python 3.10+, nothing to install). On Windows double-click `start.bat`, on a Mac `start.command`, on Linux `./start.sh`. It opens in your browser at `http://127.0.0.1:8765`, only reachable from your own machine.
2. It finds your PS5 on the network (the console needs to already run homebrew with an FTP server; this does not jailbreak anything).
3. Pick a game. It looks in your Downloads, Documents, Desktop and Steam library for matching files, reads them to identify them (by what is inside, not what they are called), and tells you what is missing.
The **My files** tab does the same thing the other way round: it lists every game file it found on your computer, which game each one fits, and has one button to queue everything that is unambiguous.
4. Press send. It uploads safely (partial files are never mistaken for finished ones, and it resumes if interrupted), then re-reads the console to confirm.

Some recomps need things that can only be prepared on a computer (building the game from a dump, converting files, a keys file). Those still get a page with the exact steps from the project's own instructions, plus the app install, so you aren't hunting through READMEs.

| | |
|---|---|
| ![A game page](docs/screenshots/game-page.png) | ![Guided steps](docs/screenshots/guided-steps.png) |
| What a game needs from you, in plain words. | Games that need preparing first show the exact steps. |
| ![My files](docs/screenshots/my-files.png) | |
| Everything found on your computer, matched to games (sample files). | |

## Staying in sync with RecompStore

The list of games comes straight from RecompStore's public catalog, so new releases and updated apps show up on their own. Installing always downloads the same GitHub release the store points to. The goal is to stay a 1:1 companion to the store: every installable game there should have a recipe here (today that's all 279 of them). I am not trying to replace the store or handle updates, which is what it does well.

The part that is by hand is the **recipes**: which file each game wants and where it goes. They live as plain data in `ps5helper/games.py`, so adding or fixing one is a small, readable change.

## Compatibility, together

I can only test on my own console, so most recipes are **untested**. I've confirmed about a dozen on a base PS5 on firmware 14.42, and `TESTING.md` is honest about the rest. That's where you come in.

![Compatibility tab](docs/screenshots/compatibility.png)

The **Compatibility** tab keeps a private list of what has worked on your console, with your firmware and the kind of file you used. If a game works (or doesn't), mark it and press *Copy report*. The report has the game, result, firmware, console model and the file's *kind and format*. It never contains your address, file names, folders or any account. Send it as a pull request (see `compat/README.md`) and the helper will show how many people have it working, and on which firmware. The aim is a community list that is more useful than any one person's testing.

## Requirements

- A PS5 that already runs homebrew with an FTP server.
- Python 3.10 or newer on your computer. No other packages.

## Commands

    python3 run.py              # opens http://127.0.0.1:8765/
    python3 run.py scan         # read-only list of what is on your PS5 and how far each game is set up
    python3 run.py tested       # games seen working on your console
    python3 run.py --offline    # never contact recompstore.com (uses the saved catalog and artwork)
    python3 -m unittest discover -s tests

It never writes to your console except through something you start, and it never overwrites an app that is already there. Installed state always comes from real files on the console, not from a store record.

## Contributing

Recipes are plain data in `ps5helper/games.py`. Compatibility reports go in `compat/reports/`. Please never post game files, keys, console addresses or account details in an issue or pull request.

## License

MIT, see `LICENSE`.
