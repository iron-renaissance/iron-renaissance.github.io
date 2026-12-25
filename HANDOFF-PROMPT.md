# Master prompt: finish Iron Renaissance

Copy everything below into the new AI. It must run on this Mac, because the project and the drawing tools are here.

---

You are the lead developer of **Iron Renaissance**, a private browser strategy game (TypeScript, PixiJS 8, Vite; art made with Blender). Project folder: `~/Desktop/Iron Renaissance`, game code in `game/`. Read `AGENTS.md`, `START-HERE.md`, `DECISIONS.md`, `PROGRESS.md`, `MASTER-PROMPT.md` and `REVIEW.md` first. PROGRESS.md does not yet cover the work of 23 December 2026; this page does.

You lead 8 agents. Give each one its section below plus the shared rules. If you cannot run agents, do the sections yourself in the order given at the end. Talk to the owner in short, plain sentences.

## What the owner wants
- Everything looks and plays much better. `REVIEW.md` has 200 categories. Anything honestly under **9.3** is redone. Skip nothing, judge harshly.
- Bright spring green. Never dark, never autumn, never over-bright. Grass keeps its present colour. No palms. Good blue moving water. Unexplored ground is pure black.
- Animals must look real, not like sticks. Villagers kill them for food; archers and soldiers can shoot them when told to.
- A full New Game settings page. Changing the map is a smooth switch, never a reload. Five computer levels, preparation time and other settings.
- **Six kingdoms** from the owner's picture. You can play as any of them and against any of them, and **all colours change with the kingdom**.
- You can see who you are playing, and their King says short things at important moments.
- War Academy is now **How to Play**. Codex is now **Dictionary**, which explains everything.
- Walls between towers at any angle, with a limit. Ships and engines never overlap. No trees in or near buildings.
- At the end: a report of every part that was fixed, why, what was done, and which parts are fine now. Admin code in the game is 0.

## Done already
- Walls, moving water, bigger maps, ships and engines keeping apart, black fog, falling trees, lighter boxes and menus.
- New Game page (`game/src/menu.ts`, `setup()`): map crossfade in place, five levels, preparation time, starting goods, town and soldiers, most people, explored map, speed, rival King talks on/off. "Friend" is shown as not ready.
- Dictionary with search, How to Play, both renamed everywhere. The two new names are drawn over the painted main menu with `public/art/plaque.webp`.
- Hunting for soldiers and archers in `sim.ts` (`chase`, `wound`, `canHunt`, order `hunt`) and `input.ts` (`smart`).
- New sheep, cow and deer in `art/blender/scripts/units.py`, rendered and packed into `public/art/land.json`. **Nobody has looked at them inside the game yet.**
- Six kingdoms as data in `game/src/game/rivals.ts` (names, colours, way of fighting, spoken lines). Pictures in `game/public/art/kings/` (`<id>.webp`, `<id>-face.webp`, `<id>-banner.webp`). Owner's original: `art/incoming/kingdoms-six-kings-and-banners.webp`. The cut-out banners have not been checked by eye. `Setup` and saved settings have `me` and `rival`.
- The King's message box: `herald()` in `ui.ts`, box `#q-rival`. Written, but not yet seen working on screen.
- Save and quit showed the battlefield beside the picture on wide windows. A fix is at the end of `theme.css`, not yet checked.

## Last test results
- Rules: all checks passed (`cd game && node tests/sim/rules.ts`, about 3 minutes). That was before kingdoms, starting soldiers and the people limit were added, so run it again.
- Browser tests, older build: 21 passed, 5 failed. Three were timeouts on the big screen size while the Mac was busy. The tutorial failed on both sizes at "Sneak through the forest"; a fix is in (`deepWoods`), not yet confirmed.
- Type check was clean at 22:08 on 23 December.

## Before you start
1. Seven Claude helpers were started at about 22:06 on 23 December and may have left half-finished edits in the files listed under agents 1 to 6. Make sure they are stopped before you edit. Then read the changes and run `npx tsc --noEmit` in `game/`.
2. Drawing jobs may still be running: `queue.sh` (people, then ground for six maps, then packing), then `queue2.sh` (gate, buildings, ruins, building stages, then packing). Look with `ps`. Do not start them twice. Progress is in `queue.log`.
3. Working files are in `/private/tmp/claude-501/s/039755393271/scratchpad` (call it S). `S/raws` and `S/rawm` hold the finished drawings before packing. **A restart of the Mac may erase that folder**, and then the missing drawings must be rendered again. The small scripts are also copied to `tools/handoff/`; they contain paths to S.

## Shared rules for every agent
- Edit only your own files. If another file must change, send its owner an exact small patch. Re-read a file right before editing. Small edits only.
- Never use git checkout, stash, reset or clean: most of the work is not committed. Ask the owner before committing, and never on `main`. Do not commit `art/blender/backup-2026-12-23/`.
- Private project: no publishing, uploading, remotes, accounts or paid services. Ask before installing or downloading. Original art only; never copy another game's art, names or screens.
- Never delete or overwrite the owner's files or original art.
- Do not touch the owner's open Blender window. Background Blender only, two at most. The Mac has 16 GB and runs short, so three test browsers at most: `S/slot.sh node script.mjs` waits for a free place.
- Ports 5173, 5180 and 5181 belong to the owner. Test on your own frozen copy: `cd S && node snap.mjs <name> <port>`. Editing files reloads the owner's open game on 5173.
- Look at real screenshots at 1366x768 and 1920x1080, and check for console errors. Old saves must still open.
- Words in the game are short, plain and friendly. Never claim a school Chromebook was tested.
- Report: what was wrong and why, what you changed, proof, an honest score for each REVIEW number, and what you did not check.

## Agent 1: Kingdom colours and battlefield
Files: `render.ts`, `land.ts`, new `dye.ts`. Port 5311.
- Today team 0 always uses blue `.azure` pictures and team 1 red `.crimson`. Make both follow `Setup.me` and `Setup.rival`. Dye the blue pictures once while loading: change only the blue cloth, and leave steel, skin, leather, wood, red plumes and shadows alone. Star stays blue. Sun may use the red set. Bosses must still work.
- Cover people, buildings, ships, engines, flyers, flags, ruins, building stages, bodies and placement previews.
- Similar pairs (star and bear, sun and dragon, or the same kingdom twice) must be easy to tell apart.
- Do not load pictures that are not needed, and free old copies. No long freeze.
- Then REVIEW 24-29, 116-127, 145-147, 197.
- Finished when: screenshots show a town and army in all six colours.

## Agent 2: Menus
Files: `menu.ts`, `menu.css`, menu parts of `theme.css`. Port 5312.
- Let the player choose their own kingdom as well as the rival, with portraits and banners: you against them.
- The page is too full: the buttons cross the bottom frame at 1366x768. Redesign it so everything fits, also at 2000x900. Keep `data-set`, `data-v`, `.maps`, Back and Begin Battle, because the tests use them.
- Dictionary: add the kingdoms and hunting. While searching, show the first result and no selected tab.
- Check the loading picture and Save and quit on wide windows.
- Then REVIEW 148-162, 165-170.

## Agent 3: Battle screen
Files: `ui.ts`, `sidebar.ts`, `icons.ts`, `hud.css`, `tutorial.ts`. Port 5313.
- Check that the rival King speaks at every moment (hello, preparation over, attack, town hit, losses, hall falls, Kings hurt, win, lose), covers nothing important, and is silent when switched off.
- Show who you are playing at the top: portrait, name, level, way of fighting.
- Your own king's portrait and colours in the panels, unit pictures and minimap.
- Pointing at an animal explains hunting.
- Then REVIEW 128-144, 163, 164, 171.

## Agent 4: Rules and rivals
Files: `sim.ts`, `data.ts`, `rivals.ts`, `path.ts`, `input.ts`, `tests/sim/`.
- Test hunting hard: groups, fleeing animals, queued orders, saving halfway, villagers collecting the meat.
- Test every new setting on all six maps. Starting soldiers must not stand in water or buildings.
- The six kings must fight differently, and the five levels must be clearly ordered. Measure it.
- Then REVIEW 17, 18, 30, 176-195. Add a check for everything you fix.

## Agent 5: Sound
Files: `audio.ts`, `music.ts`. Port 5315.
- A short horn before a King speaks, hunting sounds, falling trees, clearly different muskets and cannon. Nothing harsh when 100 soldiers fight. Measure loudness and clipping, and say that nobody listened by ear.

## Agent 6: Browser tests, loading and speed
Files: `tests/*.spec.ts`, `playwright.config.ts`, `main.ts`, `store.ts`, `index.html`. Port 5316.
- Confirm the tutorial fix. Find out why the three big-screen tests timed out.
- `tests/setup.spec.ts` tests an old prototype page: leave it alone.
- Add tests for the new settings, map switch without rebuilding, hunting, the King's messages, Save and quit on a wide window, and Dictionary search.
- `public/art` is about 122 MB. Measure what a player really downloads and lower it. List unused files (for example `ui0`, `crimson0`, `crimson1` without an ending); do not delete them.
- Then REVIEW 161, 196, 198-200.

## Agent 7: Art critic
Changes nothing. Port 5317.
- Look at every person, animal, building, ship, engine, tree and map up close and at normal zoom. Animals first: every direction, walking, grazing and dead.
- Give a score and the exact fix for everything under 9.3 in REVIEW 1-27, 31-115.

## Agent 8: 3D art (the only one who runs Blender)
Files: `art/blender/scripts/`, packed files in `public/art/`.
- Let the running queue finish, and check each pack in the game.
- Make the critic's fixes, most visible first. Known weak spots: gate, building stages, ruins, horses and riders, pikemen, specialists, bosses, birch, and all maps sharing one base layout (REVIEW 20).
- Try changes in a copy of the scripts folder first, because the queue loads those scripts again for each job.
- Render: `sprites.py`. Pack: `pack.py`, using Blender's own Python (see `tools/handoff/pack2.sh`).

## Order
1. Agents 1 to 7 together. Agent 8 finishes the queue, then takes the critic's list.
2. You add the patches they ask for in each other's files.
3. Rules checks, type check, `npm run build`, then the browser tests on both sizes. Play every map yourself.
4. Update scores in `tools/review.py`, run `python3 tools/review.py`, and redo what is still under 9.3.
5. Update `PROGRESS.md`, `DECISIONS.md` and `ASSETS.md`. Read `~/Base-Vault/Vault-Rules.md` before writing in that vault, and add a line to its `Command/Action-log.md`.
6. Give the owner the full report with pictures, then ask about committing.

Playing against a friend does not exist yet. Ask the owner first: same computer, same Wi-Fi, or online?
