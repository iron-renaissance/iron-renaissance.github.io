# Progress and roadmap
## Available now
A playable solo match in `game/`: Conquest against a rival kingdom and Survival against waves, reached through the menu (New Game, mode, Begin Battle). The standalone menu prototype still opens on its own at prototype/Iron-Renaissance.html. You can also fight a friend over the relay, with a room code. There is no online leaderboard.

## Next milestones
1. Play several full matches by hand and tune balance. Current costs, health and rival timings are a first pass.
2. Test on a real school Chromebook. Every measurement so far comes from a busy Mac.
3. Review the models listed under known limits in ASSETS.md.
4. Decide on the proposals in DECISIONS.md.

## Session log
Append date, changes, tests, results, blockers, commands and the next action after each session.

### December 21, 2026 — Phase 1 complete

Local Git on main, no remote. Verified all 55 handoff files against the ZIP before recording this entry. The separate design document only differs in a historical archive link. The existing menu remains standalone. The separate game directory contains an empty, resizable PixiJS canvas and setup tests only.

- Tested with Node 26.8.1, npm 11.19.0, Git 2.54.0 and Google Chrome 159.0.8154.113 on macOS. The lockfile pins PixiJS 8.24.0, Vite 8.4.5, TypeScript 7.1.2 and Playwright 1.66.1.
- Type checking, production build and all eight Playwright tests passed. Chrome ran at 1366×768 and 1920×1080. Covered WebGL and resizing, menu controls, keyboard navigation, empty Continue, Survival on Twin Lakes, Conquest on Stone Pass, both loading previews, Save Setup, reload, Continue and Load Game. No browser console errors or uncaught page errors. Reviewed the home and loading screenshots. The initial test used the wrong selector for Main Menu. The corrected test uses the button label.
- Both local Vite servers started successfully and were stopped. Chrome reported 117,212 bytes transferred by the time the blank canvas appeared in one local production preview. No gameplay, frame-rate, school hardware or network benchmarks yet.
- Blender was not found on PATH or in the standard application folders. No asset work, uploads, publishing or ForgeGUI usage.
- Paused for the owner's review before any gameplay work.

#### Local commands

Run from the project root with Node, npm and Google Chrome installed.

```sh
open prototype/Iron-Renaissance.html
cd game
npm ci           # Only needed to restore dependencies on a fresh checkout
npm run check    # Type check, build, then run all tests on loopback port 4173
npm run dev      # Empty canvas at http://127.0.0.1:5173/
```

Stop the server with Control-C. To inspect the built canvas, run `npm run build && npm run preview` in game and visit http://127.0.0.1:4173/. Test screenshots are local in game/test-results/.

### December 22, 2026 — Playable battle

**Rules** (`game/src/game/sim.ts`, `data.ts`): fixed 20 steps a second, no drawing code, saves as plain data. Villagers gather, build and repair. Miners walk into the mine, dig out of sight and come out loaded. Builders hammer, walk round the site and haul timber or stone. Buildings have four construction phases and can be destroyed during any of them. The King can shelter in the hall, Royal Lodge, Royal Keep, Royal Guard Hall or Hill Castle. Royal wagons, barges, balloons and aerial screws carry people. War galleys, fire kites, ornithopters and airships fight. Tunnel Works dig a hidden passage of up to 110 m. People on foot vanish under trees until they fight or an enemy comes close.

**Darkness** applies to both sides. The rival only knows what its own people have seen, and sends a scout to find the player's town. Places seen before stay on the map but dim when nobody is there.

**Interface**: every building button has a purpose icon and a popup with its use, cost and numbers. Pointing at anything on the battlefield names it. Unclaimed deposits are marked on the ground and the minimap.

**Build list** (`sidebar.ts`): always on the right, with tabs for buildings, soldiers, machines, ships and flyers. Each building lists the people, machines and upgrades it unlocks. Each unit shows where it is made and what it still needs ("Needs Stables", "Unlocks at level 3"). Units can be ordered without selecting a building, and the least busy workshop takes the order.

**Levels and content**: five kingdom levels that cost resources, shown on one page. There are no building or queue limits; houses set the population. Added 13 soldiers and engines, 8 ships, flyers and wagons, and 9 buildings.

**Tutorial** (`tutorial.ts`): 13 guided steps from War Academy, playable from start to finish.

**Music** (`music.ts`): original score made in code, with plucked strings, horns, pipe and war drums. It speeds up in battle. Checked by measurement only, not by ear.

**Rival**: moves workers off resources it has plenty of. On Normal it reached level 2 at 6 to 7 minutes and level 3 at about 13 on Arno Vale and Twin Lakes.

**Fixed while testing**: an empty map picture that stopped Twin Lakes from loading, almost no room for farms among trees (builders now fell them), soldiers snagging on river corners, music stopping on an invalid note, slow rival site searches.

#### Commands

```sh
cd game
npm run dev                                   # Game at http://127.0.0.1:5173/
npm run check                                 # Types, build, then browser tests
node tests/sim/rules.ts                       # Focused rule checks, under a minute
node tests/sim/play.ts Conquest 9             # Scripted match without a screen: mode, minutes, difficulty, map
```

Art, from `art/blender/scripts` (`FACTION=crimson` for the rival, `RESUME=1` skips finished sheets, `SPP` sets quality):

```sh
BL=/Applications/Blender.app/Contents/MacOS/Blender
RESUME=1 SPP=12 $BL -b --factory-startup -P sprites.py -- units builds icons craft siege air extra beasts phases
$BL -b --factory-startup -P pack.py           # Writes game/public/art
```

#### Results
- Rule checks pass. All 9 browser tests pass at 1366×768 and at 1920×1080, including the full tutorial, the build list, saving and loading. The three tutorial tests were rerun at 1366×768 after the last interface change.
- Script size is 477 kB (160 kB compressed). Twin Lakes started in 3.0 s from a local server.
- Survival frame times: median 16.7 ms. The slowest 5% were 33.4 ms at 1366×768 and 16.7 ms at 1920×1080, on a Mac that was also rendering. No school Chromebook has been tested.
- Still rendering when this was written: walls, siege engines, ships, flyers, some newer soldiers and buildings, and the construction phases. Land units and most buildings use stand-ins until then. Ships, flyers and walls have none, so those need checking in play once packed.
- Not yet checked: a full match played by hand, and how the music sounds.

#### Later on December 22: King, animals, cleaner screen, faces
- King's health, purse, forest escape and capture; huntable animals; cleaner layout from 424 px wide up; popups in front of all panels; right-click or two-finger click puts away a picked building; narrow-window main menu; new portraits; blue ships and flyers have final art.
- Checks: rule checks pass. At 1366x768 the 4 tutorial and interface tests and the 6 battle and setup tests pass. The 1920x1080 run has not been repeated since these changes.
- Three mountain maps (Highcrown Vales, Serpent Canyon, Storm Coast) are designed but not rendered. The menu hides them until `map_<name>.json` exists. Their three tests in `battle.spec.ts` fail until then.
- Still to render or pack: siege engines, some newer soldiers and buildings, construction phases, red ships and flyers. `sprites.py` renders, `pack.py` packs (one at a time).
- Next: play the new maps, check phases, collapse, cannon and ships by eye, rerun every test at both sizes.

#### December 23: faster income and admin panel
- Income raised (see DECISIONS). Admin panel: the ` key, or Battle Menu, then Admin; code 0. Type `gold 5000`, `all 1000`, `set wood 300`, `purse 500`, `level 5`, `spawn knight 10`, `heal`, `clear`, or a switch: `money`, `fast`, `people`, `safe`, `map`.
- Checks: `cd game && node tests/sim/rules.ts` passes, including new admin and tax rules. The panel was opened by keyboard and used in a live match at 1366x768 with no console errors.
- All 26 browser tests pass (13 each at 1366x768 and 1920x1080, `npx vite build && npx playwright test`), including the tutorial, saves and the three mountain maps. Median frame time 16.7 ms, slowest 5% 16.7 ms at 1920x1080 but 50.1 ms at 1366x768 (recheck once rendering stops), on a Mac that was also rendering. No school Chromebook tested.
- Broken-down town halls with simulated fire and smoke are packed and seen in a match. Other broken buildings, torn flyers, new people, red buildings and maps are still rendering.
- Explored land now stays open and bright. Checked in a live match at 1366x768: a soldier was right-clicked into the dark, the place opened, and it stayed open after they left; no console errors. Rule checks pass. The 26 browser tests were run before this change.

#### December 24, evening: guard, blocked message, secret passages, new maps
- Guard (G) for every soldier; "Everything is blocked" message with the wall marked; closed gaps where walls meet; secret tunnels for both sides; passages from Keeps and Hill Castles.
- One group of rule checks alone: `cd game && ONLY=slip node tests/sim/rules.ts 0`. The new rules were also seen in the running game at 1366x768.
- 15 new maps are designed. Four Rivers is drawn. The others stay out of the menu until their picture and `map_<name>.json` exist.

#### December 24, late: Story Mode mission 1 and swimming (branch `story-mode`)
- Story engine (`story.ts`, `storyui.ts`), mission 1 (`missions/1-burning-town.ts`), story map, goals, clock, speech, hints, medals, checkpoint at the river, night with fires and torches.
- Bridge on Arno Valley is whole again: moving water no longer covers the planks. Swimming for light people (`Grid.find` with `swim`).
- Commands: `cd game && node tests/sim/story.ts` (story rules); `node tests/sim/story.ts all north` (one way out on every level); `ONLY=swim: node tests/sim/rules.ts 0`; `npx playwright test tests/story.spec` (write `.spec`, because "story" alone also matches the folder name).
- Scripts won mission 1 by all four ways on Easy and Normal. On Hard the bridge and the north ford lost with a careless script; the cellar and the south ford won. Nobody has played it by hand yet.
- Every measurement comes from a very busy Mac, not a school Chromebook.
- December 25: the owner's painted faces, icons, story map and mission 1 painting are in the game. Swimming has its own pictures (front crawl, treading water), seen by day and night in the running game.
- December 25: combined with the public version (mouse controls, Zahran's palace, website). GitHub serves the repository as it is, so the website copy must be rebuilt with `node ../tools/web/build.mjs` before a push.
- December 25: Story Mode with mission 1 is online. Rule and story checks pass. Browser failures seen that day came from an overloaded Mac (30 s limits, a 12 s smoke cloud looked for after a slow screenshot); each passed when repeated.
- If git hangs: iCloud has moved files of `.git` off the Mac. `find .git -flags +dataless -type f`, then read them with `cat`.
- December 25: mouse controls finished (drag selects, Shift + drag adds, double-click + hold + drag or the right button moves the view); help texts now describe them; the story map shows only mission 1. 273 rule checks pass. Browser tests pass at both sizes, except that the build list test at 1920x1080 went over its 60 s limit in two of three runs on a very overloaded Mac (load above 100 on 8 cores) after its last picture was taken. Repeat it on a quiet Mac.
- Vite's preview refuses to start while another one runs. Serve `game/dist` with any small server and set `GAME_URL` for the tests.

#### December 25, evening: 13 maps, red buildings, armies that search on
- All 13 remaining maps are in the menu: Twin Isles, Harbour Bay, Three Roads, Green Plains, The Narrows, Hundred Ponds, Giant's Ring, Old Forest, Winding River, Giant's Teeth, Great Lake, The Fjords and the redrawn Four Rivers. `unfinished: true` in `data.ts` keeps a map out of the menu. The map list uses `card_<name>.webp`, made by `node tools/maps/cards.mjs`.
- `node tools/maps/check.mjs`: both towns get nearly the same land, trees and deposits on every map. Gold on islands (Twin Isles, Harbour Bay, Great Lake) can only be reached by ship, on purpose.
- `cd game && MARCH=1 node tests/sim/play.ts Conquest 16 Normal <map file>`: one battle on each map, both sides fought. It showed rival soldiers standing about for over a minute after they found nobody where their King had guessed. They now take the nearest building he knows of or search on; fewer than four walk home; on Beginner they still rest. Three rule checks: `ONLY='found nobody search' node tests/sim/rules.ts 0`.
- Single steps of the simulation took up to 0.5 s, twice 1.5 to 2 s, on a busy Mac. That is A10 on the to-do sheet and still open.
- 300 rule checks, the story checks and all 106 browser tests pass. The tests ran against `npx vite --port 5410` with `GAME_URL=http://127.0.0.1:5410`, which needs no built copy on a full disk.

#### December 25, late: short freezes gone, soldiers no longer wait at mines
- Cause of the freezes: soldiers sent onto a building looked for a way to a spot inside it, found none, and searched the whole map twice, each of them. The same 11-minute battle on Green Plains: worst step 5182 ms before, 12 ms after; 71 s of computing before, about 1 s after (part of that is a calmer Mac). Now such a goal means "up to that building", a long search asks once whether its goal can be reached (`Grid.nearest`), and costly searches use up more of each step's allowance.
- Soldiers without bows no longer wait outside a quarry for the miner inside. They strike the quarry.
- Checks: `ONLY='costs little'` and `ONLY='cannot be reached with' node tests/sim/rules.ts 0`. Ten 20-minute battles on five maps: nobody stuck.
- **Git and iCloud:** with a full disk, iCloud moves files of `~/Desktop/Iron Renaissance/.git` off the Mac faster than they can be read back, and git hangs. A complete copy of that folder now lies outside iCloud in `~/iron-renaissance-git`. Use it with `git --git-dir="$HOME/iron-renaissance-git" --work-tree=<folder>`.

#### December 25, night: equal powers, new crate, sharp rock on all maps
- **Powers were not equal.** `node tests/sim/powers.ts 48 <kingdom>` lets a King's usual army fight the same army without the power, sides swapped, and finds how many more soldiers make it even. Before: Jinhai 21%, Norhald 4%, Astravale and Zahran 3%, Solmere and Valmora about 1%. After: Valmora 5.4%, Astravale 5.0%, Zahran 4.9%, Jinhai 4.6%, Norhald 3.7%, Solmere 3.4%. The last two are lower on purpose, because they also build or train faster. What that is worth was not measured.
- **Bug fixed:** Valmora's spearmen never got their extra health. The rules file spearmen under infantry, so `hp_pike` was read by nobody.
- **Supply crate** drawn again (`supplies` in `loot.py`; `sprites.py -- supplies`, then `pack.py -- add:land:a_supplies`).
- **Rock:** `tools/maps/rock.mjs` was run on the 8 older maps too.

#### December 25, late night: Story off the menu, weather and night, heroes
- Story Mode has no button any more, neither on the home page nor on the New Game page. `/?story` brings both back.
- **Weather and night** (`weather.ts`) and **heroes** are new switches. Checks: `ONLY='the same sky'` and `ONLY='one general a side' node tests/sim/rules.ts 0`. A battle by script with switches: `SETUP='{"heroes":true,"weather":true}' MARCH=1 node tests/sim/play.ts Conquest 15 Normal arno`.
- **Bug fixed:** an extra rule that was switched on turned into an empty box as soon as the mouse left it.
- Browser tests now run on the finished website copy, so work can go on meanwhile: build, serve the repository folder, `GAME_URL=http://127.0.0.1:5411 npx playwright test --project=laptop`.
- **How to Play** is a full guide now (40 lessons). Check: `ONLY='names every single' node tests/sim/rules.ts 0`. What's New was out of date and has been written again.

#### December 25: playing with a friend, first part (not in the menu yet)
- `node tests/sim/duel.ts 7 arno cut` plays two players over the relay without a screen. Other ways: `plain`, `web` (live lines blocked), `cheat`, `split`. All pass; up to 9,600 steps compared, same to the last soldier.
- Relay on this computer: `node server/local.ts 5420`. On the server: `server/worker.ts` with `server/wrangler.toml` (online since December 25).

#### December 25, night: peace first, New Game in sections, Friend page
- **Peace:** `World.peace`. Check: `ONLY='during the peace' node tests/sim/rules.ts 0`. With a friend: `PREP=2 node tests/sim/duel.ts 7 bay web`.
- **New Game** has five sections. Tests press settings through `tests/press.ts`.
- **Bug fixed:** map pictures scrolled out of the list lay unseen over the section buttons and took the clicks (Chrome, because of the shadow on the window). A test now checks that nothing lies over the buttons.
- **Friend page** and the second player's view are built. `HOME` in `friend.ts` holds the server's address; empty means no Friend button. To try it without the server: `node server/local.ts 5420`, then open `/?relay=http://127.0.0.1:5420` in two windows. `tests/friend.spec.ts` does this by itself, also with live lines blocked.
- **Rain** has a sound. Nobody has listened to it yet.
- **Keeping away:** during the peace nobody comes within 75 m of the other hall. The rival's first attack still comes 1 to 2 minutes after the horn.
- **Git:** the bookmark of this work folder in the Desktop `.git/worktrees` vanished on December 25 at 20:20 (cause unknown). Commits and uploads now happen in `~/iron-renaissance-git`, branch `upload`, with the GitHub noreply address. On December 25 the whole public history was rebuilt without private names, addresses and folder paths. Never push the Desktop repository to GitHub: it still holds the old versions.
- Not done: a battle between two real computers, and playing the peace by hand.

## Smarter computer, December 25, 2026
- New in `sim.ts`: `wishes`, `study`, `deals`, `helpers`, `harbour`, `rampart`, `caution`, `weakSide`, `embark`, `voyage`, `sail`, `fit`, `grow`. Levels in `data.ts`: `DIFF`, `ADAPT`, `blend`, `rate`.
- Measured: on Arno Valley every level beat the one below it from both sides of the map after 18 minutes; with equal goods the cleverest beat the simplest on Twin Lakes, both sides. One battle seed each, so this shows the order and not exact odds.
- Fixed on the way: the horn (retreat) sent the second player's soldiers to the first player's hospital.
- Checks: `node tests/sim/rules.ts` (8 groups), `node tests/sim/story.ts`, `node tests/sim/duel.ts 4 arno plain`.

### December 26, 2026: endless Survival, bosses, playable tutorial, new menu pages
- Built: the journey (`trek.ts`), bosses (`lords.ts`), the tutorial (`tutorial.ts`), sliding buildings, new insides of the menu pages.
- Found and fixed by letting a script player travel for an hour: a cannon or catapult could never hurt a farm, because shots landed on the open field in its middle. Such a wave could go on for ever. New rule check "a cannon breaks a farm".
- Known: a last archer or two can shoot at a house for a few minutes while villagers mend it, so a wave can drag on if nobody fights them.
- Commands (in `game/`): `node tests/sim/rules.ts 0` to `7`, `node tests/sim/story.ts`, `node tests/sim/duel.ts 4 arno plain`, `npx playwright test --project=laptop` and `--project=desktop`.
- Not checked: difficulty with a real player, speed on a school Chromebook.

### December 26, 2026, later: online version and phase 4
- Endless Survival, bosses, the tutorial and the new menu pages are online. All 65 browser tests passed at both sizes; three of them only on a second run, because the disk was full and the computer overloaded.
- Phase 4 built: `craft.ts` (parts, 48 machines), the workshop window, stacked pictures.
- Drawing tip: keep Blender sheets small (`maxw=1300`). Large ones are written to the disk in tiles, and a full disk stops them.

### December 26, 2026, later still: phase 5
- Spies (`disguise`, `spies`, `intrigue` in `sim.ts`), daily challenge (`daily.ts`), medals (`medals.ts`), both shown by `menu.ts`.
- The two-player test now sends a spy from each side: both computers stay the same to the last soldier.
- Towers and halls choose their targets without `spots()`. Whatever is hidden from soldiers must be hidden from them separately.

### December 26, 2026: sharper boats, machines and broken walls (A4, A5)
- The people's lazy loading (`people()`, `warm`) now serves machines too, so a battle starts without the old 12 to 27 MB of machine pictures.
- A damaged machine can wear a picture of another sharpness than the whole one: `UView.torn` keeps its size.
- `machines.py`: a sine just below zero raised to a power became a complex number and stopped the drawing of the galley. Clamped.
- After a drawing job, count the sheets of every model. The job can stop halfway and still end without an error code.

### December 26, 2026: gliders, wagons and diving boats for the computer
- `peek` (scout glider), `embark(..., 'cart')` and `carriage` (wagons), `lurk` (diving boats) in `sim.ts`. Each side has its own glider: `glide` and `glide1`.
- Wagons are trained before the riders; otherwise the stables were always busy.
- Old fault found on the way: the computer's ships gathered beside its hall on dry land and jammed the harbour. `reaches()` measures the water a ship can get to; below `FLEET` he only keeps two fishing boats.
- `u.jam` and `u.slip`: a ship held up for 14 seconds in a narrow channel, still far from her goal, may pass through others of her side. In open water and near the goal hulls still never overlap.

### December 26, 2026: ships in Survival (E4)
- `seaway` finds the way in, `fleet` buys ships with part of the wave's points, `launch` puts soldiers aboard, `armada` runs them. Ships do not count as enemies left, so a town without ships can always finish a wave.
- Old fault mended for both sides: soldiers of a ship sunk far from land stayed "aboard" for ever. Now they drown; a King always reaches the shore.
- `tests/sim/play.ts` can play Survival again.

### December 27, 2026 — Zahran finished, tutorial starts by itself

- **Tutorial:** the first visit opens the first lesson at once. "Skip tutorial" is on every step and leads to a choice of Conquest, playing on, or the main menu. The browser remembers the visit (`irMet`), so it happens once. Anybody who already has settings or saves is not new. How to Play still starts it.
- **Zahran:** camel rider (in place of the light cavalry), scimitar guard (in place of the royal guard) and caravan court (in place of the market). Same price as what they replace. The court earns less by itself and 15% more from each caravan: about even with one caravan, 8% better with two.
- The guard was called "Curved-sword guard"; that did not fit its button. Zahran's green is calmer, like worn cloth.
- The Dictionary names each kingdom's own soldiers and buildings.
- Commands: `node tests/sim/rules.ts`; `GAME_URL=... npx playwright test`; art: `sprites.py -- realm:<letter>` then `pack.py -- <set>` and `art/ui/halls.py`.
