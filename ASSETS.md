# Asset register
| File | Use |
|---|---|
| [Logo](art/logo.png) | Master wordmark on navy |
| [Home](art/home.png) | Seven-button visual target |
| [New Game](art/new-game.png) | Matching mode selection |
| [Commander](art/commander-background.png) | Background artwork without buttons |
| [Survival](art/survival.png) | Current night siege loading reference |
| [Conquest](art/conquest.png) | Sunrise loading draft |
| [Construction](art/references/construction.png) | Isometric construction and scale concept |
| [Economy](art/references/economy.png) | Gathering, terrain and settlement concept |

The loading bars and text are painted into the references. Create separate layers before implementing progress. The terrain images are visual direction only. The detailed design contains the full roster and economy. Still needed are consistent production sprites, animation frames, construction and damage states, terrain tiles, button states, UI icons, music and sound effects.

## Blender production models
Original procedural models, built by the Python scripts in [art/blender/scripts](art/blender/scripts/). No downloaded meshes, textures or other games' assets are used. The scripts are the source; every `.blend` can be rebuilt from them.

| Library | Contents |
|---|---|
| `art/blender/library/<faction>/` | units, cavalry, bosses, buildings, defenses, walls, siege, naval, air, stages (construction, damaged, destroyed), wall_damage, ruins |
| `art/blender/library/` | Shared nature (including crops), terrain, props and animals, plus kingdom_scene.blend, a walled town under siege |
| `art/blender/renders/` | Labelled contact sheets for review. Keep out of the production bundle |

Each model is a labelled collection marked as a Blender asset. People share one skeleton and carry animation actions. The faction liveries are azure (rook), crimson (eagle) and lagoon (anchor).

**Scale:** 1 unit is 1 metre and a soldier is about 1.9 m. Landmark buildings are reduced to the soldier-to-building proportions seen in public Cossacks 3 and Red Alert 3 store screenshots. Those proportions were judged by eye and are approximate.

**Detail rule:** nails and rivets appear only where they improve the design: large gates and doors, ship hulls and iron-plated war machines.

The models are detailed render sources, not real-time meshes. `sprites.py` renders them to sheets in `art/blender/sprites_raw/` (local working files) and `pack.py` packs the finished sheets into `game/public/art/`.

**Added for the playable battle (December 22, 2026):** forest pieces (`refs_forest.py`), landmarks from the concept paintings (`refs_landmarks.py`: hill castle, domed cathedral, town hall, glider platform, watermill, repeating ballista, royal wagon, arched bridge, waterfall and others), and `refs_sky.py` (aerial screw, royal airship, tunnel mouth). `stages.py` makes four construction phases, a ruin, and a splintered wreck for sites destroyed while being built.

**Second set (December 22, 2026):** troop glider and bomber balloon (`refs_sky.py`), 13 more soldiers and engines, 9 more buildings, and separate head-and-shoulders portraits (`pt_azure`, `pt_crimson`) for the interface.

**In-game effects without art files:** dust, sparks, smoke, muzzle flash, scorch marks and the falling pieces of a collapsing building are drawn by the game. Interface icons are original line drawings in `game/src/game/icons.ts`.

**Known limits:** the hill castle is slightly over its detail budget with chunky battlements, and the waterfall has a visible base rim. The war kite, balloon and barge glide without moving parts.

## Early SVG placeholders
These files are from the earlier concept. Use for testing only. Replace them as final assets are approved.

- [archer](placeholders/archer.svg)
- [archery-range](placeholders/archery-range.svg)
- [banner](placeholders/banner.svg)
- [barracks](placeholders/barracks.svg)
- [battering-ram](placeholders/battering-ram.svg)
- [blacksmith](placeholders/blacksmith.svg)
- [castle](placeholders/castle.svg)
- [catapult](placeholders/catapult.svg)
- [cottage](placeholders/cottage.svg)
- [crossbowman](placeholders/crossbowman.svg)
- [farm-mill](placeholders/farm-mill.svg)
- [food](placeholders/food.svg)
- [gatehouse](placeholders/gatehouse.svg)
- [gold-mine](placeholders/gold-mine.svg)
- [gold](placeholders/gold.svg)
- [housing](placeholders/housing.svg)
- [iron-mine](placeholders/iron-mine.svg)
- [iron](placeholders/iron.svg)
- [king](placeholders/king.svg)
- [knight](placeholders/knight.svg)
- [lumber-mill](placeholders/lumber-mill.svg)
- [market](placeholders/market.svg)
- [militia](placeholders/militia.svg)
- [palisade](placeholders/palisade.svg)
- [royal-guard](placeholders/royal-guard.svg)
- [scout](placeholders/scout.svg)
- [siege-workshop](placeholders/siege-workshop.svg)
- [spearman](placeholders/spearman.svg)
- [stables](placeholders/stables.svg)
- [stone-wall](placeholders/stone-wall.svg)
- [stone](placeholders/stone.svg)
- [swordsman](placeholders/swordsman.svg)
- [town-center](placeholders/town-center.svg)
- [villager](placeholders/villager.svg)
- [warehouse](placeholders/warehouse.svg)
- [watchtower](placeholders/watchtower.svg)
- [wood](placeholders/wood.svg)
- [woodland](placeholders/woodland.svg)

## Added December 24, 2026, night
- `game/public/art/forts*`: old empty fortress, wrecked wagon, tipped caravan, chest of coins. Original, drawn from `art/blender/scripts/loot.py` and `buildings.py`. Loaded only when the Old forts switch is on.
- `game/public/art/zahran*`: Zahran's houses and town halls. Original, drawn from `art/blender/scripts/zahran.py`. Loaded only when Zahran is in the battle.
- `game/public/art/court*`: Zahran's caravan court with its building stages. Original, `zahran.py`, drawn with `sprites.py -- realm:z:zmarket`, packed with `pack.py -- court`.
- `game/public/art/u_*_camel*`, `u_*_scimitar*`: camel rider and scimitar guard. Original, `desert.py`. Their panel portraits come from `art/ui/own_faces.py`, which works from this project's own paintings.
- `game/public/art/*_longwater*`, `*_kings*`: two new maps, Long Water and King's Island.

## Story Mode, December 24, 2026
- Originals: `art/incoming/story/`, made by the owner with Gemini on December 24 and 25, 2026, from the prompts in `story/IMAGES.md`: people, map, icons, missions 1 to 8, Ox drawing, torn page, the eye. The files called `-first-version` are spares.
- In the game: `game/public/art/story/` (four faces, sixteen icons, the map, the painting of mission 1). Faces and icons are cut by `art/incoming/story/cut.mjs`; it also paints over the modern pencil end in Alice's hair. The other pictures go in when their mission is built.
- `game/public/art/swim*`: swimming, 12 stroke and 8 treading pictures in 8 directions for villagers, militia, spearmen, archers and scouts. Made from the game's own soldier pictures by `art/blender/swim-refs/make-swim.mjs`. Loaded only when somebody first makes for the water.

## Red buildings and the Iron Ox, December 25, 2026
- `game/public/art/town_more0.webp`: the hospital, academy, glider tower and ballista tower in Solmere's red. Original, drawn by `FACTION=crimson sprites.py -- late` and added behind the older pages with `pack.py -- add:town:b_crimson_late`. Building stages and broken forms are shared by both sides, as for every other building, and only their cloth is dyed: a red slate roof therefore still turns grey while a building stands damaged or half built.
- `game/public/art/land_more0.webp`: the lost supplies (crates, barrel, sacks). Original, `supplies` in `art/blender/scripts/loot.py`, drawn by `sprites.py -- supplies` and added with `pack.py -- add:land:a_supplies`.
- **The Iron Ox (story mission 8): set aside on December 25, 2026, not in the game.** An original model made after the owner's drawing, in `art/blender/scripts/ox.py`: `iron_ox` (rolling), `iron_ox_open` (plates folded out, winding wheels turning) and `iron_ox_wreck`. Previews from the game camera: `art/blender/previews/iron-ox-*.webp`. The final sheets are neither drawn nor packed. To go on: `sprites.py -- ox`, then `pack.py -- ox`; the battle must then call `art.load('ox')`. Its pictures are `ox.azure.walk0` to `walk3`, `idle0`, `open0` to `open3` and `wreck0`, five directions each.

## Tab icon, December 25, 2026
- `game/public/icon.svg`, `icon-32.png`, `icon-180.png`: a gold crown on a red shield. Original, drawn by hand as SVG; the PNG files are pictures of it.

## Menu pages, December 26, 2026
- `game/public/frames/oak.webp`, `parchment.webp`: board and parchment behind the menu pages. Original, drawn by `art/ui/wood.mjs`.
- `game/public/art/way_conquest.webp`, `way_hunt`, `way_survival`, `way_siege`, `way_friend`: the pictures on the Way to play cards. Original, made from our own art by `art/ui/ways.mjs`.
- `game/public/frames/paper.png` is no longer used by the game (parchment.webp took its place). Kept as an original.

## Parts of the own machine, December 26, 2026
- `game/public/art/own.json`, `own0.webp` to `own2.webp`: 3 bodies, 4 weapons and 4 extras, each drawn alone in five directions and stacked by the game. Original models in `art/blender/scripts/own.py`, drawn by `RAW=<folder> sprites.py -- own`, packed by `pack.py -- own`. Fetched only when somebody has a machine.
- `game/public/art/own/*.webp`: small pictures for the workshop window, made by `art/ui/own.mjs`.

## Boats, wagons, machines and broken walls, December 26, 2026
- `game/public/art/rigs.json`, `r_<name><n>.webp`: 25 boats, wagons, engines and flying machines in blue; the game dyes the other kingdoms. Original models in `art/blender/scripts/machines.py`, drawn by `RAW=<folder> sprites.py -- rigs` (or `rigs:ram,cog`), packed by `pack.py -- rigs`. They replace `azure*` and `crimson*`.
- `game/public/art/town_more_0.webp`: the broken pieces of the stone wall and the palisade, drawn by `sprites.py -- wallruins`, packed by `pack.py -- add:town:b_wallruin_*`.
- `game/public/art/e2_<name><n>.webp` (listed in `rigs.json`): damaged balloon, fire kite, ornithopter and sky screw, drawn by `sprites.py -- torn2`, packed by `pack.py -- torn`.
