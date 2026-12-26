# Current decisions
- Iron Renaissance — Age of Invention is the current title. Royal Gambit is historical. Use art/logo.png as the master including its plain O, silver engraving, red shadow and gold subtitle.
- One Renaissance invention era. Launch with Conquest and Survival. Keep multiplayer and multi-era progression for later.
- Seven main controls in order: Continue, New Game, Load Game, War Academy, Codex, Leaderboards, Settings. New Game contains Conquest, Survival and Back. Keep the approved mechanical buttons and commander artwork. Profile, Credits, What’s New and Fullscreen are secondary.
- Use the latest Survival painting for production reference. The HTML embeds an earlier Survival image. Preserve it for testing. The Conquest illustration is a draft to harmonize with Survival.
- Map names and options in the prototype are examples. Saved configurations are distinct from eventual match snapshots. No live leaderboards yet.
- Keep the strategy view. No first-person takeover or elaborate climate simulation. Solo minigames are optional. Power choices occur between rounds. Boss rewards expire. King rules remain provisional.
- Use the active design before “Design archive” for specifics and performance targets. Earlier tools, names, mockups and proposals do not override these decisions.

## Recorded with the Blender asset set (December 22, 2026)
**Requested by Ruben**
- Every character, building, vehicle, ship, crop, mine and terrain piece is modelled in Blender, with realism and soldier-to-building proportions close to Cossacks 3 and Red Alert 3. Those games are inspiration only; nothing is copied.
- Avoid nails and similar small studs unless they clearly improve the design.

**Conflict resolved provisionally**
- The RTS master prompt describes modern roles such as power plants, tanks and aircraft. This file fixes one Renaissance era. The roles are therefore period inventions: waterwheel (power), smelter (refinery), command wagon (mobile headquarters), turtle engine and war wagon (armour), glider, ornithopter, war kite and balloon (air), and diving boat (submarine). Magical bosses in the design archive were not modelled.

**Proposals awaiting approval**
- Three liveries: azure rook, crimson eagle and lagoon anchor, with their specialist units.

## Recorded with the playable battle (December 22, 2026)
**Requested by Ruben**
- Walking, working and dying animation for everyone, mines people enter, construction phases, and collapse at any phase.
- Shelters for the King that grow with the ages, land, river and air transport, more flying machines, tunnels and cannon animation.
- Both sides start in darkness. A place brightens only while someone of yours is there. People can cross forest unseen.
- Many icons, and a popup saying what each building is for.

**Chosen while building, open to change**
- In-game art is rendered from the Blender models to sprite sheets at 36 pixels a metre, seen from five directions and mirrored for the rest.
- The minimap sits bottom left. The Map size option is gone because each map has one size.
- Sheltering in the hall is allowed from the start, so the King is never without cover.
- The aerial screw and airship go beyond the machines in the original design. They follow Renaissance drawings and stay late-game.
- Costs, health, tunnel length (110 m) and hiding distance (5.5 m, 13 m for foresters) are first-pass numbers.

**Requested by Ruben, later the same day**
- A working tutorial, more content shown with its unlock level, and levels that cost resources.
- Build and train as much as the player can pay for. No building or queue limits.
- Action-driven medieval music, more ships, flyers and other transport.
- A build menu like Red Alert's, showing what each building unlocks. The layout idea is the inspiration; its art and icons are original.

**Chosen while building, open to change**
- Population is still limited by houses. The rival stops at 220 people to keep the game smooth.
- Placing a building on trees fells them and gives a little wood.
- Until a unit has art of its own, it borrows the closest existing figure (`KIN` in `render.ts`).

**Requested by Ruben, later again on December 22**
- The King has health, a purse, a forest escape, and can lose by being surrounded.
- Animals must be useful as food or go, and must not stand inside buildings or crops.
- More maps where rock and mountains block sides, so walls matter.
- Better faces only, leaving the rest of the figures as they are.
- A cleaner screen: design only, no change to how the game plays. A two-finger click puts away a picked building.

**Chosen while building, open to change**
- King: 650 health. Purse starts at 200, grows slowly, holds 250 per level. Loyal guards cost 75, a new hall 200.
- Four or more enemies around him with too few defenders capture him in 9 seconds. A fallen hall loses 30% of the treasury; a King inside escapes to the nearest forest.
- A King left without a hall for 3 minutes risks being betrayed: his position is shown to the rival now and then.
- Meat: sheep 100, cow 220, deer 130.
- The interface dropped its brass corner knobs and wood grain. Command buttons carry their names, and orders show only the current task.
- Portraits are taken at eye level so faces show. Battlefield figures keep the game's camera.

## Money and admin panel, December 23
**Asked for by the owner**
- Much more money and resources coming in.
- Small admin commands to control money and similar things, opened with the code 0.

**Chosen while building, open to change**
- Each load your side delivers is worth 2.5 times as much; the rival's is worth 1.5 times. Deposits still shrink by the plain amount, so they last. This tilts normal matches towards the player.
- The town hall pays 1 gold a second per kingdom level and each house 0.12. The rival gets 60% of that.
- Standard start is 800 food, 900 wood, 500 stone, 500 gold and 200 iron. Numbers are `SUPPLY`, `YIELD` and `TAX` in `game/src/game/data.ts`.
- The code is a convenience lock, not security: anyone reading the page's script can find it. Matches where a command was used stay off the leaderboard. Switches are stored in the save.

## Exploring the dark, December 23
**Asked for by the owner:** soldiers explore the dark parts of the map, open them when they go there, and the land does not close again when they leave.

**Chosen while building, open to change:** explored land stays at full brightness. Enemy soldiers there are still only seen while one of your people or buildings is near, so ambushes and a hidden King keep working. The small map shades unwatched land lightly.

## Guard, blocked paths and secret passages, December 24
**Asked for by the owner:** soldiers can be told to guard a place or building; a message when everything is blocked, saying which wall to demolish; secret passages and tunnels so either side can move unseen.

**Chosen while building, open to change:**
- Guards meet enemies within about 20 m of what they guard, never chase far, and walk back to their posts.
- Tunnels existed before, but both ends could be seen. Now each end is hidden from the other side until a soldier comes within 8 m (scout 15 m, lookout building 18 m) or sees somebody climb out. The owner of the tunnel is told when it is found.
- Digging distance raised from 110 m to 200 m, for both sides, so a tunnel can reach the other town. The mountain bases are about 300 m apart.
- Royal Keeps and Hill Castles can dig a secret passage. "Slip away" sends everyone inside out through it.
- Asked for by the owner: your own people underground are shown as small shadows with dots, on the ground and on the small map. The other side never sees them. The King's dot is gold.
- The rival King digs too, except on Beginner. Part of some attacks comes up behind the player's town. If his tunnel is found he gives it up and digs another.

## Extra rules, December 24, evening
**Asked for by the owner:** new rules are switches, off by default, so the normal game stays the same. Mill power, Brave King, different starting deposits, a retreat horn, a battle graph, more enemy kinds in the waves.

**Chosen while building, open to change:**
- All switches sit on one "Extra rules" row of the New Game page.
- Mill power: Windmill makes 6, Inventor's Watermill 10. Siege Workshop and Glider Tower need 4 each, Royal Forge and Royal Academy 3, Cannon Tower 2. Short of power they run at the share they get; under a third they stop. Everything else never needs power.
- New deposits: both towns get the same deposits at the same distance, turned or mirrored.
- Survival: fire kites from wave 12 and bombers from wave 17, one at first.

## King Hunt, December 24, evening
**Confirmed by the owner:** King Hunt is one of the five modes; the captured King is brought home, with a last chance to rescue him; clues are a switch; the decoy King is bought by the player; Quick Battle is a button.

**Chosen while building, open to change:**
- (Replaced the same evening by the owner's XP rule below: a King can be killed again.)
- He walks slowly to the captor's town hall while soldiers of that side are with him. Outnumber them for about 5 seconds and he is free. Left alone he slips away after 10 seconds.
- The computer King buys a decoy at level 2 and hides in the forest himself. He does this only in King Hunt.
- Decoy: 80 food, 120 gold, one at a time, in every mode.
- Footprints stay two and a half minutes. Decoys leave them too.
- Quick Battle: random finished map and rival, a village and ten soldiers each, full stores, no peace first. The choices on the page stay as they were.

## XP for the enemy King, December 24, night
**Confirmed by the owner:** bringing the enemy King home gives more XP than killing him. Order: killing < surrounding < bringing him home.

**Chosen while building, open to change:**
- 100, 200 and 400 XP. A new level every 500 XP. Kept on this computer. No XP with admin help or in the tutorial.
- Conquest pays 100 or 200. Bringing him home is only in King Hunt.
- With the King as prisoner, a button ends the battle at once for 200 XP. Walking him home pays 400, but he can be freed on the way.
- King Hunt: right click takes him alive, Attack (A) and a click kills him. In every mode, soldiers who surround a King stop hitting him unless they were ordered to attack him.

## Castle Siege, December 24, night
**Confirmed by the owner:** Castle Siege is one of the five modes.

**Chosen while building, open to change:** the player attacks or defends. Eight towers, stone walls, two gates and a small town stand from the start. The other side starts with 24 soldiers, two rams and two catapults. The castle wins if it holds for 20 minutes after the peace; it falls with its hall or its King. Taking or holding it pays 200 XP.

**Castle Siege balance, same night:** the first version could not be won by the attacker. Now 34 soldiers, three rams, two catapults and two trebuchets attack 24 defenders at Normal (12 at Beginner, 36 at Expert), and a computer's castle feeds at most 50 people.

## Lost things, December 24, night
**Confirmed by the owner:** things to find on the map, as a switch.
**Chosen while building, open to change:** eight things in pairs, equally far from both towns: two pairs of supplies (200 of what you have least), one pair of tents (three soldiers join), one pair of healing wells (they stay and heal both sides).

## Old forts, December 24, night
**Confirmed by the owner:** fortresses that can be occupied; they are yours only with people inside; if those die or the enemy captures it, it becomes theirs; loot nearby such as coins, turned-over caravans and wagons.
**Chosen while building, open to change:** a switch called Old forts; one or two pairs, each pair equally far from both towns; room for 12; walls cannot be broken, but every hit wounds somebody inside; wagon 100 wood and 50 gold, caravan 100 food and 100 gold, chest 150 gold.

## Story Mode, December 24, night
**Confirmed by the owner:** eight missions that end on a cliffhanger; the goal is told, never the way; names as in `story/`.
**Chosen while building, open to change:** a Story plaque on the home page, because the seven old buttons are part of the painting; mission 1 has no building, no treasury and no purse; three levels (Easy, Normal, Hard); medals once won stay won; one checkpoint is kept, at the river; story battles give no records and no experience. Mission 1 numbers differ from the plan: see the end of `story/missions/1-the-burning-town.md`.
**Bridge on Arno Valley:** the moving water was drawn over the planks in every mode. The water now leaves them free (`deck` in `land.ts`).

## Swimming, December 24, night
**Confirmed by the owner:** swimming, with its animation.
**Chosen while building, open to change:** villagers, militia, spearmen, archers and scouts swim across water up to 45 m wide when they are told to walk. In the water they move at 42% of their speed, cannot fight, and can be shot. An attack order still takes the bridge. The King, armour, riders, wagons and engines cannot swim, so bridges, fords and ships keep their use. The computer's people do not swim yet.

## Public on GitHub (December 24, 2026)
The owner chose to keep the GitHub repository and its website public: https://iron-renaissance.github.io/ . This replaces the earlier "keep source private" rule for this repository only. Never upload secrets, the art backup folder or vault notes. Ask before publishing anywhere else.

## Mouse controls (December 24, 2026)
Owner's request: hold the left or right button and drag to move the view, scroll to zoom. A right click without dragging is still an order, given when the button is let go. The selection box is Shift + drag. Settings: 'Left drag selects soldiers' and 'Two fingers move the map' bring the old behaviour back; both are off at first.

## Mouse controls, changed (December 25, 2026)
**Confirmed by the owner:** one press and drag selects people or an area; double-click, hold and drag moves the view. This replaces the left-drag rule of December 24.
**Chosen while building, open to change:** moving the view keeps whoever was selected; Shift adds to the selection; dragging with the right button still moves the view too; the old setting for left drag is gone.

## Publishing (December 25, 2026)
Owner: finished work that passed its tests goes to the public GitHub repository without asking again, the later missions' pictures included.

## Rival armies that find nobody (December 25, 2026)
**Chosen while building, open to change:** an army that reaches a guessed place and finds nobody goes on to the nearest building its King knows of, or searches unseen land. Fewer than four stragglers walk home. Beginner is unchanged. This makes the rival a little more active from Easy up.

### Kingdom powers, set by battles (December 25, 2026)
Each power is meant to be worth about 5% more soldiers in the field. Solmere and Norhald get a little less there because they also build or train faster. This replaces the first numbers, which were guesses. Tunable, in `rivals.ts`.
- Solmere: builds 20% faster, buildings 15% stronger, soldiers 6% more health. Astravale: 12% more range, archers and gunners hit 12% harder. Zahran: cavalry 15% faster, hits 15% harder.
- Norhald: trains 20% faster, foot soldiers 7% more health. Jinhai: engines fire 8% faster (wider blasts dropped: far too strong). Valmora: spearmen 10% more health, healing 30% better.

### Goals nobody can reach (December 25, 2026)
A soldier sent onto a building walks up to it. If a place is closed off, he goes as near as he can. Soldiers without bows strike a mine when the miner inside cannot be reached.

### Story Mode leaves the menu, new things come first (owner, December 25, 2026)
The owner wants Story Mode out of the game for now, mission 1 included, with everything kept. The home page has no Story button; `/?story` brings it back for work and tests. The other kingdoms' own buildings (C2) are a big job for later. New things come first: weather and night, heroes, own machines, spies, daily challenge and medals (order suggested, the owner may change it).

### Weather and night (December 25, 2026)
A switch, off by default. The sky follows from the battle's number and its clock (`weather.ts`), so nothing is saved and both sides always have the same sky. Clear for 2 to 3.5 minutes, then something else for 1.5 to 2.5 minutes; every second time it is night. First numbers, tunable: night, people see 70% as far; fog 55%; rain 90%, bows and hand guns reach 85% as far, and fire arrows burn half as well. Engines, ships and towers keep their reach in rain.

### Heroes (December 25, 2026)
A switch, off by default. Each side starts with one named general (`GENERALS` in `rivals.ts`); in Survival only the player. He costs nothing, takes no room and cannot be trained. Charge: soldiers within 16 m run 25% faster and hit 20% harder for 10 seconds. Shield wall: they take 35% less damage for 10 seconds. Each can be used once a minute. He grows with kills like other soldiers, and 150 seconds after falling he is back at the hall with what he learned. His death never ends a battle. First numbers, tunable (`HERO` in `sim.ts`).

### How to Play covers every single thing (December 25, 2026)
Owner's wish. `game/src/game/guide.ts` holds the lessons. Lists of people, buildings, machines, upgrades, decrees, powers and kingdoms come from the game's data; every name leads to its Dictionary page. Every new extra rule must get a lesson with its `flip`, and every new key a line. The rule check "names every single thing" fails otherwise.

### Playing with a friend (December 25, 2026)
Owner's wish: it must work when Wi-Fi blocks it. Both computers run the same battle and send only orders (`duel.ts`), through a small relay (`game/server/`), never directly to each other. The line (`link.ts`) is a WebSocket; where that does not get through, ordinary web requests do the same job. If a network blocks the relay's address itself, the game does not try to hide or get around that. The relay stores nothing and needs no names: a room code of six letters and a random key. Every order is checked: only your own people, only allowed orders. Every five seconds both sides compare a fingerprint of the battle. Known limit: each computer knows the whole battle, so somebody who changes the program could look through the fog.

### Nobody attacks during the preparation time (December 25, 2026)
Owner's wish, in the normal game and not a switch. While `prep` runs (`World.peace`), neither side can choose enemies as targets, hurt people or buildings, or capture the King. An attack order is refused with the time left; hunting is allowed. A horn sounds when it ends. It counts in Conquest, King Hunt, Castle Siege and battles with a friend. Survival keeps the time as the wait for the first wave. "None" means no peace. Until the horn nobody comes within 75 m (`KEEP`) of the other side's hall, on foot, by water or in the air, and nobody builds there; both sides alike, the computer included (owner's wish, December 25).

### New Game in sections (December 25, 2026)
Owner's wish: not one big page. Five sections, one at a time: Way to play, Map, Kingdoms, Start, Extra rules. The line below always sums up the choices, and Back, Quick Battle and Begin Battle are always in view. New settings go into one of these sections. Browser tests press settings with `tests/press.ts`, which opens the right section first.

## Computer levels and homes, December 25, 2026
- Owner: the computer must be able to do everything in the game and be smart; five levels plus one that keeps adjusting to the player. Levels now differ in `mind` (0 to 4) as well as goods. Hard and Expert get fewer free goods than before (work 1.25 and 1.5, before 1.4 and 1.8), because they play better.
- "Fits you": a hidden number from 0 to 4 in the player's settings. It changes after each battle, and by at most 0.6 during one. Battles against a friend, the tutorial and battles with admin help do not count.
- Owner: few buildings that send out people, instead of many houses. House 20 places (was 8), 100 wood (was 50), a free villager every 45 s; Town Houses 60 places, every 20 s; Military Quarters 30 places, a free soldier every 40 s. Free villagers stop at 14 + 6 per kingdom level, so the army keeps its room (my choice, not yet confirmed). Not in Story Mode.

## Endless Survival, bosses, tutorial and building places, December 26, 2026
- Owner: Survival is an endless chain of lands with 2 to 6 waves each, not always the same number. Then an army too big to beat comes, and there are 3 minutes to pack up and choose one of two roads. King, soldiers, villagers, upgrades and some goods come along; buildings stay behind. The score is the number of lands reached.
- Every land adds a clear step in strength (2.5 waves' worth) because everybody you saved is still with you. Measured with a simple script player only; a first guess for real players.
- Owner: many bosses without drawing endless ones. A boss is a leader, an army and one of ten tricks; from land 4 two come together, from land 8 three.
- Owner: the tutorial is played, not read. It goes level by level, circles or underlines the thing to use, and every step, list and part can be skipped. "How this works" has the details.
- Owner: "too close to the hall" and buildings that block mines must not get in the way. A building now slides up to 16 m to the nearest free place, and ground over deposits is kept for mines.

## Your own machine, December 26, 2026
- Owner: building your own machine is a rare reward, only in Survival.
- Chosen by Claude, open to change: every beaten boss leaves one part, of the kind you have fewest of, so three bosses always make one machine. Parts are used up. One machine at a time, built at the hall for 300 wood, 250 iron and 200 gold. It travels with the King.
- Measured by script: most machines beat 20 mixed soldiers and lose to 40. The dragon was made weaker after it beat 40 almost unhurt; with its best parts it still beats 40.

## Spies, daily challenge and medals, December 26, 2026
Owner's idea for spies: he looks like the enemy's own people for a time, with a timer above his head, and shows his owner the enemy's part of the map if nobody notices him. Chosen by Claude, open to change:
- Spies are an extra rule, off at first. Trained at the Forester Camp from level 2, 60 food and 90 gold. Disguise 60 seconds, rest 30. Ten seconds within 18 m of the enemy hall show that whole town for 60 seconds.
- Scouts, foresters, assassins, generals, kings, towers, tree houses and observatories see through him close by. A wound gives him away. The computer sends spies from Normal up.
- Daily challenge: one battle a day made from the date alone, so it is the same for everybody without a server. 150 to 300 XP, once a day. No winner's list, because nothing is sent anywhere.
- Medals: twenty, kept in the browser like the records. Battles with admin help, the tutorial and battles with a friend earn none.
