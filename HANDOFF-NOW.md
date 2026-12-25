**What is left: [TODO.md](TODO.md). It wins over the lists below.**

# Newest state, 24 December 2026, 16:15 (this part wins over everything below)
**Done and checked today:** 168 painted icons cut (art/ui/icons_cut.py), 141 used. Rules fixed: population limit, patient kings, hunters behind rock, army mixes. Escape closes windows. Sound measured, small sounds louder. People on foot 10% larger. Smaller cannonball blasts. Soldiers' pictures load while they train. Black floors in half-built houses fixed (art/blender/scripts/floors.py). Flying machines fly high with a far shadow. Kingdom powers switch on the New Game page. "Most people" is now "Population limit".
**Checks:** rules all pass (16:06). Browser tests 64 of 64 passed around 15:47, BEFORE flying, floors, people size, picture loading and kingdom powers: run them again. 200 soldiers fighting: slowest 5% of frames 16.8 ms. All six maps played by script without errors.
**Stopped by the usage limit (resets 19:00):** two art helpers. No game picture was replaced. Their edits to art/blender/scripts (machines, people, units, buildings, kit, sprites, pack) are not reviewed; old copies are in the scratch folders transport/backup and sharp/scripts0.
**Next:** 1 finish the art: transport is packed at 1x and needs 2x; sharper people and buildings. 2 blurry rock on hills. 3 all tests again. 4 rescore tools/review.py. 5 new ideas in the order in IDEAS.md (kingdom powers has its first part; its special soldier and building are not made). 6 PROGRESS, DECISIONS, ASSETS, vault log, full report.
**Also asked, 16:20:** every kingdom needs its own houses, riders, soldiers and machines. The plan is in IDEAS.md; make Zahran first and show the owner.
**Added by 17:30:** Guard order, blocked message, secret passages (`aware`, `search`, `slip`, `burrow`, `raiders` in sim.ts). 15 new maps: `art/blender/scripts/maps.py`; drawing runs one by one, Four Rivers is done. Browser tests still have to be run again.
**Waiting for the owner:** friends on the same Wi-Fi or from different houses.

---
# Continue Iron Renaissance (state: 23 December 2026, 23:35)

You are the lead developer of Iron Renaissance, a private browser strategy game (TypeScript, PixiJS 8, Vite, art made in Blender). You must run on this Mac. Project: `~/Desktop/Iron Renaissance`, game code in `game/`.

Read first: `AGENTS.md`, `HANDOFF-PROMPT.md` (what the owner wants, shared rules, the 8 work areas), `REVIEW.md`, `DECISIONS.md`. This page is newer, so it wins where they differ. PROGRESS.md does not cover today yet.

## Before you edit
1. Another Claude session ("RTS game design: Cossacks 3 + Red Alert 3") worked on this until now, with helpers on menus, rules and battle screen. Ask the owner whether it is stopped. Never have two AIs edit at once.
2. Look with `ps` for `queue.sh`, `queue2.sh`, `crimson.sh` and Blender. They may still be drawing. Do not start them twice.
3. Run `cd game && npx tsc --noEmit`. A helper may have been cut off in the middle of an edit.
4. Nearly everything is uncommitted. Never use git checkout, stash, reset or clean. Ask the owner before committing.

## Lessons from tonight
- Run at most 3 helpers and 3 test browsers. Seven helpers froze the Mac.
- iCloud turns project files into placeholders, and then builds and tests hang. Check: `find game art -flags +dataless -type f | wc -l`. Fix: read the files (`cat file > /dev/null`), at most 3 at a time. Finder has no "Keep Downloaded" option for this folder.
- Do not touch ports 5173 (owner's live version), 5180, 5181, or 5330 (frozen copy for the owner to play).
- The owner wants few tokens used, no wasted steps, and no loss of quality.

## Done
- Kingdom colours: `dye.ts`, `render.ts`, `land.ts`. All six kingdoms were seen in test pictures. `main.ts` now passes `setup` to `loadBattle` as its third argument: the type check is clean, but this was NOT tested in a normal match.
- Fixed a crash in `art/blender/scripts/units.py`: the animal leg function had the same name as the people's `limbs`. It is now `beast_legs`.

## Part done (read the current files first; there are no final reports)
- Menus: `menu.ts`, `menu.css`, menu parts of `theme.css`. Edited at 23:32.
- Rules: `sim.ts` and `game/tests/sim/`. Run `node tests/sim/rules.ts` again (about 3 minutes).
- Battle screen: `ui.ts`, `sidebar.ts`, `icons.ts`, `tutorial.ts`, `hud.css`. Use `dyeCanvas` and `liveries` from `dye.ts`.
- Sound: `audio.ts` was largely rewritten. Its last measurements are missing.
- Browser tests and loading: that helper was working on loading pictures only when needed. Its patch must be redone against the present `render.ts`.
- Art critic: no list of fixes was written yet.

## Drawings
Scripts are in `tools/handoff/`. Working folder S = `/private/tmp/claude-501/s/039755393271/scratchpad`. A restart of the Mac may erase S, and unpacked drawings with it.
- `queue.sh`: map grounds. Arno Valley and Storm Coast are drawn, Twin Lakes is under way, then crown, canyon and pass.
- `crimson.sh`: red soldiers, 17 of 23 sets left. Starts after `queue.sh`. If it is not running, start it.
- `queue2.sh`: gate, buildings, ruins, building stages, then packs everything into the game. Starts after `queue.sh`. Check that `crimson.sh` finished before the final packing; if not, pack `people` and `crimson` again with `pack2.sh`.
- Blender: two at most, background only. Never touch the owner's open Blender window.

## Next, in this order
1. Finish menus, rules and battle screen. Then sound, tests and the art critic.
2. Speed: with 200 soldiers fighting, the slowest 5% of frames took 66.6 ms (middle value 16.7 ms, busy Mac). Goal: under 25 ms. Measure again on a quiet Mac.
3. Cannonball explosions are too big. River and lakes were not judged up close.
4. When the drawings are packed, look at every person, animal, building and map in the game and fix the weak ones. People still look small and thin.
5. Rules, type check, `npm run build`, then all browser tests at 1366x768 and 1920x1080. Play all six maps.
6. Update the scores in `tools/review.py` and run it. Redo everything under 9.3. Never raise a score without looking.
7. Update `PROGRESS.md`, `DECISIONS.md` and `ASSETS.md`. Read `~/Base-Vault/Vault-Rules.md` before writing in that vault, and add a line to its `Command/Action-log.md`.
8. Give the owner a report with pictures: what was fixed, why, how, what is fine now, and what you did not check. Then ask about committing.

Talk to the owner in short, plain sentences. Playing against a friend does not exist yet: ask first whether it should be same computer, same Wi-Fi or online.
