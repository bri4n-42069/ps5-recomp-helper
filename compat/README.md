# Compatibility reports

One small JSON file per report, in `compat/reports/`. The helper reads them and shows, for each game, how many people
have reported it working and on which firmware. Nothing here is uploaded by the helper: you export a report, check it,
and send it in yourself (a pull request, or paste it in an issue).

## Making a report

1. Set up a game with the helper and try it on your console.
2. Open the **Compatibility** tab, set your result (Plays / Has problems), add a note if useful.
3. Press **Copy report** and save it as `compat/reports/<recipe-id>-<firmware>-<anything>.json`.

A report holds only: the recipe id and title id, the result, your firmware, the helper version, the *kind* and *format*
of the file you used (for example "ps3 disc folder", "xbox360 .iso", with its title serial and rough size) and a date.
It never holds your IP address, file names, folder paths, console login or account details. Read it before you send it.

## Fields

| field | meaning |
|---|---|
| `recipe`, `title` | recipe id (e.g. `infamous`) and the store's title id (e.g. `PPSA95463`) |
| `result` | `setup-verified` (the helper saw every check pass on the console), `plays` or `problems` |
| `firmware` | the console firmware, e.g. `14.42` |
| `helper` | helper version |
| `file` | `{kind, format, id, size_gb}` of what was sent, if anything |
| `date` | `YYYY-MM-DD` |
| `notes` | short free text (optional, max 300 characters) |
