# Ideas for Iron Renaissance

Written 24 December 2026, after reading the code. The game was not played for this. These are suggestions, not decisions. You choose.

Effort: **small** = a few edits in one or two files. **Medium** = new rules, screen and tests. **Big** = new systems or a lot of new art.

## 1. What we have

- 48 people, soldiers and machines you can use, plus the King and 5 bosses. This includes 7 ships and 7 flying machines.
- 51 buildings, 13 upgrades, 29 royal decrees, 5 boss powers.
- 6 maps, 6 kingdoms, 5 levels from Beginner to Expert.
- 2 modes: Conquest against one rival King, and Survival with endless waves and a boss every fifth wave.
- A King with health, a purse, guards, shelters, a forest escape and capture.
- Walls at any angle, tunnels, forests that hide people, hunting, trade caravans, fishing boats, market prices.
- Five formations, patrol, hold, queued orders, number groups, soldiers who gain rank from kills.
- Rival Kings with their own army style and their own messages.
- Tutorial, Dictionary, saves, local records, a profile page, an admin panel.

## 2. What is missing

Ranked by how much a player would feel it.

1. **Your kingdom is only a colour.** The six Kings fight differently as rivals. When you rule one, only the cloth and pictures change.
2. **There is nothing between battles.** No story, no set challenges, no goals. After a win you go back to the menu.
3. **Every start is the same.** The four deposits nearest your hall sit in exactly the same places on all six maps.
4. **Inventions feel like numbers.** The game is called Age of Invention, but most upgrades are "+15%".
5. **Survival waves use only 13 kinds of land unit.** No ships, no flying machines. Nothing new joins after wave 13, except bosses in turn.
6. **The rival never builds a harbour or a wall.** So your ships have little to fight, even on Storm Coast.
7. **The end screen teaches little.** It shows totals, not when or why you won or lost.
8. **Friend mode does not exist.** You must first choose: same computer, same Wi-Fi or online. It is not in the list below.

## 3. Ideas

### Kingdoms

**1. Six Ways to Rule**
- What: each kingdom you play gets one strength and one weakness. Example: Zahran has faster riders but weaker walls.
- Why fun: choosing a King finally matters, and you want to try all six.
- Effort: small. The decree system already changes speed, health, damage and gathering.
- Risk: one kingdom may be too strong. Start with 10 to 15%. Old saves must keep working.
- Art: none.

**2. One Special Machine Each**
- What: each kingdom gets one machine only it can build.
- Why fun: a clear signature for every King.
- Effort: big, because of six new models.
- Risk: more units to balance. Do it only after idea 1 works.
- Art: six machines, drawn in every direction.

**3. Rivals Who Sail and Wall**
- What: rivals build harbours and warships on water maps, and wall their gate on mountain maps.
- Why fun: sea battles become real, and siege engines get a job.
- Effort: medium to big. The computer has no ship or wall plan today.
- Risk: it may trap its own army behind its walls. Needs long tests.
- Art: none.

**4. A King's Offer**
- What: a losing rival offers gold for a three-minute truce. You accept or ignore it.
- Why fun: mercy or greed is a real choice, and the Kings feel alive.
- Effort: medium.
- Risk: the design says no surprise quest pop-ups. Keep it inside the message box he already uses.
- Art: none.

### Battle

**5. Retreat Horn**
- What: one button sends chosen soldiers home, to the hospital if you have one.
- Why fun: you save your veterans instead of losing them.
- Effort: small.
- Risk: low. It must look different from the Shelter button.
- Art: one icon.

**6. Fuller Waves**
- What: later waves bring flying machines, ships on water maps, grenadiers and organ guns. The screen names the type before it comes.
- Why fun: you prepare for each wave instead of building the same defence.
- Effort: small for land and air, medium for ships.
- Risk: a player with no archers could lose at once to flyers. Start with one or two, and warn early.
- Art: none.

**7. Boss Weak Spots**
- What: each boss has one weakness you can discover. Example: the Siege Lord cannot fire while soldiers fight him up close.
- Why fun: bosses become puzzles, not only big health bars.
- Effort: medium.
- Risk: hidden rules annoy people. Show the weakness in the Dictionary after the first meeting.
- Art: one small sign above the boss.

**8. Captured Machines**
- What: some beaten engines stay on the field. Send a villager to repair one and it is yours.
- Why fun: you steal the enemy's cannon.
- Effort: medium.
- Risk: the winner gets even stronger. Limit it to a few engines, and let wrecks vanish after a minute.
- Art: a broken look for each land engine. A dark tint can do at first.

**9. Powder Barrels**
- What: a cheap hidden trap. It blows up when enemies step close, or when hit by fire.
- Why fun: clever ambushes at bridges and passes.
- Effort: small to medium.
- Risk: chains of barrels could be too strong. Limit the number.
- Art: one barrel stack and one icon.

### Economy

**10. Workshop of Inventions**
- What: at levels 3, 4 and 5 you choose one of two inventions at the Inventor's Watermill. Each adds a new rule, not a percentage. Example: gates that drop spikes, or wagons that repair engines near them.
- Why fun: this is the heart of the theme, and each battle takes its own path.
- Effort: medium.
- Risk: too close to decrees. Decrees are luck; inventions are your plan. Six in total is enough.
- Art: six sketch-style drawings.

**11. Town Adviser**
- What: a small hint when work is slow. Example: "Your woodcutters walk far. Build a mill here."
- Why fun: beginners learn without reading.
- Effort: small to medium.
- Risk: nagging. One hint at a time, and an off switch.
- Art: none.

### Maps and world

**12. Fresh Starts**
- What: deposits and herds change place in each battle. Both sides stay fair.
- Why fun: you must look around and plan again.
- Effort: small to medium. Battles already have a seed number, and deposits are plain data.
- Risk: a deposit could land on a road or trees. Use a few tested layouts per map, not pure chance.
- Art: none.

**13. Old Ruins to Rebuild**
- What: broken towers and forts stand on the map. Repair one and it is your outpost.
- Why fun: a reason to explore and to fight in the middle.
- Effort: medium. The game knows only two sides today, so "nobody's building" is new.
- Risk: that two-sides rule sits in many places.
- Art: mostly there, because ruins are already drawn.

**14. Folding Bridge**
- What: villagers place a wooden bridge over a narrow river. Enemies can use it or break it.
- Why fun: a true Renaissance idea, and a surprise attack route.
- Effort: medium. It changes where people can walk and where ships can pass.
- Risk: units standing on it when it breaks, and ships stuck under it.
- Art: one bridge at several angles, plus a broken one.

### Modes

**15. Six Trials**
- What: six short set battles, one per kingdom, about ten minutes each. Example: escape with the King, or hold a pass with thirty soldiers. Bronze, silver or gold at the end.
- Why fun: clear goals, short enough for a school break.
- Effort: medium. Saves and the tutorial steps are a good base.
- Risk: each one needs real play testing. Make two first.
- Art: none at first. The kings and maps exist.

**16. The Lost Notebook**
- What: a story of about eight battles. You chase the stolen pages of an inventor through all six kingdoms.
- Why fun: a reason to play the next battle.
- Effort: big.
- Risk: much writing and testing. Build it from the Trials, not before them.
- Art: one painted map and a few story pictures.

**17. Quick Battle**
- What: one button. Bigger town, small army, no waiting, a random map and rival.
- Why fun: you are fighting within a minute.
- Effort: small. All these settings exist.
- Risk: low. One more button, so place it inside New Game.
- Art: none.

**18. Battle of the Day**
- What: the date picks the map, the Kings and the settings. Everybody gets the same battle, with no internet service.
- Why fun: friends at school can compare results.
- Effort: small to medium.
- Risk: results cannot be checked, so call it friendly. It is better after idea 12.
- Art: none.

**19. Survival Contracts**
- What: between waves you may accept a dare. Example: "No new towers this wave" for a better decree.
- Why fun: brave players get more, others lose nothing.
- Effort: medium.
- Risk: more to read between waves. Off by default, as in your design.
- Art: one paper seal.

**20. The Great Work**
- What: a new way to win. Build a giant clock in three stages and protect it. The rival sees it and attacks.
- Why fun: builders can win too, and the end is exciting.
- Effort: big.
- Risk: the computer must learn to stop you. It also changes how Conquest ends.
- Art: one huge building in several stages.

### Progress and rewards

**21. Inventor's Notebook**
- What: a book that fills with sketches. Build a machine for the first time, beat a boss or win a Trial, and a page appears.
- Why fun: collecting. It shows how much there is to try.
- Effort: small to medium. It is stored in the browser like the records.
- Risk: clearing the browser erases it. It must never make you stronger.
- Art: none at first. Existing pictures can be shown in brown ink.

**22. Battle Report**
- What: a line of both armies over time on the end screen, with the big moments marked.
- Why fun: you see where you won, or what to do better.
- Effort: small to medium.
- Risk: it adds a little to each save. One number every ten seconds is enough.
- Art: none.

### Fun touches

**23. Named Veterans**
- What: an Elite soldier gets a name. The end screen lists the bravest three.
- Why fun: you care about one small man in a crowd.
- Effort: small. Kills and ranks are already counted.
- Risk: low. No name labels over the whole army.
- Art: none.

**24. Picture Mode**
- What: pause, hide the panels, move the camera and save a picture.
- Why fun: you can show off your town.
- Effort: small.
- Risk: school computers may block the download.
- Art: one icon.

### Dropped on purpose

- Weather, seasons, first-person control and surprise quests: your design already removed them.
- Fear and surrender for every soldier: hard to see and hard to understand.
- Permanent power-ups between battles: they make records unfair.
- More ordinary soldiers and buildings: 48 and 51 are already a lot.
- Crowds of townspeople just for show: too heavy for a school Chromebook.

## 4. Best five to do first

1. **Six Ways to Rule** (small). It fixes the biggest gap, needs no art and uses code we have.
2. **Fuller Waves** (small for land and air). Survival gets new life from machines that are already drawn. Leave ships for later.
3. **Fresh Starts** (small to medium). Every later battle, Trial and daily battle gets better from it.
4. **Workshop of Inventions** (medium). It makes the name of the game true. Do it after the kingdoms, so both can be balanced together.
5. **Six Trials** (medium). Last, because it uses the new kingdoms, waves and inventions. Start with two.

**Before all of this:** finish the art, speed and test work in `HANDOFF-NOW.md`. New ideas on top of slow frames will not feel good.

**Next after the five:** Battle Report and Named Veterans are cheap. Rivals Who Sail and Wall is the most important larger job.

## What the owner chose (24 December 2026)
Confirmed by the owner:
- The normal strategy game stays as it is. New rules are switches on the New Game page, so people who like the plain game can leave them off.
- Switches: kingdom powers, things to find on the map, weather and night, Da Vinci's workshop.
- Wanted: story missions, medals, daily challenge, spies, playing with friends.
- Spies: a new person. A spy looks like the enemy's own people for a time, with a timer above the head. When it runs out, the spy shows his true colour. If he is not noticed, his owner sees the enemy's part of the map.
- Weather and night were dropped in an earlier design. The owner now wants them as a switch, so this replaces that choice.
- Heroes, as a switch: one named general who gains levels, has two abilities, and comes back some minutes after falling.
- Three or four kingdoms in one battle, two against two or everyone alone.
- Modes: King of the Hill, Castle Siege, King Hunt, Quick Battle, The Great Work, Sea War, Sandbox.
- Extras: a graph after the battle, a retreat horn, different starting deposits, more enemy types in the endless waves.

Order: art, speed and tests first. Then switches and kingdom powers, spies, medals and the small modes, story missions, friends last.

## Every kingdom has its own things (asked for by the owner, 24 December 2026)
Confirmed: each kingdom has different houses, its own mounted soldiers, its own soldiers and the rest.
Suggested by Claude, open to change:

| Kingdom | Houses and town | Mounted soldier | Foot soldier | Machine or building |
|---|---|---|---|---|
| Solmere | timber and plaster, red tiles (today's look) | armoured knight with a sun shield | sun guard, tall shield and mace | grand bastion |
| Astravale | pale stone, tall blue slate roofs | mounted crossbowman | star marksman, very long musket | star tower, sees far |
| Zahran | sand walls, flat roofs, domes, arches | camel rider, frightens horses | curved-sword guard | caravan court, trade gold |
| Norhald | dark logs, turf roofs, carved gables | rider on a heavy shaggy horse | two-handed axeman | long hall, trains and houses people |
| Jinhai | red pillars, curved tile roofs | lancer in small-plate armour | rocket soldier | rocket cart |
| Valmora | white walls, purple tiles, round towers | winged lancer | phoenix spearman, stands up once after falling | phoenix shrine, heals |

- Decided by the owner: all kingdoms are equally strong. They differ in designs and soldiers, and each has its own good things. No kingdom has a weakness.
- So a special soldier takes the place of a normal one, with the same cost and the same total strength, and does one thing differently. Looks and special soldiers are always on; the kingdom powers switch only adds the bonus.
- Prove it: equal money, kingdom against kingdom, many simulated battles; each should win close to half.
- Order: houses and town halls first, then riders, foot soldiers, machines, then barracks, stables, walls and towers.
- Build one whole kingdom first (Zahran, the most different) and show the owner before making the others.
- Load only the two kingdoms in the battle, so the game stays light for school Chromebooks.

## Mill power (asked for by the owner, 24 December 2026)
Confirmed: something like the power plants in other strategy games. Too little power, and things stop working.
Suggested by Claude, open to change:
- Windmills, and new waterwheels beside rivers, make power. Workshops, cannon foundries, the flying machine building and large towers use it.
- A power bar shows made and used. Short of power: those buildings slow down, and stop when there is none. Houses, farms and basic soldiers always work.
- Enemies can burn your mills to stop your workshops. The computer kingdom builds and protects mills too.
- A switch on the New Game page, off by default.

Not decided:
- How friends connect: same Wi-Fi or from different houses. Online needs the owner's OK, because the game would have to be published.

## King hunt pieces and crafting (24 December 2026, later)
Confirmed by the owner:
- The King hunt is not the one main idea of the game. Its pieces are separate modes or switches; the normal game stays as it is.
- Bringing the captured King home, with a last chance to rescue him: a mode or switch.
- Clues that show where a King has been: a switch, on or off.
- Decoy King: a person the player buys.
- Brave King (soldiers near him fight better, but he can be seen): wanted.
- Crafting stations where players make their own things from different combinations, with many makeable results drawn in advance.

Suggested by Claude, open to change:
- A design is a body + a weapon + an extra. Draw the parts separately and stack them, instead of drawing every combination. Test this with one body and two weapons first.
- Cost, weight and speed come from the parts, so a stronger machine is also dearer and slower.
- A few combinations are secret named inventions with an extra ability.
- Three saved designs per battle. A switch on the New Game page.

## Fewer modes (24 December 2026, newest; wins over the longer mode lists above)
Asked for by the owner: not too many modes. Remove irrelevant ones and anything that feels like Clash Royale.
The exact cut below was chosen by Claude, open to change:
- Keep five: Conquest, Survival, King Hunt, Castle Siege, Campaign (a painted map of lands, with the story missions inside it).
- Folded in: Royal Escape becomes a campaign mission. Bringing the King home is part of King Hunt. Sea War is Conquest on a water map. Quick Battle is a button, not a mode. Sandbox is covered by the admin panel.
- Cut: Inventor's Duel, King of the Hill, Last Castle, Caravan War, Traitor, The Great Work.
- Switches kept: kingdom powers, crafting, clues, Brave King, weather and night, heroes, things to find on the map, mill power.
- Switches cut: random events, no gunpowder, hardcore, rich or poor land.
- Later, not modes: playing with friends, daily challenge, medals.

## Story mode (24 December 2026)
Asked for by the owner: a story mode.
Suggested by Claude, open to change:
- The Campaign becomes Story Mode, so there are still five modes. It builds on idea 16, The Lost Notebook.
- Story: an old inventor vanishes and the pages of the notebook are scattered over six kingdoms. The player is a young ruler with one page. Someone is building the war machine drawn on the last page.
- Eight missions: 1 The Burning Town (escape), 2 Norhald (hold a pass), 3 Zahran (protect a caravan), 4 Astravale (spy, find the King), 5 Valmora (siege), 6 Jinhai (stop the cannon works), 7 The Betrayal (rescue your own King), 8 The Last Page (final machine boss).
- Each mission teaches one thing and gives one notebook page: a crafting part for use in later story missions. All parts are open from the start in normal battles, so records stay fair.
- One big choice after mission 5, two endings.
- Told with the painted kings' portraits and short text, no films. Build missions 1 and 2 first.

Story mode, confirmed by the owner afterwards: eight missions, ending on a cliffhanger with more to come. This replaces the two endings.
Suggested by Claude, open to change:
- Cliffhanger: the machine falls, but it was only a copy. The inventor is alive and has been building the real one. "To be continued."
- The choice after mission 5 changes who helps in mission 8, not the ending.
- Missions use the normal battle and controls, plus a set start, a goal list, and events that fire when something happens (a place reached, a time passed, a building lost).

The full plan for all eight missions, with places, clocks, speech and the picture list, is in [story/README.md](story/README.md). It is newer than the outline above.
