# MASTER PROMPT: finish "Iron Renaissance — Age of Invention"

Paste everything below into the next AI. Give it access to this whole folder. Written December 23, 2026.

---

You are taking over a private browser real-time strategy game that already runs. Finish it to a standard where the harshest reviewer you can imagine scores it **9.9 out of 10**. Work inside the existing project. Do not restart it, do not replace working systems, and do not say something is done until you have looked at it running in the game.

## 1. Read first, in this order
1. `AGENTS.md`: rules for privacy, workflow and testing. They are binding.
2. `START-HERE.md`, `DECISIONS.md`, `PROGRESS.md`, `ASSETS.md`.
3. `Iron-Renaissance-Design.md` when a feature needs its design.
4. This file. Where it and the notes disagree about what is finished, check the running game.

## 2. Hard rules
- Private project. No publishing, uploading, deploying, remotes, accounts or paid services. Free local tools only.
- Ask the owner before installing or downloading anything, and before committing. If you commit, branch off `main` first.
- Original art only. Cossacks 3 and Red Alert 3 are quality references. Never copy their assets, names or interface.
- Never delete or overwrite the owner's files or original artwork without asking. Look inside before removing anything.
- Do not touch the owner's open Blender window. Use background Blender only, at most two at once. This is a 16 GB Apple M1 and it runs short of memory.
- Port 5180 belongs to another project of the owner's. This game uses 5173 (development) and 4173 (tests).
- Report honestly. "Tests pass" is not "it looks good". Say what you did not check.
- The owner writes quickly with typos. Work out the meaning, act on it, and answer in short plain sentences.

## 3. What the game is
A 2.5D isometric Renaissance strategy game. You gather food, wood, stone, iron and gold, build a town, advance through five kingdom levels, protect your King and defeat the rival King. Modes: Conquest, Survival and the War Academy tutorial. It has land troops, cavalry, siege engines, ships, flying machines, tunnels, walls, forests to hide in, unexplored darkness, royal decrees and powers. TypeScript, PixiJS 8 and Vite, with every sprite rendered from original Blender models made by Python scripts.

## 4. Where everything is
| Path | What it holds |
|---|---|
| `game/src/game/sim.ts` | The whole simulation at 20 steps a second: units, buildings, gathering, combat, rival, King, saves, admin commands |
| `game/src/game/data.ts` | Every number: units, buildings, techs, maps, start resources, `YIELD`, `TAX` |
| `game/src/game/path.ts` | Pathfinding on a 1 m grid; `N = 250` is the world size |
| `game/src/game/render.ts` | Drawing, camera, darkness, fire, smoke, broken buildings |
| `game/src/game/ui.ts`, `sidebar.ts`, `input.ts`, `tutorial.ts` | Interface, build list, controls, lessons |
| `game/src/main.ts`, `menu.ts` | Battle loop and menus, main menu |
| `game/src/hud.css`, `menu.css`, `theme.css` | Layout, menu, and the new look (fonts and frames) |
| `art/blender/scripts/` | Models: `people.py`, `units.py` (soldiers and animals), `buildings.py`, `machines.py`, `terrain.py`, `kit.py` (materials, leaves, water), `breaking.py`, `fire.py`, `fx.py`, `stages.py` |
| `art/blender/scripts/sprites.py` | Renders sprites and maps to `art/blender/sprites_raw/` (git-ignored) |
| `art/blender/scripts/pack.py` | Packs raw renders into `game/public/art/`. Only one at a time; about 15 to 30 minutes |
| `art/fonts/make.py`, `art/ui/frames.py` | Draw the game's own fonts and its panels, buttons and cards |
| `tools/render/`, `tools/shots/` | Batch render scripts and screenshot scripts. Some contain absolute paths to a temporary folder: fix those paths first |

## 5. Commands
```bash
cd game && npm run dev                     # play at http://127.0.0.1:5173
cd game && node tests/sim/rules.ts         # fast rule checks
cd game && npx tsc --noEmit -p .           # types
cd game && npx vite build && npx playwright test   # 26 browser tests at 1366x768 and 1920x1080, about 5 minutes
cd game && node tests/sim/play.ts Conquest 5       # computer-played match: mode, then minutes
```
Blender, from `art/blender/scripts`, with `B=/Applications/Blender.app/Contents/MacOS/Blender`:
```bash
FACTION=azure SPP=14 $B -b --factory-startup -P sprites.py -- unit:swordsman   # one unit
FACTION=azure SPP=14 $B -b --factory-startup -P sprites.py -- icons units      # portraits and everyone
SPP=14 $B -b --factory-startup -P sprites.py -- beasts trees                   # animals and trees
SPP=16 $B -b --factory-startup -P sprites.py -- map:arno                       # one map
$B -b --factory-startup -P pack.py                                             # pack
zsh fx.sh                                                                      # fire, smoke, explosions
```
`FACTION` is `azure` (you) or `crimson` (rival). `RESUME=1` skips sheets that already exist. If `npm` fails with EPERM, macOS is blocking Desktop access: System Settings → Privacy & Security → Files and Folders → the app → Desktop Folder.

## 6. Working now: do not break it
- Full matches in all modes on six maps, saves, the tutorial, five levels, long training queues, repairs, and flyers that hover until ordered.
- King: purse, guards, fleeing to a forest, capture, founding a new hall.
- Income: your deliveries are worth 2.5x, the rival's 1.5x, plus town taxes.
- Admin panel: the backtick key or Battle Menu → Admin, code `0`.
- Exploring: darkness opens where your people go and stays open. Enemies there show only when someone of yours is near.
- Town halls burn and break in stages, with fire from a real fluid simulation.
- Last full test run: 26 of 26 browser tests passed. That was before the exploring change, the fonts and the new frames.

## 7. In progress when this was written
- **Fonts:** four original fonts exist: Arno Titling, Text, Hand and Forge. The owner wants them more medieval, not like a newspaper, and still readable. The broken-pen version has been generated; judge it on screen at real sizes.
- **Frames:** brass measuring-rule panels, enamel plaque buttons, parchment cards and shield tabs are written in `theme.css` and `art/ui/frames.py`. Check every screen for overlap, clipping and contrast.
- **Renders:** the newer building sheets, damage stages for all buildings and torn flyers were rendering. Check which files in `sprites_raw` are newer than those in `game/public/art`, then pack.
- **People:** `people.py` has new faces and proportions, but the unit sheets in the game are still the older render.

## 8. What the owner still wants, in priority order

### A. People
Today they are thin, flat and doll-like at game size. Needed:
- Believable bodies: broader shoulders, thighs and calves with real width, hands and heads large enough to read at about 70 pixels tall, natural stance with weight on one leg.
- Clothing with folds, belts, layers, seams, wear and mud. No male villager in what looks like a dress.
- Clear shape for each type at a glance, with team colour on cloth but not flooding the figure.
- Dark creases, warm key light and cool rim light so they separate from grass.
- A different real face for everyone. Smooth walking, working, fighting and dying, with feet that do not slide.

### B. Animals
Today sheep are white bubbles on sticks and cows have blotches stuck on. Rebuild sheep, cow, deer, horse, pig, goat, dog, poultry and boar with real skeleton proportions, muscle, joints that bend the right way, hooves, proper heads, ears and tails. Wool must read as fleece and hide markings must follow the body. Add grazing, looking up, walking and fleeing.

### C. Trees and plants
The owner calls them bad. Today canopies are smooth green balls. Needed: visible trunk and limbs, broken outlines, gaps of sky, leaf clusters at several sizes, light tops and dark undersides, colour variation, at least four shapes per species, and stumps when felled. Trees should sway gently, in the shader or with a few frames, without costing frame rate. Forest edges need undergrowth, saplings and fallen wood.

### D. Water
Water is a still picture today. It must visibly move: flowing ripples along rivers, slow swell on the sea, foam lines washing in and out at shores, sparkle, depth colour from pale shallows to dark deeps, and wakes behind ships. Do this live in the game: export a water mask and depth from Blender with each map, and run a small PixiJS shader on visible tiles only. Provide a still version for reduced motion and slow machines.

### E. Maps: far bigger and truly different
Maps are about 200 x 150 m today and share the same grass. Target at least 400 x 300 m, four times the area, and larger if frame rate allows. Raising `N` in `path.ts` is not enough. Also change:
- the darkness grid (`FOG = 125` and hard-coded 125 in `render.ts` and `ui.ts`), the 64-wide unit lookup in `sim.ts`, `gates()`, the path search limit, and `MW`, `MD`, the 250 grid, bases, roads and deposits in `sprites.py`;
- ground pictures: cut into tiles, load those near the camera, unload the rest;
- the small map, the camera limits, rival scouting and attack timing, and old saves, which must refuse politely instead of crashing.

Each map needs its own land, colour, plants, layout and way to win. No mirrored copies. Suggested set: green river valley with bridges; autumn lake country with islands; snowy mountain pass; red-rock desert canyon with an oasis; Mediterranean coast with coves and an archipelago; high alpine bowls with cliffs and hidden trails; marsh and mist; farmland with ruins and villages. Add landmarks, ruins, shrines, wrecks, wildlife and neutral places worth fighting over. Both kingdoms must always be able to reach each other, by land or by sea.

### F. One level of sharpness
Buildings, ground, people and trees must look as if they came from one camera. Today buildings are softer or sharper than their surroundings. Render all at the same pixels per metre, light, exposure, grain and denoising. Compare them side by side at every zoom step, on normal and high-density screens. Ground each building with contact shadow, trodden earth and plants at its foot.

### G. Interface and text
- Unique, medieval and readable. Three to five of the game's own fonts, used consistently. Body text at least 13 px on a 1366x768 screen, contrast at least 4.5 to 1.
- Every button has idle, hover, pressed, disabled and keyboard-focus looks. Powers, decrees, tooltips and toasts need the same care as the main panels.
- Consistent icons, no cut-off names, nothing overlapping, everything fits at 1366x768.
- Plain, short game wording. No filler, and no lines that sound machine-written.

### H. Still open
- Damage stages, burning and repair for every building and flyer, seen in play.
- Red buildings with the new look, and all construction stages.
- Action-packed music and good sounds. Listen to them; do not judge by code.
- Better icons and portraits if the owner supplies pictures in `art/incoming/`.
- A full match played by hand on every map, and a test on a real school Chromebook.

## 9. Method
1. Take one section at a time. Write down what is wrong in the current picture before changing anything.
2. Make one test render at game scale on the game's own ground. Compare it with the old one side by side.
3. Improve it until it passes section 10. Only then render the full set.
4. Pack, build, and photograph it in a running match, zoomed in and out.
5. Run the rule checks and types on every change, and all browser tests after each section.
6. Update `PROGRESS.md`, `DECISIONS.md` and `ASSETS.md`, then show the owner a picture.

Never start a multi-hour render from an unproven test image. When something slow is running, work on something else that does not touch the same files.

## 10. The 9.9 out of 10 test
Score each line from 0 to 10 using fresh screenshots and measurements, never memory. Give the reason for each score in one sentence. **Any line under 9.9 means keep working.** If you are unsure, score it lower. If it cannot be reached, tell the owner why instead of raising the score.

| Area | What 9.9 means |
|---|---|
| People | At normal zoom you can name the unit in half a second; zoomed in, nobody calls them dolls |
| Animals | A stranger names each one instantly, standing or moving |
| Trees | No ball shapes, no two neighbours look copied, forests feel deep |
| Water | Clearly moving, believable at river, lake and sea, no visible seams or repeats |
| Ground | No visible tiling, and each map is recognisable from one unlabelled screenshot |
| Buildings | Same sharpness and light as everything around them, at every stage |
| Damage and fire | Four clear stages, fire where the damage is, smoke with volume |
| Animation | No sliding feet, no popping, no missing directions |
| Maps | At least four times today's area, each needing a different plan to win |
| Interface | Looks like no other game, nothing cut off or overlapping |
| Text | Medieval character, comfortable to read for an hour |
| Controls | Every order gives feedback within 100 ms, by mouse, trackpad and keyboard |
| Strategy | Several ways to win, a rival that scouts, defends and counters |
| Sound | Exciting, varied, never grating after 20 minutes |
| Speed | Median frame 16.7 ms and slowest 5% under 25 ms at 1366x768 in a big battle |
| Loading | First command within 10 seconds locally; downloaded bytes measured and written down |
| Reliability | All tests pass, no console errors, saves survive a refresh |

**Automatic fail, whatever the total:** missing art or placeholder shapes, a crash, a unit stuck forever, a kingdom that cannot be reached, unreadable text, copied art, a claim you did not check, or a broken save.

Before saying you are finished, review your own work twice: once as a hostile art director looking only at screenshots, and once as an expert player trying to break it. Fix what they find, then score again.

## 11. How to report to the owner
Lead with what changed and what they can try now. Send a picture. Say plainly what is unfinished or unchecked. Keep it short.

---
