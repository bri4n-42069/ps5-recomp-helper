# Contributing

The two most useful things are **compatibility reports** and **fixing recipes**.

- **Report a game:** open the Compatibility tab, set the result, press *Copy report*, and send it as a pull request into `compat/reports/` (details in `compat/README.md`). The report has no address, file names or accounts in it. Please read it before sending.
- **Fix or add a recipe:** recipes are plain data in `ps5helper/games.py`. Use the existing builders (`_simple`, `_folder`, `_file`, `_mobile`, `_guide`, `_x360_assets`) and copy the style of a nearby one. Say where the destination folder comes from (the recomp's README) in the pull request.
- **Run the tests:** `python3 -m unittest discover -s tests`. One test checks that every recipe accepts a disc built from its own entries.

Never post game files, keys, dumps, console addresses or account details anywhere in the project.
