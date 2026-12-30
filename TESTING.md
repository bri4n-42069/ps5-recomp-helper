# Needs testing on a real PS5

Nothing here has been run on a real console unless it says so. Update this file as things get tested.

## Verified on the console

- Super Mario World: app install + ROM send + shows in RecompStore.
- Gears of War 2: disc + 3 title-update files; status reads 2 of 2 after the game unpacks them.
- Read-only status sweep of all installed apps (`python3 run.py scan`) matches what is on the console.

## Features to test

- [ ] One-flow install (app install, then send files) on a game other than Super Mario World.
- [ ] `.part` uploads: pull the network mid-transfer, confirm the game shows 'Sending now' and not 'installed', and that it resumes.
- [ ] 'What the game said last time it ran' note (reads `<app>/logs/*.log`) appears when files are waiting but not accepted.
- [ ] Per-game cards for multi-game apps (Saints Row, Jak, Prototype).
- [ ] New 'Install' buttons in Browse (one verb for every game) and the detail page.
- [ ] Disc recognition on real images: Wii (ISO/WBFS/RVZ/CISO), PS1 raw .bin, PS3 ISO, Xbox 360 XISO, original Xbox.
- [ ] VPN message: connect a VPN that takes the LAN route and confirm the app says why the PS5 cannot be reached.

## Recipes (each: send a real disc/ROM, open the game, confirm it starts and the app reads 'installed')

Marked `unverified` means the README only names the release, so the app cannot check the disc itself.

| Recipe | Title ID | Method | Notes |
|---|---|---|---|
| saintsrow | PPSA54107 | copy |  |
| gta4 | PPSA94004 | copy |  |
| prototype | PPSA08408 | copy |  |
| fable2 | PPSA99214 | extract |  |
| mkdd | PPSA94042 | copy |  |
| banjo | PPSA99464 | copy |  |
| melee | PPSA98994 | copy |  |
| oot | PPSA99320 | copy |  |
| windwaker | PPSA99309 | copy |  |
| sunshine | PPSA99312 | copy |  |
| minecraft | PPSA73642 | guide |  |
| burnout3 | PPSA99316 | copy | unverified: the North American Xbox release |
| jsrf | PPSA69431 | copy | unverified: the USA release |
| crimsonskies | PPSA53021 | copy | unverified: the USA release |
| eternaldarkness | PPSA99314 | copy |  |
| sm64 | PPSA99310 | copy |  |
| dusklight | PPSA99305 | copy |  |
| halo | PPSA99500 | copy |  |
| speedbreaker | PPSA90505 | copy |  |
| sims2 | PPSA99145 | copy |  |
| infamous | PPSA95463 | copy |  |
| rdr2 | PPSA91899 | guide |  |
| jak | LAPY77001 | delegate |  |
| budokai3 | PPSA93004 | extract | unverified: the Xbox 360 release |
| wweallstars | PPSA92111 | extract |  |
| skate3 | PPSA93003 | extract | unverified: the Xbox 360 release |
| svr2008 | PPSA92008 | copy |  |
| svr2007 | PPSA92007 | extract | unverified: the USA/Canada release |
| svr2011 | PPSA92011 | extract |  |
| wwe2k14 | PPSA92014 | extract | unverified: the Xbox 360 release |
| wwe13 | PPSA92013 | extract | unverified: the Xbox 360 release |
| nbastreet | PPSA93007 | extract | unverified: the Xbox 360 release |
| fifastreet | PPSA92012 | extract | unverified: the Xbox 360 release |
| reundr | PPSA99025 | copy | unverified: the USA Xbox release |
| reundr2 | PPSA99027 | copy | unverified: the USA Xbox release |
| reking | PPSA99063 | copy | unverified: the USA Xbox release |
| resplit2 | PPSA92640 | copy | unverified: the USA Xbox release |
| gtasaxbox | GTASA-XBOX | copy | unverified: the USA Xbox release |
| oogie | PPSA90030 | copy | unverified: the USA Xbox release |
| crackdown | PPSA53070 | copy |  |
| mgr | PPSA48080 | copy |  |
| stranglehold | PPSA86074 | copy |  |
| civrev | PPSA20080 | copy |  |
| deadspace2 | PPSA94108 | copy |  |
| tron | PPSA90120 | copy |  |
| cod3 | PPSA90121 | copy | unverified: the USA or Europe release |
| dantes | PPSA99343 | copy | unverified: the Xbox 360 release |
| darkness | PPSA99301 | copy | unverified: the Xbox 360 release |
| mk9 | PPSA95290 | copy |  |
| grfs | PPSA95210 | copy |  |
| aot | PPSA95310 | copy |  |
| tekkentag2 | PPSA99536 | copy | unverified: the Xbox 360 release |
| vcsreloaded | PPSA94010 | copy |  |
| frequency | PPSA64010 | copy |  |
| dusklight2 | PPSA99640 | copy |  |
| wariolandshake | PPSA99427 | copy |  |
| smg2faceship | PPSA96402 | copy |  |
| asurawrath | PPSA43817 | copy |  |
| project8 | PPSA90608 | copy | unverified: the USA or Europe release |
| tna | PPSA94007 | copy | unverified: the Xbox 360 release |
| ghwor | PPSA98683 | copy | unverified: the Xbox 360 release |
| policenauts | PPSA77066 | copy |  |
| legaia | PPSA77068 | copy | unverified: a USA disc (its instructions give no serial number) |
| rush2 | PPSA69423 | copy |  |
| waverace64 | PPSA69424 | copy |  |
| dk64 | PPSA64064 | copy |  |
| conker | PPSA64065 | copy |  |
| conker2 | PPSA92064 | copy |  |
| sm64coop | PPSA99643 | copy |  |
| animalcrossing | PPSA99660 | copy |  |
| prosperowake | PPSA99380 | copy |  |
| twinsnakes | PPSA42069 | copy |  |

## No recipe yet (READMEs too vague to write one without guessing)

- Chrono Cross (`/data/cc`, file names only in the app's `discs.txt`), Parasite Eve 1 and 2 (PC-style README, PS5 layout unclear), Legend of Dragoon.
- Second Coat: London (PS2, SCUS-97133): disc folder not stated. ICO (`/data/ico/PPSA99031/`, file name depends on region).
- Dreamcast (Ecco, Soul Calibur), Saturn (Shining Force III), arcade (OutRun): multi-file images; need a real set to design the check.
- GoldenEye + Perfect Dark: each folder needs both N64 ROMs; GoldenEye ROM hash not known. Battleship Remix needs a patched Smash Remix ROM with no known hash.
- Majora's Mask: needs `mm.o2r` made on a PC.
- Many Xbox 360 games (Max Payne 3, Burnout Revenge, Forza Horizon, Spider-Man: Edge of Time and others) need extraction or a build on a PC.

## Change log

- Browse and the game page now say "Install" for every game (a tag says "Guided setup" or "Add your files by hand").
- `python3 run.py scan`: read-only inventory of any PS5.
- Wii disc recognition (plain and packed images), Wario Land: Shake It! and Super Mario Galaxy 2 (FaceShip) recipes.
- Game-log note when files are waiting but not accepted.
- VPN detection in the connection error.

## Design pass (check in the browser)

- [ ] My PS5: summary tiles (games on PS5 / need game files / fully set up) filter the list; cards have a coloured top edge by state.
- [ ] Transfers is a floating dock: opens by itself when a transfer starts, `Transfers` button in the header toggles it, `Esc` closes it.
- [ ] Stepper shows only on the Disc and Finish steps.
- [ ] Disc step: no dead "Disc needed" button; "Scan again" instead.
- [ ] Game page: blurred cover header, "What you bring" taken from the recipe, no repeated description.
- [ ] Browse: platform filter is one scrolling row; the "Other" chip is no longer selected by default.
- [ ] First run (no saved console): start page with three checks, "Find my PS5", "Just browse the store".
- [ ] `/` focuses the search box, `Esc` closes dialogs.

## Added later (all untested on a console)

- New recipe types: **folder** (an installed PC game folder, found by a marker file such as `Blur.exe`, also looked for in Steam library folders; the marker goes last so seeing it on the console means the whole folder arrived) and **file** (one data file by name: DIABDAT.MPQ, pak0.pak, pak0.pk3, DOOM WADs).
  - Folder recipes: Blur5, Blur (Sahin), Need for Speed Most Wanted (Black Box), GTA San Andreas (GETSU), Shadow of the Tomb Raider (GETSU), Sons of the Forest (GETSU).
  - File recipes: Diablo (DevilutionX), vkQuake, Quake III, DOOM.
  - Try one small one first (Diablo's DIABDAT.MPQ, or DOOM.WAD) before a multi-GB folder.
- Disc recipes from release notes: Chrono Cross (`.cue` written by the helper), ICO, Second Coat: London, Parasite Eve, Legend of Dragoon (4 discs), Geometry Wars 2, FFTA, Kid Icarus: Uprising (decrypted .3ds), Monster Hunter Freedom Unite, Spider-Man: Edge of Time, Max Payne 3 (send disc 1 and disc 2 as two runs; Title Update 9 file `tu00000001_00000000`), Burnout Revenge, NBA Jam: On Fire, Ninja Gaiden II, Eternal Sonata, reSOT, SSX 3, Def Jam: Fight for NY.
  - Geometry Wars 2 and Max Payne 3: the app deletes or consumes its input after the first start, so the status may drop back to "missing" afterwards. Check and add an "unpacked" rule if so.
- Check on the console that the following folders really are where the apps read them: `/data/xerenge/game`, `/data/eternalsonata/360-pal`, `/data/reSOT/xbox-retail`, `/data/SSX3`, `/data/lod/disc`, `/data/cc`, `/data/ico/PPSA99031`, `/data/secondcoatlondon`, `/data/mhforever/games`, `/data/FFTARecomp`.
- Mobile games (Hydroid family, Among Us, ProsperoBlox, Minecraft Bedrock, Infinity Blade 1-3, Bounce Tales): your own `.apk`/`.xapk` (or `.ipa`, `.jar`) goes into the app's `game` folder (ProsperoBlox: `/data/hydroid/games`, Bounce Tales: `/data/BounceTales/game.jar`, Minecraft: `game/minecraft.apk`, single APK only). The helper reads the package name from the file; a file it does not know is still accepted, with a warning on recipes that have no package name (Sonic Boom, Cut the Rope, Infinity Blade). Package names for the others came from memory: confirm one by sending a real file.
- Folder recipes added later: NiGHTS into Dreams (Steam folder into app dir), OutRun 2006 (`pc/`), NFS SE (`NFSSE/`). Untested; the OutRun README names a different title id (PPSA99808) than the catalog (PPSA99815).
- Guided recipes (app installs, then exact steps are shown): BOTW SavageWind, Super Odyssey, SmashStation, MHGU, Pokopia, Xenoblade, Mario Kart World Pit Stop, Star Fox BRPS64. Each needs keys or a dump built on a computer, so the helper only installs the app. Check each release zip name still matches (the pattern was taken from the latest release at the time).
- Arcade ROM zips by file name: Daytona USA (`daytona.zip` + `daytona93.zip` into `roms/`), OutRunners (`orunners.zip` beside eboot.bin).
- Folder recipes: Morrowind (`assets/Data Files`, marker Morrowind.esm), Half-Life (`valve`, marker liblist.gam).

## Coverage push (279 recipes)

Every installable *game* in the catalog now has a recipe (checked against the saved catalog, 2026-12-30). Tools, apps and emulators (260) install through the generic installer and have no files to send.

- **Real file/folder/disc recipes** (the helper sends your files): the ones listed above, plus Sega Rally (`srallyc.zip` into `rom/`), Unreal Tournament 3 (`game/`), Engstrom/Juiced (`/data/engstrom`), World of Padman (`wop/`), Majora's Mask (`assets/mm.o2r`), Fatal Frame III ReiPan (`/data/ReiPan`), Parasite Eve 2 (serials from memory), Naughty Bear (`game/`), IzunaRecomp (app root).
- **Guided recipes** (~110): install the app, then show exact steps taken from the project's README or the store's own setup text. Anything that needs a build or conversion on a computer is a guide, not an automated send. "Nothing to bring" guides are games that need no files.
- The marker file names for UT3 (`UTGame`), World of Padman (`pak0.pk3`), Engstrom (`scripts.dat`), Doom 3 are guesses from READMEs: if your real folder is not recognised, add it by pasting the path.
- Next to check against real copies: whether each guide's folder paths still match the project's current release.
- Rolling "tested on your PS5" list: automatic. The helper records a recipe in ~/.ps5-recomp-helper/tested.json whenever it reads your console and every check for it passes, or a send finishes. Cards show a green "tested" tag. List it with: python3 run.py tested. It only proves the setup state on your console, not that the game then runs.
- Compatibility tab: firmware box, per-game result (plays / has problems) and note, "Copy report" (no address, file name or account in it), community reports read from `compat/reports/*.json` (see `compat/README.md`). Check the report text before sharing.
- Accepted file formats are declared per recipe (`exts`). Today: Dusklight `.iso`/`.ciso`, Wind Waker `.iso`/`.gcm`/`.ciso`, Super Mario Galaxy 2 `.rvz`, Wario Land: Shake It! ISO/WBFS/CISO/RVZ/WIA. A right-game-wrong-format image now says what to convert to. Not yet supported although the project reads them: CHD (ICO, Parasite Eve) and Wii GCZ, because identifying them needs decompression.
- `python3 run.py --offline` and a fresh (under 6 hours) catalog copy mean restarts do not contact recompstore.com.
- Always restart the helper with ./restart.sh: it refuses while a transfer is running.
- Firmware is read from the console (ShadowMount+'s debug log "FW: 14.42", kstuff's log `fwver=0x1442`), read only; the console model cannot be read, so pick it in the Compatibility tab. Typing a firmware by hand stops auto-detecting until you clear the box. The 12 games you said work were marked "Plays fine" on firmware 14.42, PS5 (base). inFAMOUS and SpeedBreaker finished sending after that and are left as "Not tried yet".
- Now automatic (were guides): Automobili Lamborghini (ROM by SHA-256, saved as `Automobili Lamborghini (USA).z64` in the app folder), BattleShip Remix (`baserom.remix.z64`), TMNT IV (`rom/tmnt4.sfc`, matched by CRC32 5940bd99, copier header ignored), Perfect Dark (md5), GoldenEye (needs both ROMs; its ROM is only recognised by game code NGEE). Perfect Dark and GoldenEye: the first start moves the ROMs, so "set up" may read as missing afterwards.
- New automatic: Half-Life 2 (only hl2 and platform folders, into game/), Doom 3 BFG base folder (marker _common.resources is a guess; the three _rbdoom pk4 files are still by hand), Pro Pinball: Fantastic Journey (game/FJ), Little Big Adventure 2 (TWINSEN.BIN + TWINSEN.CUE by name), Fatal Frame/MikuPan (IMG_HD.BIN and IMG_BD.BIN read straight out of the ISO, SLUS-20388 confirmed online; MOVIE folders still by hand).
- Sonic Dream Team now automatic (Project Dream PC folder into game/, marker ProjectDream.exe). FL 27/PES 21 left as a guide on purpose: its folder must keep the name "SP Football Life 2027" or "eFootball PES 2021", and the helper copies a folder's contents, not the folder itself.
- Pro Pinball: Timeshock! (WINBALL.EXE folder into game/TS) and James Pond 2 (any 901,120-byte .adf) are automatic. UT99 and Unreal Gold stay guides: both want the same System/Maps/Textures/Sounds/Music folders, so the helper cannot tell them apart.

## Why the remaining guides are still guides (checked 2026-12-30)
- Need a build or conversion on a PC first (project's own builder, Python script, RPCS3, keys): Switch / Switch 2 / 3DS ports, MotorStorm trio, LittleBigPlanet, Armored Core, Naruto, Commandos 1+2, Interstate 76, MDK, Moto Racer, Motorhead, Captain Claw, DiRT 2, Sims 1, Pandemonium, Drakengard 3, Lost Odyssey, Splinter Cell Blacklist, Waw builder, Forza Horizon, Playmuth, Unleashed Recompiled, Slay the Spire 2.
- Blue Dragon: the README says not to overlay the three discs by hand (wrong default.xex), so the project's own extract tool must run.
- UT99 and Unreal Gold: same five folders, so the helper cannot tell them apart; Unreal Gold also needs three files from UT.
- FL 27 / PES 21: the folder must keep a specific name; the helper copies contents only.
- Dreamcast, BIN/CUE-only, CHD and multi-file disc images (Ecco, Soul Calibur, Shining Force III, Moto Racer GOG): not identifiable without unpacking or a new image reader.
- Open-ended or unknown data (Bedlam 2, Raptor, Reskate, Class of '09, Cyberworld, MUGEN, Homebrew Mania, Forgotten Warrior, Hotel Suite 3, A2 Racer, The Bigs 2, MCM2): the project does not name exact files.
- Nothing to send (37): app install only.

## Disc sheets: Dreamcast, Saturn, CHD, PC CDs (new, untested on a real console)
- New image kind `cdimage`: a `.gdi` (Dreamcast) or `.cue` (Saturn / PC CD) is read for the disc's own header (SEGA SEGAKATANA / SEGASATURN title and region), then the sheet and every track file it names are sent together into one folder. A `.chd` is only recognised by its file name (the helper cannot unpack CHD), and says so on screen.
- Recipes: Ecco the Dolphin (European Dreamcast, needs region E), Shining Force III (Saturn, one folder per disc), A2 Racer II and Motocross Madness 2 (PC CDs matched by volume label + file name, flagged unverified). Check on a console: does ShadowMountPlus / the app find the files where they are sent?
- Left as guides: Soul Calibur (Voldorium builds on a Windows/Linux PC from the .gdi), Mario Kart Wii (needs Dolphin to decrypt the data partition), The Bigs 2 (the PC app extracts the ISO), Blue Dragon.

## Switch files (new, untested on a real console)
- New kind `switch`: an `.nsp` is read for its ticket's title id (from the `<rightsid>.tik` entry name); an `.xci`/stripped NSP cannot be read and is accepted without a check (flagged "unverified" on the game page).
- Metroid Dread (010093801237C000 / update ...C800), Breath of the Wild SavageWind (01007EF00011E000 / ...E800), Super Mario Odyssey (0100000000010000 / ...10800) are automatic now: base + update + `prod.keys` go into the project's import folder. Title ids are from memory of the public Switch title-id lists, not from the READMEs: if a real file is refused, the id is wrong.
- `prod.keys` is only copied, never read or logged.

## Switch 2 .nup, EEEE, Forgotten Warrior (new, untested on a real console)
- Star Fox (BRPS64): any `.nup` goes next to eboot.bin. Mario Kart World Pit Stop: `.nup` or the exefs + romfs folders into /data/mkw. Pokopia: exefs + romfs folders into game/ (the app's own browser page still handles `.nup` and the Expansion Pass). `.nup` files cannot be read, so any `.nup` is accepted (flagged unverified).
- Every Extend Extra Extreme: package matched by Xbox title id 58410872 (from the project's README); "set up" means any extra file next to eboot.bin.
- Forgotten Warrior: any `.jar` goes to /data/ForgottenWarrior (flagged unverified, a jar's game cannot be told apart).
- Daytona USA 2: dayto2pe.zip + only the ui folder read out of the PC release zip (DaytonaUSA2-0.0.18-PC.zip), sent into pc/. CannonBall: outrun.zip is sent unzipped into roms/ (the file-name pattern epr-*/mpr-* for the "set up" check is a guess). Scud Race stays a guide (its PC release file list is not known).

## More file recipes (new, untested on a real console)
- Xenoblade Chronicles: base.nsp and update.nsp told apart by size only (base > 3 GB, update < 3 GB) and renamed to the canonical names the project's setup guide asks for; plus prod.keys.
- SmashStation Ultimate: Smash Ultimate .xci, 13.0.5 update, prod.keys beside eboot.bin (title ids 01006A800016E000 / ...E800 from memory).
- GTA Liberty City Stories (Android): APK + main.*.obb + patch.*.obb into game/ (file-name patterns, new `FILE_GLOBS`).
- Soulcalibur II HD: game package renamed to game.pkg and the 01.01 update package into /data/sc2hd (update name is from the README, exact).
- Raptor (FILE000x.GLB into /data/RaptorPS5/content, shareware has the same names so it cannot be told from the full game) and Yamagi Quake II (retail baseq2 folder into assets/baseq2, replaces the demo pak0.pak; pak0.pak is not used to auto-find folders so Quake 1 files are not mistaken for it).

## Windows and Mac (changes made, never run on either)
- Folder-depth limits in the scan used "/" and would have walked whole drives on Windows; now use the OS separator. Text files are read and written as UTF-8. Added start.bat / start.command / start.sh, Windows and Mac Steam/GOG folders in the search list, and a Python 3.10 check with a plain message.
- Still untested on real Windows or macOS. Anyone trying it there: please open an issue with what broke.

## My files tab and Share on GitHub (new)
- `My files` lists everything the scan found with the games it fits; "Set up N games in one go" queues the unambiguous ones (skips games that still miss a required update/keys file and says why). Only checked against sample files, not a real send.
- `Share on GitHub` opens GitHub's own "new file" page for compat/reports with the report filled in. Check the URL actually pre-fills on a real GitHub session.
- GTA IV episodes: Xbox 360 add-on packages are now read for their own name (display name inside the STFS header), so The Lost and Damned / The Ballad of Gay Tony are found by name and sent with GTA IV into the install folder (optional extras). My files shows them as add-ons.
