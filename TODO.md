# To-do sheet

The one list for everything still to do. Read it before starting work, and update it after every finished step.
**Rule:** tick a line only after it was checked in the running game or by a test that is named here. Details of each idea are in IDEAS.md; where they differ, the newest part of IDEAS.md wins.

Signs: `[x]` done and checked, `[~]` started, `[ ]` not started.

## A. Unfinished from before (first)
- [~] A1. River crossings look like real shallow water (Long Water and King's Island done and seen in the game, Four Rivers comes last)
- [~] A2. 15 new maps drawn, each one played and looked at: Four Rivers (old crossings), Long Water, King's Island, Twin Isles, Harbour Bay, Three Roads, Green Plains, The Narrows, Hundred Ponds, Giant's Ring, Old Forest, Winding River, Giant's Teeth, Great Lake, The Fjords
- [~] A3. All 68 browser tests at both screen sizes. Found: "King's Island" could not be chosen (fixed, test again). Three old-page tests need `prototype/` beside the test copy
- [ ] A4. Better boats, wagons and machines (half drawn; needs review and 2x size)
- [ ] A5. Sharper people and buildings when zoomed in
- [ ] A6. Blurry rock on hills
- [ ] A7. Ruins and animals checked up close
- [ ] A8. Red versions of hospital, academy, flying machine building and ballista tower (enemies show the blue ones)
- [ ] A9. Map list on the New Game page looked at with every picture, both sizes
- [ ] A10. Speed measured again on a quiet Mac, also the short stalls seen in simulated matches
- [ ] A11. Score all 200 parts of REVIEW.md again; redo everything under 9.3
- [ ] A12. Full report with pictures: what was fixed, why, how, what is fine now, what was not checked

## B. New rules (each one a switch, off by default)
- [~] B1. Kingdom powers: switch and six powers work. Left: prove by simulated battles that all six are equally strong
- [x] B2. Mill power (switch): seen in the game, 7 rule checks
- [ ] B3. Crafting: build your own machine from a body, a weapon and an extra
- [x] B4. Clues (switch): Kings leave footprints for 2.5 minutes, seen in the game, 4 rule checks
- [x] B5. Brave King (switch): banner seen in the game, 5 rule checks
- [ ] B6. Weather and night
- [ ] B7. Heroes: a named general with two abilities
- [~] B8. Lost things (switch): supplies, lost soldiers, healing wells, equally far from both towns. Seen in the game, 5 rule checks on 5 maps. Left: look at the bigger crate
- [x] B9. Old forts (switch): two to four empty fortresses a battle, yours only while people are inside; every hit wounds somebody inside, the last one out or dead loses it. Wrecked wagon, tipped caravan and chest of coins beside each. The computer takes them too. Seen in the game, 10 rule checks, placed on 7 maps

## C. New people and kingdoms
- [~] C1. Zahran first, then show the owner. Done and seen in the game: own small house, large house, all five town halls and their half-built stages. Left: icons in the side panel, camel rider, curved-sword guard, caravan court
- [ ] C2. Then Solmere, Astravale, Norhald, Jinhai, Valmora. Same strength, proven by simulated battles
- [ ] C3. Spies with a timer above the head
- [x] C4. Decoy King: bought at the town hall from level 2, one at a time; looks like the King to the enemy. Seen in the game, 5 rule checks
- [ ] C5. Rivals who build ships and walls
- [ ] C6. Three or four kingdoms in one battle

## D. Ways to play (five modes only: Conquest, Survival, King Hunt, Castle Siege, Story)
- [x] D1. Quick Battle button: browser test passes at laptop size, seen on the page
- [x] D2. King Hunt: catch the King, walk him home, he can be won back. Seen from start to finish in the game, 8 rule checks, 2 simulated battles
- [x] D2b. XP for the enemy King (owner, December 24): killed 100, surrounded 200, brought home 400. Shown at the end and on the Profile page. Seen in the game, 11 rule checks
- [x] D3. Castle Siege: walled castle, attack or defend, 20 minutes. Seen in the game, 6 rule checks on 7 maps, 4 complete test sieges: careful play wins on Normal, careless play loses, Hard is hard
- [~] D4. **Set aside by the owner on December 25: only mission 1 for now.** Story Mode, missions 1 and 2 first (story/README.md). Mission 1 is online since December 25: story map, start and swimming seen on the live page; not yet played by hand from start to end. All pictures for missions 1 to 8 are in `art/incoming/story/`. Mission 2 is half built and untested on the local branch `help-mission2`
- [ ] D5. Story missions 3 to 8 and the Iron Ox (set aside, later)
- [ ] D6. Daily challenge
- [ ] D7. Medals
- [ ] D8. Playing with friends, last. Needs the owner to choose: same Wi-Fi, or from different houses

## E. Small extras
- [x] E1. Retreat horn (T): button seen, 3 rule checks
- [x] E2. Battle graph: seen on the end screen
- [x] E3. New deposits (switch): seen in the game, two battles, two layouts; 3 rule checks
- [~] E4. Survival waves: bomber and fire kite seen flying in wave 17; 2 rule checks. Left: ships on water maps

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
- [ ] Repeat the desktop test "build list" on a quiet Mac: it ran out of time twice while the Mac was overloaded
