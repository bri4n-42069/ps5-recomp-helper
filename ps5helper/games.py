"""Per-game recipes. One entry = what disc it takes, what else it needs, where it goes, and what you do on the PS5 after.

Everything here comes from each project's own README/release notes (checked 2026-12-30); the 'source' key says where.
method: "copy"     put the disc image (and extras) into a folder on the console
        "extract"  unpack the Xbox 360 disc on this computer and stream the files into the app folder
        "delegate" hand the disc to the project's own PC tool
"""

import re

GAMES = [
    {
        "id": "saintsrow", "release": {"repo": "ChaosTheory1075/sr-ps5", "asset": r"SAINTS-ROW-ReInstated-.*\.zip"}, "name": "Saints Row: ReInstated", "blurb": "Saints Row (2006) and Saints Row 2, Xbox 360",
        "store_name": "SAINTS ROW: ReInstated", "title": "PPSA54107", "method": "copy",
        "sub": "install",
        "discs": [
            {"kind": "xbox360", "ids": ["545107D1"], "label": "Saints Row (2006)"},
            {"kind": "xbox360", "ids": ["545107FC"], "label": "Saints Row 2"},
        ],
        "extras": {
            "545107D1": [{"label": "Saints Row Title Update 1", "pattern": "TU_1A521UH", "required": True,
                          "hint": "A file named TU_1A521UH_... with no extension, from your Xbox 360's Content/0000000000000000/545107D1/000B0000 folder."}],
            "545107FC": [{"label": "Saints Row 2 Title Update 3", "pattern": "TU_1A521VS", "required": True,
                          "hint": "A file named TU_1A521VS_... with no extension, from your Xbox 360's Content/0000000000000000/545107FC/000B0000 folder."}],
        },
        "after": ["On the PS5, open SAINTS ROW: ReInstated from the home screen.",
                  "It installs everything it finds in its install folder, one game at a time. This can take a while.",
                  "When it finishes, pick the game on the app's HOME page. You can delete the copied files afterwards to get the space back."],
        "source": "github.com/ChaosTheory1075/sr-ps5",
    },
    {
        "id": "gta4", "release": {"repo": "elripalda/gta4-ps5", "asset": r"PPSA94004\.zip"}, "name": "Grand Theft Auto IV", "blurb": "Liberty Recompiled, USA Xbox 360 disc",
        "store_name": "Grand Theft Auto IV", "title": "PPSA94004", "method": "copy",
        "sub": "install",
        "discs": [{"kind": "xbox360", "ids": ["545407F2"], "size": 7835492352, "label": "Grand Theft Auto IV (USA)", "rename": "Grand Theft Auto IV (USA).iso"}],
        "extras": {"*": [{"label": "Title Update 8 (optional: RecompStore can download it for you)", "pattern": "TU_1A581VI", "required": False,
                          "hint": "Only needed if you did not let RecompStore fetch it."},
                         {"label": "Episode: The Lost and Damned (optional)", "display": "The Lost and Damned", "pattern": "", "required": False,
                          "hint": "Your Xbox 360 episode package (a long hex name, no extension). The helper finds it by the name inside the file."},
                         {"label": "Episode: The Ballad of Gay Tony (optional)", "display": "The Ballad of Gay Tony", "pattern": "", "required": False,
                          "hint": "Your Xbox 360 episode package (a long hex name, no extension). The helper finds it by the name inside the file."}]},
        "after": ["On the PS5, open Grand Theft Auto IV and press X on Home to install the game (about 17 GB free needed).",
                  "For the two episodes, copy their packages from your Xbox 360 into the same install folder and install them from the app's Episodes page."],
        "source": "github.com/elripalda/gta4-ps5",
    },
    {
        "id": "prototype", "release": {"repo": "ChaosTheory1075/proto-ps5", "asset": r"PROTOTYPE-ReEvolution-.*\.zip"}, "name": "PROTOTYPE: ReEvolution", "blurb": "Prototype and Prototype 2, Xbox 360",
        "store_name": "PROTOTYPE: ReEvolution", "title": "PPSA08408", "method": "copy",
        "sub": "install",
        "discs": [{"kind": "xbox360", "ids": ["4156084E"], "label": "Prototype"},
                  {"kind": "xbox360", "ids": ["415608A7"], "label": "Prototype 2"}],
        "extras": {},
        "after": ["On the PS5, open PROTOTYPE: ReEvolution. It installs every disc it finds, one at a time.",
                  "Prototype and Prototype 2 are both inside this one app: choose on its HOME page."],
        "source": "github.com/ChaosTheory1075/proto-ps5",
    },
    {
        "id": "fable2", "release": {"repo": "dragonscales123/Fable-2-RecompPS5", "asset": r"Fable2-PS5-PPSA99214-.*\.zip"}, "name": "Fable II", "blurb": "Game of the Year edition, Xbox 360 (beta)",
        "store_name": "Fable II", "title": "PPSA99214", "method": "extract",
        "sub": "",
        "discs": [{"kind": "xbox360", "ids": ["4D5307F1"], "label": "Fable II"}],
        "extras": {"*": [{"label": "Lossless.dll (optional, for frame generation)", "pattern": "Lossless.dll", "required": False,
                          "hint": "From your own copy of Lossless Scaling. Skip if you do not have it."}]},
        "after": ["On the PS5, launch Fable II from the home screen.",
                  "It is a beta: back up your saves. Graphics menu: press the touchpad and Options together."],
        "source": "github.com/dragonscales123/Fable-2-RecompPS5",
    },
    {
        "id": "mkdd", "release": {"repo": "CallMeBrado/Mario-Kart-Double-Dash-PS5-Recomp", "asset": r"PPSA94042-.*\.zip"},
        "name": "Mario Kart: Double Dash!!", "blurb": "GameCube disc, USA (GM4E01), uncompressed",
        "store_name": "Mario Kart: Double Dash!!", "title": "PPSA94042", "method": "copy", "target_abs": "/data/mkdd",
        "discs": [{"kind": "gamecube", "ids": ["GM4E01"], "size": 1459978240, "label": "Mario Kart: Double Dash!! (USA)", "rename": "game.iso"}],
        "extras": {},
        "after": ["On the PS5, run ShadowMountPlus as you normally do and launch Mario Kart: Double Dash!! as the PS5 user who should own the save.",
                  "The game starts by itself when it finds the disc. If it asks for setup anyway, open the address shown on the TV in a browser and send the ISO there instead.",
                  "The disc is stored at /data/mkdd/game.iso, outside the app folder, so reinstalling or updating the app keeps it."],
        "source": "github.com/CallMeBrado/Mario-Kart-Double-Dash-PS5-Recomp",
    },
    {
        "id": "banjo", "release": {"repo": "feliperugai/lighthouse-ps5", "asset": r"lighthouse-ps5-[0-9.]+\.zip"},
        "name": "Lighthouse (Banjo-Kazooie)", "blurb": "Nintendo 64 ROM (.z64), US, PAL or Japan",
        "store_name": "Lighthouse (Banjo-Kazooie)", "title": "PPSA99464", "method": "copy", "target_abs": "/data/lighthouse",
        "discs": [{"kind": "n64", "ids": ["1fe1632098865f639e22c11b9a81ee8f29c75d7a", "ded6ee166e740ad1bc810fd678a84b48e245ab80",
                                          "90726d7e7cd5bf6cdfd38f45c9acbf4d45bd9fd8", "bb359a75941df74bf7290212c89fbc6e2c5601fe"],
                   "label": "Banjo-Kazooie ROM", "rename": "Banjo-Kazooie.z64"}],
        "extras": {},
        "after": ["On the PS5, open Lighthouse (Banjo-Kazooie) from the home screen.",
                  "When it says it found a ROM, press X to answer Yes. Converting it takes about a minute, the first time only.",
                  "Press the touch pad in the game to open its menu."],
        "source": "github.com/feliperugai/lighthouse-ps5",
    },
    {
        "id": "melee", "release": {"repo": "CallMeBrado/Super-Smash-Bros-Melee-PS5-Recomp", "asset": r"PPSA98994-.*\.zip"},
        "name": "Super Smash Bros. Melee", "blurb": "GameCube disc, USA (GALE01), disc 1, revision 2", "store_name": "Super Smash Bros. Melee",
        "title": "PPSA98994", "method": "copy", "target_abs": "/data/gcf-ppsa98994",
        "discs": [{"kind": "gamecube", "ids": ["GALE01"], "rev": 2, "label": "Super Smash Bros. Melee (USA, rev 2)", "rename": "game.iso"}], "extras": {},
        "check": [{"label": "Super Smash Bros. Melee", "installed": [{"file": "/data/gcf-ppsa98994/game.iso", "min": 100000000}, {"log": "/data/gcf-ppsa98994/boot.log", "has": "First GX frame"}],
                   "ready": [{"file": "/data/gcf-ppsa98994/game.iso", "min": 100000000}], "done": "the game has verified its disc and started",
                   "waiting": "disc is on the console: start the game once to verify it", "todo": "no disc on the console yet"}],
        "after": ["On the PS5, run ShadowMountPlus as usual and launch Melee as the PS5 user who should own the save.",
                  "If the game still waits for a browser upload, open the address shown on the TV and send the ISO there instead.",
                  "Choose Yes when it offers to create Game Data."],
        "source": "github.com/CallMeBrado/Super-Smash-Bros-Melee-PS5-Recomp",
    },
    {
        "id": "oot", "release": {"repo": "damiantw/PS5_Shipwright", "asset": r"PPSA99320\.zip"},
        "name": "Ocarina of Time (Ship of Harkinian)", "blurb": "Nintendo 64 ROM, any byte order", "store_name": "Ship of Harkinian (Ocarina of Time)", "title": "PPSA99320",
        "method": "copy", "target_abs": "/data/soh",
        "discs": [{"kind": "n64", "n64codes": ["NZLE", "NZLP", "NZLJ"], "label": "Ocarina of Time ROM", "rename": "Ocarina of Time.z64"}], "extras": {},
        "check": [{"label": "Ocarina of Time", "installed": [{"file": "/data/soh/oot.o2r", "min": 1000000}],
                   "ready": [{"count": "/data/soh", "pattern": ["*.z64", "*.n64", "*.v64"], "min_size": 1000000}], "done": "the game has converted your ROM",
                   "waiting": "ROM is on the console: open the game and it converts it (about 30 seconds)", "todo": "no ROM in /data/soh yet"}],
        "after": ["On the PS5, open Ship of Harkinian. The first start converts the ROM with a progress bar, about 30 seconds.",
                  "If it says the ROM was rejected, the reason is on screen and in /data/soh/logs."],
        "source": "github.com/damiantw/PS5_Shipwright",
    },
    {
        "id": "windwaker", "release": {"repo": "griches/PS5_SwitchWaker", "asset": r"WindWaker-PS5-.*\.zip"},
        "name": "The Wind Waker", "blurb": "GameCube disc, USA (GZLE01)", "store_name": "Wind Waker", "title": "PPSA99309", "method": "copy",
        "discs": [{"kind": "gamecube", "ids": ["GZLE01"], "label": "Zelda: The Wind Waker (USA)"}], "extras": {},
        "check": [{"label": "The Wind Waker", "installed": [{"count": "{app}", "pattern": ["*.iso", "*.ciso", "*.gcm"], "min_size": 100000000}],
                   "done": "the disc image is in the app folder", "todo": "no disc image in the app folder yet"}],
        "after": ["On the PS5, open Wind Waker. The very first start can spend several minutes preparing graphics before the title shows.",
                  "It asks to create a save file on first start, like an empty memory card."],
        "source": "github.com/griches/PS5_SwitchWaker",
    },
    {
        "id": "sunshine", "release": {"repo": "griches/PS5_Sunshine", "asset": r"Sunshine-PS5-v.*\.zip"},
        "name": "Super Mario Sunshine", "blurb": "GameCube disc, USA (GMSE01) revision 0", "store_name": "Super Mario Sunshine", "title": "PPSA99312", "method": "copy",
        "discs": [{"kind": "gamecube", "ids": ["GMSE01"], "rev": 0, "label": "Super Mario Sunshine (USA, rev 0)"}], "extras": {},
        "check": [{"label": "Super Mario Sunshine", "installed": [{"count": "{app}", "pattern": ["*.iso", "*.ciso", "*.gcm"], "min_size": 100000000}],
                   "done": "the disc image is in the app folder", "todo": "no disc image in the app folder yet"}],
        "after": ["On the PS5, open Super Mario Sunshine from the home screen."],
        "source": "github.com/griches/PS5_Sunshine",
    },
    {
        "id": "smw", "release": {"repo": "thesmokesession-bit/smw-ps5", "asset": r"SuperMarioWorld-PS5-.*\.zip"},
        "name": "Super Mario World", "blurb": "SNES ROM (.sfc), USA", "store_name": "Super Mario World", "title": "PPSA99451", "method": "copy", "sub": "rom",
        "discs": [{"kind": "snes", "ids": ["6b47bb75d16514b6a476aa0c73a683a2a4c18765"], "label": "Super Mario World (USA)", "rename": "smw.sfc"}], "extras": {},
        "check": [{"label": "Super Mario World", "installed": [{"file": "{app}/smw_assets.dat", "min": 1000}],
                   "ready": [{"count": "{app}/rom", "pattern": ["*.sfc", "*.smc"], "min_size": 100000}], "done": "the game has built its assets from your ROM",
                   "waiting": "ROM is in the app: open the game once so it builds its assets", "todo": "no ROM in the app's rom folder yet"}],
        "after": ["On the PS5, open Super Mario World. The first start reads the ROM and builds its assets, then the game starts."],
        "source": "github.com/thesmokesession-bit/smw-ps5",
    },
    {
        "id": "minecraft", "release": {"repo": "Shadow1363/MCVR", "asset": r"PPSA73642\.zip"},
        "name": "Minecraft Java (MCVR)", "blurb": "Needs a Microsoft account with Minecraft Java Edition", "store_name": "MCVR (Minecraft Java)", "title": "PPSA73642", "method": "guide",
        "discs": [], "extras": {},
        "check": [{"label": "Minecraft Java", "installed": [{"file": "{app}/eboot.bin", "min": 1000000}], "done": "the app is installed. Sign in with your Microsoft account inside it",
                   "todo": "app not installed"}],
        "after": ["Nothing needs sending from this computer: the game downloads Minecraft itself.",
                  "Open MCVR on the PS5 and choose Accounts to sign in with a Microsoft account that owns Minecraft: Java Edition.",
                  "Pick Fabric MCVR for split screen or PS VR2, or Vanilla for plain Minecraft."],
        "source": "github.com/Shadow1363/MCVR",
    },
    {
        "id": "gow2", "release": {"repo": "chonzytron/Gears-of-War-2-PS5", "asset": r"PPSA94120.*\.zip"},
        "name": "Gears of War 2", "blurb": "Xbox 360 disc (USA) plus Title Update 6", "store_name": "Gears of War 2", "title": "PPSA94120", "method": "copy", "sub": "install",
        "discs": [{"kind": "xbox360", "ids": ["4D53082D"], "label": "Gears of War 2 (USA)"}],
        "extras": {"4D53082D": [{"label": "Gears of War 2 Title Update 6", "pattern": "TU_16L621D", "required": True, "item": "Title Update 6",
                                  "hint": "The TU_16L621D_... files with no extension, from your Xbox 360's Content/0000000000000000/4D53082D/000B0000 folder. There is one per disc build: send all three.", "multi": True, "count": 3}]},
        "check": [{"label": "Game disc", "installed": [{"any_of": [{"count": "{app}/install", "pattern": "*.iso", "min_size": 1000000000}, {"count": "{app}/logs", "pattern": "gow2_*.log"}]}],
                   "done": "the disc image is in the install folder", "todo": "no disc image in the install folder yet"},
                  {"label": "Title Update 6", "installed": [{"any_of": [{"extra": "{app}/game/update", "min": 5}, {"count": "{app}/install", "pattern": "TU_16L621D*", "min": 3}]}],
                   "done": "the update package is there or the game has already unpacked it", "todo": "no Title Update 6 in the install folder yet"}],
        "after": ["On the PS5, open Gears of War 2. The first start checks your files and prepares the game; Title Update 6 is unpacked in seconds.",
                  "It then asks whether to delete the packages it no longer needs. Press Cross to delete or Circle to keep. Keep the disc image: the game reads from it."],
        "source": "github.com/chonzytron/Gears-of-War-2-PS5",
    },
    {
        "id": "burnout3", "release": {"repo": "griches/PS5_Burnout3", "asset": r"PPSA99316.*\.zip"},
        "name": "Burnout 3: Takedown", "blurb": "Original Xbox disc, USA", "store_name": "Burnout 3: Takedown", "title": "PPSA99316", "method": "copy", "sub": "dump",
        "discs": [{"kind": "xbox", "label": "Burnout 3: Takedown (Xbox disc image)"}], "extras": {}, "unverified": "the North American Xbox release",
        "check": [{"label": "Burnout 3: Takedown", "installed": [{"any_of": [{"count": "{app}/dump", "pattern": ["*.iso", "*.xiso"], "min_size": 100000000}, {"file": "{app}/dump/default.xbe"}]}],
                   "done": "the disc image is in the dump folder", "todo": "no disc image in the dump folder yet"}],
        "after": ["On the PS5, open Burnout 3: Takedown. If the disc is the wrong region or damaged, a notification says so."],
        "source": "github.com/griches/PS5_Burnout3",
    },
    {
        "id": "jsrf", "release": {"repo": "Marice/jsrf-ps5", "asset": r".*\.zip"},
        "name": "Jet Set Radio Future", "blurb": "Original Xbox disc, USA", "store_name": "Jet Set Radio Future", "title": "PPSA69431", "method": "copy", "sub": "dump",
        "discs": [{"kind": "xbox", "label": "Jet Set Radio Future (Xbox disc image)"}], "extras": {}, "unverified": "the USA release",
        "check": [{"label": "Jet Set Radio Future", "installed": [{"any_of": [{"count": "{app}/dump", "pattern": ["*.iso", "*.xiso"], "min_size": 100000000}, {"file": "{app}/dump/default.xbe"}]}],
                   "done": "the disc image is in the dump folder", "todo": "no disc image in the dump folder yet"}],
        "after": ["On the PS5, open Jet Set Radio Future and follow its first-start screens."],
        "source": "github.com/Marice/jsrf-ps5",
    },
    {
        "id": "crimsonskies", "release": {"repo": "thesmokesession-bit/crimsonskies-ps5", "asset": r".*\.zip"},
        "name": "Crimson Skies: High Road to Revenge", "blurb": "Original Xbox disc image, USA", "store_name": "Crimson Skies: High Road to Revenge", "title": "PPSA53021", "method": "copy", "sub": "ROM",
        "discs": [{"kind": "xbox", "label": "Crimson Skies: High Road to Revenge (Xbox disc image)"}], "extras": {}, "unverified": "the USA release",
        "check": [{"label": "Crimson Skies: High Road to Revenge", "installed": [{"any_of": [{"count": "{app}/ROM", "pattern": ["*.iso", "*.xiso"], "min_size": 100000000}, {"file": "{app}/ROM/default.xbe"}]}],
                   "done": "the disc image is in the ROM folder", "todo": "no disc image in the ROM folder yet"}],
        "after": ["On the PS5, open Crimson Skies. If the game is missing or is not the USA release, a notification says so and the app closes."],
        "source": "github.com/thesmokesession-bit/crimsonskies-ps5",
    },
    {
        "id": "eternaldarkness", "release": {"repo": "griches/PS5_EternalDarkness", "asset": r".*\.zip"},
        "name": "Eternal Darkness: Sanity's Requiem", "blurb": "GameCube disc: USA, Europe, Japan or Korea", "store_name": "Eternal Darkness: Sanity's Requiem", "title": "PPSA99314", "method": "copy", "sub": "dump",
        "discs": [{"kind": "gamecube", "ids": [i], "label": "Eternal Darkness (%s)" % n, "rename": i + ".iso"} for i, n in (("GEDE01", "USA"), ("GEDP01", "Europe"), ("GEDJ01", "Japan"), ("GEDW01", "Korea"))],
        "extras": {},
        "check": [{"label": "Eternal Darkness", "installed": [{"count": "{app}/dump", "pattern": ["*.iso", "*.gcm"], "min_size": 100000000}],
                   "done": "the disc image is in the dump folder", "todo": "no disc image in the dump folder yet"}],
        "after": ["On the PS5, open Eternal Darkness. The first start prepares the game from your disc."],
        "source": "github.com/griches/PS5_EternalDarkness",
    },
    {
        "id": "sm64", "release": {"repo": "griches/PS5_Ghostship", "asset": r"Mario64-PS5-v.*\.zip"},
        "name": "Super Mario 64", "blurb": "Nintendo 64 ROM (.z64), US or Japan", "store_name": "Super Mario 64", "title": "PPSA99310", "method": "copy",
        "discs": [{"kind": "n64", "ids": ["9bef1128717f958171a4afac3ed78ee2bb4e86ce"], "label": "Super Mario 64 (USA)", "rename": "baserom.us.z64"},
                  {"kind": "n64", "ids": ["8a20a5c83d6ceb0f0506cfc9fa20d8f438cafe51"], "label": "Super Mario 64 (Japan)", "rename": "baserom.jp.z64"}],
        "extras": {},
        "check": [{"label": "Super Mario 64", "installed": [{"count": "{app}", "pattern": "baserom.*.z64", "min_size": 1000000}, {"file": "{app}/userdata/sm64.o2r"}],
                   "ready": [{"count": "{app}", "pattern": "*.z64", "min_size": 1000000}], "done": "ROM is in the app and the game has converted it",
                   "waiting": "ROM is in the app: open the game once so it converts it", "todo": "no ROM in the app folder yet"}],
        "after": ["On the PS5, open Super Mario 64 from the home screen. The first start converts the ROM in a few seconds."],
        "source": "github.com/griches/PS5_Ghostship",
    },
    {
        "id": "dusklight", "release": {"repo": "griches/PS5_Dusklight", "asset": r"Dusklight-PS5-v.*\.zip"},
        "name": "Dusklight (Twilight Princess)", "blurb": "GameCube disc, USA (GZ2E01), .iso or .ciso", "store_name": "Dusklight", "title": "PPSA99305", "method": "copy",
        "discs": [{"kind": "gamecube", "ids": ["GZ2E01"], "label": "Zelda: Twilight Princess (USA)"}], "extras": {},
        "check": [{"label": "Twilight Princess", "installed": [{"count": "{app}", "pattern": ["*.iso", "*.ciso"], "min_size": 100000000}],
                   "done": "the disc image is in the app folder", "todo": "no disc image in the app folder yet"}],
        "after": ["On the PS5, open Dusklight from the home screen. It finds the disc image in its own folder."],
        "source": "github.com/griches/PS5_Dusklight",
    },
    {
        "id": "halo", "release": {"repo": "thelinkin3000/SlipstreamCE", "asset": r"halo-ps5-release\.zip"},
        "name": "Halo: Combat Evolved", "blurb": "Original Xbox disc image (.iso)", "store_name": "Halo: Combat Evolved", "title": "PPSA99500", "method": "copy", "target_abs": "/data/halo",
        "discs": [{"kind": "xbox", "ids": ["4D530004"], "label": "Halo: Combat Evolved"}], "extras": {},
        "check": [{"label": "Halo: Combat Evolved", "installed": [{"count": "/data/halo/maps", "pattern": "*.map", "min": 5}],
                   "ready": [{"count": "/data/halo", "pattern": ["*.iso", "*.xiso"], "min_size": 100000000}],
                   "done": "disc is on the console and its maps are unpacked", "waiting": "disc is on the console: open the game once to unpack its maps (about 1.7 GB)",
                   "todo": "no disc in /data/halo yet"}],
        "after": ["On the PS5, open Halo. The first start unpacks the maps from the disc, which takes a while."],
        "source": "github.com/thelinkin3000/SlipstreamCE",
    },
    {
        "id": "speedbreaker", "release": {"repo": "bystritskiy/speedbreaker-ps5", "asset": r"PPSA90505\.zip"},
        "name": "SpeedBreaker (Need for Speed: Most Wanted)", "blurb": "Xbox 360 disc (2005): USA, English PAL or Spanish", "store_name": "SpeedBreaker", "title": "PPSA90505",
        "method": "copy", "target_abs": "/data/speedbreaker",
        "discs": [{"kind": "xbox360", "sha256s": ["aebdf3c14d1e4e4ed2c130d94bc1a0e97bd6d5bf39bdfdef33c3909c9cc4ba4c", "e2ea2ff11bf84cb30430d824d7bfe699a3acf3e7400d21b9a7c938e3d7a10474",
                                                   "aad15fc218d034de3131f746e0b763dd8049a40dd676efc87667fcaf4fc72694"], "label": "Need for Speed: Most Wanted (2005)"}],
        "extras": {},
        "check": [{"label": "Need for Speed: Most Wanted", "installed": [{"any_of": [{"count": "/data/speedbreaker", "pattern": "*.iso", "min_size": 100000000}, {"file": "/data/speedbreaker/game/default.xex"}]}],
                   "done": "the disc is on the console", "todo": "no disc in /data/speedbreaker yet"}],
        "after": ["On the PS5, start SpeedBreaker. It checks the disc image and the game is played from it."],
        "source": "github.com/bystritskiy/speedbreaker-ps5",
    },
    {
        "id": "sims2", "release": {"repo": "heni0xyz/Sims-2-PS5", "asset": r"The-Sims-2-PS5-.*\.zip"},
        "name": "The Sims 2", "blurb": "Original Xbox disc, USA", "store_name": "The Sims 2", "title": "PPSA99145", "method": "copy",
        "discs": [{"kind": "xbox", "sha1s": ["16f9e41ce26c315a758f25d43ba1fa9d3809d1ad"], "label": "The Sims 2 (USA, Xbox)"}], "extras": {},
        "check": [{"label": "The Sims 2", "installed": [{"count": "{app}/assets", "pattern": "*", "min": 2}],
                   "ready": [{"count": "{app}", "pattern": "*.iso", "min_size": 100000000}], "done": "the game is unpacked",
                   "waiting": "disc is in the app folder: open The Sims 2, choose Install and press X", "todo": "no disc in the app folder yet"}],
        "after": ["On the PS5, open The Sims 2, choose Install and press X. Extraction and compiling happen on the console and take a while.",
                  "Afterwards it asks whether to keep the source ISO."],
        "source": "github.com/heni0xyz/Sims-2-PS5",
    },
    {
        "id": "infamous", "release": {"repo": "ChaosTheory1075/infamous-ps5", "asset": r"inFAMOUS-ReCharged-.*\.zip"},
        "name": "inFAMOUS: ReCharged", "blurb": "inFAMOUS, inFAMOUS 2 and Festival of Blood", "store_name": "inFAMOUS: ReCharged", "title": "PPSA95463", "method": "copy", "sub": "install",
        "discs": [{"kind": "ps3", "ids": ["BCUS98119", "BCES00220"], "label": "inFAMOUS (PS3 disc image)"}, {"kind": "ps3", "ids": ["BCUS98125"], "label": "inFAMOUS 2 (PS3 disc image)"}], "extras": {},
        "check": [{"label": "inFAMOUS", "installed": [{"extra": "{app}/if1", "ignore": ["mods", "logs"]}], "done": "the game has been installed from your disc", "todo": "not installed yet: needs your disc or dump"},
                  {"label": "inFAMOUS 2", "installed": [{"extra": "{app}/if2", "ignore": ["mods", "logs"]}], "done": "the game has been installed from your disc", "todo": "not installed yet: needs your disc or dump"}],
        "after": ["Open inFAMOUS: ReCharged on the PS5, pick the game and press X to install it. Keep the app open until it says PLAY; you can then delete the disc image from the install folder.",
                  "inFAMOUS 2 also needs its four official updates: the app downloads them for you from its CONTENT page. Festival of Blood comes from its own PSN package, which the app handles on its screens."],
        "source": "github.com/ChaosTheory1075/infamous-ps5",
    },
    {
        "id": "rdr2", "release": {"repo": "theghostonline1/RDR2-PS5-PORT", "asset": r"RDR2-PS5-PORT-.*\.zip"},
        "name": "Red Dead Redemption 2", "blurb": "Uses your PS4 copy with the 1.32 update", "store_name": "Red Dead Redemption 2 PS5 Port", "title": "PPSA91899", "method": "guide",
        "discs": [], "extras": {},
        "check": [{"label": "Red Dead Redemption 2", "installed": [{"log": "/data/rdr2-ps5-port/port.log", "has": "GAME in hand"}],
                   "done": "the port has run your copy of the game", "todo": "the port has not run yet"}],
        "after": ["Install your own PS4 copy of Red Dead Redemption 2 with the plain 1.32 update on the PS5 (disc, or digital copy).",
                  "Then open RDR2 Launcher from the home screen. Nothing needs sending from this computer."],
        "source": "github.com/theghostonline1/RDR2-PS5-PORT",
    },
    {
        "id": "jak", "release": {"repo": "0iy/opengoal-ps5", "asset": r"OpenGOAL-PS5\.zip"}, "name": "Jak and Daxter (OpenGOAL)", "blurb": "Jak 1, 2 and 3: PS2 discs, converted on this computer",
        "store_name": "OpenGOAL", "title": "LAPY77001", "method": "delegate",
        "discs": [
            {"kind": "ps2", "ids": ["SCUS-97124", "SCES-50361", "SCPS-15021", "SCPS-56003"], "label": "Jak and Daxter: The Precursor Legacy"},
            {"kind": "ps2", "ids": ["SCUS-97265", "SCES-51608", "SCPS-15057", "SCKA-20010"], "label": "Jak II"},
            {"kind": "ps2", "ids": ["SCUS-97330", "SCUS-97516", "SCES-52460", "SCKA-20040"], "label": "Jak 3"},
        ],
        "extras": {},
        "delegate": {"tool_dirs": ["~/opengoal-ps5-gui"], "script": "pc_import.py"},
        "after": ["On the PS5, open OpenGOAL and pick the game you just added.", "Jak 1, 2 and 3 each need their own disc: add them one at a time."],
        "source": "github.com/0iy/opengoal-ps5",
    },
]

def _simple(gid, name, blurb, title, discs, sub="", target_abs="", patterns=("*.z64",), min_size=1000000, after=(), source="", need=1, extras=None):
    """A game that only needs one file (or a few) copied into one folder: the shared recipe shape."""
    base = target_abs or "{app}" + ("/" + sub if sub else "")
    g = {"id": gid, "name": name, "blurb": blurb, "store_name": name, "title": title, "method": "copy", "discs": discs, "extras": extras or {},
         "after": list(after), "source": "github.com/" + source,
         "check": [{"label": name, "installed": [{"count": base, "pattern": list(patterns), "min": need, "min_size": min_size}],
                    "done": "your file is in place" if need == 1 else "both files are in place", "todo": "nothing sent yet" if need == 1 else "needs %d files" % need}]}
    if sub:
        g["sub"] = sub
    if target_abs:
        g["target_abs"] = target_abs
    return g


def _xbox_iso(gid, name, title, source, dest, region="USA", rename=None, unpacked=None, after=None, sub=""):
    """Original Xbox games whose app unpacks a disc image on its first start: the image goes into one folder on the console."""
    base = dest if dest.startswith("/") else "{app}"
    disc = {"kind": "xbox", "label": "%s (original Xbox disc image, %s)" % (name, region)}
    if rename:
        disc["rename"] = rename
    g = _simple(gid, name, "Original Xbox disc image, " + region, title, [disc], sub=sub, target_abs=dest if dest.startswith("/") else "", patterns=("*.iso", "*.xiso"),
                min_size=100000000, source=source,
                after=after or ["On the PS5, open %s. The first start unpacks your disc, and after that you can delete the .iso." % name])
    if unpacked:
        g["check"][0]["installed"] = [{"any_of": [g["check"][0]["installed"][0], {"file": unpacked, "min": 1000}]}]
    g["unverified"] = "the %s Xbox release" % region
    return g


def _x360_iso(gid, name, title, source, sub="install", dest="", tid=None, rename=None, updates=(), after=None, unverified="", min_size=1000000000, need=1):
    """Xbox 360 games whose app reads the disc image itself: the .iso goes in one folder, title updates beside it (or in a folder of their own)."""
    disc = {"kind": "xbox360", "label": name + " (Xbox 360 disc image)"}
    if tid:
        disc["ids"] = [tid]
    if rename:
        disc["rename"] = rename
    g = _simple(gid, name, "Xbox 360 disc image", title, [disc], sub=sub, target_abs=dest, patterns=("*.iso",), min_size=min_size, source=source, need=need,
                after=after or ["On the PS5, open %s. It checks your files on the first start." % name])
    if updates:
        g["extras"] = {"*": [dict(u, required=True) for u in updates]}
    if unverified:
        g["unverified"] = unverified
    return g


def _ps2_iso(gid, name, title, source, serial, sub="", after=None):
    """A PlayStation 2 game whose app reads the .iso from one folder."""
    return _simple(gid, name, "PlayStation 2 disc image", title, [{"kind": "ps2", "ids": [serial], "label": "%s (PS2 disc, %s)" % (name, serial)}],
                   sub=sub, patterns=("*.iso",), min_size=100000000, source=source,
                   after=after or ["On the PS5, open %s. If the disc is not the right one, the app says so on screen." % name])


def _rom64(gid, name, title, sha1, rename, source, sub="", after=(), label=None):
    return _simple(gid, name, "Nintendo 64 ROM, USA", title,
                   [{"kind": "n64", "ids": [sha1] if isinstance(sha1, str) else sha1, "label": label or name + " ROM", "rename": rename}],
                   sub=sub, source=source, after=after or ["On the PS5, open %s from the home screen. The first start checks and converts your ROM." % name])


def _folder(gid, name, title, source, dest, marker, what, after=(), sub="", include=()):
    """A PC game: the folder of an installed copy (the one that holds `marker`) is copied into one folder on the console."""
    disc = {"kind": "folder", "markers": [marker.lower()], "label": "%s (installed game folder)" % name}
    g = _simple(gid, name, what, title, [disc], sub=sub, target_abs=dest, patterns=(marker,), min_size=1, source=source,
                after=list(after) or ["On the PS5, open %s." % name])
    g["method"] = "folder"
    g["marker"] = marker
    if include:  # the marker file itself is not sent, so "set up" means the first listed folder has files in it
        g["include"] = list(include)
        base = dest or "{app}" + ("/" + sub if sub else "")
        g["check"][0]["installed"] = [{"extra": base + "/" + include[0]}]
    return g


def _guide(gid, name, title, source, blurb, steps, store_name=None, asset=None):
    """An app that needs your own game files prepared on a computer, or a build step. I install the app and show exact steps."""
    return {"id": gid, "release": {"repo": source, "asset": asset or (r"%s.*\.zip" % title)}, "name": name, "blurb": blurb, "store_name": store_name or name,
            "title": title, "method": "guide", "discs": [], "extras": {},
            "check": [{"label": name, "installed": [{"file": "{app}/eboot.bin", "min": 1000000}], "done": "the app is installed. Finish the steps shown below",
                       "todo": "app not installed"}],
            "after": list(steps), "source": "github.com/" + source}


def _file(gid, name, title, source, filename, what, sub="", dest="", after=()):
    """A game that needs one data file from your copy (a WAD, a pak, an MPQ) placed in one folder."""
    disc = {"kind": "file", "ids": [filename.lower()], "rename": filename, "label": "%s (%s)" % (name, filename)}
    return _simple(gid, name, what, title, [disc], sub=sub, target_abs=dest, patterns=(filename,), min_size=1000, source=source,
                   after=list(after) or ["On the PS5, open %s." % name])


def _isofiles(gid, name, title, source, dest, serial, label, files, after=()):
    """A PS2 disc image whose only needed files (not the whole disc) are read out of the image and sent into one folder."""
    disc = {"kind": "ps2", "ids": [serial], "label": label + " (PS2 disc image)"}
    g = _simple(gid, name, "PlayStation 2 disc image (.iso)", title, [disc], target_abs=dest, patterns=tuple(n for _p, n in files), min_size=1000,
                need=len(files), source=source, after=list(after))
    g["method"] = "isofiles"
    g["iso_files"] = files
    return g


def _cdimage(gid, name, title, source, blurb, titles, dest, regions=(), subfolder=False, check_dir="", after=()):
    """Dreamcast and Saturn discs (.gdi or .cue with their track files) or a .chd: every file of the image goes into one folder on the console."""
    disc = {"kind": "cdimage", "titles": [t.upper() for t in titles], "label": "%s disc image" % name}
    if regions:
        disc["regions"] = list(regions)
    g = _simple(gid, name, blurb, title, [disc], target_abs=dest, patterns=("*",), min_size=1, source=source, after=list(after))
    g["method"] = "cdimage"
    g["subfolder"] = subfolder
    g["check"][0]["installed"] = [{"extra": check_dir or dest}]
    g["check"][0]["done"] = "the disc image is on the console"
    return g


def _switch(gid, name, title, source, dest, base_tid, upd_tid, upd_ver, blurb, base_exts=(".nsp", ".xci"), after=()):
    """Switch ports that read your base game, its update and prod.keys from one folder on the console."""
    exts = lambda e: {"exts": list(e), "allow_blank": True}
    discs = [dict(kind="switch", ids=[base_tid], label=name + " (base game)", **exts(base_exts)),
             dict(kind="switch", ids=[upd_tid], label="%s %s update" % (name, upd_ver), **exts((".nsp",))),
             {"kind": "file", "ids": ["prod.keys"], "label": "Your Switch keys (prod.keys)"}]
    g = _simple(gid, name, blurb, title, discs, target_abs=dest, patterns=("*.nsp", "*.xci", "prod.keys"), min_size=1, need=3, source=source, after=list(after))
    g["check"][0]["todo"] = "needs the game, its %s update and prod.keys" % upd_ver
    g["unverified"] = "which title id your file has: a stripped NSP or an XCI cannot be read, so those are accepted without checking"
    return g


def _nup(gid, name, title, source, dest, blurb, folder=(), nup=True, after=()):
    """Switch 2 ports that read a decrypted .nup (and/or the dump's exefs + romfs folders) from one folder on the console."""
    discs = []
    if nup:
        discs.append({"kind": "switch", "exts": [".nup"], "ids": [], "allow_blank": True, "label": name + " (.nup)"})
    if folder:
        discs.append({"kind": "folder", "markers": [folder[0]], "label": name + " (dump folder with exefs and romfs)"})
    g = _simple(gid, name, blurb, title, discs, target_abs=dest, patterns=(("*.nup",) if nup else ()) + (("main",) if folder else ()), min_size=1, source=source, after=list(after))
    g["unverified"] = "which game your file is: .nup files cannot be read without keys, so any .nup is accepted"
    if folder:
        g["marker"], g["include"] = folder[0], list(folder)
        g["check"][0]["installed"] = [{"any_of": ([{"count": dest, "pattern": ["*.nup"], "min": 1}] if nup else []) + [{"extra": dest + "/" + folder[0]}]}]
    return g


def _mobile(gid, name, title, source, kind="apk", package="", sub="game", dest="", rename="", note=""):
    """Android and iOS games the app wraps: your own APK/XAPK (or IPA) goes into the app's game folder."""
    exts = {"apk": ("*.apk", "*.xapk", "*.apks", "*.apkm"), "ipa": ("*.ipa",), "jar": ("*.jar",)}[kind]
    disc = {"kind": kind, "label": "%s (%s)" % (name, {"apk": "Android APK or XAPK", "ipa": "iOS .ipa", "jar": "Java .jar"}[kind])}
    if package:
        disc["ids"] = [package]
        disc["allow_blank"] = True
    if rename:
        disc["rename"] = rename
        exts = (rename,)
    g = _simple(gid, name, {"apk": "Your own Android game file (.apk or .xapk)", "ipa": "Your own iOS game file (.ipa)", "jar": "Your own Java game file (.jar)"}[kind], title,
                [disc], sub=sub, target_abs=dest, patterns=exts, min_size=100000, source=source,
                after=["On the PS5, open %s. %s" % (name, note or "The first start unpacks the game from your file.")])
    if not package:
        g["unverified"] = "the right game's file"
    return g


def _x360_assets(gid, name, title, source, blurb="Xbox 360 disc", tid=None, update=None, check_file="Assets/default.xex", after=(), unverified="", sub="Assets", skip=("$SystemUpdate",), dest="", dest_file="default.xex"):
    """Games that want the disc's files extracted into the app's Assets folder (leaving out $SystemUpdate), plus an optional title update."""
    disc = {"kind": "xbox360", "label": name + " (Xbox 360 disc)"}
    if tid:
        disc["ids"] = [tid]
    g = {"id": gid, "name": name, "blurb": blurb, "store_name": name, "title": title, "method": "extract", "sub": sub, "skip": list(skip),
         "discs": [disc], "extras": {}, "source": "github.com/" + source,
         "after": list(after) or ["On the PS5, open %s and press START GAME. The disc's files are already in place." % name],
         "check": [{"label": "Game files", "installed": [{"file": "{app}/" + check_file, "min": 1000}], "done": "the disc's files are extracted into Assets", "todo": "the disc has not been sent yet"}]}
    if unverified:
        g["unverified"] = unverified
    if dest:
        g["target_abs"] = dest
        g["check"][0]["installed"] = [{"file": dest + "/" + dest_file, "min": 1000}]
        g["check"][0]["done"] = "the disc's files are extracted into " + dest
    if update:
        g["extras"] = {"*": [dict(update, required=True)]}
        g["check"].append({"label": update["label"], "installed": [update["rule"]], "done": "in place", "todo": "not sent yet"})
        for e in g["extras"]["*"]:
            e.pop("rule", None)
    return g


def _xbox_assets(gid, name, title, source, sub="GameData", check_file="GameData/default.xbe", region="USA", after=(), dest=""):
    """Original Xbox games that want the disc's files extracted into a folder of the app."""
    g = _x360_assets(gid, name, title, source, blurb="Original Xbox disc image, " + region, sub=sub, check_file=check_file, skip=(),
                     after=after or ["On the PS5, open %s. The disc's files are already in place." % name], unverified="the %s Xbox release" % region,
                     dest=dest, dest_file="default.xbe")
    g["discs"] = [{"kind": "xbox", "label": "%s (original Xbox disc, %s)" % (name, region)}]
    g["check"][0]["done"] = "the disc's files are extracted into %s" % sub
    return g


GAMES += [
    _xbox_assets("resot", "reSOT: Prince of Persia, The Sands of Time", "PPSA99023", "bystritskiy/rePOP-ps5", dest="/data/reSOT/xbox-retail",
                 after=["On the PS5, open reSOT. The disc's files are already in /data/reSOT/xbox-retail. Only the USA retail disc is accepted."]),
    _xbox_iso("ssx3", "SSX 3", "PPSA92048", "RogerioSobrinho/PS5_SSX3", "/data/SSX3", region="Europe",
              after=["On the PS5, open SSX 3. Its first-run installer finds the image in /data/SSX3, checks it, and copies the game's files."]),
    _xbox_assets("defjam", "Def Jam: Fight for NY", "PPSA92046", "elripalda/defjam-ps5",
                 after=["On the PS5, open Def Jam: Fight for NY. The disc's files are already in place. HD texture packs are optional downloads listed in its README."]),
    _folder("blur5", "Blur5", "PPSA11016", "bornaradusin/Blur5", "/data/Blur5/base", "Blur.exe", "Installed PC copy of Blur (the folder with Blur.exe)"),
    _folder("blursahin", "Blur (Sahin)", "PPSA99404", "7tg/sahin", "/data/sahin/base-games/Blur", "Blur.exe", "Installed PC copy of Blur (the folder with Blur.exe)"),
    _folder("nfsmw", "Need for Speed: Most Wanted (Black Box)", "PPSA99403", "lavavex/nfs-blackbox-ps5", "/data/nfs-blackbox/base-games/NFSMW", "speed.exe",
            "Installed PC copy of Need for Speed: Most Wanted (the folder with speed.exe), left unmodded",
            after=["On the PS5, open the app, pick the Xbox 360 look or not, and press Install. It takes about three minutes."]),
    _folder("gtasapc", "GETSU-SAN (GTA San Andreas)", "PPSA99604", "CHI-GETSU/GTA-SA-PS5-Homebrew", "/data/gtasa-homebrew/base-games/GTASA", "gta_sa.exe",
            "Installed classic PC copy of GTA San Andreas (the folder with gta_sa.exe)",
            after=["On the PS5, open GETSU-SAN and choose Install."]),
    _folder("getsuraider", "GETSU RAIDER (Shadow of the Tomb Raider)", "PPSA99606", "CHI-GETSU/GETSU-RAIDER-PS5-Homebrew", "/data/getsu-raider/dropzone/ShadowOfTheTombRaider", "SOTTR.exe",
            "Installed PC copy of Shadow of the Tomb Raider (the folder with SOTTR.exe)"),
    _folder("getsusotf", "GETSU SOTF (Sons of the Forest)", "PPSA99605", "CHI-GETSU/GETSU-SOTF-PS5-Homebrew", "/data/getsu-sotf/dropzone/SonsOfTheForest", "SonsOfTheForest.exe",
            "Installed PC copy of Sons of the Forest (the folder with SonsOfTheForest.exe)"),
    _file("diablo", "Diablo (DevilutionX)", "PPSA99308", "griches/PS5_DevilutionX", "DIABDAT.MPQ", "DIABDAT.MPQ from your copy of Diablo"),
    _file("vkquake", "vkQuake", "PPSA99010", "mihawk-99/PS5_vkQuake", "pak0.pak", "Quake's pak0.pak (shareware or the full game)", sub="id1"),
    _file("quake3", "Quake III Arena", "PPSA99319", "griches/PS5_Quake3e", "pak0.pk3", "Quake III Arena's pak0.pk3", sub="baseq3",
          after=["On the PS5, open Quake III Arena. The 1.32 point release's pak1 to pak8 go in the same baseq3 folder; copy those by hand."]),
    _simple("doom", "DOOM (PS5)", "A WAD from your copy of DOOM, DOOM II, TNT or Plutonia", "PPSA99666",
            [{"kind": "file", "ids": [w.lower()], "rename": w, "label": "DOOM WAD (%s)" % w} for w in ("DOOM.WAD", "DOOMU.WAD", "DOOM2.WAD", "TNT.WAD", "PLUTONIA.WAD")],
            sub="wads", patterns=("*.wad",), min_size=1000, source="lowbit/ps5-doom", after=["On the PS5, open DOOM. It picks up the WADs in its wads folder."]),
    _mobile("subway", "Subway Surfers", "PPSA26370", "ZiZc3/Hydroid", package="com.kiloo.subwaysurf"),
    _mobile("gdlite", "Geometry Dash Lite", "PPSA26371", "ZiZc3/Hydroid", package="com.robtopx.geometryjumplite"),
    _mobile("crossyroad", "Crossy Road", "PPSA26372", "ZiZc3/Hydroid", package="com.yodo1.crossyroad"),
    _mobile("sonicdash", "Sonic Dash", "PPSA26375", "ZiZc3/Hydroid", package="com.sega.sonicdash"),
    _mobile("sonicboom", "Sonic Boom", "PPSA26376", "ZiZc3/Hydroid"),
    _mobile("shadowfight2", "Shadow Fight 2", "PPSA26377", "ZiZc3/Hydroid", package="com.nekki.shadowfight"),
    _mobile("jetpackjoyride", "Jetpack Joyride", "PPSA26378", "ZiZc3/Hydroid", package="com.halfbrick.jetpackjoyride"),
    _mobile("templerun2", "Temple Run 2", "PPSA26379", "ZiZc3/Hydroid", package="com.imangi.templerun2"),
    _mobile("fruitninja", "Fruit Ninja", "PPSA26380", "ZiZc3/Hydroid", package="com.halfbrick.fruitninja"),
    _mobile("cuttherope", "Cut the Rope", "PPSA26385", "ZiZc3/Hydroid"),
    _mobile("amongus", "Among Us", "PPSA75866", "OdobGames/amongus-ps5", package="com.innersloth.spacemafia"),
    _mobile("prosperoblox", "ProsperoBlox (Roblox)", "PPSA90001", "donoigabriel6-a11y/ProsperoBlox", package="com.roblox.client", dest="/data/hydroid/games",
            note="Keep the file in /data/hydroid/games, not in the app folder: updating the app replaces its folder."),
    _mobile("minecraftbedrock", "Minecraft Bedrock", "PPSA26386", "TheRealRexo/Minecraft-Jailbroken-PS5", package="com.mojang.minecraftpe", rename="minecraft.apk",
            note="It needs a single .apk (not a split bundle, .xapk or .apkm)."),
    _mobile("infinityblade1", "Infinity Blade", "PPSA26383", "ZiZc3/Infinity-Blade-PS5", kind="ipa"),
    _mobile("infinityblade2", "Infinity Blade II", "PPSA26382", "ZiZc3/Infinity-Blade-PS5", kind="ipa"),
    _mobile("infinityblade3", "Infinity Blade III", "PPSA26381", "ZiZc3/Infinity-Blade-PS5", kind="ipa"),
    _mobile("bouncetales", "Bounce Tales", "BNTL00001", "youss17x/Bounce-Tales-PS5", kind="jar", dest="/data/BounceTales", rename="game.jar",
            note="Saves are kept in /data/BounceTales."),
    _folder("nights", "NiGHTS into Dreams", "PPSA99821", "tibelchior/Nights-PS5", "", "Nights.exe",
            "Your Steam copy of NiGHTS into Dreams, exactly as Steam installed it (only the build with SHA-256 6395ad70\u2026 works)", sub="NiGHTS Into Dreams"),
    _folder("outrun2006", "OutRun 2006: Coast 2 Coast", "PPSA99815", "tibelchior/OutRun2006-PS5", "", "OR2006C2C.EXE",
            "Your installed PC copy of OutRun 2006: Coast 2 Coast (the folder with OR2006C2C.EXE)", sub="pc"),
    _folder("nfsse", "The Need for Speed SE", "PPSA99786", "tibelchior/NFS-PS5", "", "NFS_DOS.EXE",
            "The Special Edition CD's files (NFS_DOS.EXE, FRONTEND, GAMEDATA, SIMDATA) copied into one folder", sub="NFSSE"),
    _guide("mhgu", "Monster Hunter Generations Ultimate", "PPSA99888", "Fiqiri-Arifi/MHGURecomp-PS5", "Needs your Switch dump (v1.4.0) and a PC to build once",
           ["On a Windows or Linux PC, download MHGU-PS5-Helper from the project's releases and point it at your own v1.4.0 dump (exefs and romfs, or .nsp/.xci with prod.keys).",
            "It builds /data/mhgu/mhgugame.so; copy what it produces to /data/mhgu/ on the PS5.",
            "Open the app: its first screen lists which files are still missing."], asset=r"PPSA99888.*\.zip"),
    _simple("daytonausa", "Daytona USA", "Both arcade ROM zips: daytona.zip and daytona93.zip", "PPSA98638",
            [{"kind": "file", "ids": [w], "rename": w, "label": "Daytona USA arcade ROM (%s)" % w} for w in ("daytona.zip", "daytona93.zip")],
            sub="roms", patterns=("daytona*.zip",), min_size=1000000, need=2, source="JJBurtenshaw/DaytonaUSA-PS5",
            after=["On the PS5, open Daytona USA. The first start builds the game once and moves your original zips to /data/daytona-rom-originals."]),
    _simple("outrunners", "OutRunners", "orunners.zip (World) arcade ROM", "PPSA98538", [{"kind": "file", "ids": ["orunners.zip"], "rename": "orunners.zip", "label": "OutRunners arcade ROM (orunners.zip)"}],
            patterns=("orunners.zip",), min_size=1000000, source="JJBurtenshaw/OutRunners-PS5", after=["On the PS5, open OutRunners."]),
    _folder("morrowind", "Morrowind (OpenMW)", "PPSA99630", "mshivam019/morrowind-ps5", "", "Morrowind.esm",
            "Your complete Morrowind 'Data Files' folder (with Morrowind.esm, plus Tribunal and Bloodmoon if you have them)", sub="assets/Data Files"),
    _folder("halflife", "Half-Life (Xash3D)", "PPSA19111", "GordonProsperoMan/xash3d-ps5", "", "liblist.gam",
            "The 'valve' folder from your Steam copy of Half-Life", sub="valve"),
    _x360_assets("izuna", "Ninja Gaiden II (IzunaRecomp)", "PPSA94203", "YaibaKamikaze/IzunaRecomp", sub="", check_file="default.xex",
                 unverified="the Xbox 360 release", after=["On the PS5, open IzunaRecomp. The disc's files (default.xex and the .ng2 archives) are already in the app folder."]),
    _x360_assets("naughtybear", "Naughty Bear Recompiled", "PPSA99862", "MegaCadeDev/NaughtyBearRecomp", sub="game", check_file="game/default.xex",
                 unverified="the Xbox 360 Gold Edition", after=["On the PS5, open Naughty Bear Recompiled. It finds default.xex in the game folder next to eboot.bin."]),
    _simple("reipan", "Fatal Frame III (ReiPan)", "European PS2 disc image of Project Zero 3 (.iso, SLES-53825)", "PPSA39393",
            [{"kind": "ps2", "ids": ["SLES-53825"], "label": "Project Zero 3 / Fatal Frame III (Europe)"}],
            target_abs="/data/ReiPan", patterns=("*.iso",), min_size=100000000, source="Nikoru14/ReiPan-PZ",
            after=["On the PS5, open ReiPan. It plays straight from the .iso."]),
    _simple("parasiteeve2", "Parasite Eve 2", "Both USA PlayStation discs (.bin)", "PPSA77023",
            [{"kind": "ps1", "ids": ["SLUS-01042"], "label": "Parasite Eve II disc 1 (SLUS-01042)", "rename": "disc1.bin"},
             {"kind": "ps1", "ids": ["SLUS-01055"], "label": "Parasite Eve II disc 2 (SLUS-01055)", "rename": "disc2.bin"}],
            sub="parasite-eve-ii/discs", patterns=("disc1.bin", "disc2.bin"), min_size=100000000, need=2, source="GUMMIBRI/parasite-eve-ii-pc",
            after=["On the PS5, open Parasite Eve 2. The HD pack is optional and downloads from its Mods menu."]),
    _guide('linksawakening', "Link's Awakening", 'PPSA99670', 'mshivam019/la-ps5', "Needs a PC step first: on a Linux or WSL2 PC, run the project's extractor on your own Switch 1.0.0 dump and ke",
           ["On a Linux PC (or WSL2) run the project's extractor on your own Switch 1.0.0 dump and keys (about 35 GB free).", "Copy the extracted folder into the game's folder on the PS5 over FTP."]),
    _guide('futbol13', 'FUTBOL13', 'PPSA99405', '7tg/futbol13', 'PES 2013 PC folder (with pes2013.exe) and its product code',
           ["Put your PES 2013 product code on one line in a file named code.txt next to pes2013.exe in your PES 2013 folder.", "Copy your PES 2013 folder to the PS5 and open FUTBOL13, then press Install.", "To bring saves and squads, first copy the PC's Documents\\KONAMI\\Pro Evolution Soccer 2013\\save folder to /data/futbol13/saves/PES2013/save/."]),
    _guide('naruto', 'Naruto: Rise of a Ninja', 'PPSA99680', 'mshivam019/naruto-ps5', 'Xbox 360 disc image (ISO) of Naruto: Rise of a Ninja',
           ["On a PC with Python, Git and about 20 GB free, run the setup from the project's GitHub release with your own Naruto: Rise of a Ninja ISO.", "It makes game/naruto.module. Copy that into the game's folder on your PS5. Redo it after each update."]),
    _guide('openrct2', 'OpenRCT2', 'PPSA99728', 'lowbit/ps5-openrct2', 'RollerCoaster Tycoon 2 game files (GOG or Steam)',
           ["On the PS5 open OpenRCT2. On first start it takes your RollerCoaster Tycoon 2: the GOG offline installer (.exe and .bin), the installed game folder (with Data, ObjData, Scenarios, Tracks, Landscapes), or a ZIP of that folder.", "Choose the files in the app's own page from a phone or computer on the same network."]),
    _guide('rekhcom', 'ReKHCoM', 'PPSA98511', 'darkxex/ReKHCom-PS5', 'Chain of Memories ROM (GBA)',
           ["On a Windows PC, extract ReKHCoM from the project's release and use Install ROM with your own Chain of Memories cartridge dump (EU, US or JP).", "Then follow the project's page for copying the prepared files to the PS5."]),
    _guide('clanbomber', 'ClanBomber', 'PPSA77028', 'GUMMIBRI/ClanBomber-PS5', 'PS5 homebrew launcher; bundled game assets included. Install the game ZIP, not the separate source archive.',
           ["Nothing to send: the game's files come with the app. Install the game ZIP, not the source archive."]),
    _guide('ct5', 'CT5 HD-2D', 'PPSA28361', 'savageforengland-hue/Triggered-Chrono-RecompHD2D', 'USA copy of the game',
           ["Follow the project's page: it needs your own USA copy of Chrono Trigger."]),
    _guide('dirt2', 'DiRT 2', 'PPSA99777', 'tibelchior/DiRT2-PS5', 'PC game (v1.1)',
           ["On a computer, copy your Colin McRae: DiRT 2 PC folder (version 1.1, the one with dirt2_game.exe) into the project's gamedata/Dirt 2/ and run its build, as the project's page says.", "Copy the built dist/PPSA99777 (about 10 GB) to /data/homebrew/PPSA99777 over FTP."]),
    _guide('captainclaw', 'Captain Claw', 'PPSA99782', 'tibelchior/Claw-PS5', 'copy of the original Captain Claw CD',
           ["On a computer run the project's tools/prepare-game-files.sh with your Captain Claw CD image (needs bsdtar or 7z).", "Copy the result, dist/PPSA99782, to /data/homebrew/PPSA99782 and rescan with ShadowMountPlus."]),
    _guide('motoracer', 'Moto Racer', 'PPSA99785', 'tibelchior/MotoRacer-PS5', 'GOG version',
           ["On a computer run the project's make.sh with your GOG offline installer setup_moto_racer_2.1.0.11.exe. It unpacks, translates game.EXE and builds the title.", "Copy the built dist/PPSA99785 to the console."]),
    _guide('ut99', 'Unreal Tournament', 'PPSA99781', 'tibelchior/UT99-PS5', 'Unreal Tournament v400',
           ["Copy the System, Maps, Textures, Sounds and Music folders from your Unreal Tournament v400 into /data/homebrew/PPSA99781/UnrealTournament/. Keep the patched UMenu.u and UTMenu.u that the app already holds in System.", "Open the game from the home screen; rescan with ShadowMountPlus if the tile is missing."]),
    _guide('newblitz', 'New Blitz 2027', 'PPSA99961', 'blitzrecomp/newblitz', 'A jailbroken PS5 (etaHEN, or ShadowMountPlus with an ELF loader) and your own NFL Blitz 2000 (USA) dump, v1.0 ',
           ["Open the app and use Load ROM on its page to pick your own NFL Blitz 2000 (USA) dump, v1.0 or v1.1, or build it with Blitz Builder as the project's page says."]),
    _guide('ringout', 'RingOut', 'PPSA99875', 'GUMMIBRI/RingOut-PS5', 'US GameCube disc and Windows Setup Kit. Optional Xbox and US PS2 discs add Spawn and Heihachi.',
           ["Use the project's Windows Setup Kit with your own US GameCube disc (optional Xbox and US PS2 discs add Spawn and Heihachi). Then copy the result to the PS5."]),
    _guide('i76', 'Interstate 76 (I26)', 'PPSA99798', 'tibelchior/I26-PS5', 'Interstate 76 GOG "Arsenal"',
           ["On a computer build the title with your Interstate 76 GOG 'Arsenal' install as the project's page says; your game files go in the title's i76 folder.", "Copy the built PPSA99798 folder to /data/homebrew/."]),
    _guide('motorhead', 'Motorhead', 'PPSA99790', 'tibelchior/Motorhead-Glide-PS5', 'Motorhead Game files',
           ["On a computer run the project's make.sh with your Motorhead game folder (and motor.exe from the official 3.0 patch plus SMACKW32.DLL).", "Copy the built title to /data/homebrew/."]),
    _guide('drakengard3', 'Drakengard 3 Recompiled', 'PPSA93100', 'soyjxck/dod3-recomp', 'Drakengard 3 (PS3) game files',
           ["Either: on a computer with the PC release use Game Files > Prepare for PS5, then copy the PPSA93100 folder to /data/homebrew.", "Or: copy your PS3 game, the 1.01 update and any DLC into /data/homebrew/PPSA93100/install and pick Install in the title. Installing on the console can take hours."]),
    _guide('ut2004', 'Unreal Tournament 2004', 'PPSA99803', 'tibelchior/UT2004-PS5', 'OldUnreal install ISO',
           ["Build the title on a computer from the OldUnreal UT2004 install as the project's page says, then copy dist/PPSA99803 to /data/homebrew/."]),
    _guide('unrealgold', 'Unreal Gold', 'PPSA99791', 'tibelchior/UnrealGold-PS5', 'Unreal Gold',
           ["Copy the System, Maps, Textures, Sounds and Music folders from your own Unreal Gold into the title's folder as the project's page lists, then copy the title to /data/homebrew/PPSA99791."]),
    _guide('mdk', 'MDK', 'PPSA99802', 'tibelchior/MDK-PS5', 'GOG version (it may work with others found online)',
           ["On a computer copy your MDK folders (GOG, Steam or CD) into the project's game-files folder and run its build, then copy dist/PPSA99802 to /data/homebrew/."]),
    _guide('revolt', 'Re-Volt', 'PPSA99806', 'tibelchior/ReVolt-PS5', 'RVGL Game files',
           ["Install the title, then add your own RVGL game files to it as the project's page describes. Cheat file unlock-all.txt (next to eboot.bin) opens all cars and tracks."]),
    _guide('scudrace', 'Scud Race', 'PPSA99816', 'tibelchior/ScudRace-PS5', 'scud.zip arcade ROM and the PC release',
           ["Copy scud.zip and the files from the Scud Race PC release (wanszai/Scud-Race on GitHub) into /data/homebrew/PPSA99816/pc. A text file in that folder lists what goes there."]),
    _guide('fl27', 'FL 27 & PES 21', 'PPSA27027', 'youss17x/SP-FL-27-PS5', 'Football Life 2027 or PES 2021 for PC',
           ["Copy your PC game folder to /data/spfl27/game, named 'SP Football Life 2027' or 'eFootball PES 2021'. A USB drive works too. Needs kstuff-ng."]),
    _guide('roblox', 'Roblox', 'PPSA26384', 'OdobGames/roblox-ps5', 'Internet and a Roblox account',
           ["Nothing to send: on first start the app downloads Roblox from APKPure and checks the file. To use your own copy instead, put your arm64 APK or XAPK in /data/hydroid/games/ first."]),
    _guide('pokeplatinum', 'Pokémon Prosperous Platinum', 'PPSA92108', 'cybervisi0n/pokeplatinum', 'Pokémon Platinum ROM and a PC to extract it',
           ["On a PC, get the PC version from the same GitHub release, open it once and pick your Pokemon Platinum .nds file so it extracts the game.", "Copy the extracted folders into /data/homebrew/PPSA92108, next to eboot.bin."]),
    _guide('towelket', 'Towelket', 'PPSA92146', 'plutobox/ps5-Towelket', 'Internet for the Library tab',
           ["Open the Library tab and pick a game to download it. To add your own games, put each one in its own folder in /data/easyrpg/games/."]),
    _guide('mldreamteam', 'Mario & Luigi Dream Team PS5', 'PPSA93170', 'meandmydawgcoco-collab/dream-team-ps5', 'A jailbroken PS5, a Windows PC, and your own decrypted European 3DS copy (00040000000D9000)',
           ["On a Windows PC use the project's tools with your own decrypted European 3DS copy (title 00040000000D9000), then copy the result to the PS5 as its page says."]),
    _guide('sm3dland', 'Super Mario 3D Land PS5', 'PPSA93190', 'meandmydawgcoco-collab/super-mario-3d-land-ps5', 'A jailbroken PS5, a Windows PC, and your own decrypted European 3DS copy (0004000000053F00)',
           ["On a Windows PC use the project's tools with your own decrypted European 3DS copy (title 0004000000053F00), then copy the result to the PS5 as its page says."]),
    _guide('stickerstar', 'Paper Mario Sticker Star Remastered', 'PPSA93160', 'meandmydawgcoco-collab/sticker-star-ps5', 'A jailbroken PS5, a Windows PC, and your own decrypted European 3DS copy (00040000000A5F00)',
           ["On a Windows PC use the project's tools with your own decrypted European 3DS copy (title 00040000000A5F00), then copy the result to the PS5 as its page says."]),
    _guide('motorstorm', 'MotorStorm', 'PPSA98137', 'JohnsGoated/motorstorm-ps5-recomp', 'MotorStorm US disc (BCUS98137) as a decrypted .iso, and a PC with Python and RPCS3',
           ["On a PC unpack the project's release zip and run setup.py with your decrypted MotorStorm US .iso (BCUS98137) and your RPCS3 folder. It copies 5.3 GB into the PPSA98137 folder.", "Copy that folder over the installed one in /data/homebrew."]),
    _guide('motorstormapoc', 'MotorStorm: Apocalypse', 'PPSA30484', 'JohnsGoated/motorstorm-apocalypse-ps5-recomp', 'European disc (BCES00484 v01.00) as a decrypted ISO or folder, and a PC with Python and RPCS3 (PS3 firmware in',
           ["On a PC with Python and RPCS3 (PS3 firmware installed) run the project's setup with your European disc (BCES00484 v01.00, decrypted ISO or folder). About 10 GB free.", "Copy the resulting folder over the installed one in /data/homebrew."]),
    _guide('motorstormpr', 'MotorStorm: Pacific Rift', 'PPSA30485', 'JohnsGoated/motorstorm-pacific-rift-ps5-recomp', 'European disc, BCES00129 v01.00, as a decrypted ISO or folder, and a PC with Python and RPCS3 (with the PS3 fi',
           ["On a PC with Python and RPCS3 (PS3 firmware installed) run the project's setup with your European disc (BCES00129 v01.00, decrypted ISO or folder).", "Copy the resulting folder over the installed one in /data/homebrew."]),
    _guide('mm7', 'Might and Magic VII: For Blood and Honor', 'PPSA99967', 'tristinbaker/mm7-ps5', 'Might and Magic VII (GOG or Steam) and a PC',
           ["On a PC download the project's release zip and run install.py with your PS5's address and your Might and Magic VII folder (GOG or Steam). It copies DATA, Anims, SOUNDS and Music, about 580 MB."]),
    _guide('dkr', 'Diddy Kong Racing Recompiled', 'PPSA94678', 'drwellness666/DKR-R-PS5', 'Both US ROMs of Diddy Kong Racing (1.0 and 1.1)',
           ["Put both US Diddy Kong Racing ROMs (1.0 and 1.1) in a DKRR folder on a USB stick and plug it in. Send DKRR-Installer.elf from the project's release to your PS5 (port 9021).", "It prepares /data/dkrr and copies the ROMs. European ROMs do not work. Update the game from this store, not inside the game."]),
    _guide('mh4u', 'Monster Hunter 4 Ultimate', 'PPSA99889', 'Fiqiri-Arifi/4u-native-PS5', 'European copy (.3ds) with its 1.1.0 update (.cia), and a Windows PC',
           ["On a Windows PC run MH4U-PS5-Helper from the project's releases with your European MH4U (.3ds) and its 1.1.0 update (.cia). It puts its files in /data/mh4u on the PS5 over FTP or USB."]),
    _guide('wild2', 'Breath of the Wild (Wild2Recomp)', 'PPSA99330', 'MochiKernel/Wild2Recomp', '.nup dump of version 1.9.0, and a computer to build it',
           ["Download the builder from the project's GitHub page, choose your version 1.9.0 .nup and follow its steps, then copy the result to the PS5. Updating here brings this guide back: build again for the new version. Saves are kept."]),
    _guide('squid2', 'Splatoon Raiders (Squid2Recomp)', 'PPSA99302', 'MochiKernel/Squid2Recomp', '.nup dump of version 1.1.1 and a PS5 or computer to build it.',
           ["Download the builder from the project's GitHub page, choose your version 1.1.1 .nup and follow its steps, then copy the result to the PS5. Updating here brings this guide back: build again for the new version. Saves are kept."]),
    _guide('freedink', 'GNU FreeDink', 'PPSA89215', 'Aykoth/freedink-ps5', 'Dink Smallwood files (HD recommended), added with FreeDink PS5 Setup on a PC',
           ["On a PC use FreeDink PS5 Setup with your Dink Smallwood files (HD recommended) to prepare them, then copy the output to the PS5."]),
    _guide('lbp', 'LittleBigPlanet', 'PPSA93181', 'meandmydawgcoco-collab/littlebigplanet-ps5', 'European disc (BCES00141) with the 1.30 update, RPCS3 and a Windows PC to make the game files',
           ["On a Windows PC use RPCS3 and the project's tools with your European LittleBigPlanet disc (BCES00141) and the 1.30 update to make the game files, then copy them to the PS5."]),
    _guide('shar', 'The Simpsons: Hit & Run', 'PPSA99317', 'skidgfx/SHAR-PS5', 'PC copy of the game, a computer, and about 15 GB free',
           ["On a computer with Python and FFmpeg copy everything from your installed game folder into PPSA99317/assets, then run: python convert_fmv.py --install PPSA99317", "Copy the whole PPSA99317 folder to /data/homebrew/ on the PS5."]),
    _guide('tabletennis', 'Rockstar Games Presents Table Tennis', 'PPSA99911', 'dr00tb/Table-Tennis-Rockstar-Prospero', 'USA/Europe Xbox 360 disc image, a computer, about 7 GB free',
           ["On a computer with Python unpack the project's zip and run: python3 add-game-data.py --iso TableTennis.iso", "Copy the PPSA99911 folder to /data/homebrew/ on the PS5."]),
    _guide('sims1', 'The Sims', 'PPSA99817', 'tibelchior/Sims-PS5', 'Steam version of `The Sims Legacy Collection`',
           ["On a computer build the title from your Steam copy of The Sims Legacy Collection as the project's page says, then copy dist/PPSA99817 to /data/homebrew/."]),
    _guide('armoredcore', 'MechanizedRecomp', 'PPSA99413', 'Dimi-Sama/MechanizedRecomp', 'decrypted Armored Core: Verdict Day PS3 disc image (.iso, USA or Europe), a PC with RPCS3 to prepare the file ',
           ["On a PC with RPCS3 prepare the file once from your decrypted Armored Core: Verdict Day .iso (USA or Europe), then copy it to the PS5 by USB (exFAT) or FTP as the page says."]),
    _guide('yoshibook', 'Yoshi and the Mysterious Book', 'PPSA99260', 'PashaKagan/YATMB-PS5', 'dump of Yoshi and the Mysterious Book as one .nup with update 1.0.2 merged (about 19.5 GB), about 1.5 GB free ',
           ["Build the title with the project's builder from your Yoshi and the Mysterious Book .nup (with update 1.0.2 merged, about 19.5 GB), then copy the result to the PS5."]),
    _guide('pandemonium', 'Pandemonium!', 'PPSA99820', 'tibelchior/Pandemonium-PS5', 'Pandemonium cue + bin',
           ["On a computer run the project's build.sh data with your Pandemonium BIN/CUE (not ISO), then build the title and copy dist/PPSA99820 to /data/homebrew/."]),
    _guide('nfl2k28', 'NFL 2K28', 'PPSA92028', 'elripalda/2K28-PS5', 'SOFTDRINK 2K28 ISO (from 2K5 Mod Studio)',
           ["Follow the project's page with your SOFTDRINK 2K28 ISO (made with 2K5 Mod Studio)."]),
    _guide('sts2', 'Slay the Spire 2', 'PPSA57202', 'JohnsGoated/slay-the-spire-2-ps5-port', 'Steam copy of Slay the Spire 2 (Windows version), a way to copy files to the PS5 (FTP or a file manager), abou',
           ["Copy your Steam Slay the Spire 2 (Windows version) files to the PS5 as the project's page lists (about 3.5 GB free)."]),
    _guide('waw', 'World at War Builder', 'PPSA99242', 'somebody133/world-at-war-ps5', 'decrypted xbox 360 game',
           ["Use the project's builder with your decrypted Xbox 360 World at War files, then copy the result to the PS5."]),
    _guide('knockoutcity', 'Knockout City', 'PPSA94050', 'CallMeBrado/Knockout-City-PS5', 'A free Steam account, about 24 GB of space, and a free Pirate Radio account to play online',
           ["Needs a free Steam account and about 24 GB of space; the game's files are downloaded in the app. A free Pirate Radio account is needed to play online."]),
    _guide('commandos1', 'Commandos: Behind Enemy Lines', 'PPSA94100', 'tibelchior/Commandos-PS5', 'GOG Commandos Ammo Pack',
           ["On a computer build the title from your GOG Commandos Ammo Pack as the project's page says, then copy it to /data/homebrew/."]),
    _guide('commandos2', 'Commandos: Beyond the Call of Duty', 'PPSA94101', 'tibelchior/Commandos-BCD-PS5', 'GOG Commandos Ammo Pack',
           ["On a computer build the title from your GOG Commandos Ammo Pack as the project's page says, then copy it to /data/homebrew/."]),
    _guide('ghinfinity', 'GH: Infinity', 'PPSA99883', 'natedogg118/GH-Infinity', 'Xbox 360 disc image (.iso) of Guitar Hero: Warriors of Rock, USA, Europe version. About 14 GB free for the ima',
           ["Use the project's setup with your Guitar Hero: Warriors of Rock .iso (USA or Europe). About 14 GB free for the image and the installed game."]),
    _guide('lostodyssey', 'Lost Odyssey', 'PPSA99212', 'dragonscales123/LostOdysseyRecompPS5', 'Lost Odyssey discs (USA/Europe 4-disc set), extracted, and a Windows or Linux PC to build the shaders once.',
           ["Extract your Lost Odyssey discs (USA/Europe 4-disc set) and run the project's builder on a Windows or Linux PC to build the shaders once, then copy the result to the PS5."]),
    _guide('blacklist', 'Splinter Cell: Blacklist', 'PPSA90827', 'hexreaper711/splinter-cell-blacklist-ps5', 'Xbox 360 Images for both discs',
           ["Use the project's builder with your Xbox 360 images of both Splinter Cell: Blacklist discs, then copy the result to the PS5."]),
    _guide('bluedragon', 'Blue Dragon', 'PPSA99213', 'dragonscales123/rebluePS5', 'Bring your own Blue Dragon discs. This has been tested on USA/Europe discs.',
           ["Extract your Blue Dragon discs (USA or Europe) and copy the files to /data/homebrew/PPSA99213/game/ so that game/default.xex exists."]),
    _guide('unleashed', 'Unleashed Recompiled', 'PPSA99902', 'Nazky/UnleashedRecomp-Prospero', 'Xbox 360 game files',
           ["Copy your Sonic Unleashed Xbox 360 game files as the project's page lists. Mods go in /data/UnleashedRecomp/mods."]),
    _guide('simpsonsgame', 'The Simpsons Game', 'PPSA74207', 'LoZazaMastro/TheSimpsonsGame-PS5-Builder', 'Xbox 360 ISO',
           ["On Windows use TheSimpsonsGame-PS5-Builder with your Simpsons Game ISO/XISO or extracted folder. It makes a PPSA74207 folder: copy it to /data/homebrew/ on the PS5."]),
    _guide('ringracers', "Dr. Robotnik's Ring Racers", 'PPSA99620', 'premohq/PS5-RINGRACERS', 'Internet on the first start',
           ["Nothing to send. The app needs internet on the first start."]),
    _guide('mugen', 'MUGEN Unleashed', 'PPSA99736', 'scristopher/mugen-unleashed', 'To add characters, put them in the chars folder and stages in the stages folder, then list them in data/select',
           ["Characters go in the chars folder and stages in stages, listed in data/select.def. Copy everything back to /data/homebrew/PPSA99736."]),
    _guide('mvc2', 'Marvel vs. Capcom 2: New Age of Heroes', 'PPSA30068', 'codemasterv/Marvel_vs_Capcom_2_PS5', 'PPSA30068.zip extracted to /data/homebrew and psnr on my github if you want to play online with friends',
           ["Extract PPSA30068.zip into /data/homebrew."]),
    _guide('homebrewmania', 'Homebrew Mania', 'PPSA99707', 'ryonsagain/Homebrew-Mania-PS5', 'song packs',
           ["Add your song packs as the app's page says."]),
    _guide('playmuth', 'Playmuth', 'FAKE78002', 'GabrielSilla/Playmuth', 'dump of Forza Horizon 2 or Horizon 3, and the Azimuth launcher for PC',
           ["Use the Azimuth launcher on a PC with your Forza Horizon 2 or 3 dump as the project's page says."]),
    _simple("segarally", "Sega Rally Championship", "srallyc.zip arcade ROM (Revision C)", "PPSA99812",
            [{"kind": "file", "ids": ["srallyc.zip"], "rename": "srallyc.zip", "label": "Sega Rally arcade ROM (srallyc.zip)"}],
            sub="rom", patterns=("srallyc.zip",), min_size=1000000, source="tibelchior/SegaRally-PS5",
            after=["On the PS5, open Sega Rally Championship. The first start takes longer."]),
    _folder("ut3", "Unreal Tournament 3", "PPSA99809", "tibelchior/UT3-PS5", "", "UTGame", "Your Steam 'Unreal Tournament 3' folder (it holds Binaries, Engine and UTGame)", sub="game"),
    _folder("engstrom", "Engstrom (Juiced)", "PPSA98371", "fthdgn-gh/Engstrom", "/data/engstrom", "scripts.dat", "Your Juiced for PC folder (the one with scripts.dat)"),
    _folder("worldofpadman", "World of Padman", "PPSA99517", "chrhaeusler/worldofpadman", "", "pak0.pk3", "The 'wop' folder from the free World of Padman 1.7.0 zip (worldofpadman.net)", sub="wop"),
    _guide('appppsa69421', 'SuperTuxKart', 'PPSA69421', 'Marice/stk-ps5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa59322', 'Celeste Classic', 'PPSA59322', 'darkxex/PS5_Celeste', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa47402', 'Syobon Action', 'PPSA47402', 'kvaps/syobon-action-ps5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa28319', 'Middle Ages Ping Pong', 'PPSA28319', 'STL1te/MedievalTennis', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99993', 'Pulse', 'PPSA99993', 'shwan-ps5/pulse', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa98001', 'PokeMMO', 'PPSA98001', 'Shabbypenguin/PokeMMO-Prospero', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('mkwii', 'Kart PS5', 'PPSA99611', 'Phi1ow/mkwii-ps5', 'Needs your own game files',
           ["Extract your own Mario Kart Wii PAL (RMCP01) data partition with Dolphin into the app's DATA folder (it must hold DATA/sys/main.dol and DATA/files/rel/StaticR.rel).", "Add your own signed libc.prx and keep portable.txt beside eboot.bin as the project's guide shows, then add the app to /data/shadowmount/manual.lst."]),
    _guide('appppsa92042', 'NetHack', 'PPSA92042', 'plutobox/ps5-NetHack', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa92043', 'Brogue CE', 'PPSA92043', 'plutobox/ps5-BrogueCE', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa92041', 'Dungeon Crawl Stone Soup', 'PPSA92041', 'plutobox/ps5-crawl', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa70727', 'osu!', 'PPSA70727', 'actuallyssstaris/ProjectCadence', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('classof09', "Class of '09", 'PPSA09009', 'dannyboyjaros/ps5classof09', 'Needs your own game files',
           ["You must own Class of '09: generate the data files from your own copy and copy the files listed in GAME_FILES.txt into the app's assets/game folder."]),
    _guide('appppsa09010', "Class of '09: The Re-Up", 'PPSA09010', 'dannyboyjaros/ps5classof09thereup', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa09011', "Class of '09: The Flip Side", 'PPSA09011', 'dannyboyjaros/ps5classof09theflipside', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('forzahorizon', 'Forza Horizon for PS5', 'PPSA99690', 'mshivam019/fh-ps5', 'Needs your own game files',
           ["On a computer run the project's setup with your Forza Horizon Xbox 360 disc 1 image (USA). It makes a checked PPSA99690 folder: copy it to /data/homebrew/ on the PS5."]),
    _guide('appppsa99616', 'I Wanna Be The Guy: Remastered Tribute Edition', 'PPSA99616', 'kaizerfcm/iwbtg-remastered-tribute-edition', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('bedlam2', 'Bedlam 2: Absolute Bedlam (PS5)', 'PPSA94003', 'ChaDea1/Bedlam2-PS5', 'Needs your own game files',
           ["Put your DOS game files in /data/Bedlam2PS5/content/ (the app creates the folder)."]),
    _guide('appppsa98514', 'DevilutionX', 'PPSA98514', 'darkxex/DevilutionXPS5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa98513', 'Apotris', 'PPSA98513', 'darkxex/Apotris-PS5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('reskate', 'ReSkate', 'PPSA99223', 'Xnos666/ReSkate-PS5', 'Needs your own game files',
           ["Bring your own skate. game files and place them as the project's page says."]),
    _guide('appppsa99006', 'ProsperoPuzzles', 'PPSA99006', 'BlackBearRevived/ProsperoPuzzles', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa52210', 'Codename Engine (PS5 port)', 'PPSA52210', 'Richie133/Friday-Night-Funkin-Codename-Ps5-port', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('thirdbirthday', 'The 3rd Birthday', 'PPSA77025', 'GUMMIBRI/the-3rd-birthday-recomp', 'Needs your own game files',
           ["On a Windows PC unzip the project's release, start The 3rd Birthday.exe and choose your US disc image (ULUS10567, plain .iso) to Prepare game.", "Copy the prepared game folder into the app's folder on the PS5 as the project's page says."]),
    _guide('appppsa58001', 'Lantern Miner', 'PPSA58001', 'RedHotBallBag/lantern-miner-ps5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99874', 'ProsperoCraft', 'PPSA99874', 'mateo-cogeanu/ProsperoCraft', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('mm6', 'Might and Magic VI: The Mandate of Heaven', 'PPSA99966', 'tristinbaker/mm6-ps5', 'Needs your own game files',
           ["On a PC download the project's release zip and run: python3 install.py --ps5 <ps5 ip> --mm6 <your Might and Magic VI folder (GOG or Steam)>"]),
    _guide('appppsa99858', '4 Wins', 'PPSA99858', 'Yahballon/4Wins', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa77305', 'PSteroid5', 'PPSA77305', 'futurepr0n/PSteroid5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa50001', 'SudokuZen', 'PPSA50001', 'Bruce303lee/sudokuzen', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('wwhd', 'Wind Waker HD', 'PPSA99641', 'mshivam019/ww-ps5', 'Needs your own game files',
           ["On a computer run the project's setup with your USA Wii U version 0 dump (or its extracted code, content and meta folders).", "With the game closed, copy the resulting game/ folder (game.wwhd, code/, content/ ...) into the installed PPSA99641 folder."]),
    _guide('cyberworld', 'Cyberworld Endless', 'CWEN00001', 'saschb2b/Mega-Man-Battle-Network-Cyberworld-Endless', 'Needs your own game files',
           ["Add your own Mega Man Battle Network ROMs as the project's page says; they supply the battles, chips and music."]),
    _guide('soulcalibur', 'Soul Calibur PS5', 'PPSA77030', 'GUMMIBRI/voldorium', 'Needs your own game files',
           ["Use a disc dump you made yourself of the USA Soul Calibur (the .gdi and every track file). The project's page lists the build steps."]),
    _guide('appfake99603', 'Zork I, II & III', 'FAKE99603', 'M9k/Zork-I-II-III-PS5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa58401', 'Suds & Sorcery', 'PPSA58401', 'RedHotBallBag/suds-and-sorcery', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99009', 'ProsperoLichess', 'PPSA99009', 'BlackBearRevived/ProsperoLichess', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appcbtp00016', 'Clan Bomber 3:D', 'CBTP00016', 'GUMMIBRI/ClanBomber-3D-PS5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa92310', 'GridClash', 'PPSA92310', 'Comatron/GridClash-PS5', 'Nothing to bring',
           ["The first start takes a little longer. Online matches run on a server in Germany, so expect some lag from America or Asia."]),
    _guide('appppsa99982', 'Hand in Hand', 'PPSA99982', 'shwan-ps5/hand-in-hand', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99983', 'Not Even a Mouse', 'PPSA99983', 'shwan-ps5/not-even-a-mouse', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99985', 'Perihelion', 'PPSA99985', 'shwan-ps5/perihelion', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa84157', 'Grainfall', 'PPSA84157', 'MrGoodGuy2144/ps5-grainfall', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa99219', 'DragonFight', 'PPSA99219', 'dragonscales123/DragonFightPS5', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa96284', 'Fare Frenzy', 'PPSA96284', 'roieeedouek/fare-frenzy', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('appppsa92119', 'Coverline: Pier 9', 'PPSA92119', 'roieeedouek/coverline-ps5', 'Nothing to bring',
           ["A second player needs their own signed-in user and a second DualSense. Pull the trigger to join."]),
    _guide('appppsa99361', 'GoldenNote', 'PPSA99361', 'exploitizm/GoldenNote', 'Nothing to bring',
           ["To sing with a phone, connect it to the same network as the PS5 and scan the QR code on the TV."]),
    _guide('bigs2', 'The Bigs 2', 'PPSA99262', 'mdomangue26/The-Bigs-2-Recompiled', 'Needs your own game files',
           ["Put your The Bigs 2 disc image (.iso) with the app and let its setup screen extract it once, as the project's page describes. Back up the folder as a whole."]),
    _guide('appppsa91640', 'Rind Rush', 'PPSA91640', 'roieeedouek/rind-rush', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _guide('hotelsuite3', 'HotelSuite3', 'PPSA99438', 'MochiKernel/HotelSuite3', 'Needs your own game files',
           ["Add your own copy of Luigi's Mansion 3 as the project's page says."]),
    _guide('appppsa99740', 'Ikemen GO', 'PPSA99740', 'scristopher/Ikemen-GO', 'Nothing to bring',
           ["Nothing to send: this one needs no files from you. Open it on the PS5."]),
    _file("mm64", "Majora's Mask (2 Ship 2 Harkinian)", "PPSA99621", "mshivam019/tmm64-ps5", "mm.o2r", "mm.o2r, extracted from your own Majora's Mask ROM with desktop 2Ship 5.0.1", sub="assets"),
    _simple("lamborghini", "Automobili Lamborghini: Recompiled", "USA Nintendo 64 ROM", "PPSA91300",
            [{"kind": "n64", "sha256s": ["cab2467684a58bc19c787423d704a961aa497629763367d9fe691172de58591c"], "label": "Automobili Lamborghini (USA)", "rename": "Automobili Lamborghini (USA).z64"}],
            patterns=("Automobili Lamborghini (USA).z64",), min_size=1000000, source="alondero/automobililamborghini-recomp",
            after=["On the PS5, open Automobili Lamborghini: Recompiled. Saves and settings go in the data folder next to the ROM."]),
    _simple("battleshipremix", "BattleShip Remix", "Smash Remix 2.0.1 ROM", "PPSA99264",
            [{"kind": "n64", "sha1s": ["13716381ed5e29be2606e0f4724b18fd00789d04"], "label": "Smash Remix 2.0.1", "rename": "baserom.remix.z64"}],
            patterns=("baserom.remix.z64",), min_size=1000000, source="lucasliet/BattleShip-remix",
            after=["Make the ROM yourself at smashremix.net/patcher from your own Smash 64 ROM. On the PS5, open BattleShip Remix: the first launch extracts what it needs."]),
    _simple("tmnt4", "TMNT IV: Turtles in Time", "USA Super Nintendo ROM (1 MB, no copier header)", "PPSA99452",
            [{"kind": "snes", "crc32s": ["5940bd99"], "label": "Turtles in Time (USA)", "rename": "tmnt4.sfc"}],
            sub="rom", patterns=("tmnt4.sfc",), min_size=500000, source="thesmokesession-bit/tmnt4-ps5",
            after=["On the PS5, open TMNT IV. Logs are in tmnt.log in the app folder."]),
    _simple("perfectdark", "Perfect Dark", "USA Perfect Dark ROM (Rev 1)", "PPSA64007",
            [{"kind": "n64", "md5s": ["e03b088b6ac9e0080440efed07c1e40f"], "label": "Perfect Dark (USA, Rev 1)", "rename": "perfectdark.z64"}],
            patterns=("*.z64", "*.n64", "*.v64"), min_size=8000000, source="thesmokesession-bit/perfect-eye",
            after=["On the PS5, open Perfect Dark. The first start puts the ROM in place. The Xbox 360 (XBLA) version is optional for the HD look: the project's page says where it goes."]),
    _simple("goldeneye", "GoldenEye 007", "Perfect Dark (USA Rev 1) and GoldenEye 007 (USA) ROMs", "PPSA64008",
            [{"kind": "n64", "md5s": ["e03b088b6ac9e0080440efed07c1e40f"], "label": "Perfect Dark (USA, Rev 1)", "rename": "perfectdark.z64"},
             {"kind": "n64", "n64codes": ["NGEE"], "label": "GoldenEye 007 (USA)", "rename": "goldeneye.z64"}],
            patterns=("*.z64", "*.n64", "*.v64"), min_size=8000000, need=2, source="thesmokesession-bit/perfect-eye",
            after=["On the PS5, open GoldenEye. It runs on the Perfect Dark engine, so it needs both ROMs. The first start converts the levels (about a minute)."]),
    _folder("hl2", "Half-Life 2 (Source Port)", "PPSA20040", "gmorb/source-port-ps5", "", "hl2.exe",
            "Your Steam copy of Half-Life 2 on the steam_legacy beta (only its hl2 and platform folders are sent)", sub="game", include=("hl2", "platform"),
            after=["On the PS5, open Source Port. Use the pre-anniversary (steam_legacy) build of Half-Life 2: the newer files give a black menu."]),
    _folder("doom3bfg", "Doom 3 BFG", "PPSA99313", "griches/PS5_Doom3", "", "_common.resources",
            "The 'base' folder of Doom 3 BFG Edition (Steam: DOOM 3, app 208200; or GOG)", sub="base",
            after=["Also copy _rbdoom_core.pk4, _rbdoom_blood.pk4 and _rbdoom_global_illumination_data.pk4 from RBDoom3BFG 1.6.0's release into /data/homebrew/PPSA99313/base/ yourself.",
                   "On the PS5, open Doom 3 BFG."]),
    _folder("propinballfj", "Pro Pinball: Fantastic Journey", "PPSA99822", "tibelchior/ProPinball-PS5", "", "FJOURNEY.EXE",
            "Your Pro Pinball: Fantastic Journey folder (with FJOURNEY.EXE, PICN1113.DLL, winst.cfg and the dat folder)", sub="game/FJ"),
    _simple("lba2", "Little Big Adventure 2", "Your CD as TWINSEN.BIN and TWINSEN.CUE (BIN/CUE, not ISO)", "PPSA99819",
            [{"kind": "file", "ids": ["twinsen.bin"], "rename": "TWINSEN.BIN", "label": "Little Big Adventure 2 CD image (TWINSEN.BIN)"},
             {"kind": "file", "ids": ["twinsen.cue"], "rename": "TWINSEN.CUE", "label": "Little Big Adventure 2 cue sheet (TWINSEN.CUE)"}],
            sub="game", patterns=("TWINSEN.BIN", "TWINSEN.CUE"), min_size=100, need=2, source="tibelchior/LBA2-PS5",
            after=["The FILE line in the .cue must say TWINSEN.BIN. On the PS5, open Little Big Adventure 2."]),
    _isofiles("mikupan", "Fatal Frame (MikuPan)", "PPSA39390", "Nikoru14/MikuPan-OTS-Prospero", "/data/MikuPan", "SLUS-20388", "Fatal Frame (USA)",
              [(["IMG_HD.BIN"], "IMG_HD.BIN"), (["IMG_BD.BIN"], "IMG_BD.BIN")],
              after=["On the PS5, open MikuPan. For the cutscenes, also copy the MOVIE and MOVIE2 folders from your disc into /data/MikuPan/ yourself."]),
    _folder("sonicdreamteam", "Sonic Dream Team", "PPSA99977", "hitagila/Sonic-Dream-Team-PS5", "", "ProjectDream.exe",
            "Your unmodified Project Dream PC folder (ProjectDream.exe, UnityCrashHandler64.exe and ProjectDream_Data)", sub="game",
            after=["On the PS5, register and open Sonic Dream Team the way you open other apps from /data/homebrew."]),
    _folder("propinballts", "Pro Pinball: Timeshock!", "PPSA99823", "tibelchior/Timeshock-PS5", "", "WINBALL.EXE",
            "Your Pro Pinball: Timeshock! Windows CD folder (with WINBALL.EXE, PICN1113.DLL and the DAT folder)", sub="game/TS"),
    _simple("jamespond2", "James Pond 2: Codename RoboCod", "Amiga disk image (.adf)", "PPSA99323",
            [{"kind": "file", "exts": [".adf"], "size": 901120, "label": "James Pond 2 Amiga disk (.adf)"}],
            patterns=("*.adf",), min_size=800000, source="griches/JamesPond2RobocodRecomp",
            after=["Use the Kixx re-release or a common crack. Any file name works. On the PS5, open James Pond 2: it plays straight from the disk."]),
    _cdimage("ecco", "Ecco the Dolphin: Defender of the Future", "PPSA99350", "cherryduck/PS5_EccoDefender", "European Dreamcast disc (.gdi with its tracks, .cue with its .bin files, or .chd)",
             ["ECCOTHEDOLPHIN"], "/data/homebrew/PPSA99350/game/disc", regions=("E",),
             after=["Rescan with ShadowMountPlus, then open Ecco the Dolphin on the PS5."]),
    _cdimage("sf3", "Shining Force III", "PPSA93303", "damiantw/sfiii-ps5", "Saturn disc images (.cue with its .bin files, or .chd)",
             ["SHININGFORCE"], "/data/shiningforceiii", subfolder=True,
             after=["Shining Force III is three scenarios, so send each disc you have: send this again with the next one. The app finds them by content."]),
    _cdimage("a2racer", "A2 Racer II", "PPSA69428", "Marice/a2-racer-2-ps5", "A2 Racer II (Netherlands v1.01) disc image (.bin and .cue)",
             ["A2RACER"], "/data/homebrew/PPSA69428/dump",
             after=["Start A2 Racer II on the PS5. The first start copies the game's files out of the disc image (once), after that the image can be removed."]),
    _cdimage("mcm2", "Motocross Madness 2 (OpenMCM2)", "PPSA20002", "Stormy-Dev/openmcm2-ps5", "Motocross Madness 2 CD image (.cue and .bin)",
             ["MOTOCROSSMADNESS2", "MCM2"], "/data/homebrew/PPSA20002/GameData",
             after=["On the PS5, start Motocross Madness 2 (OpenMCM2)."]),
    _switch("metroiddread", "Metroid Dread", "PPSA96410", "ayanemran/dread-ps5", "/data/dread/nsp", "010093801237C000", "010093801237C800", "2.1.0",
            "Switch game (.nsp), its 2.1.0 update (.nsp) and your prod.keys", base_exts=(".nsp",),
            after=["Open Dread on the PS5 and press Cross. The first start takes about 10 minutes. Leave the files there: the game reads them every time. .nsz and .xci do not work."]),
    _switch("savagewind", "Breath of the Wild (SavageWind)", "PPSA90212", "bizkut/SavageWindRecomp", "/data/savagewind/import", "01007EF00011E000", "01007EF00011E800", "1.9.0",
            "Switch game (.nsp or .xci), its 1.9.0 update (.nsp) and your prod.keys",
            after=["Open the app on the PS5. The first start builds the game code from your files and takes a while. Afterwards you can delete what is in the import folder."]),
    _switch("superodyssey", "Super Mario Odyssey (Super Odyssey)", "PPSA90310", "MooBooMaboo/super-odyssey-ps5", "/data/odyssey/import", "0100000000010000", "0100000000010800", "1.4.1",
            "Switch game (.nsp or .xci), its 1.4.1 update and your prod.keys",
            after=["Open the app. If the import fails, the screen says why."]),
    _simple("eeee", "Every Extend Extra Extreme", "Xbox Live Arcade package (the file with a long hex name, no extension)", "PPSA58410",
            [{"kind": "xbox360pkg", "ids": ["58410872"], "label": "Every Extend Extra Extreme (Xbox Live Arcade package)"}],
            patterns=("*",), min_size=1000000, source="zefie/e4-recomp-ps5",
            after=["On the PS5, open Every Extend Extra Extreme. The first start converts and compiles the game from the package on the console and keeps the result (it takes a few minutes, once)."]),
    _mobile("forgottenwarrior", "Forgotten Warrior Remastered", "FWRG00001", "youss17x/Forgotten-Warrior-PS5", kind="jar", dest="/data/ForgottenWarrior",
            note="The first launch extracts what it needs from the .jar into /data/ForgottenWarrior/data, after that you can delete the .jar."),
    _nup("starfox64", "BarrelRollPS64 (Star Fox)", "PPSA96464", "geeohgeesus/BRPS64", "/data/homebrew/PPSA96464", "Star Fox .nup (decrypted, with the 1.2.0 update: one combined .nup, or send the game and then the update)",
         after=["Open BRPS64 on the PS5. Filenames can stay as they are."]),
    _nup("mkwpitstop", "Mario Kart World: Pit Stop", "PPSA99193", "exploitizm/mkw-pit-stop", "/data/mkw", "Mario Kart World dump (1.9.0, 1.8.0 or 1.0.0): a decrypted .nup, or the folder holding exefs and romfs",
         folder=("exefs", "romfs"),
         after=["Open Pit Stop on the PS5, press Square for a dump folder (Cross for a .nup). It plays from where the files are, so leave them there."]),
    _nup("pokopia", "Pokopia PS5", "PPSA94011", "CallMeBrado/Pokopia-PS5-Recomp", "/data/homebrew/PPSA94011/game", "Decrypted dump folder holding exefs and romfs (Pokopia 2.0.1 or 3.0.0)",
         folder=("exefs", "romfs"), nup=False,
         after=["Open Pokopia on the PS5. The Expansion Pass and saves can be added later from the app's own page."]),
    dict(_simple("daytona2", "Daytona USA 2", "Arcade ROM set dayto2pe.zip and the PC release zip (for its ui folder)", "PPSA99811",
                 [{"kind": "file", "ids": ["dayto2pe.zip"], "label": "Daytona USA 2 Power Edition arcade ROM set (dayto2pe.zip)"},
                  {"kind": "file", "ids": ["daytonausa2-0.0.18-pc.zip"], "unzip": "ui", "label": "Daytona USA 2 PC release 0.0.18 (only its ui folder is sent)"}],
                 target_abs="/data/homebrew/PPSA99811/pc", patterns=("dayto2pe.zip",), min_size=1000, source="tibelchior/DaytonaUSA2-PS5",
                 after=["On the PS5, open Daytona USA 2. daytona2.zip and scud.zip are optional extra tracks: copy them into the same pc folder yourself."]),
         check=[{"label": "Daytona USA 2", "installed": [{"file": "/data/homebrew/PPSA99811/pc/dayto2pe.zip", "min": 1000}, {"extra": "/data/homebrew/PPSA99811/pc/ui"}],
                 "done": "ROM set and ui folder are in place", "todo": "needs dayto2pe.zip and the ui folder"}]),
    dict(_simple("cannonball", "CannonBall PS5 (OutRun)", "OutRun arcade ROM set (outrun.zip, sitdown/upright Rev B)", "PPSA98537",
                 [{"kind": "file", "ids": ["outrun.zip"], "unzip_all": True, "label": "OutRun arcade ROM set (outrun.zip, sent unzipped)"}],
                 target_abs="/data/homebrew/PPSA98537/roms", patterns=("epr-*", "mpr-*"), min_size=1000, need=1, source="JJBurtenshaw/CannonBall-PS5",
                 after=["On the PS5, open CannonBall. If it says a ROM file is missing, the project's docs/ROM_REQUIREMENTS lists the exact names."]), unverified="that your zip holds the file names this port expects"),
    dict(_simple("xenoblade", "Xenoblade Chronicles", "Base game NSP (uncompressed), the 2.0.0 update NSP and prod.keys", "PPSA99426",
                 [{"kind": "switch", "exts": [".nsp"], "min_gb": 3.0, "rename": "base.nsp", "label": "Xenoblade Chronicles base game (.nsp, uncompressed)"},
                  {"kind": "switch", "exts": [".nsp"], "max_gb": 3.0, "rename": "update.nsp", "label": "Xenoblade Chronicles 2.0.0 update (.nsp)"},
                  {"kind": "file", "ids": ["prod.keys"], "label": "Your Switch keys (prod.keys)"}],
                 target_abs="/data/homebrew/PPSA99426", patterns=("base.nsp", "update.nsp", "prod.keys"), min_size=1, need=3, source="KongaTime/XBC-Recomp-PS5-Port",
                 after=["On the PS5, open Xenoblade Chronicles and choose Prepare Game with Cross. XCI and NSZ do not work, only plain NSP files."]),
         unverified="which game the NSP is (told apart by size only: the base game is the big one, the update the small one)"),
    _switch("smashstation", "SmashStation Ultimate", "PPSA96505", "geeohgeesus/SmashStation-Ultimate", "/data/homebrew/PPSA96505", "01006A800016E000", "01006A800016E800", "13.0.5",
            "Smash Ultimate (.xci), the 13.0.5 update (.nsp) and your prod.keys", base_exts=(".xci", ".nsp"),
            after=["On the PS5, open SmashStation Ultimate. Optional DLC goes in its dlc folder yourself. Mods are added from inside the app."]),
    dict(_simple("lcs", "GTA: Liberty City Stories", "Android 2.4 APK with its main and patch .obb files", "PPSA99253",
                 [{"kind": "apk", "ids": ["com.rockstargames.gtalcs"], "allow_blank": True, "label": "Liberty City Stories 2.4 (Android APK)"},
                  {"kind": "file", "ids": ["main.*.obb"], "label": "Liberty City Stories main .obb"},
                  {"kind": "file", "ids": ["patch.*.obb"], "label": "Liberty City Stories patch .obb"}],
                 sub="game", patterns=("*.apk", "main.*.obb", "patch.*.obb"), min_size=1000, need=3, source="Press5elect/LCS",
                 after=["On the PS5, open Liberty City Stories. Saves are in /data/lcs."]), unverified="that your APK is the 2.4 one"),
    dict(_simple("sc2hd", "Soulcalibur II HD Online for PS5", "PS3 game package and the 01.01 update package (.pkg)", "PPSA77069",
                 [{"kind": "file", "ids": ["up0700-npub31366_00-sc2hdonlinegame1-a0101-v0100-pe.pkg"], "label": "Soulcalibur II HD 01.01 update package"},
                  {"kind": "file", "ids": ["up0700-npub31366_00-sc2hdonlinegame1*.pkg"], "rename": "game.pkg", "label": "Soulcalibur II HD game package (sent as game.pkg)"}],
                 target_abs="/data/sc2hd", patterns=("game.pkg", "*.pkg"), min_size=1000000, need=1, source="codemasterv/Soulcalibur-II-HD-PS5",
                 after=["Soulcalibur II HD installs the packages into /data/sc2hd/hdd0 on the first start (once). Extract the app's PPSA77069 contents into /data first."]), unverified="the exact update package name"),
    dict(_simple("raptor", "Raptor: Call of the Shadows", "Your DOS game files: FILE0000.GLB to FILE0004.GLB", "PPSA94002",
                 [{"kind": "file", "ids": ["file000?.glb"], "label": "Raptor game data (FILE000x.GLB)"}],
                 target_abs="/data/RaptorPS5/content", patterns=("FILE*.GLB",), min_size=10000, need=1, source="ChaDea1/RaptorPS5",
                 after=["Send each FILEnnnn.GLB you have (send this again for the next one). The app also offers the free shareware itself if you have none. Open Raptor on the PS5."]),
         unverified="that the .GLB is from the full game (the shareware has the same names)"),
    dict(_folder("yamagiq2", "Yamagi Quake II", "PPSA99007", "BlackBearRevived/ps5-yamagi-quake2", "", "pak0.pak",
                 "The baseq2 folder of your own Quake II (pak0.pak and the folders next to it)", sub="assets/baseq2",
                 after=["The app ships with the demo's pak0.pak: this replaces it, do not mix demo and retail files. Retail campaigns are not tested on the PS5 by the project. Open Yamagi Quake II."]),
         unverified="that this is the classic Quake II baseq2 (not the 2023 remaster, which the project does not test)"),
    _x360_assets("burnoutrevenge", "Burnout Revenge", "PPSA92006", "bystritskiy/xerenge-ps5", dest="/data/xerenge/game", skip=(),
                 unverified="the USA Xbox 360 release", after=["On the PS5, open Burnout Revenge. The disc's files are already in place."]),
    _x360_assets("nbajam", "NBA Jam: On Fire Edition", "PPSA91010", "elripalda/nbajam-ps5", unverified="the Xbox 360 release",
                 after=["On the PS5, open NBA Jam: On Fire Edition. Mods from nba-jam.com go in the app's Mods folder and install from its MODS page."]),
    _x360_iso("maxpayne3", "Max Payne 3 RePrescribed", "PPSA95454", "ChaosTheory1075/mp3-ps5", tid="5454086B", need=2,
              updates=[{"label": "Max Payne 3 Title Update 9", "pattern": "tu00000001", "hint": "The file tu00000001_00000000 (about 18 MB, no extension), Title Update 9."}],
              after=["On the PS5, open Max Payne 3 RePrescribed. It installs everything in install/ one at a time, then asks whether to delete the files. Send disc 1 and disc 2 one after the other."]),
    _x360_assets("ninjagaiden2", "Ninja Gaiden II (Ninja's Dawn)", "PPSA94202", "YaibaKamikaze/ninjas-dawn-ps5", sub="Game Data", check_file="Game Data/default.xex",
                 unverified="the Xbox 360 release", after=["On the PS5, open Ninja Gaiden II (Ninja's Dawn). The disc's files are already in Game Data."]),
    _x360_assets("eternalsonata", "Eternal Sonata Reprise", "PPSA99979", "hitagila/EternalSonataReprise-PS5", dest="/data/eternalsonata/360-pal",
                 unverified="the European (PAL) Xbox 360 release", after=["On the PS5, open Eternal Sonata Reprise. ShadowMountPlus only picks up new titles while no game is running."]),
    _x360_assets("budokai3", "Dragon Ball Z: Budokai 3", "PPSA93004", "elripalda/dbz-budokai3-ps5", check_file="Assets/DBZ3/yae3_xenon.xex", unverified="the Xbox 360 release"),
    _x360_assets("wweallstars", "WWE All Stars", "PPSA92111", "elripalda/wweallstars-ps5", tid="54510866",
                 update={"label": "WWE All Stars Title Update 2", "pattern": "tu00000005", "to_app": True,
                         "hint": "The file tu00000005_00000000 from your Xbox 360's Content/0000000000000000/54510866/000B0000 folder, as it is.",
                         "rule": {"file": "{app}/tu00000005_00000000", "min": 1}}),
    _x360_assets("skate3", "Skate 3", "PPSA93003", "elripalda/skate3-ps5", unverified="the Xbox 360 release",
                 update={"label": "Skate 3 Title Update 3", "pattern": "TU_12K2276",
                         "hint": "A file named TU_12K2276_... with no extension, from your Xbox 360's Content folder.",
                         "rule": {"count": "{app}/Assets", "pattern": "TU_12K2276*"}}),
    _simple("svr2008", "SmackDown vs. Raw 2008", "Xbox 360 disc image (.iso)", "PPSA92008",
            [{"kind": "xbox360", "label": "SmackDown vs. Raw 2008 (Xbox 360 disc)"}], patterns=("*.iso",), min_size=1000000000, source="elripalda/SvR2008-Recomp-PS5",
            after=["On the PS5, open SmackDown vs. Raw 2008 and press START GAME. It unpacks the disc image itself."]),
    _x360_assets("svr2007", "SmackDown vs. Raw 2007", "PPSA92007", "elripalda/svr2007-ps5", skip=("$SystemUpdate", "nxeart"), unverified="the USA/Canada release"),
    _x360_assets("svr2011", "SmackDown vs. Raw 2011", "PPSA92011", "elripalda/svr2011-ps5", skip=("$SystemUpdate", "nxeart"), sub="", check_file="default.xex"),
    _x360_assets("wwe2k14", "WWE 2K14", "PPSA92014", "elripalda/wwe2k14-ps5", unverified="the Xbox 360 release",
                 update={"label": "WWE 2K14 Title Update 1.0.3 (default.xexp)", "pattern": "default.xexp",
                         "hint": "The title update's default.xexp file (version 1.0.3), from your Xbox 360 or a title update extractor.",
                         "rule": {"file": "{app}/Assets/default.xexp", "min": 1}}),
    _x360_assets("wwe13", "WWE '13", "PPSA92013", "elripalda/wwe13-ps5", unverified="the Xbox 360 release",
                 update={"label": "WWE '13 Title Update (default.xexp)", "pattern": "default.xexp",
                         "hint": "The title update's default.xexp file (version 2.0.1.0), from your Xbox 360 or a title update extractor.",
                         "rule": {"file": "{app}/Assets/default.xexp", "min": 1}}),
    _x360_assets("nbastreet", "NBA Street Homecourt", "PPSA93007", "elripalda/nbastreet-ps5", sub="GameData", check_file="GameData/default.xex", unverified="the Xbox 360 release"),
    _x360_assets("fifastreet", "FIFA Street", "PPSA92012", "elripalda/fifastreet-ps5", sub="GameData", check_file="GameData/default.xex", unverified="the Xbox 360 release"),
    _xbox_iso("reundr", "Need for Speed: Underground", "PPSA99025", "bystritskiy/reUndr-ps5", "/data/reUndr", unpacked="/data/reUndr/game/default.xbe"),
    _xbox_iso("reundr2", "Need for Speed: Underground 2", "PPSA99027", "bystritskiy/reUndr2-ps5", "/data/nfsu2", unpacked="/data/nfsu2/game/default.xbe"),
    _xbox_iso("reking", "The Lord of the Rings: The Return of the King", "PPSA99063", "coru182/reKing", "/data/rotk", unpacked="/data/rotk/game/default.xbe"),
    _xbox_iso("resplit2", "TimeSplitters 2", "PPSA92640", "coru182/reSplit2", "/data/ts2", unpacked="/data/ts2/game/default.xbe"),
    _xbox_iso("gtasaxbox", "Grand Theft Auto: San Andreas (Xbox)", "GTASA-XBOX", "cicalooo/gtasa-ps5-recomp", "/data/gtasa", unpacked="/data/gtasa/default.xbe",
              after=["Open the game from the PS5 home screen (it needs a launcher such as ShadowMountPlus). This port needs the first USA release of the disc."]),
    _xbox_iso("oogie", "The Nightmare Before Christmas: Oogie's Revenge", "PPSA90030", "KongaTime/The-Nightmare-Before-Christmas-PS5-Port", "{app}", rename="Oogie.iso"),
    _x360_iso("crackdown", "Crackdown", "PPSA53070", "ChaosTheory1075/crackdown-ps5",
              updates=[{"label": "Crackdown Title Update 6", "pattern": "TU_16L61US", "hint": "A file named TU_16L61US_... with no extension, from your Xbox 360's Content folder."}]),
    _x360_iso("mgr", "Metal Gear Rising: Revengeance", "PPSA48080", "ChaosTheory1075/mgr-ps5",
              updates=[{"label": "Metal Gear Rising Title Update 4", "pattern": "tu00000001", "hint": "The file tu00000001_00000000 (about 66 MB), from your Xbox 360's Content folder."}]),
    _x360_iso("stranglehold", "Stranglehold", "PPSA86074", "ChaosTheory1075/sh-ps5",
              updates=[{"label": "Stranglehold Title Update 1", "pattern": "TU_16LE1UI", "hint": "A file named TU_16LE1UI_... with no extension, from your Xbox 360's Content folder."}]),
    _x360_iso("civrev", "Civilization Revolution", "PPSA20080", "ChaosTheory1075/civrev-ps5",
              updates=[{"label": "Civilization Revolution Title Update 3", "pattern": "TU_1A581V5", "hint": "A file named TU_1A581V5_... with no extension (folder 7DC1293B), from your Xbox 360's Content folder."}]),
    _x360_iso("deadspace2", "Dead Space 2", "PPSA94108", "chonzytron/Dead-Space-2-PS5",
              updates=[{"label": "Dead Space 2 Title Update 2", "pattern": "TU_12K226V", "hint": "A file named TU_12K226V_... with no extension, from your Xbox 360's Content folder."}]),
    _x360_iso("tron", "Tron: Evolution", "PPSA90120", "KongaTime/Tron-Evolution-PS5-Port", sub="dump", tid="425607ED",
              after=["On the PS5, open Tron: Evolution and choose PLAY. Leave the .iso where it is: the game reads it directly."]),
    _x360_iso("cod3", "Call of Duty 3", "PPSA90121", "KongaTime/Call-Of-Duty-3-PS5-Port", sub="dump", unverified="the USA or Europe release",
              after=["On the PS5, open Call of Duty 3 and choose PLAY. Leave the .iso where it is: the game reads it directly."]),
    _x360_iso("dantes", "Dante's Inferno", "PPSA99343", "KongaTime/Dantes-Inferno-PS5-Port", sub="dump", unverified="the Xbox 360 release",
              updates=[{"label": "Dante's Inferno Title Update 2", "pattern": "", "to_sub": "tu", "hint": "The Title Update 2 package, any file name, from your Xbox 360's Content folder."}],
              after=["On the PS5, open Dante's Inferno and choose Prepare Game, then play. Leave the .iso where it is."]),
    _x360_iso("darkness", "The Darkness", "PPSA99301", "KongaTime/The-Darkness-Recomp-PS5", sub="", unverified="the Xbox 360 release",
              after=["On the PS5, open The Darkness, pick your ISO and press X to import it. Keep the .iso until it finishes."]),
    _x360_iso("mk9", "Mortal Kombat Komplete Edition", "PPSA95290", "cptlamarca/mk9-ps5", sub="", tid="575207FD",
              after=["On the PS5, open Mortal Kombat. Pick your disc image on the install screen and press X."]),
    _x360_iso("grfs", "Ghost Recon: Future Soldier", "PPSA95210", "cptlamarca/grfs-ps5", sub="", tid="55530833",
              after=["On the PS5, open Ghost Recon: Future Soldier. Pick your disc image on the install screen and press X."]),
    _x360_iso("aot", "Army of Two: The Devil's Cartel", "PPSA95310", "cptlamarca/AOT-TDC-PS5", sub="", tid="454109AB",
              after=["On the PS5, open Army of Two. Pick your disc image on the install screen and press X."]),
    _x360_iso("tekkentag2", "Tekken Tag Tournament 2", "PPSA99536", "PrimetimeFluff/tekken-tag-tournament2-ps5", sub="", dest="/data/ttt2", rename="tekken.iso", unverified="the Xbox 360 release",
              updates=[{"label": "Tekken Tag Tournament 2 Title Update 3", "pattern": "TU_174Q22P", "hint": "A file named TU_174Q22P_... with no extension, from your Xbox 360's Content folder."}],
              after=["On the PS5, open Tekken Tag Tournament 2. Do not extract the disc image."]),
    _ps2_iso("vcsreloaded", "Grand Theft Auto: Vice City Stories Reloaded", "PPSA94010", "ModdedLonewolf/GTA-Vice-City-Stories-Reloaded-PS5", "SLUS-21590", sub="disc"),
    _ps2_iso("frequency", "FreQuency", "PPSA64010", "thesmokesession-bit/frequency-remaster", "SCUS-97125"),
    _simple("dusklight2", "Twilight Princess (Dusklight, mshivam019)", "GameCube disc, USA (GZ2E01 revision 0)", "PPSA99640",
            [{"kind": "gamecube", "ids": ["GZ2E01"], "rev": 0, "label": "Zelda: Twilight Princess (USA, revision 0)", "rename": "game.iso"}],
            patterns=("game.iso",), min_size=100000000, source="mshivam019/dusklight-ps5",
            after=["On the PS5, open Twilight Princess (Dusklight) from the home screen. It finds game.iso in its own folder."]),
    _simple("wariolandshake", "Wario Land: Shake It!", "Wii disc image, USA (RWLE01 revision 0): ISO, WBFS, CISO, RVZ, WIA or GCZ", "PPSA99427",
            [{"kind": "wii", "ids": ["RWLE01"], "rev": 0, "label": "Wario Land: Shake It! (USA, revision 0)"}],
            sub="roms", patterns=("*.iso", "*.wbfs", "*.ciso", "*.rvz", "*.wia", "*.gcz"), min_size=100000000, source="KongaTime/Wario-Land-Shake-It-PS5",
            after=["On the PS5, open Wario Land: Shake It!. The first start extracts and checks your disc, which takes a while."]),
    _simple("smg2faceship", "Super Mario Galaxy 2 (FaceShip)", "Wii disc image, USA (SB4E01), as a .rvz file", "PPSA96402",
            [{"kind": "wii", "ids": ["SB4E01"], "exts": [".rvz"], "label": "Super Mario Galaxy 2 (USA, .rvz)"}],
            target_abs="/data/faceship", patterns=("*.rvz",), min_size=100000000, source="ayanemran/faceship-ps5",
            after=["On the PS5, open FaceShip. HD texture packs, if you have one, go in /data/faceship/hd/pack."]),
    _x360_iso("asurawrath", "Asura's Wrath", "PPSA43817", "Blue-Xan/asuras-wrath-ps5", sub="", dest="/data/asura/install", tid="43430817",
              after=["On the PS5, open Asura's Wrath. DLC packages go in the same folder; open Content to add them later."]),
    _x360_iso("project8", "Tony Hawk's Project 8", "PPSA90608", "bloohunnits/project8-ps5", sub="", dest="/data/project8", unverified="the USA or Europe release",
              after=["On the PS5, open Tony Hawk's Project 8. Leave the .iso where it is: the game plays from it."]),
    _x360_iso("tna", "TNA iMPACT! Reloaded", "PPSA94007", "kamb205/TNA-iMPACT-Reloaded-PS5", sub="", unverified="the Xbox 360 release",
              after=["On the PS5, open TNA iMPACT! Reloaded. It finds the .iso in its own folder and reads it in place."]),
    _x360_iso("ghwor", "Guitar Hero: Warriors of Rock", "PPSA98683", "gangouskhan/GHWoR-PS5", sub="", dest="/data/ghwor/isos", unverified="the Xbox 360 release",
              after=["On the PS5, open Guitar Hero: Warriors of Rock and run Disc Setup. Optional extra discs go in the same folder."]),
    _simple("policenauts", "Policenauts", "Japanese PlayStation discs, both (.bin)", "PPSA77066",
            [{"kind": "ps1", "ids": ["SLPS-00215"], "label": "Policenauts disc 1 (SLPS-00215)", "rename": "disc1.bin"},
             {"kind": "ps1", "id_prefix": "SLPS-", "size": 613822608, "label": "Policenauts disc 2 (SLPS-00216)", "rename": "disc2.bin"}],
            target_abs="/data/policenauts/disc", patterns=("disc1.bin", "disc2.bin"), min_size=100000000, need=2, source="codemasterv/Policenauts-PS5-PPSA77066",
            after=["On the PS5, open Policenauts. The first start writes the .cue files next to your discs."]),
    _simple("chronocross", "Chrono Cross", "Both USA PlayStation discs (.bin)", "PPSA64109",
            [{"kind": "ps1", "ids": ["SLUS-01041"], "label": "Chrono Cross disc 1 (SLUS-01041)", "rename": "Chrono Cross (USA) (Disc 1).bin", "cue": "Chrono Cross (USA) (Disc 1).cue"},
             {"kind": "ps1", "ids": ["SLUS-01080"], "label": "Chrono Cross disc 2 (SLUS-01080)", "rename": "Chrono Cross (USA) (Disc 2).bin", "cue": "Chrono Cross (USA) (Disc 2).cue"}],
            target_abs="/data/cc", patterns=("Chrono Cross (USA) (Disc 1).bin", "Chrono Cross (USA) (Disc 2).bin"), min_size=100000000, need=2,
            source="savageforengland-hue/Chrono-Cross-PS5",
            after=["On the PS5, rescan your mounter and open Chrono Cross v1.1. It reads both discs from /data/cc. This package needs kstuff, OnionHEN and ShadowMount+."]),
    _simple("ico", "ICO", "PlayStation 2 disc image (.iso), any retail region", "PPSA99031",
            [{"kind": "ps2", "ids": [sn], "label": "ICO (%s)" % rg, "rename": "Ico_%s.iso" % nm}
             for sn, rg, nm in (("SCUS-97113", "North America", "USA"), ("SCES-50760", "Europe", "PAL"), ("SCPS-11003", "Japan", "JPN"),
                                ("SCPS-56001", "Korea", "KOR"), ("SCPS-55001", "Asia", "CN"))],
            target_abs="/data/ico/PPSA99031", patterns=("Ico_*.iso",), min_size=100000000, source="bystritskiy/ico-ps5",
            after=["On the PS5, open ICO. The first start checks your disc and copies the game's files, which takes a few minutes. After that you can delete the .iso."]),
    _simple("secondcoat", "Second Coat: London (The Getaway)", "PlayStation 2 disc image (.iso), USA or Europe", "PPSA99020",
            [{"kind": "ps2", "ids": ["SCUS-97133"], "label": "The Getaway (USA)", "rename": "game.iso"},
             {"kind": "ps2", "ids": ["SCES-51159"], "label": "The Getaway (Europe, version 2.03 or 3.00)", "rename": "game.iso"}],
            target_abs="/data/secondcoatlondon", patterns=("game.iso",), min_size=100000000, source="SecondCoat/second-coat-london",
            after=["On the PS5, open Second Coat: London. Its launcher checks the disc. HD textures come from the launcher's Mods page."]),
    _simple("parasiteeve", "Parasite Eve", "Both USA PlayStation discs (.bin)", "PPSA77022",
            [{"kind": "ps1", "ids": ["SLUS-00662"], "label": "Parasite Eve disc 1 (SLUS-00662)", "rename": "disc1.bin"},
             {"kind": "ps1", "ids": ["SLUS-00668"], "label": "Parasite Eve disc 2 (SLUS-00668)", "rename": "disc2.bin"}],
            sub="parasite-eve-data/discs", patterns=("disc1.bin", "disc2.bin"), min_size=100000000, need=2, source="GUMMIBRI/parasite-eve-ps5",
            after=["On the PS5, open Parasite Eve. Press L3 + R3 for its settings."]),
    _simple("lod", "The Legend of Dragoon", "All four USA PlayStation discs (.bin)", "PPSA77067",
            [{"kind": "ps1", "ids": [sn], "label": "Legend of Dragoon disc %d (%s)" % (n, sn), "rename": "disc%d.bin" % n}
             for n, sn in ((1, "SCUS-94491"), (2, "SCUS-94584"), (3, "SCUS-94585"), (4, "SCUS-94586"))],
            target_abs="/data/lod/disc", patterns=("disc1.bin", "disc2.bin", "disc3.bin", "disc4.bin"), min_size=100000000, need=4,
            source="codemasterv/The_Legend_of_Dragoon_PS5_Recomp",
            after=["On the PS5, open The Legend of Dragoon. The first start writes the .cue files next to your discs."]),
    _simple("geometrywars2", "Geometry Wars: Retro Evolved 2", "Xbox Live Arcade package (the file with a long hex name, no extension)", "PPSA99322",
            [{"kind": "xbox360pkg", "ids": ["584108FF"], "label": "Geometry Wars: Retro Evolved 2 (Xbox Live Arcade package)"}],
            sub="dump", patterns=("*",), min_size=1000000, source="griches/PS5_GeometryWars2",
            after=["On the PS5, open Geometry Wars 2. The first start makes the game's data from your package, about half a minute, once. After that you can delete the package."]),
    _simple("ffta", "Final Fantasy Tactics Advance", "Game Boy Advance ROM (.gba), USA or Europe", "PPSA98512",
            [{"kind": "gba", "ids": ["AFXE", "AFXP"], "label": "Final Fantasy Tactics Advance (GBA ROM)"}],
            target_abs="/data/FFTARecomp", patterns=("*.gba",), min_size=1000000, source="darkxex/FFTARecomp-PS5",
            after=["On the PS5, open Final Fantasy Tactics Advance. It starts by itself once it finds the ROM."]),
    _simple("kidicarus", "Kid Icarus: Uprising", "Decrypted USA Nintendo 3DS image (.3ds)", "PPSA99423",
            [{"kind": "3ds", "ids": ["0004000000030100"], "decrypted": True, "label": "Kid Icarus: Uprising (decrypted USA .3ds)"}],
            patterns=("*.3ds",), min_size=100000000, source="KongaTime/Kid-Icarus-Uprising-PS5-Port",
            after=["On the PS5, open Kid Icarus: Uprising. Keep exactly one .3ds in the app folder."]),
    _simple("mhfu", "Monster Hunter Freedom Unite (Pokke Hunters Forever)", "PSP disc image (.iso), USA or Europe, version 1", "PPSA91213",
            [{"kind": "psp", "ids": ["ULUS10391", "ULES01213"], "label": "Monster Hunter Freedom Unite (PSP disc)"}],
            target_abs="/data/mhforever/games", patterns=("*.iso",), min_size=100000000, source="Stormy-Dev/pokke-hunters-forever-ps5",
            after=["On the PS5, open Pokke Hunters Forever. The first start checks the disc and translates the game on the console, which takes a few seconds."]),
    _x360_iso("spidermaneot", "Spider-Man: Edge of Time", "PPSA99300", "KongaTime/Spider-Man-Edge-Of-Time-PS5", sub="",
              after=["On the PS5, open Spider-Man: Edge of Time. The game installs itself from your ISO, with a progress screen. DLC, if you have it, goes in a folder named dlc in the app folder."],
              unverified="the Xbox 360 release"),
    _simple("legaia", "Legend of Legaia", "PlayStation disc (.bin), USA", "PPSA77068",
            [{"kind": "ps1", "id_prefix": "SCUS-", "label": "Legend of Legaia (USA)", "rename": "disc1.bin"}],
            target_abs="/data/legaia/disc", patterns=("disc1.bin",), min_size=100000000, source="codemasterv/Legend-of-Legaia-PS5-Recomp",
            after=["On the PS5, open Legend of Legaia. The first start writes the .cue file next to your disc."]),
    _rom64("rush2", "Rush 2 Recompiled", "PPSA69423", "01b0a31b1accc18061e8c85f6c5edf0dbd79f097", "Rush 2.z64", "Marice/rush2-ps5"),
    _rom64("waverace64", "Wave Race 64: Recompiled", "PPSA69424", "508dfc2d4caa42b6f6de5263d0aed5e44ac7966a", "Wave Race 64.z64", "Marice/wave-race-64-ps5"),
    _rom64("dk64", "DK64 Rekongpiled", "PPSA64064", "cf806ff2603640a748fca5026ded28802f1f4a50", "Donkey Kong 64.z64", "Samclay8/DK64-Rekongpiled-PS5"),
    _rom64("conker", "Conker's Bad Fur Day", "PPSA64065", "4cbadd3c4e0729dec46af64ad018050eada4f47a", "Conker.z64", "Samclay8/CBFD-Recompiled-PS5"),
    _rom64("conker2", "Conker's Bad Fur Day Recompiled", "PPSA92064", "4cbadd3c4e0729dec46af64ad018050eada4f47a", "Conker.z64", "DevOldSchool/conkers-bfd-recomp-ps"),
    _rom64("sm64coop", "Super Mario 64 Co-op (sm64coopdx)", "PPSA99643", "9bef1128717f958171a4afac3ed78ee2bb4e86ce", "baserom.us.z64", "KongaTime/SM64CoopDX-PS5-Edition", sub="user",
           after=["On the PS5, open sm64coopdx. It needs the unmodified US ROM and reads its data from it."], label="Super Mario 64 ROM (USA)"),
    _simple("animalcrossing", "Animal Crossing", "GameCube disc, USA (GAFE01) revision 0", "PPSA99660",
            [{"kind": "gamecube", "ids": ["GAFE01"], "rev": 0, "label": "Animal Crossing (USA, rev 0)", "rename": "game.iso"}],
            sub="data/rom", patterns=("*.iso",), min_size=100000000, source="mshivam019/ac-ps5",
            after=["On the PS5, open Animal Crossing from the home screen."]),
    _simple("prosperowake", "ProsperoWake (Wind Waker)", "GameCube disc, USA or Europe, revision 0", "PPSA99380",
            [{"kind": "gamecube", "ids": ["GZLE01", "GZLP01"], "rev": 0, "label": "The Wind Waker (USA or Europe, rev 0)"}],
            patterns=("*.iso", "*.gcm", "*.ciso"), min_size=100000000, source="mgoodings/ProsperoWake",
            after=["On the PS5, open the app. The first start prepares the game's graphics, which takes a few minutes."]),
    _simple("twinsnakes", "Metal Gear Solid: The Twin Snakes", "GameCube discs 1 and 2, USA", "PPSA42069",
            [{"kind": "gamecube", "id_prefix": "GGSE", "discno": 0, "label": "The Twin Snakes, disc 1 (USA)"},
             {"kind": "gamecube", "id_prefix": "GGSE", "discno": 1, "label": "The Twin Snakes, disc 2 (USA)"}],
            sub="twin-snakes", patterns=("*.iso", "*.gcm"), min_size=100000000, need=2, source="codemasterv/MGS-TwinSnakes-PS5",
            after=["Send disc 1 and disc 2 one after the other. On the PS5, open the game: it reads the disc number from each image and swaps discs for you."]),
]

for _g in GAMES:
    if _g["id"] == "ico":  # after the first start the game keeps its own archive and the image can be deleted
        _g["check"][0]["installed"] = [{"any_of": [_g["check"][0]["installed"][0], {"file": "/data/ico/PPSA99031/ico.o2r", "min": 1000000}]}]
    if _g["id"] == "parasiteeve2":
        _g["unverified"] = "a USA disc (the serial numbers SLUS-01042 and SLUS-01055 came from memory)"
    if _g["id"] in ("ut3", "worldofpadman"):
        _g["unverified"] = "this exact folder or package (the marker file name came from the project's page, not a real copy)"
    if _g["id"] in ("dusklight", "windwaker"):  # what the project's README says its disc reader takes
        _fm = [".iso", ".ciso"] if _g["id"] == "dusklight" else [".iso", ".gcm", ".ciso"]
        for _d in _g["discs"]:
            _d["exts"] = _fm
            _g["formats"] = " or ".join(_fm)
    if _g["id"] == "goldeneye":
        _g["unverified"] = "this GoldenEye ROM (it is recognised by its game code NGEE only)"
    if _g["id"] == "eeee":  # the package lands next to eboot.bin, so "sent" is anything in the app folder besides what ships there
        _g["check"][0]["installed"] = [{"extra": "{app}", "ignore": ["eboot.bin", "sce_sys", "sce_module", "music", "userdata", "assets", "license", "license.txt", "readme.md", "notice", "notice.txt"]}]
    if _g["id"] in ("a2racer", "mcm2", "sf3"):
        _g["unverified"] = "this exact image (it is recognised by its disc label and file name only)"
    if _g["id"] == "legaia":
        _g["unverified"] = "a USA disc (its instructions give no serial number)"
from . import disc as _discmod
_discmod.ARCADE_ZIPS = {i for _g in GAMES for _d in _g["discs"] if _d["kind"] == "file" for i in _d.get("ids", []) if i.endswith(".zip")}
_discmod.KNOWN_SWITCH.update({"01007EF00011E000": "Breath of the Wild", "01007EF00011E800": "Breath of the Wild update", "0100000000010000": "Super Mario Odyssey", "0100000000010800": "Super Mario Odyssey update", "010093801237C000": "Metroid Dread", "010093801237C800": "Metroid Dread update"})
_discmod.FILE_GLOBS = {i for _g in GAMES for _d in _g["discs"] if _d["kind"] == "file" for i in _d.get("ids", []) if "*" in i}
_discmod.FILE_NAMES = {i for _g in GAMES for _d in _g["discs"] if _d["kind"] == "file" for i in _d.get("ids", []) if i.endswith((".bin", ".cue", ".keys", ".pkg")) and "*" not in i}
_discmod.MARKERS = {m for _g in GAMES for _d in _g["discs"] for m in _d.get("markers", [])} - {"pak0.pak"} | {"ps3_disc.sfb"}  # pak0.pak also names Quake 1 / Quake 3 files, which must not be taken for a folder
_discmod.APK_PACKAGES = {i for _g in GAMES for _d in _g["discs"] if _d["kind"] == "apk" for i in _d.get("ids", [])}
BY_ID = {g["id"]: g for g in GAMES}


def disc_matches(d, disc):
    """True if the identified image fits this one disc entry of a recipe."""
    if d["kind"] != disc.get("kind"):
        return False
    if d.get("ids") and disc.get("id") not in d["ids"] and not (d.get("allow_blank") and not disc.get("id")):
        return False
    if d.get("id_prefix") and not str(disc.get("id", "")).startswith(d["id_prefix"]):
        return False
    if "discno" in d and disc.get("discno") != d["discno"]:
        return False
    if d.get("md5s") and disc.get("md5") not in d["md5s"]:
        return False
    if d.get("n64codes") and disc.get("n64code") not in d["n64codes"]:
        return False
    if "rev" in d and disc.get("rev") != d["rev"]:
        return False
    if d.get("sha1s") and disc.get("sha1") not in d["sha1s"]:
        return False
    if d.get("sha256s") and disc.get("sha256") not in d["sha256s"]:
        return False
    if d.get("size") and abs(disc.get("size", 0) - d["size"]) > 4 << 20:
        return False
    if d.get("markers") and not all(m in disc.get("entries", []) for m in d["markers"]):
        return False
    if d.get("decrypted") and not disc.get("decrypted"):
        return False
    if d.get("crc32s") and disc.get("crc32") not in d["crc32s"]:
        return False
    if d.get("titles"):
        flat = re.sub(r"[^A-Z0-9]", "", str(disc.get("title", "")).upper())
        if not any(t in flat for t in d["titles"]):
            return False
    if d.get("regions") and disc.get("system") != "chd" and not any(r in str(disc.get("region", "")) for r in d["regions"]):
        return False
    if d.get("min_gb") and disc.get("size", 0) < d["min_gb"] * 1e9:
        return False
    if d.get("max_gb") and disc.get("size", 0) > d["max_gb"] * 1e9:
        return False
    if d.get("exts") and not str(disc.get("name", "")).lower().endswith(tuple(d["exts"])):
        return False
    return True


def format_problem(game, disc):
    """If this image is the right game but in a file format the recomp cannot read: the formats it does take, else None."""
    for d in game["discs"]:
        if d.get("exts") and disc_matches({k: v for k, v in d.items() if k != "exts"}, disc):
            return list(d["exts"])
    return None


def match_disc(game, disc):
    """Which of the game's discs this identified image is, or None."""
    return next((d for d in game["discs"] if disc_matches(d, disc)), None)


def extras_of(game, d):
    """The extra files (title updates and so on) that go with one disc entry."""
    ex, seen = [], set()
    for k in list(d.get("ids") or []) + ["*"]:
        for e in game.get("extras", {}).get(k, []):
            if e["label"] not in seen:
                seen.add(e["label"]); ex.append(e)
    return ex


def extras_for(game, disc):
    ex = game.get("extras", {})
    return list(ex.get(disc.get("id"), [])) + list(ex.get("*", []))
