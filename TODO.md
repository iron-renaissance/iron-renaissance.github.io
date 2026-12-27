# To-do sheet

The one list for everything still to do. Read it before starting work, and update it after every finished step.
**Rule:** tick a line only after it was checked in the running game or by a test that is named here. Details of each idea are in IDEAS.md; where they differ, the newest part of IDEAS.md wins.

Signs: `[x]` done and checked, `[~]` started, `[ ]` not started.

## A. Unfinished from before (first)
- [x] A1. River crossings look like real shallow water: ragged sandbanks, stones on the bed, drifting light. Seen in the game on Twin Isles, Four Rivers and Winding River
- [x] A2. 15 new maps drawn. The last 13 were each loaded and looked at in the game at laptop size (own town, one telling place), checked for fairness (`tools/maps/check.mjs`) and played for 16 minutes by script on December 25. Not played by hand
- [x] A3. All 106 browser tests pass (53 at 1366x768, 53 at 1920x1080), December 25, evening
- [x] A4. Boats, wagons and machines: all 25 drawn again at twice the sharpness (galley, airship, trebuchet 1.7 times), one small set each, fetched when the first one appears (`pack.py -- rigs`). The two old sets every battle downloaded are gone (12 MB, or 27 MB with Solmere). The fire ship burns with moving flames
- [x] A5. Sharper people and buildings when zoomed in: soldiers, buildings, machines, and now the broken pieces of both walls (12 pictures) are all at least 1.5 times as sharp as the layout
- [x] A6. Blurry rock on hills: cracks and layers on all 21 maps (`tools/maps/rock.mjs`). Six of the 8 older maps looked at in the game on December 25, good; Four Lakes and Long Water only by file
- [~] A7. Ruins and animals up close: wagon, caravan, chest, tent, well, sheep, cow and the fort towers beside them looked at in the game on December 25, good; the supply crate was blurry and was drawn again. Left: deer, old stone ruins
- [x] A8. Red versions of hospital, academy, glider tower and ballista tower: seen beside the blue ones in the game
- [x] A9. Map list on the New Game page: all 21 maps show a picture; seen at 1366x768 and 1920x1080
- [~] A10. Short stalls in simulated matches fixed on December 25: worst step 5.2 s before, 0.03 to 0.18 s after, in 10 to 20 minute battles. Left: frame speed measured on a school Chromebook
- [ ] A11. Score all 200 parts of REVIEW.md again; redo everything under 9.3
- [ ] A12. Full report with pictures: what was fixed, why, how, what is fine now, what was not checked

**Order after A (December 25):** B6 weather and night, B7 heroes, B3 own machines, C3 spies, D6 and D7 daily challenge and medals. A4 boats and machines are drawn in between.

## Phases (owner's plan, December 25)
- [x] Phase 1. The computer uses nearly the whole game (walls, harbours, warships, landings, trade, every upgrade building) and plays smart; five real levels and a sixth, "Fits you" (C5). Homes send out people by themselves
- [x] The computer uses scout gliders, wagons and diving boats (from Normal up). Seen in battles by script: gliders on six maps, wagons carrying soldiers on five, a diving boat sinking a warship on Storm Coast. Rule checks "the computer's scout glider", "wagons", "diving boats", December 26
- [x] Ships no longer block each other for minutes: new ships wait on open water, no fleet on a river cut up by fords, a blocked ship squeezes past in a narrow channel. Rule check "the computer's fleet and the water it has", December 26
- [ ] Left from phase 1: hear from the owner whether the new Normal is fair. Two warships can still wait for each other for about two minutes on the island map
- [x] Phase 2. Survival as an endless journey: a chain of lands, 2 to 6 waves in each, then 3 minutes to pack up and a choice of two roads. Score is lands reached. Rule checks "endless Survival" and "packing up", browser test `journey.spec.ts`, December 26
- [ ] Left from phase 2: played only by script so far (land 2 to 4 in an hour); hear from the owner whether it gets hard at the right speed
- [x] Phase 3. Bosses from three parts (leader, army, one of ten tricks); two together from land 4, three from land 8. Rule checks "bosses and their tricks", December 26
- [x] Playable tutorial: seven parts, circles and underlines, a hand that shows the move, every step and part can be skipped. `tutorial.spec.ts`, December 26
- [x] Buildings slide to the nearest free place; ground for mines and a bigger hall stays free. Rule checks "never blocks a mine", December 26
- [x] New look inside the menu pages: oak, parchment, painted cards, December 26
- [x] Phase 4. Your own machine (B3): every boss in Survival leaves a part; 3 bodies, 4 weapons and 4 extras make 48 machines, six with a secret name. Rule checks "boss parts" and "what the parts do", browser test `machine.spec.ts`, seen in the game from all sides, December 26
- [x] Phase 5. Spies (C3), daily challenge (D6), medals (D7): built, rule checks and own browser test pass, seen in the game, December 26. Full browser run at both sizes: three real faults found and mended

- [x] The tutorial starts by itself on the first visit, with a Skip tutorial button on every step; it never starts by itself twice (owner's wish, December 27). Browser test "first visit" in `tutorial.spec.ts`

## B. New rules (each one a switch, off by default)
- [~] B1. Kingdom powers: switch and six powers work. Battles with sides swapped (`tests/sim/powers.ts`) set each power to 3.4% to 5.4% more soldiers in the field. Left: faster building and training (Solmere, Norhald) cannot be measured there and are a guess
- [x] B2. Mill power (switch): seen in the game, 7 rule checks
- [x] B3. Crafting: build your own machine from a body, a weapon and an extra. Became phase 4: only in Survival, not a switch
- [x] B4. Clues (switch): Kings leave footprints for 2.5 minutes, seen in the game, 4 rule checks
- [x] B5. Brave King (switch): banner seen in the game, 5 rule checks
- [~] B6. Weather and night (switch): rain, fog and night, the same for both sides, with a sign that counts down. 9 rule checks. All three looked at in the game on December 25, browser test written. Left: sound of rain
- [x] B7. Heroes (switch): a named general on each side, charge (C) and shield wall (D), levels from kills, back after 2.5 minutes. Seen in the game, 13 rule checks, 1 browser test, two 15-minute battles by script. He uses the champion's picture
- [~] B8. Lost things (switch): supplies, lost soldiers, healing wells, equally far from both towns. Seen in the game, 5 rule checks on 5 maps. The crate was drawn again and seen in the game on December 25
- [x] B9. Old forts (switch): two to four empty fortresses a battle, yours only while people are inside; every hit wounds somebody inside, the last one out or dead loses it. Wrecked wagon, tipped caravan and chest of coins beside each. The computer takes them too. Seen in the game, 10 rule checks, placed on 7 maps

## C. New people and kingdoms
- [x] C1. Zahran: houses, five town halls, half-built stages, camel rider, scimitar guard, panel pictures and the caravan court. Slim, muted and worn, as the owner asked on December 27. Seen in the game at 1366x768; rule checks "a kingdom's own soldiers", browser test `kingdom.spec.ts`. Next: hear from the owner
- [~] C2. **A big job of its own. Owner, December 26: the buildings come right after C1's caravan court.** Solmere, Astravale, Norhald, Jinhai, Valmora. Same strength, proven by simulated battles
- [x] C3. Spies with a timer above the head: an extra rule
- [x] C4. Decoy King: bought at the town hall from level 2, one at a time; looks like the King to the enemy. Seen in the game, 5 rule checks
- [ ] C5. Rivals who build ships and walls
- [ ] C6. Three or four kingdoms in one battle

## D. Ways to play (five modes only: Conquest, Survival, King Hunt, Castle Siege, Story)
- [x] D1. Quick Battle button: browser test passes at laptop size, seen on the page
- [x] D2. King Hunt: catch the King, walk him home, he can be won back. Seen from start to finish in the game, 8 rule checks, 2 simulated battles
- [x] D2b. XP for the enemy King (owner, December 24): killed 100, surrounded 200, brought home 400. Shown at the end and on the Profile page. Seen in the game, 11 rule checks
- [x] D3. Castle Siege: walled castle, attack or defend, 20 minutes. Seen in the game, 6 rule checks on 7 maps, 4 complete test sieges: careful play wins on Normal, careless play loses, Hard is hard
- [~] D4. **Taken out of the menu by the owner on December 25, mission 1 too.** All files stay; `/?story` opens it. Before that: only mission 1. Story Mode, missions 1 and 2 first (story/README.md). Mission 1 is online since December 25: story map, start and swimming seen on the live page; not yet played by hand from start to end. All pictures for missions 1 to 8 are in `art/incoming/story/`. Mission 2 is half built and untested on the local branch `help-mission2`
- [ ] D5. Story missions 3 to 8 and the Iron Ox (set aside, later)
- [x] D6. Daily challenge
- [x] D7. Medals: twenty, on the Profile page
- [~] D8. Playing with a friend, from anywhere (owner's wish, December 25). Done: relay server online, line with a fallback to plain web requests, shared battle clock, Friend page with a room code, second player's own view, guide lesson, tests with two browsers. The server's address is iron-renaissance-relay.iron-renaissance.workers.dev. Left: one battle between two real computers
- [x] D9. Peace during the preparation time: nobody can attack or go near the other town (owner's wish, December 25)
- [x] D10. New Game in five sections (owner's wish, December 25)

## E. Small extras
- [x] E1. Retreat horn (T): button seen, 3 rule checks
- [x] E2. Battle graph: seen on the end screen
- [x] E3. New deposits (switch): seen in the game, two battles, two layouts; 3 rule checks
- [x] E4. Survival waves: bomber and fire kite seen flying in wave 17. Ships on maps with a sea or great lake: boats land soldiers, warships come once you build by the water, all sail away when the soldiers are beaten. A wave with ships costs the enemy the same as one without. 22 rule checks "also come by ship", 8 battles by script, a landing seen in the game, December 26

- [x] E-guide. How to Play explains everything (owner's wish, December 25): 40 lessons in 7 parts, all 162 people, buildings, machines, upgrades, decrees, powers and kingdoms, all extra rules, all keys. Checked by a rule check, so a new thing without a lesson fails the tests

## Cut by the owner's wish for fewer modes
King of the Hill, The Great Work, Sandbox (the admin panel covers it), Inventor's Duel, Last Castle, Caravan War, Traitor. Sea War is Conquest on a water map. Do not build these.

## Done on 24 December
- [x] Guard order (G), seen in the game, 7 rule checks
- [x] "Everything is blocked" message, the wall flashes gold
- [x] Gaps where walls meet are closed, 48 rings tested
- [x] Secret tunnels for both sides, passages from Keeps and Hill Castles, dots only the owner of the soldiers sees
- [x] Far end of a tunnel had no picture
- [x] Loading: a battle that loses its pictures (laptop asleep) asks again instead of freezing at 79%. Tested with 4 pictures that never came: loaded in 27 s

## Play link
- [x] GitHub website (owner chose to keep it public): https://iron-renaissance.github.io/ . The owner's account made the repository public on December 24, 2026. After changes: rebuild with tools/web/build.mjs, commit, push
- [x] One clean link, https://iron-renaissance.github.io : live page tested on December 25
- [x] Scroll zooms; drag draws the selection box (Shift adds more); double-click, hold and drag moves the view, as does the right button
- [x] The desktop test "build list" passes on a quieter Mac (December 25, evening)
