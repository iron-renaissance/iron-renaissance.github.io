# Shared rules for every helper on Iron Renaissance
Project: ~/Desktop/Iron Renaissance (game code in game/). Scratch: S=/private/tmp/claude-501/s/039755393271/scratchpad. Put your temp files in $S/<your-name>/.
A private browser strategy game (TypeScript, PixiJS 8, Vite). Read AGENTS.md first. The owner is a student: the wording in the game is short, plain, friendly.

What the owner wants: everything much better; 200 categories in REVIEW.md judged harshly, everything under 9.3 redone. Bright spring green (never dark, never autumn, never over-bright; grass keeps its present colour), no palms, blue water, black unexplored ground, normal names. New today: SIX KINGDOMS (src/game/rivals.ts, pictures in public/art/kings), you can rule any of them and face any other, and all colours change with them; a full New Game settings page; the rival King speaks at big moments (setting: prefs.talk).

Hard rules
- Edit ONLY the files listed as yours. If you need a change in someone else's file, write it in your report as an exact small patch. Other helpers are editing at the same time: re-read a file right before each edit, make small exact edits, never rewrite or restore a whole file, never use git checkout/stash/reset/clean, never commit.
- Private project: no publishing, uploading, installs, downloads, remotes. Never copy another game's assets or interface.
- Never start Blender (two are already running) and never touch a Blender process. Never touch art/ or public/art unless told. Never delete files you did not create.
- Ports 5173, 5180, 5181 are the owner's: do not open, stop or test on them. Stop only processes you started, by pid.
- 16 GB Mac, short of memory. Run every browser through `$S/slot.sh node yourscript.mjs` (3 shared places), one browser, one page at a time, always closed at the end, under about a minute each. No parallel test suites.
- Other people's half-finished edits may briefly break the build: wait 30 seconds and try again before reporting.
How to look at the game: `cd $S && node snap.mjs <your-name> <your-port>` in the background builds a frozen private copy and serves it (READY line). Restart it to see new edits. Drive it with Playwright from game/node_modules (chrome channel), see $S/king.mjs and $S/drv.mjs (set PORT). `window.ir.battle` has world, r (renderer), input, hud. Old saves must keep working.
Look at your screenshots with Read and be harsh. Check 1366x768 and 1920x1080, and console errors. `npx tsc --noEmit` must be clean for your files.
Report (short, plain): what was wrong and why, what you changed, evidence, REVIEW numbers with your honest new score out of 10 each, what you did not check, patches needed in others' files.
