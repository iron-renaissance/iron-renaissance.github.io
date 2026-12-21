# Iron Renaissance — Age of Invention

**Build a fortified city, command an army and use Renaissance engineering to reshape the battlefield.**

Game design document · December 21, 2026 · Browser real-time strategy · Formerly Royal Gambit

**Project status.** The browser prototype supports menu navigation, click sounds, saved setups and loading screen previews. The game systems below describe the intended build. The king rules are a working proposal for playtesting. The final victory and defeat conditions are still open.

**Use this edition for development.** The [design archive](#design-archive) preserves the previous file for reference. Older instructions inside it, including its “Current decisions” heading, are historical. This is a design specification. It does not claim a working build or tested performance.

| Jump to | Main question |
|---|---|
| [The first ten rounds](#the-first-ten-rounds) | What makes a player start another round? |
| [Modes and victory](#modes-and-victory) | How do Survival, Conquest and later modes differ? |
| [Kingdom and economy](#kingdom-and-economy) | What do villagers, buildings and resources do? |
| [Map and construction](#map-and-construction) | Why does location matter? |
| [Armies and command](#armies-and-command) | How do players control, develop and counter armies? |
| [Royal Council](#royal-council) | How do buffs, combinations and contracts work? |
| [Boss powers](#boss-powers) | What do you win by defeating a commander? |
| [Solo settings](#solo-settings) | When do minigames and harder challenges appear? |
| [Records and saves](#records-and-saves) | What survives a round, a loss or closing the browser? |
| [Art and performance](#art-and-performance) | What does the player see and what must a Chromebook handle? |
| [Release plan](#release-plan) | What belongs in the first playable test, V1 and future releases? |
| [Decisions and open questions](#decisions-and-open-questions) | What was removed, deferred or left unresolved? |

## The first ten rounds

**Infinite Survival example.** For the other launch mode, see [Conquest](#conquest-at-launch).

The player stays in the strategy view. Construction, harvesting and training overlap with scouting and fighting. The settlement persists between invasions. Each victory changes what you can do next.

1. **Settle.** Place the first buildings on a mostly natural map. Assign a group to timber, another to food and another to construction. Find room for houses and a defensible escape route.
2. **Prepare.** Scouts reveal likely approaches and enemy forces. Set rally points, queue troops and face formations toward the crossing. Start the next invasion early if ready.
3. **Defend.** Give orders from above. Workers follow existing assignments, towers fire and reinforcements rally automatically. Pull civilians back, hold a gate, flank a ram or move the king.
4. **Choose.** Pause solo play for the Royal Council when the wave or strategic round ends. Pick one of three randomized cards. A selected contract becomes an objective for a later round. No quest window interrupts the fight.
5. **Expand.** Repair breaches, promote survivors, recover equipment and push toward a mine or tunnel. Save and leave or start again from the same battlefield.

### One possible run

| Moment | What happens | Decision |
|---|---|---|
| Opening | The nearest gold vein lies beyond a damaged bridge. | Repair it early or spend the wood on a palisade. |
| Rounds 1–2 | Early attackers approach the farms. The Council offers faster building, piercing arrows or more gold at the expense of stone. | Decide which advantage will shape the opening. |
| Rounds 3–4 | Scouts find a tunnel past the bridge. A veteran division is ready for reinforcement. | Guard both exits or use the tunnel to flank the next assault. |
| Round 5 | An elite cavalry commander attacks. | Brace spearmen at the crossing and keep a reserve near the king. |
| Rounds 6–9 | The enemy has seen the wall defense. Its crews bring siege equipment. | Raid the crews and salvage the ram, or pull back and repair. |
| Round 10 | The Siege Lord bombards the outer wall. Defeating him grants his barrage. | Choose where to use it before its displayed expiry. |
| Next round | The outer wall is still broken. The army still has its veterans. | Cover repairs with the captured power or spend it opening a route to the next outpost. |

This illustrates the loop. Starting layouts, first enemies, Council draws and commanders vary. There is no fixed ten-round script or random wave modifier deck.

## Modes and victory

**V1 launches with two solo modes, Infinite Survival and Conquest.** Both share the same kingdom building, combat, upgrade and save systems. Multiplayer is planned for later.

| Mode | Objective and rhythm | Record |
|---|---|---|
| **Infinite Survival · V1** | Protect one king against escalating invasions on an expandable map. Elite encounters around every fifth wave, major bosses every tenth in place of the elite. Keep playing until the king falls. | Highest fully cleared wave |
| **Conquest · V1** | A finite war against one or more independently developing kingdoms. The opposing king is the target. Attack whenever you choose. Council breaks at the end of a strategic round. Rival commanders can appear without a scheduled boss fight. | Fastest victory under common challenge conditions |
| **Multiplayer · later** | Private rooms, cooperative Survival, duels, teams, shared kingdoms and eventually free-for-all. In The Invader one human spends a growing invasion budget and commands major bosses against defenders. | Separate team-size, mode and competitive records |
| **Historical Evolution · deferred** | Carry one settlement from the 1800s through industrialization, the world wars, Cold War, digital era and 2020s. Advancement depends on research, infrastructure, population and investment. | Separate era and difficulty records |

## The Age of Invention

One fictional era combines medieval kingdoms, Renaissance gunpowder and experimental machinery. The visual balance is roughly 60% medieval, 25% Renaissance and 15% inventions. Grow from a village to an empire within this world. There is no mandatory timeline. Historical Evolution remains a separate idea for later consideration.

Use timber, linen, stone, iron, brass, rope, water power and gunpowder. Knights and longbowmen can serve alongside pikemen, musketeers, cannon crews and engineers. Keep mechanisms visible so players can understand how an invention works. Exclude magic and futuristic equipment.

### Inventions to prototype

These are candidates for playtesting. Decide which make V1 after testing their tactical value and performance.

| Invention | Decision for the player |
|---|---|
| Waterwheel workshop | Build beside a river for access to machinery or keep production behind walls. |
| Counterweighted drawbridge | Leave a supply route open for returning workers or raise it to slow attackers. |
| Armored war wagon | Protect a repeating ballista on an open road or use lighter infantry on narrow paths. |
| Canvas glider | Use a high launch point to scout an approach before committing the army. |
| Timber crane | Commit workers to a forward crossing while maintaining defenses at home. |

**Example encounter.** A rival advances while a supply cart is still across the river. A glider reveals a second column approaching the ford. The player can raise the bridge early, send cavalry to cover the cart or divert the war wagon to the ford.

The Crown & The Outlaws is a separate game concept. Its factions are outside this design.

### Conquest at launch

Start with a finite solo war against a CPU kingdom. Both rulers can be attacked from the opening. The CPU gathers resources, builds its own settlement, trains troops, scouts and chooses when to raid or defend. Cutting off its mines affects what it can afford. Destroying its castle can force a retreat, but the enemy king must fall to win. Losing your own king ends the match.

The Royal Council appears at strategic round boundaries. Construction, orders and positions carry over. There are no scheduled bosses or Survival milestones. Rank victory times separately from Survival wave scores under comparable conditions. One rival is the initial test case for the broader multi-kingdom design.

## Kingdom and economy

**Workers are autonomous and individually selectable.** A villager assigned to timber finds a tree, chops, carries logs to storage and repeats. A depleted target sends the worker to another valid site. A temporary gate repair can finish with that same worker returning to the forest. Evacuate civilians during danger, then resume their previous assignments.

- **Food** recruits and sustains expansion of the workforce and army. No individual hunger simulation.
- **Wood** funds early buildings, bows, bridges and siege equipment.
- **Stone** supports durable fortifications, towers and castles.
- **Gold** pays for advanced recruitment, research, trade and upgrades.
- **Iron** supports armor, weapons and advanced military units.
- **Housing** caps the combined civilian and military population. Losing housing blocks further recruitment above capacity. Existing people survive.

Work assignments include farming, logging, mining, building, repair, smithing and trade. Use a workforce panel for job counts, priorities and idle workers. Workers visibly carry resources. Warehouses shorten trips. Avoid requiring a player to schedule deliveries by hand.

### Kingdom expansion

| Tier | Settlement | New options |
|---|---|---|
| I | Hamlet | Worker economy, militia, wooden structures |
| II | Village | Barracks, archery and watchtowers |
| III | Town | Stone defenses, cavalry and smithing |
| IV | Citadel | Siege workshops, elite troops and castles |
| V | Empire | Royal divisions, advanced defenses and early cannons |

### Building catalogue

The following is the proposed building pool. The [release plan](#release-plan) distinguishes launch targets from later content.

- **Civilian and economic** — Town Center, House, Farm, Windmill, Lumber Mill, Quarry, Gold Mine, Iron Mine, Warehouse, Market, Blacksmith and Academy.
- **Military** — Barracks, Archery Range, Stables, Siege Workshop, Training Grounds, Hospital and Royal Academy. The training buildings still need distinct roles before both make a release.
- **Defense and expansion** — Wooden Wall, Stone Wall, Reinforced Wall, Gate, Watchtower, Archer Tower, Ballista Tower, Cannon Tower, Barricade, Outpost, Fortress, Castle and Bridge.

Buildings take time. Preview placement and rotation, assign workers, watch foundations and scaffolding appear, then activate the finished structure. Additional workers speed the task with diminishing returns. Queue, prioritize, cancel, upgrade, demolish, repair and rebuild. A damaged settlement can use existing foundations to rebuild at reduced cost. Bridge repairs and remote outposts should compete with spending on the capital.

## Map and construction

Generate grassland, forests, rivers, rocks, hills, cliffs, deposits and crossings. Protect starting access to essential resources and reachable routes. Use a seed to reproduce the layout. High ground improves observation, forests conceal movement, and bridges and passes concentrate forces. Different maps change the player's opportunities through geography.

**Exploration awards infrastructure only.** An abandoned fortress becomes a forward base after repairs. A tunnel bypasses a mountain. A watchtower reveals the valley. A ruined settlement offers foundations. Other possibilities include damaged bridges, quarries, mines, old perimeter walls, hidden valleys, shallow crossings and future docks. Discovering a location never rolls a card, spawns a magical reward or drops treasure. An abandoned camp may provide a usable structure. Council cards and boss powers remain separate.

**Construction → Defenses & Infrastructure** contains trenches, wooden spikes, temporary bridges, drawbridges, moats, barricades, archer platforms, siege ramps, defensive ditches, traps, explosive barrels and temporary fortifications. Build them with time and materials through the existing construction commands. Keep engineering out of a separate management screen.

**Placement bonuses stay limited.** Farms benefit from windmills. Short storage trips improve gathering. Elevated towers see or reach farther. Nearby smiths may speed equipment delivery to barracks. Avoid a web of mandatory adjacency bonuses. These are candidates for testing.

### Damage players can read

| State | Visual feedback and consequence |
|---|---|
| Healthy | Intact materials and normal operation |
| Worn | Chips, dents and darker shading. Normally supported walls at 60–70% remain standing and useful. |
| Weakened | Missing stone, deeper cracks or split planks. Builders can intervene. |
| Critical | Dust, leaning and a warning before local failure. Pull units away or rush a repair. |
| Destroyed | A persistent breach, ruined foundation or broken bridge alters movement until repaired. |

Use health, armor and local support. Wood splinters and burns, stone cracks, metal bends. Projectiles follow visible arcs, cavalry pushes lighter units and siege impacts open specific wall segments. Avoid uncontrolled chain collapses. Loose debris, fallen soldiers and subtle optional blood clear in about 3–5 seconds. Damage to the terrain or structure stays legible. Engineers and builders handle repairs. Small visual effects never block a path after cleanup.

## Armies and command

The player controls people by giving orders. The camera stays above the field, including when the king is selected. No takeover key, first-person combat, manual riding or worker possession.

| Input or command | Result |
|---|---|
| Left click, drag, double-click | Select a unit, a group or nearby units of the same type |
| Right-click | Move, gather, build, repair, attack or interact with the target |
| Shift and right-click | Queue successive orders |
| Ctrl and number, then number | Assign and recall a control group |
| S, H and Space | Stop, hold position and pause solo play respectively |
| Drag facing, use formations | Set width and direction for lines, columns, squares, wedges, circles, shield walls or loose spacing |
| Army orders | Attack-move, focus fire, patrol, guard, follow, escort, retreat, garrison, ungarrison and capture |
| Production | Recruit once, a fixed quantity or continuously. Pause on shortage and resume automatically. Rally to a location, wall or commander. |
| Camera | Keyboard or edge scrolling, mouse wheel and trackpad zoom. Keep labels readable at different zoom levels. |

### Army development and chess roles

The king is the loss condition. The queen commands flexible forces, rooks organize fortifications, bishops support recovery and knights lead mobile attacks. Ordinary soldiers are pawns who can earn promotion. Retain the distinction between a royal commander and a regular cavalry unit. Check warns about a threat. Royal guards can intercept attacks. A successful attack on the enemy king ends Conquest. Free movement applies everywhere.

- The larger roster includes militia, swordsmen, spearmen, pikemen, shield bearers, heavy infantry and royal guards. Ranged options include archers, longbows, crossbows and early hand cannons. Mounted options include scouts, light cavalry, heavy knights and mounted archers.
- Siege options include rams, catapults, trebuchets, ballistae, siege towers and cannons. Officers, standard bearers, medics, spies, scouts and military engineers are support candidates.
- **Specialization** gives a surviving force a role. Archer branches can favor long range, armor penetration or fire. Cavalry can favor heavy charges, mounted archery or lances. A siege crew can specialize in range, fire or multiple projectiles. These are military choices within one era.
- **Veterans and morale** operate at formation scale. A surrounded division that loses its officer may retreat or surrender. Elite formations can hold longer. Keep manual retreat, defensive stances and meaningful flanking. Avoid tracking personal inventories or individual fatigue.
- **Captured equipment** survives as an identifiable recoverable object, distinct from debris. Send workers to recover an abandoned ram, damaged cannon, catapult, siege tower or cart. A crew must secure and repair it before use.

### Enemy decisions

Use actual enemy forces and intelligence. A scout that sees massed archers can inform a shield-heavy response. Failed cavalry assaults can lead to a ranged approach. A defended bridge can provoke a flank. Unprotected mines attract raids. Opponents learn from repeated encounters within the run. Let players deny intelligence and deceive scouts. Avoid randomly applying invasion-wide armor, speed or health modifiers. In Conquest, opponents must build, recruit and pay for their armies.

## Royal Council

**Choose one of three cards after each cleared Survival wave or at the end of each Conquest round.** The game waits for the choice in solo. Keep previously selected upgrades until the run ends unless a card states a shorter duration. The working five tiers are Common, Rare, Epic, Legendary and Mythic. Preserve the draft and random sequence when saving.

The aim is to build strong combinations across economy, infantry, ranged units, cavalry, siege, defense, construction and commanders. A player can lean into archery and walls, cheap infantry, cavalry, veterans, a wealthy expanding kingdom or siege engineering. Let the choices shape that identity over time.

### Proposed card pool examples

| Kind | Examples |
|---|---|
| Straight buffs | Archers fire 25% faster, cavalry moves 30% faster, construction accelerates 20%, mining gains 40%, housing gains 15%, projectile range rises 20%, walls gain 50% durability or recruitment accelerates 25%. |
| Battlefield effects | Piercing Volley passes through several targets. Last Stand speeds up troops below 25% health. Heavy Impact adds a secondary shockwave. Counterattack rewards holding a gate. Royal Banner strengthens troops near the king. |
| Economy and production | Scavengers recovers materials from destroyed siege gear. Field Recruitment allows troops to train at captured camps. Double Shift enables parallel recruitment. Emergency Militia helps workers defend themselves. |
| Terrain and formations | High Ground strengthens elevated towers. Shield formations reflect projectiles. A cavalry charge can knock light troops back. |
| Rare opportunities | A visiting merchant offers foreign recruits, uncommon equipment, building plans, a temporary mercenary force or intelligence for resources already earned. Merchant availability is a proposal for later testing. |

| Trade-off | Benefit | Cost |
|---|---|---|
| Glass Cannon | Archers deal 80% more damage | 40% less health |
| Iron Legion | Infantry gains 60% armor | 25% slower movement |
| Mass Production | Double recruitment speed | Recruits have 20% less health |
| Golden Kingdom | Double gold production | Stone production falls 30% |
| Fortress Doctrine | 75% more building health | Construction takes 25% longer |
| Bloodlust | Attack speed rises after eliminations | Less effective healing |

All numbers are starting points for balancing. Secret combinations can evolve several compatible buffs into one clear battlefield effect.

- **Inferno Barrage** combines fire, piercing and multiple arrows into a burning volley.
- **Thunderhoof** combines heavy cavalry, speed and knockback into shockwave charges.
- **Carpet Bombardment** combines explosive catapults, range and double projectiles.
- **Iron Wall** combines reinforced shields, formation bonuses and projectile reflection.

Keep earned promotions meaningful. Exclude Revolution, which offered immediate mass promotion. Keep the ordinary king-death rule intact. The former heir, repeated resurrection and army teleportation are outside the current working pool.

## Boss powers

A boss shows an ability in battle. Defeat that commander and **use the same ability yourself**. The power comes from the defeated commander and sits beside the ordinary Council reward. Scouting should expose a weakness before the fight. No boss ability permanently carries into the next run.

| Commander | What the enemy does | What the player earns |
|---|---|---|
| Siege Lord | Bombards the defenses with siege batteries | Target an area for an artillery barrage |
| Horde King | Launches a mass cavalry charge | Call mounted reinforcements from the map edge |
| Iron Emperor | Protects his formation with reinforced armor | Temporarily reinforce the army |
| Architect | Rapidly builds forward defenses | Complete selected defensive construction immediately |
| Black General | Conceals a flanking force | Temporarily conceal one formation |
| Conqueror | Takes structures rapidly | Accelerate building capture |
| Twin Kings | Synchronize attacks from two directions | Temporarily double a formation's fighting strength |
| Admiral | Controls naval approaches | Naval ability reserved for water-based warfare later |

**Duration.** A one-round power expires at the end of the next playable round. A match power expires when the current run ends, including an endless Survival run. Saving and continuing preserves the original expiry, cooldown and remaining charges. Display the duration before accepting a power and beside its command icon. Activation stays in the RTS interface.

**Balance proposals.** Use charges or cooldowns, with at most two equipped powers as an initial test. Ordinary boss powers could last one round and legendary ones the rest of the match. The exact cap, rarity mapping and cooldowns are open. Prioritize the first five commanders in the table. An Invader player can later control the invading boss through strategy commands.

## Solo settings

### Optional minigames

Offer a solo settings toggle. A player who enjoys skill challenges can enable them and earn performance-based advantages in their own run. A player who disables them can manage a complete kingdom through normal orders. Minigames never appear in multiplayer. Do not apply one player's settings to everyone.

Offer these activities between rounds so attention stays on the battlefield during combat. A standalone archery or catapult challenge does not switch the live game into personal combat. The initial candidates are archery, construction and catapult aiming. Smithing, mining and cavalry practice remain possible later additions.

| Activity | Optional solo reward |
|---|---|
| Archery | Accelerate ranged recruitment or earn an elite archer for a perfect result |
| Construction | Advance one pending building project |
| Catapult aiming | Improve siege accuracy for a limited period |
| Blacksmithing | Temporarily improve equipment |
| Mining | Earn additional resources |
| Cavalry practice | Improve a division's charge temporarily |

### Advanced contracts

These have a separate setting from minigames. They are voluntary and never interrupt a battle. They change what the player agrees to attempt, without randomly altering the enemy army.

- **Off** hides advanced contracts.
- **Adaptive** offers them only after sustained strong performance. The qualifying threshold needs playtesting.
- **Always available** is explicit opt-in, including for a new player.

Possible contracts include an early invasion for extra resources, a tower-free defense for a rare upgrade, overlapping assaults for a chance at a legendary reward, defending an exposed settlement for workers, preserving every building for an upgrade or defeating the commander first for equipment. The player can ignore the offer. Keep these separate from routine Council buffs so declining a challenge leaves an ordinary progression path.

## Records and saves

| Progress | Lifetime |
|---|---|
| Decrees and military research | Current run unless explicitly timed |
| Boss powers | Next round or current match only |
| Soldier experience and promotion | While that soldier survives |
| Structures and upgrades | While the structure survives, subject to repair and reconstruction |
| Settlement tiers | Current kingdom |
| Kingdom milestones | Infinite Survival only |
| Records, discovered combinations and cosmetic recognition | Across runs, without permanent combat advantages |

### Infinite Survival milestones

Visual rewards mark a long campaign. Example targets are a town square at 100 citizens, a grand marketplace appearance at 500, imperial architecture at 1,000, a captured banner for the first boss and a victory monument for five. Rounds 25, 50 and 100 could unlock increasingly elaborate castle and capital appearances. The scale is aspirational until tested on a Chromebook. Ordinary Conquest and short battles do not trigger these milestones.

### Fair comparison and continuity

- Track personal best, global and weekly highest cleared wave and friend challenges. A shared seed should reproduce terrain, starting conditions, difficulty and the reward schedule. Split records by mode and team size. Do not mix runs with different advantages. The working recommendation is a separate category for solo minigame bonuses or nonstandard settings.
- Pause, adjust speed, autosave at round boundaries and save manually midbattle. Preserve the seed, king, worker assignments, queued orders, formation experience, captured equipment, building timers, damage, resources, contracts, buffs, pending rewards and boss cooldowns. A reload must not reroll choices.
- On defeat, show which breach led to the king's death, the final settlement and the record. Allow immediate restart or replay of that seed. A later Hall of Kings could store fallen settlements and campaign summaries. Reusing ruins as physical locations remains a later idea. Offline attacks against copies of other players' kingdoms remain undecided.

## Art and performance

**Gameplay.** Bright, readable spring and summer terrain with natural greens, timber, stone and iron, small banner-colored soldiers and visible job animations. Maintain a classic angled RTS view with actual elevation, orthographic projection, roughly 35–45° above the ground and a 45° horizontal orientation. Zoom from a formation overview to close inspection. Fade obstructions over selected units. Aim for detailed silhouettes and simplified textures that remain clear at school-laptop resolution.

### Home screen and navigation

Keep the project private. Develop locally and use a private repository for backups. Do not publish builds without approval.

Place the engraved silver Iron Renaissance title at upper left. Give both lines equal width, with a sweeping R, plain oval O, crimson shadows and a gold Age of Invention subtitle. Keep the red-plumed commander on the right with his rapier, sash and plans. Behind him, silhouette the compass banner, pikemen and glider builders against a narrow sunset.

Mount seven oxblood buttons on an iron rail with brass Roman numerals. Highlight the selected row in parchment gold. Reuse this style for submenus and Back. Support mouse, arrow keys, Enter and Escape.

| Main menu | Destination |
|---|---|
| I · Continue | Reopen the latest setup in the prototype. Resume a match once battle saves exist. |
| II · New Game | Choose Conquest or Survival, read the objective and configure the match. |
| III · Load Game | Browse three local setup slots in the prototype. |
| IV · War Academy | Learn command, economy, fortifications and siege tactics. |
| V · Codex | Browse units, buildings and inventions. |
| VI · Leaderboards | Separate Conquest and Survival records. Online rankings are pending. |
| VII · Settings | Menu sounds, transitions, solo minigames and default speed. |

Footer links include Profile, Credits, What’s New and Fullscreen. Multiplayer comes later.

**Battle setup.** Preview Arno Valley, Twin Lakes or Stone Pass. Choose difficulty, map size, starting resources and speed. Save Setup keeps the latest three configurations. Preview Battle shows the corresponding static loading illustration. Live combat and mid-battle saving remain planned.

**Loading art.** Use a painted historical strategy style. Conquest features a sunrise march and glider. Survival shows the commander on a moonlit parapet watching a torchlit army. Retain the engraved title and slender brass progress bar.

**Interface.** Show the five resources, housing, wave, invasion countdown, speed and pause at the top. Put the minimap, construction categories, recruitment and progress queues at the right. Put unit information, formations, commands and usable boss powers at the bottom. Show remaining duration clearly. Remove the old Tab takeover button.

**Proposed implementation.** Browser-native TypeScript and PixiJS with WebGL, lightweight terrain, reusable Blender-rendered sprites, eight directional animation sets, batched textures, baked light and simple shadows. Cache static map sections. Reduce distant animation and effects, skip offscreen rendering and keep simulation results identical across graphics settings. Use shared formation routes, local steering, spatial lookups and staggered worker checks. Profile simulation before moving heavy work to a Web Worker.

**Chromebook budgets.** Aim for under 1.5 MB compressed before the first meaningful order, five seconds on a 5 Mbps cold connection, two seconds on return and at least 30 FPS at 1366 × 768 in battle. These are unverified targets. Stream later content before it is needed. Keep local saves in IndexedDB with export and import for shared devices. Let solo continue after required assets are cached. Support trackpads and keyboard shortcuts. School network access still depends on permitted hosting.

## Release plan

| Stage | Scope |
|---|---|
| First playable test | One meadow, king, twelve workers, housing, food and wood, barracks, archers, wall, one attack, king evacuation, repair, one three-card draft and save/resume. Test one optional archery activity separately. |
| V1 shared systems | Both solo modes launch together. One varied terrain family, five resources, housing, roughly 18 building entries, ten military unit types, six chess roles, five formations, about 45 upgrades, three optional solo minigames, saves and comparable leaderboards. These are scope estimates, not fixed quotas. |
| V1 · Infinite Survival | Endless escalating invasions, five boss commanders as a target, temporary captured powers, kingdom milestones and highest-wave rankings. |
| V1 · Conquest | Rival economies, scouting, enemy kings, raids, territorial capture, adaptation, a finite victory and fastest-win rankings. |
| Multiplayer | Shared and competing kingdoms, cooperative Survival, private matches and The Invader. No solo minigames. |
| Later | More inventions, fallen kingdoms, sandbox and possible historical Evolution. New eras depend on asset capacity. |

**Conquest launch test.** Play through a win and a loss. Verify that raiding a mine delays rival recruitment, the CPU can defend and counterattack, and the match continues if a king escapes a fallen capital. Reload a midbattle save and verify both economies, orders and the victory timer resume correctly.

**Playtest before scaling.** Confirm that a new player can issue a first order, spot the king, move a formation, survive an invasion and explain the next upgrade choice. Test losing the capital while escaping with the king. Confirm a defeated boss grants the demonstrated ability, then confirm it expires correctly even after save and reload. Check that minigames can stay off and advanced contracts do not appear for beginners unless enabled.

**Performance test.** Separately test 50, 150, 300 and 600 moving units, 500 trees, 50 buildings, simultaneous arrows, worker deliveries and rerouting when a gate fails. Measure the first command, input delay, frame times, memory after twenty minutes and a late save reload on real school hardware. The stress scene is a test, not a promised unit cap.

## Decisions and open questions

- **Removed from the active plan** — first-person and individual combat controls, character takeover, climate and seasonal simulation, disruptive weather, compulsory minigames, random enemy modifiers, surprise midbattle quest prompts, exploration power-up drops, mass promotion through Revolution and permanent boss powers.
- **Kept with limits** — useful placement bonuses, formation-scale morale, visible supply trips, predictable local destruction, optional rewarded solo activities, advanced opt-in contracts, and kingdom milestones confined to Infinite Survival.
- **Still open** — final victory conditions and art polish, the exact V1 roster, maximum equipped boss powers, durations per commander, challenge thresholds, the final competitive categories and whether offline kingdom attacks belong at all. Merchant auctions, army templates and detailed specialist progression remain ideas for testing.
- **Historical** — alternate eras, art treatments, prototype counts and earlier feature suggestions remain below for traceability. In any conflict, follow the active design above.

---

## Design archive

**Previous edition preserved in full.** The following archival text records how the concept evolved. Its headings, working instructions, examples and “current” labels reflect the earlier edition. They do not override the active design above.

<details>
<summary>Expand the complete previous design and conversation record</summary>

# Royal Gambit
## Game design, technical plan and design history

**Build a kingdom. Command its people. Step into the fight. Keep your king alive.**

A browser strategy game for quick starts and campaigns that can last across multiple sessions. The king may flee a burning capital with a handful of survivors and rebuild. A castle can be replaced. The king is the one character the player must protect.

**Working title** Royal Gambit · **Earlier names** One Castle and Crownfall · **Design record** December 19, 2026

### Find a feature

| Section | What it covers |
|---|---|
| [Current decisions](#current-decisions) | Which version to follow when two ideas disagree |
| [A playable opening](#a-playable-opening) | First orders, skill play, siege, upgrades and saving |
| [The first castle concept](#the-first-castle-concept) | One Castle, Crownfall, the original expansion curve and controls |
| [Upgrade catalogue](#upgrade-catalogue) | Army, economy, castle, ruler, combinations and events |
| [Campaign and encounters](#campaign-and-encounters) | Terrain, evolving enemies, bosses, records and replay goals |
| [Reference direction](#reference-direction) | Seven screenshots, original art, screen layout and camera |
| [King and court](#king-and-court) | Chess powers, promotion, rival kings, comeback, builds and names |
| [Civilization and construction](#civilization-and-construction) | Resource sites, full rosters, housing, timed buildings, minigames, Council cards, eras and sample campaign |
| [Orders and automation](#orders-and-automation) | Job loops, every shortcut, temporary orders, formations, production queues and direct control |
| [Modes and destruction](#modes-and-destruction) | Enemy schedules, evolution, support, damage, cleanup, rebuilding, multiplayer and release plan |
| [School Chromebook plan](#school-chromebook-plan) | Performance budgets, update rates, streaming, storage and stress tests |
| [Web camera and art](#web-camera-and-art) | Terrain, sprite production, zoom, eight directions, visual requirements and renderer |
| [Original project brief](#original-project-brief) | Previous edition, preserved for comparison |

## Current decisions

Use this section to interpret the complete historical proposals below. Examples, exact numbers, names and development estimates are proposals for playtesting. No performance target has been measured on a school Chromebook.

| Decision | Current working direction | Alternative retained for context |
|---|---|---|
| First release | Medieval solo Survival. Build the core simulation once. Follow with Conquest, multiplayer and Evolution. | An earlier plan put solo Conquest first. |
| Survival | Defend the king on a persistent, expandable map. Escalating invasions, elite commanders around every fifth round, major invasions every tenth. A major invasion takes the elite slot. | Fantasy bosses are options for a themed ruleset. The first realistic fights depend on armies, terrain and equipment. |
| Conquest | One finite war. Defeat the opposing king. Rival economies run continuously. Legendary officers can be found through scouting. | Scheduled boss fights belong to Survival. |
| Evolution | Long campaigns from the 1800s through the 2020s, keeping the same territory. Research, population and investment trigger advancement. | A medieval prologue, futuristic extension and endless variant are options. |
| King and court | The king's death ends the ordinary run. Free movement, chess-inspired roles and promotion. | Royal Bloodline is an explicit optional one-time succession exception. Exclude it from strict king-death competitions. |
| Opening | Start on mostly natural terrain with people and resources. Let the player decide where to settle. | A ready town center, a 16-piece court, wandering survivors and ruined cities are possible starting scenarios. |
| Round break | In Survival, resolve the invasion before showing three Council choices. In Conquest use the end of the day. Keep the world, orders and construction progress intact. | The earlier wave model used a separate preparation period. |
| Side quests | Offer optional contracts as Council cards. Accepted tasks play out on the map. | Surprise midbattle quest popups were dropped. |
| Resources | Food, wood, stone, gold and iron. Housing serves workers and troops. | The simplified prototype economy used wood, stone and gold. |
| Direct control | Tab enters or leaves the selected character. The king is the default hero. Workers and troops resume orders. | The earliest plan only allowed the king. |
| Camera | Orthographic view over terrain with real elevation. Use Blender-rendered, directional 2D art for large numbers of units and buildings. Latest renderer proposal is Three.js with WebGL. | PixiJS remains the earlier candidate for a flatter map. Use one renderer for the prototype. |
| Destruction | Local support, armor and health. Sound sections stand at 60–70%. Shade cracks and warn before failure. Clear loose material in seconds. Breaches remain. | The wall and tower tables are separate balance examples. |
| Competition | Compare equivalent runs. Use separate solo, co-op by team size, competitive, weekly and mode records. | Personal achievements and unrestricted custom games stay in the player's history. |

### Rules that keep the game approachable

- Open a link, start without a compulsory account and make the first meaningful decision quickly. Keep the start screen focused on Play, Continue Kingdom, Leaderboards, Collection and Settings.
- Give skilled players ways to intervene personally. A player who delegates work can still win. The map remains readable during battles and the army keeps executing orders.
- Make each loss understandable. Show the final breach, where the king fell, the last orders, surviving veterans and best record. Offer a one-click restart and the option to replay the seed.
- Share identical challenge conditions by link, including generated map, starting resources, difficulty and the schedule of available rewards. Allow friends to compare strategies without needing to be online together. Keep shared challenges separate from free play.
- Let players pause and resume solo games midbattle. Preserve the map, unit jobs, target assignments, queues, construction time, damaged structures, commander histories, selected upgrades, active contracts, round state and random sequence. Avoid a save reload changing Council choices.
- Preserve game rules at lower graphics settings. Reduce decorative effects, animation detail and resolution before changing what players can see or command.

## A playable opening

A sample run combines the agreed systems. It is one possible opening among many.

1. A king and twelve villagers reach a forest clearing by a ford. Drag-select five villagers and right-click the trees. The others lay foundations for housing and build a food supply. A scout finds gold beyond the river.
2. A supply cart begins returning from the forest. Send three farmers to help on the gate temporarily. Watch the frame rise. They return to farming when the job ends.
3. Set the archery range to train a fixed number of archers and rally on the wall. Press Tab for a brief archery challenge while the rest of the kingdom runs. A good result accelerates the next training cycle.
4. Scouts see cavalry taking the ford. Face the spearmen toward the crossing. One wall section drops to 65%. The face darkens, but the walkway stays open. A ram strikes a weaker foundation and a local breach opens.
5. Take over a catapult to stop the ram, then lead the king's guard through the breach. Workers retreat. Bodies and loose debris clear within seconds. The gap remains until engineers rebuild it.
6. Choose a Council reward. Faster builders help repair the gate, mercenaries let you push across the river, or a caravan contract offers a larger future payoff. Resume civilian jobs, save the run or press on.

### Prototype and scale tests

**First playable slice.** One meadow, a king, twelve workers, houses, trees, farming, a barracks, a wall, archers, one raid, one archery challenge, three Council cards and a midbattle save. Verify a villager can switch jobs, evacuate and resume without losing the original task.

**Separate stress scene.** Use the larger benchmark described later. Include a gate breach that changes routes, mass selection, simultaneous orders, worker deliveries and hundreds of arrows. Test on a real managed Chromebook with ordinary school tabs open. Measure time until an order works, input delay, frame time during a breach, memory after twenty minutes, cold and warm loads and time to resume a late save. A 30 FPS frame allows about 33 ms. Test on a trackpad as well as a mouse.

**Scope after the test.** Expand toward the earlier targets of 15–20 buildings, 8–10 military units, six chess roles, 30–40 cards and three skill activities. Keep the full catalogues as expansion material. The opening slice and the performance scene answer different questions.

## The first castle concept

### One Castle

The earliest idea starts with one small wooden tower and a single archer. After each attack choose a building piece and place it anywhere valid. Options included archer towers, catapults, barracks, cannons, moats, rotating blades, wizard towers, dragon nests and floating fortresses. The player can aim the castle's main weapon. A rival player can build the attacking army. The record is the furthest day survived.

### Crownfall

The next version combined real-time formation combat, personal action and escalating sieges on one evolving world. The original sequence was preparation, siege, loot and one of three upgrades, then territory expansion. Start the next attack early, pause, accelerate or save for another day. The future of a run matters because players can see everything they built.

| Approximate round | Visible expansion milestone |
|---|---|
| 1 | Wooden keep, five soldiers and a farm |
| 5 | Palisade, archers and barracks |
| 10 | Stone fortress, cavalry and watchtowers |
| 15 | Outlying villages, bridges and siege weapons |
| 25 | Walled city with multiple fallback lines |
| 40 | Royal capital, elite divisions and major fortifications |
| 60+ | Satellite castles, independent settlements and legendary armies |

The targets describe the intended feeling of growth. Development order, starting forces and army size depend on the scenario. Thousands of soldiers are a long-term scale ambition subject to real browser tests.

### Command and personal combat

From above, drag formations, station archers, command cavalry charges, build bridges, operate siege weapons, capture resource sites and zoom back to see the kingdom. In the early King mode, Tab zooms toward the ruler while keeping the angled view. Use WASD and the mouse to swing a sword, block, fire a bow, mount a horse, activate abilities and lead a charge. An example set piece is a western breach with 300 attackers and 50 friendly knights. Keep every other division on its last order. Later proposals extend control to workers, an archer on a wall or a single siege crew.

### Original construction catalogue

| Military | Economy | Fortifications | Special |
|---|---|---|---|
| Barracks | Farm | Wall | Academy |
| Archery range | Lumber mill | Tower | Royal forge |
| Stables | Gold mine | Gate | Cathedral |
| Siege workshop | Quarry | Moat | Alchemist |
| Blacksmith | Marketplace | Ballista | Royal palace |
| Training grounds | Fishing docks | Traps | Observatory |

Show buildings changing across multiple upgrade tiers. The earliest simplified economy spent gold on troops and upgrades, wood on buildings and early defenses, and stone on stronger construction. Workers gather automatically after assignment. Timed building should overlap with scouting and combat so there is always something to do.

## Upgrade catalogue

Use the following early pool alongside the later chess decrees, card drafts and optional challenges. Within a run, compatible effects stack and can unlock secret combinations.

| Family | Original effects |
|---|---|
| Military | Multiple arrows per archer, knockback on cavalry charge, swordsmen heal on elimination, every fifth recruit is elite, projectile reflection by shield formations, explosive barrels for catapults, troops gain strength when surrounded |
| Economy | Additional gold per enemy, occasional farm recruits, automatic repairs between attacks, income from captured territory, every third building free, regrowing forests around lumber mills |
| Castle | Spiked walls, lightning towers, boiling oil at gates, destroyed buildings explode, defensive regeneration, freezing moats |
| King | Earthquake strikes, personal bodyguards, flaming arrows, temporary giant form, chain lightning, cavalry stampede, spectral doubles |

The first sample draft offered Reinforced Bows for 20% faster archers, Burning Rain to ignite enemies and spread fire, or Undying Legion to revive the fallen as spectral warriors for a battle.

| Evolution | Required combination | Payoff |
|---|---|---|
| Inferno Barrage | Multi-arrow, fire arrows, explosions | Explosive volleys cover an area |
| Thunderhoof | Heavy cavalry, speed, knockback | Mounted charges send out shockwaves |
| Living Fortress | Regeneration, stone walls, spikes | Self-repairing walls attack nearby enemies |
| Immortal Guard | Resurrection, elite soldiers, life steal | Fallen elites can return repeatedly while dealing damage |
| Storm Artillery | Lightning, catapults, chain attacks | Thunderstorms form at impact sites |
| Endless Legion | Double recruitment, cheap infantry, morale | Reinforcements keep arriving during battle |

### Events to offer through the Council

| Event | Choice and consequence |
|---|---|
| The Wandering Warlord | Win a personal duel and recruit a commander. |
| The Golden Caravan | Escort traders for a major economic reward. The later card grants permanent trade income. |
| The Rebellion | Stabilize a rebellious captured village before it becomes an enemy stronghold. |
| The Blacksmith | Exchange three ordinary upgrades for one legendary effect. |
| The Dragon Egg | Guard the egg for five rounds to hatch a dragon in the fantasy ruleset. |
| The Fallen Kingdom | Race rivals to secure an abandoned realm's territory and resources. |

## Campaign and encounters

### Worlds built from terrain

Use these as biome recipes for generated maps. Each recipe changes a decision the player makes.

| Region | Strategic identity |
|---|---|
| Greenvale | Open grasslands, river crossings, woodland and productive farms |
| Iron Peaks | Rich mines, narrow passes and elevated defense |
| Frosthold | Rivers freeze into new invasion routes |
| Sunspire | Scarce timber, desert towns and valuable trade routes |
| The Archipelago | Islands, shipyards and coastal attacks |
| Ashen Lands | Volcanic ground and disruptive eruptions |
| Kingswood | Concealed paths, ambush sites and dense trees |
| The Great Divide | A deep canyon separates two territories |

Scouts can discover restorable castles, bandit treasure camps, recruitable villages, ruins granting legendary upgrades, mercenary camps, concealed deposits, enemy fortresses, controllable bridges and traveling merchants. Keep the starting landscape largely empty. Pick discoveries appropriate to the seed and mode.

### Enemy development

| Earlier wave range | New threat or decision |
|---|---|
| 1–3 | Small frontal infantry probes teach basic orders. |
| 4–6 | Archers supported by shields make one-unit armies less effective. |
| 7–9 | Cavalry circles toward exposed workers and undefended gates. |
| 10 | A commander arrives with a siege army. |
| 11–15 | Coordinated approaches force the player to split reserves. |
| 16–20 | Siege towers, battering rams and catapults threaten fortifications. |
| 21–30 | Enemy settlements produce reinforcements. Players can raid them. |
| 31–40 | Rivals adapt to the player's strongest defenses. |
| 41–50 | Multiple kingdoms form alliances. |
| 51+ | Combined forces and legendary commanders layer previous threats. |

Scouting should reveal counters in time to answer them. Heavy archery invites shield formations. An entrenched wall network may attract siege equipment. Later Survival proposals vary the first enemy type, timing and direction within difficulty bands.

### Earlier boss roster

These concepts predate the more grounded Survival roster. They remain available as alternatives, themed events and sources of captured gear, special troops and abilities.

| Round | Commander | Encounter |
|---|---|---|
| 5 | Iron Knight | Heavily armored leader |
| 10 | Siege Master | Mobile siege fortress |
| 15 | Wolf King | Fast flanking cavalry |
| 20 | Colossus | A giant breaks open the wall |
| 25 | Necromancer | Raises casualties on the battlefield |
| 30 | Red Dragon | Flies over defenses and burns buildings |
| 40 | Twin Kings | Two synchronized armies |
| 50 | Emperor | Controls a rival empire |

### Competition, saved kingdoms and pacing

In the original Invader pitch one attacker spent a growing budget against up to four defenders. Options included mass infantry, elite cavalry, siege engines, commanders, monsters and additional directions of attack. The attacker could possess the warlord. The later rules focus possession on major invasions. Earlier names also included Kingdom Wars and Daily Siege. The latter gives everyone one shared map, identical enemies and the same available upgrade opportunities.

The Hall of Kings preserves fallen campaigns. Record final territory, army composition, selected upgrades, named veterans, statistics, final map and an optional campaign timelapse. Let players inspect friends' kingdoms or replay their seeds. Use multiple save slots, unlockable civilizations, customizable kings, architectural styles, a permanent discovery index and historical achievements. Keep ranked starting conditions comparable.

| Illustrative player | Siege | Largest army | Enemies defeated |
|---|---:|---:|---:|
| Atlas | 103 | 2,481 | 48,231 |
| Ruben | 97 | 1,824 | 42,105 |
| Storm | 89 | 1,430 | 39,812 |
| Knight | 82 | 1,430 | 32,715 |

These sample records illustrate the scoreboard layout. Values are fictional.

| Time horizon | Player payoff |
|---|---|
| Seconds | Land a hit, gather materials or break a wall section. |
| A minute or two | Finish a meaningful order, repel an attack or improve a unit. |
| Several rounds | Unlock a troop type, building or new territory. |
| Five and ten rounds | Face an elite or major invasion and choose a stronger reward. |
| Session | Zoom out to see the expanded settlement. |
| Run | Discover an unusual combination, comeback or personal best. |
| Across runs | Try a civilization, unlock cosmetics and compare records. |

Earlier prototype options included six troop types, eight buildings, twenty upgrades, three bosses and one map. The later production target is larger. Prototype the moment of play first.

## Reference direction

The seven supplied screenshots establish camera distance, battlefield readability and construction layout. In order, they show a compact base in combat, a blue coastal base with build controls, a large shoreline base with a right-hand minimap and production grid, army formations crossing natural terrain, a close stone keep, a settlement with fields and troop blocks, and a partly built wooden perimeter on open grass. Use original models, icons and architecture. The document records the visual requirements in words. The image files remain separate.

The opening worker split in the [Cossacks 3 guide around 1m24s](https://www.youtube.com/watch?v=X10o8g0nmtc&t=84s) suggests letting separate groups build a town center and mill at the same time. The [later discussion around 11m09s](https://www.youtube.com/watch?v=X10o8g0nmtc&t=669s) supports remote barracks controls while the camera is elsewhere. The [Red Alert 3 guide](https://www.youtube.com/watch?v=eum4WG_YfhE) describes a choice between more income and an early forward construction push. For Royal Gambit, a new gold outpost should create a valuable building site and a new flank to defend. These observations came from the transcript, creator notes and supplied screenshots. Video playback was unavailable.

---

**Complete conversation record.** The next six chapters retain the supplied Markdown in chronological order, including early suggestions, sample values, original player requests, names and technology alternatives. The short original brief follows the record. Refer to the current decisions above for the latest direction.


---

## King and court

**Wait, the chess concept could actually give this game its own identity.**

Imagine combining the strategic importance of chess pieces, the massive medieval battles of Cossacks and the unpredictable progression of Equation Brawler.

The entire game revolves around one simple rule:

# If your king dies, your kingdom falls.

You can lose your castle, your entire army, your resources and every building you own. As long as your king survives, you can rebuild.

That creates opportunities for incredible comebacks.

## 1. The royal pieces

Instead of literally playing chess on a grid, each chess piece represents an important part of your kingdom.

| Piece     | Role                               | Special ability                                                     |
| --------- | ---------------------------------- | ------------------------------------------------------------------- |
| ♔ King    | You, the heart of your kingdom     | Inspires nearby troops and can personally fight                     |
| ♕ Queen   | Most powerful individual commander | Commands multiple divisions and possesses powerful combat abilities |
| ♖ Rooks   | Fortress commanders                | Specialize in defense, fortifications and siege warfare             |
| ♗ Bishops | Support commanders                 | Heal, boost morale and provide special abilities                    |
| ♘ Knights | Elite cavalry commanders           | Lead charges, flank armies and assassinate enemy commanders         |
| ♙ Pawns   | Ordinary soldiers                  | Can earn promotions through combat                                  |

You could begin with the traditional chess composition of 16 pieces.

As your kingdom expands, each piece eventually commands its own division of soldiers.

Your knight could lead 50 cavalry. Your bishop could support 100 infantry. Your rook could command an entire defensive district.

The battlefield is completely real-time and freely navigable.

## 2. Pawn promotion could be an incredible mechanic

Every ordinary soldier has the potential to become something extraordinary.

A soldier who survives several battles, eliminates enough enemies or accomplishes a difficult objective becomes eligible for promotion.

You choose what they become.

- Knight
- Bishop
- Rook
- Queen, under exceptional conditions

Imagine a random soldier from round one surviving until round 37 and becoming your most powerful commander.

You could even name them, inspect their history and see how many battles they've survived.

Losing them would actually mean something.

## 3. Every run starts differently

This is where the unpredictability comes in.

You press **Play** and receive a randomly generated starting situation.

| Run | Starting situation                                                       |
| --- | ------------------------------------------------------------------------ |
| 1   | A small castle surrounded by forests and rivers                          |
| 2   | An abandoned mountain fortress with excellent defenses but few resources |
| 3   | An island kingdom with fishing villages                                  |
| 4   | A burning kingdom with surviving elite soldiers                          |
| 5   | A wealthy trading settlement without walls                               |
| 6   | A ruined castle containing a mysterious underground chamber              |
| 7   | A traveling king with 15 soldiers and no established settlement          |

Even the first enemy encounter changes.

You might face bandits, mounted raiders, a rival king, wolves, deserters or a small siege force.

You never know exactly how your kingdom will develop.

## 4. Chess-inspired abilities

This could be the signature feature that ties everything together.

### Castling

Instantly exchange your king's position with one of your rook commanders during an emergency. Limited cooldown and range.

### Promotion

Transform an experienced pawn into a royal commander.

### Check

When enemies have a clear opportunity to attack your king, the game warns you. In solo, time briefly slows down, giving you a chance to respond.

### Sacrifice

Voluntarily sacrifice a royal piece to activate an extremely powerful ability.

### Royal Guard

Nearby soldiers automatically intercept attacks directed at the king.

### Checkmate

Eliminate an enemy king to defeat that rival kingdom and claim its remaining territory.

## 5. The enemies have kings too

This is where I would change the previous concept significantly.

Instead of enemies simply spawning at the edge of the map every round, **rival kingdoms exist throughout the world.**

They have their own:

- Kings and queens
- Castles
- Economies
- Armies
- Royal commanders
- Technologies
- Strategies
- Territories

Each enemy king has a different personality.

| Enemy king      | Behavior                                     |
| --------------- | -------------------------------------------- |
| The Conqueror   | Constantly attacks with massive armies       |
| The Architect   | Constructs nearly impenetrable fortresses    |
| The Raider      | Attacks your economy and retreats            |
| The Assassin    | Sends elite units directly after your king   |
| The Merchant    | Accumulates wealth and hires mercenaries     |
| The Tyrant      | Sacrifices soldiers for overwhelming attacks |
| The Necromancer | Recruits fallen soldiers                     |
| The Strategist  | Studies your defenses and adapts             |

Every round represents another period of conflict. Rival kingdoms expand, recruit and prepare attacks.

You have the freedom to invade them before they invade you.

Defeating all nearby kingdoms reveals new territory with increasingly dangerous opponents.

## 6. The upgrade system

After each round, choose one of three **Royal Decrees**.

Some improve your economy, some improve individual chess pieces, and others completely change the rules of your kingdom.

### Common

- Pawns gain 20% more health.
- Farms produce additional gold.
- Knights move 15% faster.
- Walls regenerate between attacks.

### Rare

- Bishops can heal buildings.
- Knights gain a second charge.
- Pawns require half the experience to promote.
- Rooks deploy automatic defensive towers.

### Epic

- Your queen gains a powerful ranged attack.
- Every promoted pawn produces two recruits.
- Cavalry charges create shockwaves.
- Defeated enemies occasionally join your army.

### Legendary

- **Twin Crowns** — Recruit a second queen.
- **Royal Bloodline** — Designate an heir who can succeed your king once.
- **Walking Fortress** — Rooks transform into enormous mobile siege towers.
- **Divine Intervention** — A bishop can resurrect a fallen commander.
- **King's Wrath** — Your king becomes stronger for every fallen royal piece.
- **Revolution** — All current pawns receive an immediate promotion opportunity.

### Mythic

- **The Immortal Legion** — Fallen soldiers return as spectral warriors during the next siege.
- **The Mad King** — Your king becomes an extraordinarily powerful fighter, but loses his protection aura.
- **The Grandmaster** — Once per battle, reposition your entire army instantly within friendly territory.

## 7. Different ways to play

The randomized upgrades should naturally encourage completely different strategies.

| Build           | Playstyle                                            |
| --------------- | ---------------------------------------------------- |
| Fortress        | Enormous walls, artillery and defensive towers       |
| Horde           | Thousands of inexpensive pawns                       |
| Royal Elite     | A small army of incredibly powerful commanders       |
| Cavalry         | Speed, flanking and devastating charges              |
| Warrior King    | Personally participate in every major battle         |
| Economic Empire | Accumulate wealth and purchase powerful armies       |
| Holy Kingdom    | Healing, resurrection and defensive abilities        |
| Assassin        | Infiltrate enemy territory and eliminate rival kings |

You shouldn't have to select a build before starting. Your kingdom develops through the decisions you make throughout the run.

## 8. Multiplayer could be exceptional

### King vs. King

Two players begin on opposite sides of a generated map.

Build a kingdom, expand, choose upgrades and attempt to eliminate the opposing king.

### Royal Alliance

Two to four players each control a royal piece within the same kingdom.

- Player one controls the King.
- Player two controls the Queen.
- Player three controls a Knight.
- Player four controls a Bishop or Rook.

Everyone can personally fight and command their own divisions.

### The Mad King — Juggernaut equivalent

One player controls an extraordinarily powerful king with an established fortress and special abilities.

Everyone else starts as smaller kingdoms surrounding him.

The Mad King receives increasingly powerful abilities while the other players must cooperate to overthrow him.

### Free-for-all

Up to eight kingdoms on one large map. Form alliances, betray friends, expand territory and become the last surviving king.

## 9. The comeback mechanic

Imagine this happening:

> You're on round 43. Your capital is burning. Your queen is dead. Both rooks have fallen. An enemy army has destroyed your final gate.
>
> You switch into King mode, mount a horse and escape through the forest with twelve surviving soldiers.
>
> You discover an abandoned fortress in the mountains, rebuild your army and eventually return to conquer your old capital.

**The game continues because your king survived.**

That would create memorable stories unique to each player's run.

## 10. The leaderboard

The main competitive metric remains the highest round survived, with standardized difficulty for ranked runs.

You could also track:

- Most enemy kings eliminated.
- Largest kingdom by territory.
- Largest army assembled.
- Longest-surviving pawn.
- Most successful comeback.
- Highest co-op round.
- Fastest conquest.
- Weekly shared-map challenge.

Players could inspect each other's kingdom, royal family, upgrades and battle history.

# Potential names

| Name                  | Feel                        |
| --------------------- | --------------------------- |
| **Kingfall**          | Simple and memorable        |
| **Last Crown**        | Survival-focused            |
| **Checkmate**         | Direct chess connection     |
| **Crownbound**        | Medieval and premium        |
| **Kingsguard**        | Protecting the king         |
| **Royal Gambit**      | Chess and medieval strategy |
| **King's Last Stand** | Immediately understandable  |
| **Sovereign**         | Serious strategy            |
| **Crown & Conquer**   | Expansion and warfare       |
| **The Last King**     | Strong central objective    |

My favorite working title is **Royal Gambit**.

I'd keep the chess influence in the hierarchy, promotion system, abilities and victory conditions. I wouldn't introduce square grids, restricted chess movements or turn-based combat. Those would interfere with the large-scale battles and freedom you're looking for.

The entire game can be explained in three sentences:

**Build your kingdom. Conquer rival kings. Protect your king at all costs.**

Everything else is depth that players discover as they play.



---

## Civilization and construction

i want to add more characters like hosuing army and things from cossacs and red alert. Also we can add like mini games in it for eg archery we can let the player do it themselves and expand faster if they do it orr sm. Also, we can add later different timezones like the kingdom then 1900 then 1980 ww2 then today and then futuristic. Also the map would be jsut terrain and maybe some gold mines and trees and we could put things there so its easier to do instead of full map. yEs also the physics have to be close but not as realy so like a wall would stand if there is 60-70% of it but it shoudl show liek how shaded it is like so if it will fall or not. Also, the sidequests during battle like point 9 above need to be like the eq powerups that come after each level ends. Boss rounds idk bc were just trying to defeat a kingdom and thats the only goal but we could make another game mode thats like infinite evo but idk. Also, building should take time. Go study videos of it after this so you know how they are.

Worked for 1m 35s

I think we have a much stronger game concept now. **A real-time kingdom-building strategy game with chess-inspired objectives, randomized progression, playable characters and physics-based destruction.**

I reviewed your seven reference images, the transcript of a [Cossacks 3 development and economy tutorial](https://www.youtube.com/watch?v=X10o8g0nmtc\&utm_source=chatgpt.com), and the creator's detailed strategy notes for a [Red Alert 3 build-order guide](https://www.youtube.com/watch?v=eum4WG_YfhE\&utm_source=chatgpt.com). Video playback itself stalled, so I couldn't fully study the animations.

One thing worth carrying over is how construction, resource gathering, military production and territorial expansion happen simultaneously. You're constantly making decisions while your previous decisions are being carried out.

Here's how I'd develop our concept.

# ROYAL GAMBIT

*Working title*

**Build your civilization. Command your armies. Protect your king. Defeat the enemy kingdom.**

## 1. The main game mode — Conquest

I would remove scheduled boss rounds from the main mode entirely.

The enemy kingdom is your boss.

You and the CPU start on opposite sides of a procedurally generated landscape with approximately equal starting resources.

You both independently develop civilizations, gather resources, construct buildings, train soldiers and expand.

Every round brings new opportunities, upgrades and strategic threats.

There is one victory condition.

**Eliminate the enemy king while keeping yours alive.**

You could win through:

- Overwhelming military power.
- Destroying the enemy economy.
- Sneaking assassins behind enemy defenses.
- Surrounding the enemy castle.
- Personally leading a cavalry charge.
- Destroying the enemy's defensive infrastructure.
- Capturing strategic territory and cutting off resources.

A player could win with 50 soldiers against someone with 500 if their strategy is good enough.

## 2. How rounds work without interrupting gameplay

This is important because traditional RTS games run continuously, while Equation Brawler has distinct rounds.

I'd combine both through **days and nights**.

| Phase         | Duration       | Gameplay                                                   |
| ------------- | -------------- | ---------------------------------------------------------- |
| Morning       | 30 seconds     | Receive intelligence, assign workers and plan expansion    |
| Day           | 90 seconds     | Build, explore, recruit, train and attack                  |
| Evening       | 30 seconds     | Prepare defenses, reposition and conduct raids             |
| Night         | 30 seconds     | Reduced visibility, surprise attacks and covert operations |
| Royal Council | Paused in solo | Choose one of three randomized upgrades                    |

Each in-game day represents one round. These durations are starting balance estimates.

Construction continues throughout the day and night. You can attack whenever you want. The enemy isn't obligated to attack every round.

The CPU could spend three days preparing an army while making you wonder what it's planning.

You can pause, save, resume and adjust game speed in solo.

# 3. The world and terrain generation

I completely agree with starting with mostly natural terrain. This also makes development more manageable and gives players significantly more creative freedom.

### The map initially contains

- Grasslands
- Forests with individually harvestable trees
- Rivers
- Lakes
- Mountains
- Hills
- Cliffs
- Beaches
- Stone deposits
- Gold mines
- Iron deposits
- Animals
- Occasional abandoned structures

Everything else is constructed during gameplay.

You choose where to establish your capital, construct roads, build bridges, position defensive walls and develop villages.

### Different terrain affects gameplay

| Terrain       | Strategic effect                       |
| ------------- | -------------------------------------- |
| Forest        | Conceals troops and provides wood      |
| Hills         | Improves visibility and ranged attacks |
| Mountains     | Creates natural defensive barriers     |
| Rivers        | Requires bridges or transportation     |
| Fertile land  | Improves food production               |
| Mud           | Slows cavalry and heavy equipment      |
| Cliffs        | Provides natural protection            |
| Shallow water | Allows slower infantry crossings       |

Maps would use randomized generation with rules ensuring both players have reasonable access to essential resources and viable routes toward each other.

You could also share a map seed with friends.

# 4. A living civilization

This is something I'd take heavily from the feeling of Cossacks.

Your kingdom should actually look inhabited. Workers should walk between buildings, farmers should work fields, carts should transport materials and soldiers should train in courtyards.

### Civilian characters

| Character      | Responsibility                           |
| -------------- | ---------------------------------------- |
| Villager       | General labor and construction           |
| Farmer         | Produces food                            |
| Lumberjack     | Cuts and transports timber               |
| Miner          | Extracts gold, stone and iron            |
| Builder        | Constructs and repairs structures        |
| Blacksmith     | Produces equipment                       |
| Merchant       | Conducts trade                           |
| Hunter         | Hunts wildlife                           |
| Fisherman      | Produces food near water                 |
| Engineer       | Operates and repairs siege equipment     |
| Scholar        | Researches technologies                  |
| Physician      | Treats injured units                     |
| Scout          | Explores and gathers intelligence        |
| Messenger      | Delivers orders and information          |
| Caravan driver | Transports resources between settlements |

To keep it simple, villagers automatically take on professions when assigned to buildings. You don't have to individually recruit every profession.

### Military characters

| Category       | Units                                          |
| -------------- | ---------------------------------------------- |
| Light infantry | Militia, spearmen, swordsmen                   |
| Heavy infantry | Armored guards, pikemen, royal guards          |
| Ranged         | Archers, crossbowmen, longbowmen               |
| Cavalry        | Scouts, mounted archers, knights               |
| Elite          | Champions, assassins, berserkers               |
| Support        | Medics, standard bearers, drummers             |
| Siege          | Catapult crews, trebuchet crews, ram operators |
| Naval          | Sailors, marines, warship crews                |
| Leadership     | Captains, generals, royal commanders           |

### Royal characters

Keep our chess-inspired hierarchy.

- **King** — The central victory condition and playable ruler.
- **Queen** — Powerful military and economic commander.
- **Rooks** — Defensive commanders and fortress specialists.
- **Bishops** — Healing, morale and support specialists.
- **Knights** — Mobile offensive commanders.
- **Pawns** — Ordinary soldiers capable of promotion.

Each royal commander can lead a division, gain experience, develop abilities and eventually become legendary.

# 5. Housing and population

Population should be one of the main reasons to physically expand.

| Building          | Population capacity |
| ----------------- | ------------------- |
| Wooden cottage    | +8                  |
| Stone house       | +15                 |
| Townhouse         | +25                 |
| Residential block | +50                 |
| Military quarters | +30 military        |
| Royal palace      | +100                |

Your population is shared between workers and soldiers.

For example, if you have 100 population capacity:

- 25 farmers
- 15 lumberjacks
- 10 miners
- 10 builders
- 40 soldiers

You could recruit more soldiers by converting workers, but your economy would suffer.

Destroying a house temporarily prevents further recruitment if you're over capacity. Existing citizens remain alive, giving you time to recover.

This creates meaningful decisions without requiring a complicated population simulator.

# 6. The complete building system

I'd organize the construction menu similarly to the right-side construction panels in your reference images.

### Civilian buildings

| Building    | Purpose                        | Base construction time |
| ----------- | ------------------------------ | ---------------------- |
| House       | Population                     | 12s                    |
| Farm        | Food                           | 20s                    |
| Windmill    | Food production bonus          | 25s                    |
| Lumber mill | Timber processing              | 20s                    |
| Mine        | Resource extraction            | 25s                    |
| Warehouse   | Shortens transportation routes | 15s                    |
| Market      | Resource trading               | 35s                    |
| Blacksmith  | Equipment upgrades             | 35s                    |
| University  | Research                       | 60s                    |
| Hospital    | Treats wounded units           | 40s                    |

### Military buildings

| Building                 | Purpose             | Base construction time |
| ------------------------ | ------------------- | ---------------------- |
| Barracks                 | Infantry            | 30s                    |
| Archery range            | Ranged units        | 25s                    |
| Stables                  | Cavalry             | 40s                    |
| Siege workshop           | Siege equipment     | 50s                    |
| Training grounds         | Military experience | 30s                    |
| Military academy         | Advanced units      | 60s                    |
| Docks                    | Naval units         | 45s                    |
| Royal guard headquarters | Elite soldiers      | 75s                    |

### Defensive buildings

- Wooden palisades
- Stone walls
- Reinforced walls
- Gates
- Drawbridges
- Watchtowers
- Arrow towers
- Ballista towers
- Moats
- Barricades
- Outposts
- Fortresses
- Castles

### Construction mechanics

When placing a building:

1. A transparent building preview appears.
2. The player chooses its position and rotation.
3. Builders physically travel to the site.
4. Materials arrive.
5. Foundations appear.
6. Scaffolding and walls gradually rise.
7. The building becomes operational.

Assigning additional builders reduces construction time with diminishing returns.

| Builders | Example construction time |
| -------- | ------------------------- |
| 1        | 60s                       |
| 2        | 40s                       |
| 4        | 25s                       |
| 8        | 18s                       |

Buildings under construction can be attacked, abandoned, repaired or prioritized.

# 7. Playable minigames — One of the strongest ideas

I would call this system **Direct Control**.

Almost every important activity can operate automatically, but the player can personally step in to improve its effectiveness.

That gives players something enjoyable to do while their civilization develops.

## Archery

Select an archery range and enter a short archery challenge.

- Aim with your mouse.
- Account for distance and wind.
- Hit moving targets.
- Build consecutive-hit combos.
- Unlock trick shots.

| Performance | Reward                     |
| ----------- | -------------------------- |
| Bronze      | 10% faster archer training |
| Silver      | 20% faster training        |
| Gold        | 30% faster training        |
| Perfect     | Free elite archer          |

Bonuses last for the next in-game day unless otherwise specified.

## Blacksmithing

Control a hammer and strike heated metal at the correct moment.

Better timing produces higher-quality equipment.

- Improved swords
- Stronger armor
- Faster equipment production
- Chance of producing exceptional equipment

## Construction

Personally participate in assembling a building through a short placement and timing challenge.

Successful completion advances construction by up to 25%.

Imagine desperately completing a castle gate seconds before enemy cavalry arrives.

## Mining

Break through rock layers, identify valuable deposits and uncover hidden resources.

Possible rewards include additional materials, rare minerals and temporary production bonuses.

## Cavalry training

Ride through an obstacle course, jump over barriers and strike targets.

Successful runs improve cavalry charge effectiveness or reduce training time.

## Siege equipment

Personally operate a catapult or trebuchet during battle.

- Adjust launch angle.
- Control power.
- Account for terrain.
- Target weak structural sections.
- Watch the projectile travel and impact.

## Hunting

Take control of a hunter and track animals through forests for additional food.

## Sword fighting

Enter the training courtyard and practice blocking, dodging and counterattacking against soldiers.

Improve your king's combat abilities.

### Important balancing rule

Minigames should always be optional.

Otherwise, players will eventually feel obligated to complete eight repetitive activities every round just to remain competitive.

I'd limit major minigame rewards to two per day, with unlimited practice. In solo, the world could slow down while participating. Multiplayer would continue in real time.

# 8. Semi-realistic physics and destruction

Your idea of damaged structures remaining standing is exactly the direction I'd take.

Every building consists of destructible sections, with a separate structural integrity system.

### Wall damage

| Remaining integrity | Appearance                            | Behavior         |
| ------------------- | ------------------------------------- | ---------------- |
| 100–85%             | Clean stone                           | Fully functional |
| 84–70%              | Minor cracks and scratches            | Stable           |
| 69–55%              | Darkened stone and missing bricks     | Still standing   |
| 54–35%              | Deep cracks and exposed interior      | Weakened         |
| 34–15%              | Missing sections, dust and leaning    | Critical         |
| 14–1%               | Severe instability and falling debris | Near collapse    |
| 0%                  | Rubble                                | Destroyed        |

The entire wall shouldn't collapse because a single section was destroyed.

Instead, every segment has its own support calculation. Removing a supporting foundation could collapse the structure above it even when the overall building retains substantial health.

### Visual damage indicators

- Darker shading around impact points.
- Expanding cracks.
- Missing bricks.
- Dust falling from damaged structures.
- Exposed wooden supports.
- Smoke and scorched materials.
- Slight structural leaning.
- Small debris falling before collapse.

Players should be able to judge structural condition without constantly looking at health bars.

### Environmental destruction

- Catapults creating actual breaches.
- Towers collapsing onto nearby units.
- Bridges breaking underneath armies.
- Trees falling and temporarily blocking routes.
- Wooden buildings spreading fire.
- Gates bending under repeated impacts.
- Rubble creating temporary cover.
- Cavalry knocking back lighter infantry.

For performance, I'd use predefined destruction sections and simplified physics calculations. Simulating every individual brick across a kingdom would be unnecessarily expensive.

# 9. The Royal Council — Your power-up system

This replaces the previous side quests that interrupted battles.

At the end of every round, the game presents **three randomized cards**. You choose one.

These can be permanent upgrades, extraordinary events, strategic opportunities or new characters.

### Example — Day 4

| 🟢 Common                        | 🔵 Rare                           | 🟣 Epic                               |
| -------------------------------- | --------------------------------- | ------------------------------------- |
| **Efficient Builders**           | **Mercenary Company**             | **Master Architect**                  |
| Construction becomes 15% faster. | Receive 12 experienced swordsmen. | Your next three towers cost no stone. |

### Example — Day 11

| 🔵 Rare                       | 🟣 Epic                               | 🟠 Legendary                                      |
| ----------------------------- | ------------------------------------- | ------------------------------------------------- |
| **Hidden Gold**               | **Royal Academy**                     | **The Exiled Prince**                             |
| Reveal a hidden gold deposit. | All current soldiers gain experience. | A foreign prince joins you with 30 elite cavalry. |

### Example — Day 23

| 🟣 Epic                                 | 🟠 Legendary                                     | 🔴 Mythic                                                    |
| --------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------ |
| **Iron Rain**                           | **The Great Wall**                               | **Revolution**                                               |
| Archers occasionally fire three arrows. | All existing stone walls receive reinforcements. | Every surviving veteran pawn becomes eligible for promotion. |

### Cards can also introduce optional challenges

**The Golden Caravan**

Protect a merchant caravan during the next round to receive a permanent trade bonus.

**The Abandoned Fortress**

Discover a ruined fortress. Restore it within three rounds to acquire an additional military base.

**The Foreign General**

Defeat a visiting general in a playable duel to recruit him.

**The Great Migration**

Receive 60 civilians immediately, but provide sufficient housing within two days to retain them.

You're deciding whether to accept these challenges. They appear at the end of rounds instead of randomly interrupting your gameplay.

# 10. Technology and historical eras

I would absolutely keep this as a long-term expansion.

These would be different technological **eras**.

| Era                   | Military                               | Buildings                         | Transportation              |
| --------------------- | -------------------------------------- | --------------------------------- | --------------------------- |
| Medieval              | Knights, archers, trebuchets           | Castles and villages              | Horses, carts               |
| Renaissance           | Musketeers, cannons                    | Forts and workshops               | Carriages, sailing ships    |
| Industrial, 1800–1900 | Riflemen, artillery                    | Factories and railways            | Trains                      |
| World Wars, 1914–1945 | Tanks, infantry, aircraft              | Bunkers and airfields             | Trucks and armored vehicles |
| Cold War, 1960–1989   | Helicopters, advanced armor            | Radar stations and military bases | Modern vehicles             |
| Modern                | Contemporary military units            | Modern cities and infrastructure  | Aircraft and vehicles       |
| Future                | Mechs, energy weapons, advanced drones | Futuristic cities                 | Hovercraft                  |

The chess-inspired structure could remain consistent throughout every era.

| Medieval | WWII              | Modern                  | Future            |
| -------- | ----------------- | ----------------------- | ----------------- |
| King     | Supreme commander | Head of state           | Central commander |
| Knight   | Armored division  | Rapid-response division | Mech division     |
| Rook     | Bunker commander  | Defense commander       | Shield commander  |
| Bishop   | Field hospital    | Support division        | Repair drones     |
| Pawn     | Infantry          | Infantry                | Robotic infantry  |

However, I wouldn't develop all these eras initially. Each one requires different buildings, animations, technologies, units and balance.

**Make the medieval era an excellent standalone game first.**

# 11. Game modes

## Conquest — Main mode

- Player against one or more CPU kingdoms.
- Randomly generated terrain.
- Real-time construction.
- Royal Council upgrades.
- Unlimited rounds until victory or defeat.
- Save and resume.
- No scheduled bosses.

## Infinite Evolution — Endless mode

This is where historical progression becomes particularly interesting.

Start with a medieval kingdom and continuously advance through technological eras while defending against increasingly sophisticated civilizations.

Your territory remains persistent.

Your original medieval castle might eventually become a historical monument surrounded by a modern capital.

The objective is to survive as long as possible and reach the most advanced civilization.

This would have the closest progression loop to Equation Brawler.

## Sandbox

Unlimited resources, custom terrain, adjustable CPU behavior and unrestricted construction.

Players can design kingdoms and simulate massive battles.

## Multiplayer

- 1v1 Conquest
- 2v2 Kingdom Wars
- Cooperative kingdoms
- Free-for-all
- The Invader
- Shared kingdom with different player responsibilities

# 12. Make the CPU feel alive

I would avoid simply giving the enemy more health every round.

Each CPU kingdom should be developing independently and have a recognizable playstyle.

| CPU personality | Strategy                                     |
| --------------- | -------------------------------------------- |
| Expansionist    | Rapidly captures resources and territory     |
| Defensive       | Develops enormous fortifications             |
| Aggressive      | Attacks early and frequently                 |
| Economic        | Builds a powerful economy before attacking   |
| Tactical        | Exploits poorly defended areas               |
| Deceptive       | Uses smaller attacks to distract you         |
| Opportunistic   | Attacks when your army is occupied elsewhere |

Scouts can reveal their developments.

You might discover that an enemy has been quietly building eight trebuchets behind a forest. You now have a decision to make before they reach your capital.

# 13. The interface

Based on your references, I'd use an angled, zoomable 2.5D world with a fixed strategy-game interface.

### Top bar

- Gold
- Wood
- Stone
- Food
- Iron
- Population
- Current day
- Game speed
- Pause

### Right panel

- Minimap
- Civilian construction
- Military construction
- Defenses
- Recruitment
- Research
- Special abilities
- Active production queues

### Bottom panel

- Selected character or building
- Health and experience
- Available commands
- Formation choices
- Direct Control button
- Upgrade options

### Game world

- Drag-select troops.
- Right-click movement.
- Smooth camera zoom.
- Visible construction progress.
- Formation previews.
- Optional health bars.
- Colored banners.
- Natural environmental lighting.
- Clearly distinguishable armies.

I'd aim for the natural landscapes and army scale of your Cossacks references, combined with the organized construction interface and building readability of your Red Alert references.

# 14. What an actual session could look like

**Day 1:** You spawn near a river with twelve villagers, a king and five guards. You construct farms, houses and a lumber mill. You personally participate in an archery challenge and earn a free elite archer.

**Day 2:** You discover a gold mine across the river. You begin building a bridge and receive a Royal Council upgrade that improves mining.

**Day 4:** Enemy scouts discover your settlement. You begin constructing wooden walls.

**Day 6:** Your enemy attacks with cavalry. You take control of your king and personally defend a damaged gate.

**Day 9:** You discover an enemy village and capture its farms, damaging their economy.

**Day 13:** Your capital has become a fortified town. You have 180 citizens, 85 soldiers and three experienced royal commanders.

**Day 18:** The enemy launches a massive siege. Your western wall collapses, forcing your king to retreat into the inner castle.

**Day 22:** You launch a counterattack, personally operate a trebuchet to destroy their gate and lead your army into their capital.

**Day 23:** The enemy king falls. Your entire campaign is recorded, including a timelapse of your civilization's development from empty terrain to victory.

---

# 15. What we should actually build first

| Feature             | First version                           |
| ------------------- | --------------------------------------- |
| Historical eras     | Medieval                                |
| Environment         | Procedurally generated grasslands       |
| Opponents           | One CPU kingdom                         |
| Resources           | Five                                    |
| Buildings           | 15–20                                   |
| Military units      | 8–10                                    |
| Royal characters    | Six chess-inspired roles                |
| Royal Council cards | 30–40                                   |
| Minigames           | Archery, construction and catapult      |
| Physics             | Destructible walls, gates and buildings |
| Game modes          | Solo Conquest                           |
| Saving              | Manual and automatic                    |
| Multiplayer         | Subsequent development                  |
| Platform            | Browser, desktop-first                  |

## What makes this game distinctive

I think the strongest feature is the ability to **personally participate in almost every layer of your civilization.**

You can be the architect designing the capital, the general commanding hundreds of troops, the archer defending a tower, the engineer operating a trebuchet or the king personally fighting for survival.

Meanwhile, the randomized Royal Council decisions ensure that two kingdoms built on the exact same terrain can develop completely differently.

That's the combination I'd build the game's identity around.



---

## Orders and automation

but look all of these roles have to be sort of like repetitve so the farmers just go do this that but you can select htme and tell them go here like in red alret.

Exactly. You want **autonomous units with direct player control**, like a traditional RTS. Every individual person in your kingdom exists physically, has a job and continuously performs it until you give them another order.

You shouldn't have to manage every citizen individually, but you should have the freedom to.

# 1. How workers behave

Every profession has a repeating behavior loop.

| Unit       | Automatic behavior                                               |
| ---------- | ---------------------------------------------------------------- |
| Farmer     | Walk to field → Harvest → Deliver food → Return                  |
| Lumberjack | Find tree → Chop → Carry wood → Deliver → Repeat                 |
| Miner      | Enter mine → Extract resources → Deliver → Return                |
| Builder    | Travel to construction site → Build → Find next assigned project |
| Fisherman  | Walk to water → Fish → Deliver food → Return                     |
| Hunter     | Find animal → Hunt → Collect meat → Return                       |
| Blacksmith | Collect materials → Produce equipment → Store → Repeat           |
| Merchant   | Travel between markets → Trade → Return                          |
| Physician  | Find wounded soldier → Heal → Find next patient                  |
| Engineer   | Find damaged structure → Repair → Continue searching             |
| Guard      | Patrol assigned area → Engage threats → Return to patrol         |
| Scout      | Explore assigned region → Reveal terrain → Report discoveries    |

All of this happens visibly in the world.

You could sit back and watch your entire civilization functioning.

# 2. Selecting and commanding units

The controls should be consistent across almost every character.

| Action                               | Control                                            |
| ------------------------------------ | -------------------------------------------------- |
| Select individual unit               | Left-click                                         |
| Select multiple units                | Click and drag                                     |
| Select nearby units of the same type | Double-click                                       |
| Move somewhere                       | Right-click terrain                                |
| Assign a job                         | Right-click resource or building                   |
| Attack                               | Right-click enemy                                  |
| Protect someone                      | Right-click friendly commander with Guard selected |
| Queue instructions                   | Shift + right-click                                |
| Assign control group                 | Ctrl + 1–9                                         |
| Recall control group                 | 1–9                                                |
| Stop current action                  | S                                                  |
| Hold position                        | H                                                  |
| Enter direct control                 | Tab                                                |
| Pause                                | Space                                              |

### Example

You select 15 villagers.

- Right-click a forest — they become lumberjacks.
- Right-click a gold mine — they become miners.
- Right-click an unfinished castle — they begin construction.
- Right-click an empty field — they move there and wait.
- Right-click a damaged wall — they repair it.
- Right-click a barracks — they begin military training if eligible.

You don't have to permanently designate their profession.

**Their current assignment determines their occupation, tools, animations and appearance.**

# 3. Temporary orders and permanent orders

This is something I'd add to make management easier.

Suppose ten farmers are harvesting food when an enemy approaches.

You select them and order them to retreat inside the castle.

Once the threat is eliminated, you click **Resume Work**, and everyone returns to their previous assignments automatically.

You could also issue a temporary construction order.

> Help build this wall, then return to farming.

Workers remember their previous job, workplace and queued instructions.

# 4. Military units work similarly

Soldiers shouldn't just stand completely still waiting for instructions.

Each group has a selectable behavior.

| Behavior      | What they do                                        |
| ------------- | --------------------------------------------------- |
| Aggressive    | Pursue enemies within a large radius                |
| Defensive     | Engage nearby enemies and return to position        |
| Hold Position | Attack within range without moving                  |
| Patrol        | Repeatedly travel between selected points           |
| Guard         | Follow and protect a selected unit                  |
| Escort        | Protect moving villagers or caravans                |
| Retreat       | Withdraw when health becomes critical               |
| Garrison      | Enter a tower, castle or defensive building         |
| Attack Move   | Advance toward a destination while engaging enemies |

You could assign 20 archers to defend the eastern wall and completely forget about them until something happens.

# 5. Army formations

This is where I'd incorporate more of the Cossacks experience.

Select 100 soldiers and choose a formation.

- **Line** — Wide ranged attacks.
- **Column** — Moving through narrow spaces.
- **Square** — Protecting against attacks from multiple directions.
- **Wedge** — Breaking enemy formations.
- **Shield wall** — Blocking incoming projectiles.
- **Circle** — Protecting the king.
- **Loose formation** — Reducing casualties from artillery.

Right-click and drag to determine the formation's width and facing direction.

When you command a formation, individual soldiers automatically find their positions and navigate around obstacles.

# 6. Buildings also have repeating behaviors

You shouldn't have to click the barracks every time you want another soldier.

Every production building has three options.

- **Produce once**
- **Produce a specific quantity**
- **Produce continuously ∞**

For example:

| Building       | Current order | Rally point            |
| -------------- | ------------- | ---------------------- |
| Barracks       | ∞ Spearmen    | Northern gate          |
| Archery range  | 25 Archers    | Western wall           |
| Stables        | ∞ Knights     | Cavalry commander      |
| Siege workshop | 3 Trebuchets  | Outside castle         |
| Town center    | ∞ Villagers   | Nearest available farm |
| Blacksmith     | ∞ Swords      | Military warehouse     |

Production automatically pauses when resources or population capacity run out and resumes when available.

You can also right-click somewhere with a building selected to establish a rally point.

# 7. Every unit can be individually controlled

This is where our game becomes more interesting.

Select someone and press **Tab** to zoom into their perspective while keeping the angled 2.5D camera.

| Character         | Direct gameplay                                 |
| ----------------- | ----------------------------------------------- |
| Archer            | Personally aim and fire arrows                  |
| Knight            | Ride a horse and perform charges                |
| Swordsman         | Attack, block and dodge                         |
| Farmer            | Harvest crops more efficiently                  |
| Lumberjack        | Time swings to cut trees faster                 |
| Builder           | Complete construction challenges                |
| Miner             | Personally extract valuable materials           |
| Engineer          | Repair damaged structures                       |
| Catapult operator | Aim and launch projectiles                      |
| Scout             | Sneak through enemy territory                   |
| King              | Fight, lead troops and activate royal abilities |

Press Tab again, and the character resumes its assigned behavior.

You could even jump between characters during the same battle.

# 8. Intelligent worker management

To prevent late-game micromanagement, add a population management panel.

| Occupation    | Assigned | Available workplaces |
| ------------- | -------- | -------------------- |
| Farming       | 32       | 45                   |
| Lumber        | 18       | 30                   |
| Mining        | 25       | 30                   |
| Construction  | 14       | 24                   |
| Blacksmithing | 6        | 8                    |
| Fishing       | 8        | 12                   |
| Idle          | 7        | —                    |

You can increase or decrease workers using simple plus and minus buttons.

Other useful controls:

- Select all idle workers.
- Automatically replace depleted resource targets.
- Automatically repair buildings.
- Prioritize certain construction projects.
- Evacuate civilians during attacks.
- Resume all previous assignments.
- Automatically assign newly created villagers based on workforce targets.

These are optional conveniences. Players can still control every person manually.

# 9. How every character should feel alive

Even when nobody is actively commanding them:

- Workers carry visible resources.
- Trees physically disappear when harvested.
- Mines gradually become depleted.
- Farmers harvest and replant crops.
- Builders hammer away at scaffolding.
- Soldiers march in formation.
- Archers draw their bows.
- Guards patrol walls.
- Horses move and graze when idle.
- Merchants travel with loaded carts.
- Injured soldiers limp toward hospitals.
- Civilians run away from nearby fighting.

Each unit should have basic animations and predictable behavior. There's no need for advanced AI models controlling individual characters.

## The fundamental design rule

**Everything runs automatically once assigned, everything can be commanded manually, and almost everything can be experienced personally.**

That allows three different playstyles within the same game.

- **Strategist** — Manage the economy and command armies entirely from above.
- **Commander** — Organize formations and personally participate in major battles.
- **Adventurer** — Delegate most management and spend time controlling individual characters.

The player can switch between all three whenever they want, without interrupting the rest of their kingdom.



---

## Modes and destruction

the rubble and stuff liek blodo and soldier bodies hsould be gone in about 3-5 seconds but the destruction of stuff should be shown but be balanced so its not like too hard. So like wood rock iron, towers, etc. Also, how can we make it so there is a mode with bosses where you're goign infitie there is a mode wehre its like you do one battle and or ,utliplayer or othe rmutimdoes but i want to combine bosses with solo player or remove if unncessary. Also, we can add a mode where they do evolution from like 1800 - 2020s if they play long enoguh.

I think we should keep bosses, but integrate them into the world so they feel like part of an actual war. We also need to prevent the game from becoming too complicated or having ten different modes that divide the player base.

# 1. Game modes

I'd organize everything around **three main modes**, with multiplayer available within them.

| Mode          | Objective                                    | Duration  | Bosses           | Multiplayer |
| ------------- | -------------------------------------------- | --------- | ---------------- | ----------- |
| **Conquest**  | Defeat the opposing kingdom                  | 15–45 min | Enemy commanders | Yes         |
| **Survival**  | Survive increasingly powerful invasions      | Endless   | Yes              | Co-op       |
| **Evolution** | Advance civilization through historical eras | Long-term | Era-specific     | Yes         |

All three share the same construction, economy, combat, physics and upgrade systems.

## Mode 1 — Conquest

This is the classic Cossacks and Red Alert experience.

- Choose your map size, civilization and difficulty.
- Start with basic resources and villagers.
- Develop your kingdom.
- Receive randomized Royal Decrees after every day.
- Build armies and invade enemy territory.
- Eliminate the enemy king.

You can play against one or multiple CPUs, friends or a combination.

### Should Conquest have bosses?

I'd introduce **legendary enemy commanders** instead of scheduled boss fights.

For example, the enemy kingdom could recruit a powerful cavalry general who leads an army of 100 horsemen. Killing him weakens their cavalry and rewards you with a special upgrade.

These commanders physically exist within the enemy kingdom. You can discover them through scouting, ambush them or encounter them during a siege.

They aren't mandatory encounters.

## Mode 2 — Survival

**This should be the flagship mode and the most similar to Equation Brawler's progression loop.**

You establish a kingdom in the center of a large unexplored world. Hostile factions surround you.

Every round, enemies become stronger, more numerous and more strategic.

You can still explore, invade enemy outposts, capture resources and expand your kingdom between invasions.

### Round progression

| Round | Event                                                    |
| ----- | -------------------------------------------------------- |
| 1     | Small bandit attack                                      |
| 2     | Infantry and scattered archers                           |
| 3     | Mounted raiders                                          |
| 4     | Coordinated attack from two directions                   |
| 5     | **Elite enemy commander**                                |
| 6–9   | Siege equipment and stronger formations                  |
| 10    | **Major boss invasion**                                  |
| 11–14 | New enemy faction                                        |
| 15    | **Elite enemy commander**                                |
| 20    | **Major boss invasion**                                  |
| 30+   | Multiple factions and combined invasion strategies       |
| 50+   | Legendary armies and increasingly difficult combinations |

These would be randomized within difficulty ranges. Round one shouldn't always have the same enemies or attack direction.

### Bosses that actually fit the game

I wouldn't make every boss a giant fantasy monster with a massive health bar. Strategy should matter.

| Boss                  | Threat                                                    | How to defeat it                                   |
| --------------------- | --------------------------------------------------------- | -------------------------------------------------- |
| **The Siege Lord**    | Commands enormous trebuchets and reinforced rams          | Destroy his siege equipment or flank his army      |
| **The Iron Emperor**  | Leads heavily armored infantry                            | Use penetrating weapons and surrounding formations |
| **The Horde King**    | Commands hundreds of fast cavalry                         | Build chokepoints and deploy pikemen               |
| **The Admiral**       | Invades from rivers and coastlines                        | Destroy his fleet or capture landing zones         |
| **The Architect**     | Constructs temporary fortresses near your capital         | Attack his construction crews                      |
| **The Black General** | Sends decoy armies while targeting your king              | Maintain scouts and royal guards                   |
| **The Conqueror**     | Establishes an entire competing kingdom                   | Destroy his capital before it becomes too powerful |
| **The Fallen King**   | Commands a corrupted version of a previous fallen kingdom | Counter its army composition                       |

Higher-level bosses could combine mechanics from previous bosses.

Defeating one gives you a selection of three especially powerful upgrades, unique buildings, captured equipment or recruitable commanders.

### Why Survival should be the main mode

- Immediately understandable.
- Meaningful global leaderboard.
- Different builds every run.
- Continuous progression.
- Entertaining even without other players.
- Easy to save and resume.
- Naturally supports cooperative multiplayer.

Someone could spend days developing a kingdom and trying to reach round 100.

## Mode 3 — Evolution

This could eventually become the game's biggest feature.

**Start in the 1800s and progress into the 2020s while maintaining the same civilization, territory and history.**

You could also eventually introduce an extended version starting in medieval times.

| Era       | Main technology               | Warfare                                       |
| --------- | ----------------------------- | --------------------------------------------- |
| 1800–1849 | Early industrialization       | Muskets, cavalry, cannons                     |
| 1850–1899 | Railways and factories        | Rifles, artillery, ironclads                  |
| 1900–1918 | Early mechanization           | Machine guns, early aircraft, tanks           |
| 1919–1945 | Mass industrial warfare       | Armored divisions, bombers, warships          |
| 1946–1969 | Cold War technology           | Jets, helicopters, radar                      |
| 1970–1989 | Advanced mechanization        | Modernized armor and electronics              |
| 1990–2009 | Digital technology            | Advanced aircraft and precision equipment     |
| 2010–2029 | Contemporary technology       | Drones, modern vehicles and advanced defenses |
| 2030+     | Optional futuristic expansion | Robotics and experimental technology          |

### How advancement works

Players advance through research and development rather than simply waiting for a timer.

Each era requires:

- A population milestone.
- Specific research.
- Industrial infrastructure.
- Sufficient resources.
- A major technological investment.

You choose when to advance.

Older buildings can be upgraded into modern equivalents.

| 1800s          | 1940s           | 2020s                            |
| -------------- | --------------- | -------------------------------- |
| Wooden house   | Brick apartment | Modern residential complex       |
| Blacksmith     | Weapons factory | Advanced manufacturing facility  |
| Stable         | Vehicle depot   | Armored vehicle facility         |
| Cannon tower   | Bunker          | Automated defensive installation |
| Horse carriage | Military truck  | Modern transport                 |
| Small harbor   | Naval shipyard  | Modern naval base                |

Your original capital physically transforms as the centuries pass.

Older structures could even remain as historic landmarks.

I would save this mode for a major future update because of the enormous number of assets it requires.

# 2. Destruction and physics

We should aim for **visually satisfying destruction with predictable, forgiving gameplay**.

## Temporary effects

| Effect                     | Duration                   |
| -------------------------- | -------------------------- |
| Fallen soldiers            | 3–5 seconds                |
| Small blood effects        | 2–4 seconds                |
| Broken weapons and shields | 3–5 seconds                |
| Small flying debris        | 2–3 seconds                |
| Dust clouds                | 2–4 seconds                |
| Large falling rubble       | 3–5 seconds after settling |
| Explosion particles        | 1–3 seconds                |
| Projectile trails          | Under 1 second             |

Everything gradually fades or sinks into the ground.

Blood should be subtle, stylized and optionally disabled. The battlefield needs to remain readable when hundreds of soldiers are fighting.

## Persistent destruction

These remain until repaired, rebuilt or removed.

- Broken wall sections.
- Destroyed bridges.
- Missing towers.
- Burned building foundations.
- Breaches in gates.
- Harvested forests.
- Depleted mines.
- Scorched terrain that gradually recovers.

For example, a tower collapses, large stones scatter, dust rises and nearby soldiers react. After five seconds, the loose debris disappears, leaving a simplified damaged foundation.

The destruction remains obvious without hundreds of individual objects accumulating.

# 3. Material-based destruction

Different materials should behave differently.

| Material         | Durability  | Fire resistance | Construction speed | Cost       |
| ---------------- | ----------- | --------------- | ------------------ | ---------- |
| Wood             | Low         | Low             | Very fast          | Cheap      |
| Reinforced wood  | Medium      | Medium          | Fast               | Affordable |
| Stone            | High        | High            | Medium             | Moderate   |
| Reinforced stone | Very high   | High            | Slow               | Expensive  |
| Iron             | Very high   | Very high       | Slow               | Expensive  |
| Steel            | Exceptional | Very high       | Very slow          | Advanced   |

### Wood

- Splinters when struck.
- Burns progressively.
- Can be repaired quickly.
- Useful for early expansion.

### Stone

- Develops cracks.
- Loses individual bricks.
- Requires siege equipment for efficient destruction.
- Produces heavy falling debris.

### Iron

- Dents and bends.
- Shows exposed reinforcement.
- Resists ordinary attacks.
- Costs more to repair.

# 4. Structural integrity

I'd use a simplified support system alongside ordinary health.

Every structure has three properties:

- **Health** — Remaining durability.
- **Support** — How much of its foundation remains functional.
- **Armor** — Resistance to different attacks.

### Example tower

| Integrity | Appearance                         | Functionality          |
| --------- | ---------------------------------- | ---------------------- |
| 100–80%   | Clean                              | Fully operational      |
| 79–60%    | Slight shading, cracks             | Fully operational      |
| 59–40%    | Missing bricks, darker damage      | Slightly slower firing |
| 39–20%    | Major damage, exposed interior     | Reduced efficiency     |
| 19–1%     | Falling fragments, warning effects | Critical               |
| 0%        | Collapse                           | Destroyed              |

A tower with 65% integrity should comfortably remain standing.

Destroying most of its foundation could cause an earlier collapse, but there should be a visible warning and a short opportunity to repair or evacuate it.

A single damaged brick should never cause your entire castle to collapse.

# 5. Balancing destruction so it stays fun

This is extremely important. Players will get frustrated if something they spent 30 minutes constructing disappears in three seconds.

I'd introduce:

- **Automatic repairs** — Available builders repair damaged structures when safe.
- **Quick reconstruction** — Destroyed buildings can be rebuilt from their foundations at a reduced cost.
- **Repair priority** — Mark gates, walls or towers as essential.
- **Limited chain destruction** — One collapsing tower cannot automatically destroy an entire city.
- **Damage resistance** — Ordinary soldiers struggle against advanced fortifications.
- **Recoverable resources** — Salvage some materials from destroyed structures.
- **Visible warnings** — Players receive time to react before critical structures collapse.

### Example balance targets

| Structure           | Build time | Rebuild time | Rebuild cost |
| ------------------- | ---------- | ------------ | ------------ |
| Wooden wall segment | 8s         | 4s           | 40%          |
| Stone wall segment  | 20s        | 10s          | 50%          |
| House               | 15s        | 7s           | 50%          |
| Watchtower          | 30s        | 15s          | 50%          |
| Barracks            | 40s        | 20s          | 55%          |
| Fortress            | 90s        | 45s          | 60%          |

These are initial playtesting targets.

# 6. Combining bosses with multiplayer

Instead of building completely independent multiplayer games, use modifiers on existing modes.

| Multiplayer option | Description                                         |
| ------------------ | --------------------------------------------------- |
| **Duel**           | 1v1 Conquest                                        |
| **Alliances**      | 2v2, 3v3 or 4v4                                     |
| **Shared Kingdom** | Friends control different parts of one civilization |
| **Co-op Survival** | Defend against endless invasions together           |
| **The Invader**    | One player controls the enemy invasions             |
| **Free-for-all**   | Multiple competing kingdoms                         |
| **Evolution Wars** | Compete to advance through technological eras       |

### The Invader — Our Juggernaut equivalent

This is where bosses and multiplayer come together.

One player is the invading emperor. Everyone else defends a shared kingdom.

The emperor:

- Chooses invasion directions.
- Purchases enemy troops using a round budget.
- Organizes formations.
- Deploys siege equipment.
- Selects invasion modifiers.
- Personally controls a boss every tenth round.

The defenders:

- Expand their kingdom.
- Build fortifications.
- Train armies.
- Control individual commanders.
- Select Royal Decrees.
- Personally participate in battles.

Both sides become increasingly powerful.

Players joining as the invading emperor could replace the CPU without requiring an entirely different game.

# 7. The final home screen structure

Keep it extremely simple.

### PLAY

| Mode          | Description                                 |
| ------------- | ------------------------------------------- |
| **Conquest**  | Build your kingdom and defeat your rivals.  |
| **Survival**  | Defend your king against endless invasions. |
| **Evolution** | Lead your civilization through centuries.   |

After selecting a mode:

- Solo
- Play with friends
- Public match
- Custom game

Other navigation:

- Continue Kingdom
- Leaderboards
- Collection
- Settings

No overwhelming list of game modes, battle passes or unnecessary currencies.

# 8. Meaningful leaderboards

Each mode needs a different competitive measurement.

| Mode                    | Primary ranking                              |
| ----------------------- | -------------------------------------------- |
| Survival                | Highest round completed                      |
| Conquest                | Fastest victory on a standardized challenge  |
| Evolution               | Highest era and survival difficulty achieved |
| Competitive multiplayer | Skill rating                                 |
| Co-op Survival          | Highest round completed by team size         |
| Weekly challenge        | Best performance on an identical map         |

Randomly generated kingdoms can have their own records, while competitive challenges use shared starting conditions.

# My recommendation for development

I'd actually build **Survival first**, followed by Conquest.

Survival lets you establish the addictive gameplay loop without immediately requiring a sophisticated CPU capable of building an entire competing civilization.

### Version 1 — Medieval Survival

- Procedural terrain
- Autonomous villagers
- Selectable and controllable characters
- Housing and population
- Construction timers
- Resource gathering
- Army formations
- Direct character control
- Semi-realistic destruction
- Royal Decrees
- Mini-games
- Boss invasions
- Saving and resuming
- Leaderboards

### Version 2 — Conquest

- Rival civilizations
- Independent enemy economies
- Strategic CPU personalities
- Capturable territory
- Diplomacy and alliances
- Enemy kings and commanders

### Version 3 — Multiplayer

- Co-op survival
- Competitive conquest
- The Invader
- Private rooms

### Version 4 — Evolution

- Historical eras
- Industrialization
- Modern warfare
- Technological advancement
- Persistent civilizations across centuries

**The most important thing is that every mode shares the same underlying game.** The buildings, armies, resources, controls, construction and destruction stay consistent. What changes is the objective, enemy behavior and progression.

That gives us a much more coherent game while leaving enormous room for future updates.



---

## School Chromebook plan

now first of all everyhtign here is really good remember all of this in the chat and put into memory. Second of all why eq is good is that it loads fast and works on school chromebooks, how cna we make ours too.

Worked for 1m 40s

## 1. I've saved our game concept

I saved the complete design in your Library, including the game modes, characters, autonomous workers, construction, physics, progression, historical eras, multiplayer and development priorities.

[**Royal-Gambit.md**](#design-archive)

Permanent ChatGPT memory is disabled in this conversation, so I couldn't add it there. You can reference this file in a new conversation and ask me to remember it.

## 2. Making the game run on school Chromebooks

This is actually one of the most important decisions we need to make **before writing any code**.

A game with hundreds of independently moving soldiers, destructible buildings, working villagers and enemy AI is considerably more demanding than Equation Brawler.

However, we can design around those limitations from the beginning.

# Our performance targets

| Metric                   | Target                                |
| ------------------------ | ------------------------------------- |
| First playable load      | Under 5 seconds on 5 Mbps             |
| Returning player load    | Under 2 seconds                       |
| Initial download         | Under 1.5 MB compressed               |
| Minimum target RAM       | 4 GB device                           |
| Normal gameplay          | 60 FPS where possible                 |
| Large Chromebook battles | 30+ FPS                               |
| Account required         | No                                    |
| Download required        | No                                    |
| Dedicated graphics card  | No                                    |
| Installation required    | No                                    |
| Solo internet dependency | None after assets are cached, ideally |

These are engineering targets that we'll need to verify on actual Chromebooks.

# 3. The biggest decision — Fake 3D

I would use **pre-rendered 3D graphics displayed in a 2D engine**, giving us the 2.5D appearance you want.

We create detailed 3D models in Blender, including:

- Castles
- Houses
- Soldiers
- Horses
- Trees
- Catapults
- Watchtowers
- Villagers
- Military equipment

We then render them into transparent animated images from an angled perspective.

The browser displays these images instead of calculating the full 3D geometry, lighting and shadows every frame.

| Feature                | Real-time 3D            | Our 2.5D approach         |
| ---------------------- | ----------------------- | ------------------------- |
| Detailed buildings     | Expensive at scale      | Relatively inexpensive    |
| Hundreds of soldiers   | Demanding               | More manageable           |
| Lighting               | Calculated continuously | Mostly baked into artwork |
| Shadows                | Potentially expensive   | Simple ground shadows     |
| Camera zoom            | Yes                     | Yes                       |
| Free camera rotation   | Yes                     | Limited                   |
| Chromebook performance | More challenging        | Better potential          |

The main sacrifice would be unrestricted camera rotation. We can still have beautiful graphics, smooth zooming, terrain elevation and detailed animations.

This is particularly suitable for the Cossacks-inspired perspective you showed me.

# 4. How we handle hundreds of soldiers

Imagine having 500 archers on screen.

We shouldn't load 500 separate character models.

Instead, we create one shared archer animation set.

| Animation     | Frames per direction |
| ------------- | -------------------- |
| Idle          | 4                    |
| Walking       | 8                    |
| Shooting      | 8                    |
| Taking damage | 3                    |
| Death         | 6                    |

Every archer uses the same artwork, with different positions, animation timings, colors and health.

We combine images into texture atlases so the graphics processor can efficiently draw large groups together. This is an established WebGL optimization technique. [MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices?utm_source=chatgpt.com)

Each soldier still exists individually and can be selected.

## Different detail depending on zoom

| Camera distance | Rendering                                            |
| --------------- | ---------------------------------------------------- |
| Close           | Detailed soldiers, weapons, particles and animations |
| Medium          | Standard animations and simplified shadows           |
| Far             | Reduced animation frames and effects                 |
| Extremely far   | Formation indicators and colored silhouettes         |
| Outside screen  | No visual rendering                                  |

The game should never spend graphics resources drawing something you cannot see.

# 5. Optimizing autonomous characters

This will probably be a bigger challenge than the graphics.

Every farmer, soldier, builder and enemy has its own behavior. However, they don't need to make complex decisions 60 times every second.

### Separate update frequencies

| System                    | Proposed frequency  |
| ------------------------- | ------------------- |
| Visual rendering          | 30–60 FPS           |
| Direct player input       | Every frame         |
| Movement simulation       | 20–30 times/sec     |
| Combat decisions          | 10 times/sec        |
| Worker decisions          | 2–5 times/sec       |
| Resource calculations     | 1–2 times/sec       |
| Enemy strategic decisions | Every 2–5 seconds   |
| Long-term CPU planning    | Every 10–20 seconds |

For example, a farmer who has already decided to harvest crops doesn't need to reconsider that decision continuously.

They follow their assigned routine until something changes.

### Army movement

If you select 300 soldiers and tell them to cross a bridge, we shouldn't calculate 300 completely independent long-distance routes.

We calculate a shared route for the formation. Individual soldiers then adjust their positions locally to avoid obstacles and maintain formation.

### Background simulation

We can also move expensive simulation calculations into Web Workers, allowing the interface to remain responsive. Browser technologies support moving computational work away from the main interface thread. [web.dev](https://web.dev/articles/offscreen-canvas?authuser=447\&utm_source=chatgpt.com)

# 6. Loading the game incredibly fast

One mistake would be downloading the entire game before allowing anyone to play.

Instead, use progressive loading.

| When                   | What downloads                                      |
| ---------------------- | --------------------------------------------------- |
| Opening website        | Basic interface and essential game code             |
| Starting kingdom       | Grass, trees, villagers, king and starter buildings |
| First few minutes      | Military units, walls and early upgrades            |
| Before siege warfare   | Catapults, advanced enemies and destruction effects |
| Before boss encounters | Relevant boss artwork and abilities                 |
| Entering multiplayer   | Multiplayer-specific systems                        |
| Choosing Evolution     | Relevant historical-era assets                      |

A medieval Survival player should never have to download futuristic soldiers, modern tanks or assets for modes they aren't using.

### Initial download budget

| Asset                | Target     |
| -------------------- | ---------- |
| Game engine and code | 400 KB     |
| Interface            | 100 KB     |
| Terrain              | 200 KB     |
| Starting buildings   | 300 KB     |
| Starting characters  | 300 KB     |
| Essential sounds     | 100 KB     |
| Other assets         | 100 KB     |
| **Total**            | **1.5 MB** |

This is an ambitious budget. We'd measure it throughout development and adjust the artwork and loading strategy accordingly.

The remaining assets download progressively and are cached for future sessions.

# 7. Optimizing destruction

Your 3–5 second disappearance rule is particularly useful here.

We can implement damage through pre-rendered visual stages.

| Stage | Building appearance                              |
| ----- | ------------------------------------------------ |
| 100%  | Original building                                |
| 75%   | Minor damage                                     |
| 50%   | Major cracks and missing sections                |
| 25%   | Severe structural damage                         |
| 0%    | Collapse animation followed by ruined foundation |

Only the actual collapse requires temporary debris calculations.

Afterward, the game displays a simple ruined foundation that remembers its previous building type and reconstruction cost.

We can reuse debris objects instead of continuously creating and deleting them.

### Chromebook effects limits

- Limited simultaneous particles.
- Simplified fire animations.
- Maximum debris count.
- Automatic cleanup after 3–5 seconds.
- No expensive volumetric smoke.
- No continuous individual brick simulations.
- No real-time ragdolls for every soldier.

The gameplay consequences stay identical across graphics settings.

# 8. Automatic Chromebook graphics mode

The game should automatically detect its performance during actual gameplay and adjust visual settings.

| Feature              | Performance    | Standard       | High     |
| -------------------- | -------------- | -------------- | -------- |
| Target FPS           | 30             | 60             | 60+      |
| Shadows              | Simple         | Detailed baked | Enhanced |
| Grass animation      | Off            | Limited        | Full     |
| Weather effects      | Minimal        | Medium         | Full     |
| Water                | Static texture | Animated       | Enhanced |
| Destruction debris   | Low            | Medium         | High     |
| Character animations | Reduced        | Standard       | Full     |
| Blood effects        | Minimal        | Optional       | Optional |
| Gameplay mechanics   | All            | All            | All      |

Players with weaker computers should have access to exactly the same strategic abilities and army sizes.

# 9. What technology I would use

| Component               | Technology                                           |
| ----------------------- | ---------------------------------------------------- |
| Programming language    | TypeScript                                           |
| Rendering engine        | PixiJS with WebGL                                    |
| Game simulation         | Custom TypeScript systems                            |
| 3D asset creation       | Blender                                              |
| Graphics storage        | Compressed WebP and sprite atlases                   |
| Pathfinding             | Hierarchical pathfinding and shared formation routes |
| Physics                 | Lightweight custom physics                           |
| Background calculations | Web Workers                                          |
| Local saves             | IndexedDB                                            |
| Asset caching           | Service Worker                                       |
| Development             | Claude Code or Codex                                 |
| Hosting                 | Static hosting on a school-permitted domain          |
| Leaderboard             | Supabase                                             |
| Multiplayer later       | Authoritative game server with WebSockets            |

I'd avoid Unity WebGL and Unreal for this particular project because our priority is an extremely lightweight browser experience.

# 10. School accessibility

Since you're in MCPS, we also have to consider school network restrictions.

I would design the game to:

- Work directly inside Chrome.
- Require no extensions.
- Require no software installation.
- Support Chromebook keyboards and trackpads.
- Offer keyboard shortcuts for common actions.
- Avoid mandatory Google sign-in.
- Allow solo play without a constant server connection.
- Support downloadable and importable save files in case local browser data is cleared.

Schools can independently restrict website access through managed Chrome policies, so no hosting platform guarantees school availability. [Chrome Enterprise and Education Help](https://support.google.com/chrome/a/answer/7532419?hl=en-t\&utm_source=chatgpt.com)

# 11. What we should build before the actual game

Before spending weeks designing castles, characters and menus, I'd build a **performance prototype**.

It should contain:

- One procedurally generated terrain.
- 500 trees.
- 50 buildings.
- 100 working villagers.
- 200 friendly soldiers.
- 200 enemy soldiers.
- Destructible walls.
- Hundreds of arrows.
- Camera movement and zoom.
- Resource collection.
- A functioning battle.

Test progressively with 50, 150, 300 and 600 moving units on an actual school Chromebook.

If performance drops, identify the expensive system and optimize it before adding anything else.

## My recommended design philosophy

**Make the game look expensive while being computationally inexpensive.**

Players don't care whether a beautiful castle is an actual 3D model or a pre-rendered image. They care that it looks good, responds immediately, and doesn't freeze when an enemy army attacks.

Our biggest advantage over larger strategy games could be that someone sends a friend a link, they open it on their Chromebook, and within five seconds they're already commanding villagers and building their kingdom.



---

## Web camera and art

it hsoudl eb playable on web and i want to iensurewe have the same view like 3d of cossacs and stuff with those 3dimages

Yes. I would build this **entirely for the web with a 2.5D isometric perspective**, matching the visual depth and camera angle of the Cossacks and Red Alert screenshots you provided.

We can achieve that appearance using **pre-rendered 3D sprites**.

## 1. How the graphics would work

We create actual 3D models in Blender and render them into transparent images from a consistent camera angle.

| Asset    | How it's created            | How it appears in-game                       |
| -------- | --------------------------- | -------------------------------------------- |
| Castle   | Detailed 3D model           | Pre-rendered building with depth and shadows |
| Soldier  | Animated 3D character       | Directional animated sprite                  |
| Tree     | 3D vegetation model         | Layered sprite with subtle movement          |
| Catapult | Animated 3D machinery       | Animated firing and reloading sequence       |
| House    | 3D model                    | Multiple construction and destruction stages |
| Horse    | Animated 3D model           | Directional running animation                |
| Terrain  | Textured terrain geometry   | Actual elevation, slopes and cliffs          |
| Water    | Animated shader or textures | Moving rivers and lakes                      |

Players should feel like they're playing a 3D strategy game.

## 2. The camera

I'd establish these starting specifications.

| Setting                | Specification                                              |
| ---------------------- | ---------------------------------------------------------- |
| Perspective            | Orthographic 2.5D                                          |
| Camera elevation       | 35–45° above the ground                                    |
| Horizontal orientation | 45°                                                        |
| Movement               | WASD, arrow keys or edge scrolling                         |
| Zoom                   | Smooth mouse-wheel and trackpad zoom                       |
| Rotation               | Fixed initially, potentially four viewing directions later |
| Direct control         | Smooth zoom toward selected character                      |

### Three zoom levels

**Close view**

- Individual armor and weapons.
- Workers carrying resources.
- Visible construction animations.
- Detailed stonework and building damage.
- Personal combat and minigames.

**Normal view — Default**

- Similar framing to your Cossacks screenshots.
- Several buildings visible simultaneously.
- Clearly distinguishable soldiers.
- Easy unit selection and construction.
- Visible terrain elevation.

**Strategic view**

- Entire settlements.
- Large military formations.
- Multiple defensive layers.
- Territory and resource management.
- Distant enemy movements.

## 3. Buildings need to feel genuinely three-dimensional

Every building should have:

- Visible front and side walls.
- Detailed roofs.
- Ambient shading.
- Ground contact shadows.
- Windows and entrances.
- Chimney smoke.
- Animated flags.
- Construction scaffolding.
- Multiple damage stages.
- Destruction animations.
- Individual architectural details.

Characters walking behind buildings should be correctly obscured. When a selected character is hidden behind a structure, the building becomes partially transparent.

## 4. Character animations

Each character would initially have eight directional animation sets.

| Direction | Animations                     |
| --------- | ------------------------------ |
| North     | Walking, idle, combat, working |
| Northeast | Walking, idle, combat, working |
| East      | Walking, idle, combat, working |
| Southeast | Walking, idle, combat, working |
| South     | Walking, idle, combat, working |
| Southwest | Walking, idle, combat, working |
| West      | Walking, idle, combat, working |
| Northwest | Walking, idle, combat, working |

We could eventually increase important characters, such as the king, to 16 directions for smoother movement.

## 5. The visual style I would lock in

Based on your reference images:

- Realistic medieval proportions.
- Rich natural greens and earth tones.
- Detailed stone, timber and iron materials.
- Bright natural daylight.
- Consistent directional shadows.
- Dense, natural-looking forests.
- Rolling terrain and actual elevation.
- Small, individually animated soldiers.
- Color-coded armies.
- Large-scale settlements.
- Realistic but simplified destruction.
- Clean, compact strategy-game interface.

**Avoid:**

- Flat illustrations.
- Cartoon mobile-game graphics.
- Oversized characters.
- Obvious low-poly geometry.
- Pixel art.
- Excessive glowing effects.
- Plastic-looking materials.
- Flat, featureless terrain.
- Artificial tile outlines outside construction mode.

## 6. The technology

I'd slightly revise our previous technology plan to accommodate actual terrain elevation.

| Component       | Technology                                            |
| --------------- | ----------------------------------------------------- |
| Platform        | Browser                                               |
| Language        | TypeScript                                            |
| Rendering       | Three.js with WebGL                                   |
| Terrain         | Lightweight 3D geometry                               |
| Buildings       | Pre-rendered 3D sprites                               |
| Characters      | Animated directional sprites                          |
| Asset creation  | Blender                                               |
| Shadows         | Baked shadows and lightweight ground shadows          |
| Interface       | HTML/CSS                                              |
| Game simulation | Custom TypeScript                                     |
| Optimization    | Instancing, texture atlases and distance-based detail |

This hybrid approach gives us genuine terrain depth while keeping the most numerous objects, particularly soldiers, relatively inexpensive to render.

## 7. What the player experiences

Someone opens the website on their Chromebook and sees a vast green landscape with forests, rivers, exposed rock deposits and rolling hills.

Their villagers stand beside a wooden town center. They drag-select workers and send them toward a forest. Workers begin chopping trees, carrying logs and building cottages.

They zoom into a newly constructed barracks and watch individual soldiers emerge, assemble into formations and march toward the castle gates.

Everything appears three-dimensional, even though much of the artwork has been rendered in advance.

**That's the visual direction I'd commit to for Royal Gambit.** Browser-native, detailed 2.5D medieval strategy with the scale and perspective of classic PC strategy games, optimized from the beginning for school Chromebooks.

---

## Original project brief

# Royal Gambit
## Game design and Chromebook plan
Working title • December 19, 2026 • Ruben

Build a kingdom, command its people and step into any role yourself. Protect the king. If the city falls but the king escapes, rebuild. This is a standalone browser strategy game for short sessions and long saved campaigns. It is separate from Helmet Wars and the study app.

## What makes it fun
- Open a link and give an order immediately. No mandatory account or tutorial. Continue Kingdom, Play, Leaderboards, Collection and Settings are enough.
- Cossacks inspires the scale and working villages, Red Alert 3 the command interface and construction queues, Equation Brawler the unpredictable upgrades, replayability and meaningful records. Use original art, maps and mechanics.
- Bright, natural, angled 2.5D, zoom from a readable army to individual workers. Trees fall, carts travel, roofs rise from scaffolding, flags show allegiances and formations respond visibly. Top strip for resources, population, time and pause. Minimap, construction tabs and production queues on the right. Selection, commands and direct control below.
- Start each run differently. A forest may give cover to a raid, a river can shelter a weak army, a contested gold vein can force early expansion. Seed terrain, resources, starting situations and enemy plans. Ensure viable routes and equitable starting access. Build settlements rather than loading finished cities.

## Mode sequence
1. Medieval Survival first. Endless invasions, new directions, tactics, factions and combinations. Elite commander around every fifth round and major boss every tenth, replacing that round's elite. Examples include a siege lord with vulnerable artillery, a cavalry horde, a field architect building forward forts and an admiral on suitable maps. Boss victories offer a special choice of captured equipment, commanders or upgrades. Rank highest completed round, split by team size and difficulty.
2. Conquest. Both sides build and spend resources on one persistent map. Eliminate the enemy king while keeping yours alive. No scheduled bosses. Scout and counter optional rival generals. Opponents can raid, fortify, hoard, expand or feint. Interrupt their economy, cut bridges or capture mines. Rank fastest victory under shared conditions.
3. Multiplayer. Private codes, duels, alliances, free-for-all, shared kingdom, cooperative Survival and The Invader. One human budgets and commands enemy armies, taking direct control of major bosses. Keep solo playable without a server. Share the simulation across modes.
4. Evolution. Grow the same capital from the early 1800s through industrialization, World War I, interwar and WWII, Cold War, digital era and 2020s. Advance through research, infrastructure, population and investment. Upgrade old buildings, retain landmarks, translate royal roles into commanders. Optional medieval start and future eras later. Separate era/difficulty records. Sandbox is a later option.

## Round rhythm and rewards
Try three-minute days with morning planning, daytime expansion, evening preparation and night raids. Time keeps moving through construction and combat. Conquest allows attacks anytime. In Survival, tie the council to a cleared invasion. Solo supports pause, speed control, midbattle save, autosave, multiple kingdoms and resume. Keep ranked runs from rerolling rewards on reload.
 
At the end of each round choose one of three Royal Decrees. Stack bonuses, recruit specialists, change production, improve formations or accept an optional objective for a bigger payoff. Present side quests here, never as surprise midbattle interruptions. Examples include escort a caravan for trade income, house migrants, restore a fortress, duel a general. Combine multi-arrow, fire and explosions into Inferno Barrage. Reward alternate approaches such as elite guards, a cheap horde, fortifications, cavalry or a warrior king. Scale enemy tactics as well as numbers.
 
Weekly shared seeds, friends and global rankings, saved final kingdom views, notable veterans, battle history and timelapses make a lost run worth remembering.

## People, supply and commands
- Wood, stone, food, gold and iron. Housing caps the combined workforce and army. Losing a house blocks new recruitment above capacity without deleting survivors.
- Villagers switch tools and appearance by assignment. Farmers, lumberjacks, miners, builders, hunters, fishers, blacksmiths, merchants, cart drivers, engineers, physicians, scholars, scouts and messengers repeat visible work loops. A lumberjack finds a tree, chops it, delivers to a nearby store and repeats. Handle depletion, danger, evacuation, idle workers, repairs, priorities and resume previous work.
- Drag selection, double-click same type, right-click context orders, Shift queue, Ctrl+number groups, stop, hold, guard, patrol, escort, retreat, garrison and attack-move. Drag facing and width for line, column, wedge, square, shield wall, circle or loose formation. Production can run once, by quantity or continuously. Rally to a point or commander. Pause and resume queues as resources and capacity permit.
- Infantry, archers, crossbows, cavalry, elite guards, siege crews, scouts, officers, medics and later ships. King leads, queen commands, rooks defend, bishops support, knights charge, pawns earn promotions. Chess influences roles, castling rescues and check warnings. Free movement without a chessboard. The king's death ends the run.
- Tab into a selected character with a closer angled camera. Move with WASD, aim and act with the mouse. Tab back to resume work. Other orders continue. Optional skill activities include archery, smithing, building, mining, riding, catapult aiming, hunting and sword training. Try two rewarded activities per day, unlimited practice. Keep automation viable. Slow time during solo activities if needed.
- Place and rotate houses, markets, farms, mills, mines, warehouses, hospitals, universities, barracks, ranges, stables, siege workshops, docks, walls, gates, towers, forts and bridges. Workers travel, deliver materials and visibly construct in stages. More builders help with diminishing returns. Try 12 seconds for a cottage and 90 for a fortress. All balance numbers are provisional.

## Damage
Local armor, health and support per segment. Wood splinters and burns, stone cracks, iron dents. At 60–70% integrity a normally supported wall stands and functions. Shading, missing pieces, dust, leaning and warnings signal greater danger. Limit cascading failures, allow evacuation, auto-repair, salvage and discounted reconstruction. Clear loose rubble, bodies and optional subtle blood in about 3–5 seconds. Retain destroyed segments, simplified foundations, cut trees and broken crossings. Recompute routes only for meaningful changes.

## Chromebook engineering targets
These are prototype goals, not measured results. Start with TypeScript, a lean WebGL sprite renderer such as PixiJS and an independent fixed-step simulation. Render Blender artwork into reusable directional sprites offline. Batch by texture atlas, cache terrain chunks, cull offscreen art and use fewer animation frames at distance. A closer view swaps in sharper art. Selectable units retain their identities. Share long routes by formation, use local steering, spatial buckets and staggered work checks. Keep direct controls responsive with immediate visual feedback. Use a worker for heavy simulation when profiling justifies it. Simplify effects before reducing simulation quality. Never tie competitive outcomes to graphics settings.
 
Target a compressed opening transfer under 1.5 MB, first order in 5 seconds on a 5 Mbps connection, repeat in 2 seconds and 30 FPS during battle at 1366 × 768. Load only starter art and audio initially, stream later units in advance. Cache versioned assets. Keep saves in IndexedDB with export/import for shared or cleared profiles. Test permitted access on managed school devices.
 
First slice: one meadow, 12 villagers, a king, a cottage, wood gathering, barracks, a wall, archers, one raid, a manual archery activity, council choice and resume. Separately stress-test 50, 150, 300 and 600 moving units. Test a gate breach, many simultaneous orders, a late save reload and a 20-minute session on a real low-end Chromebook. Record cold/warm time to first command, frame times, input lag and memory growth. Expand to more content only after the basic loop is enjoyable and the device passes.


</details>
