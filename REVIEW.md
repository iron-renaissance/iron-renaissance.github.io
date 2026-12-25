# Review in 200 categories

Scores are out of 10 and were given by Claude from screenshots and tests on a Mac. The pass mark is 9.3. "?" means not judged yet.

**Pass: 31. Below 9.3: 159. Not judged: 10.** Written by `tools/review.py`.


## Ground and maps

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 1 | Grass colour | 5 | 9.3 | yes | Matched to the owner's picture (measured 110,117,61 against 109,117,61) |
| 2 | Grass detail | 5 | 8 | no | Stand-in ground from the old map; real renders are queued |
| 3 | Dirt roads | 7 | 8.5 | no | Soft edges; sharper with the real ground |
| 4 | Road joins at the hall | 6 | 8.5 | no | Blend into one yard |
| 5 | Cobble under towns | 4 | 9 | no | Buildings share one ground, no base patches |
| 6 | Ground repeats when zoomed out | 5 | 8 | no | Slight pattern remains until the real ground is in |
| 7 | Map edges | 5 | 9 | no | Black past the edge, no gaps |
| 8 | Unexplored land | 6 | 9.3 | yes | Black with a soft edge, as asked |
| 9 | Map size | 5 | 9.3 | yes | 400 by 300 metres |
| 10 | Room at sea | 5 | 9.3 | yes | Wide water on Storm Coast |
| 11 | Arno Valley | 6 | 9 | no | Green; waits for real ground |
| 12 | Twin Lakes | 6 | 9 | no | Green with blossom |
| 13 | Stone Pass | 3 | 8.8 | no | Was still snow; now green |
| 14 | Highcrown Vales | 6 | 8.8 | no | Green pines |
| 15 | Serpent Canyon | 4 | 8.8 | no | Palms removed, green |
| 16 | Storm Coast | 4 | 9.2 | no | Black tiles fixed, real shore |
| 17 | Cliffs and hills | ? | ? | ? | Not looked at closely yet |
| 18 | Bridges and fords | ? | ? | ? | Not looked at closely yet |
| 19 | Flowers and bushes | 7 | 9 | no | Scattered and small |
| 20 | Same base layout on each map | 6 | 6.5 | no | All starts look alike: vary the deposits and roads |

## Water

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 21 | Water colour | 4 | 9.4 | yes | Deep blue |
| 22 | Waves | 3 | 9.3 | yes | 13 wave trains move across each other |
| 23 | Shoreline | 4 | 9.2 | no | Foam and wet sand |
| 24 | Foam patches | 3 | 8.8 | no | A few drifting patches look like cloud |
| 25 | Shallow water | 5 | 9 | no | Lighter near land |
| 26 | River | 5 | 8.5 | no | Same shader; needs a close look in play |
| 27 | Lakes | 5 | 8.5 | no | Same shader; needs a close look in play |
| 28 | Ship wakes | 5 | 8.6 | no | White edge is a little hard |
| 29 | Bow spray | 5 | 8.2 | no | Reads as smoke: make it thinner |
| 30 | Water speed cost | ? | ? | ? | Not measured alone |

## Trees and nature

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 31 | Oak | 7 | 9 | no | Full crown and roots |
| 32 | Pine | 7 | 9.2 | no | Good shape |
| 33 | Birch | 6 | 8 | no | Trunk too white |
| 34 | Blossom trees | 7 | 9 | no | Soft pink |
| 35 | Cypress | 7 | 8.7 | no | Plain shape |
| 36 | No palms | 1 | 10 | yes | None on any map (counted) |
| 37 | No autumn trees | 2 | 10 | yes | None on any map (counted) |
| 38 | Tree shadows | 7 | 9 | no | Long and soft |
| 39 | Trees fall for buildings | 3 | 9.3 | yes | Tested: none left within 3.4 m |
| 40 | Stumps | 5 | 9 | no | Left after cutting |
| 41 | Trees near buildings | 2 | 9.4 | yes | Tested |
| 42 | Tree variety | 6 | 9 | no | Eight kinds |
| 43 | Sheep | 6 | 8.3 | no | Too white and simple |
| 44 | Cattle | 6 | 8.3 | no | Too white |
| 45 | Deposits | 7 | 9 | no | Clear colours and signs |

## Buildings

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 46 | Hamlet hall | 7 | 9.2 | no | Thatch and timber |
| 47 | Empire hall | 8 | 9.5 | yes | Domes, fountain, guards |
| 48 | Houses | 7 | 9.2 | no | Tile, beams, flower boxes |
| 49 | Market | 7 | 9.3 | yes | Awnings and goods |
| 50 | Farm | 7 | 9 | no | Rows and fences |
| 51 | Windmill | 7 | 9 | no | Seen in town |
| 52 | Barracks | 7 | 8.9 | no | Sharper render queued |
| 53 | Blacksmith | 7 | 8.9 | no | Sharper render queued |
| 54 | Stables | 7 | 8.8 | no | Sharper render queued |
| 55 | Hospital | 7 | 8.8 | no | Sharper render queued |
| 56 | Archery range | 7 | 8.8 | no | Sharper render queued |
| 57 | Siege workshop | 7 | 8.8 | no | Sharper render queued |
| 58 | Harbour | 6 | 8.8 | no | Sits on the shore |
| 59 | Mines | 7 | 9 | no | Scaffold and rock |
| 60 | Watchtower | 7 | 9.2 | no | Good timber |
| 61 | Stone wall | 3 | 9.4 | yes | Any angle, no gaps, crenels |
| 62 | Palisade | 5 | ? | ? | Not viewed since the change |
| 63 | Gate | 4 | 7 | no | Old picture at slanted angles; new render queued |
| 64 | Construction stages | 6 | 7 | no | Sharper render queued |
| 65 | Ruins | 6 | 7 | no | Sharper render queued |
| 66 | Red kingdom's buildings | 6 | 8 | no | Sharper render queued |
| 67 | Building shadows | 7 | 9 | no | Match the sun |
| 68 | Flags | 7 | 8.8 | no | Team colour is clear |
| 69 | Roof detail | 7 | 9.2 | no | Tiles vary |
| 70 | Scale next to people | 7 | 9 | no | Believable |

## Characters and meshes

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 71 | Villager, man | 4 | 9.2 | no | New straw hat, scarf, vest |
| 72 | Villager, woman | 4 | 9.2 | no | New shawl and apron |
| 73 | Everyone looks the same | 3 | 9.3 | yes | Men and women now alternate |
| 74 | King | 5 | 9.3 | yes | Fur collar, cape, orb |
| 75 | Farmer | 4 | 9.1 | no | New |
| 76 | Woodcutter | 4 | 9.1 | no | New |
| 77 | Miner | 4 | 9.1 | no | New |
| 78 | Builder | 4 | 9.1 | no | New |
| 79 | Carriers | 4 | 9 | no | New |
| 80 | Militia | 4 | 9 | no | New |
| 81 | Spearman | 4 | 9 | no | New |
| 82 | Swordsman | 4 | 9.2 | no | New stance, cape, sash |
| 83 | Archer | 4 | 9 | no | New |
| 84 | Heavy infantry | 5 | 7.5 | no | Old mesh; new render queued |
| 85 | Musketeer | 5 | 7.5 | no | Old mesh; new render queued |
| 86 | Crossbowman | 5 | 7.5 | no | Old mesh; new render queued |
| 87 | Cavalry | 5 | 7 | no | Old mesh; new render queued |
| 88 | Pikes and guards | 5 | 7 | no | Old mesh; new render queued |
| 89 | Specialists | 5 | 7 | no | Old mesh; new render queued |
| 90 | Bosses | 5 | 7 | no | Not in the new style yet |
| 91 | Standing pose | 3 | 9.2 | no | Weight on one leg, breathing |
| 92 | Walk | 4 | 8.8 | no | Eight frames |
| 93 | Attack | 5 | 8.7 | no | Seven frames |
| 94 | Death | 5 | 8.6 | no | Five frames |
| 95 | Faces in play | 4 | 8.5 | no | Small at this zoom |
| 96 | Cloth detail | 3 | 9 | no | Layers and folds |
| 97 | Armour shine | 5 | 9 | no | Clear |
| 98 | Team colours | 7 | 9.3 | yes | Blue and red read at once |
| 99 | Close zoom sharpness | 5 | 8 | no | A little soft at full zoom |
| 100 | Portraits | 7 | 9.3 | yes | Painted heads |

## Ships, machines and flyers

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 101 | War galley | 8 | 9.4 | yes | Oars, shields, crew |
| 102 | Great cog | 8 | 9.3 | yes | Deck cargo |
| 103 | Barge | 7 | 9 | no | Ramp |
| 104 | Fishing boat | 7 | 8.9 | no | Small and clear |
| 105 | Ships overlapping | 2 | 9.5 | yes | Tested: never closer than 0.23 m |
| 106 | Ships at the pier | 3 | 9 | no | Pushed clear of the harbour |
| 107 | Fleets crossing | 2 | 9.4 | yes | Tested |
| 108 | Fire ship | 6 | 9.3 | yes | Could blow up out of reach; fixed, 16 of 16 |
| 109 | Cannon model | 7 | 9.1 | no | Wood and bronze |
| 110 | Cannons overlapping | 3 | 9.3 | yes | New rule, tested with eight engines |
| 111 | Ram and catapult | 7 | 8.7 | no | Not viewed closely |
| 112 | Trebuchet | 7 | 8.7 | no | Not viewed closely |
| 113 | Balloons and airships | 7 | 8.7 | no | Apart by 3 m, tested |
| 114 | Wagons | 7 | 8.6 | no | Same new spacing |
| 115 | Crew animation | 6 | 8.5 | no | Simple loops |

## Battle effects

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 116 | Musket fire | 2 | 9.2 | no | Made a cannon blast; now a small flash |
| 117 | Musket hits | 2 | 9.2 | no | Made craters; now a puff of dirt |
| 118 | Cannon blast | 7 | 9 | no | Large and warm |
| 119 | Arrows | 7 | 8.8 | no | Clear flight |
| 120 | Explosions | 8 | 9.2 | no | Filmed fire |
| 121 | Smoke | 7 | 8.8 | no | Sometimes hides men |
| 122 | Dust | 7 | 8.9 | no | Fine |
| 123 | Collapse | 7 | 8.8 | no | Falls in pieces |
| 124 | Fires on damage | 7 | 8.8 | no | Real flames |
| 125 | Bodies | 6 | 8.6 | no | Fade after a while |
| 126 | Screen shake | 7 | 9 | no | Can be turned off |
| 127 | Health bars | 7 | 9 | no | Only when hurt |

## Battle screen

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 128 | Panels | 5 | 9.2 | no | Lit leather and brass |
| 129 | Build list | 6 | 9.1 | no | Pictures and names |
| 130 | Locked buildings | 3 | 8.9 | no | Were near black; lighter now |
| 131 | Level tags | 6 | 9 | no | Lock and level |
| 132 | Resource bar | 7 | 9.2 | no | Clear numbers |
| 133 | Clock and speed | 7 | 9 | no | Clear |
| 134 | Minimap | 6 | 9.1 | no | Unexplored part on paper |
| 135 | Minimap view box | 7 | 9 | no | Clear |
| 136 | King's panel | 7 | 9.2 | no | Portrait, purse, danger |
| 137 | Selection card | 7 | 9 | no | Portrait and orders |
| 138 | Order buttons | 7 | 8.9 | no | Dead first button in the hall |
| 139 | Hover popups | 7 | 9.1 | no | In front and on screen |
| 140 | Kingdom Levels | 3 | 9 | no | Was tiny and dim; now on paper |
| 141 | Battle menu | 6 | 9.1 | no | Clear plaques |
| 142 | Pause shade | 4 | 9 | no | Was too dark |
| 143 | Objective line | 6 | 8.7 | no | Cannot be reopened easily |
| 144 | Map name banner | 7 | 8.8 | no | Overlaps the view briefly |
| 145 | Selection rings | 7 | 9 | no | Clear |
| 146 | Building outline | 7 | 9 | no | Clear |
| 147 | Deposit signs | 7 | 8.9 | no | Shown on every deposit |

## Menus

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 148 | Main menu painting | 9 | 9.4 | yes | Strong |
| 149 | Main menu buttons | 9 | 9.3 | yes | Painted plaques |
| 150 | New Game page | 6 | 8.8 | no | Mostly empty on the right |
| 151 | Battle setup | 5 | 9.2 | no | Bigger map, new choices |
| 152 | Map preview | 6 | 8.6 | no | Simple picture |
| 153 | War Academy | 3 | 9.2 | no | Picture and one step per line |
| 154 | Codex | 3 | 9.3 | yes | Groups, portrait, stat bars |
| 155 | Settings | 3 | 9.2 | no | New dials and switches |
| 156 | Profile | 2 | 9.2 | no | Six result tiles |
| 157 | Credits | 3 | 9 | no | On paper |
| 158 | What's New | 3 | 9 | no | On paper |
| 159 | Leaderboards | 4 | 8.8 | no | Not seen with results in it |
| 160 | Load Game | 4 | 8.8 | no | Not seen with many saves |
| 161 | Loading screen | 7 | 9 | no | Painting and bar |
| 162 | Admin panel | 7 | 8.8 | no | Code 0 |
| 163 | Results screen | ? | ? | ? | Not reached in this round |
| 164 | Royal Council | ? | ? | ? | Not reached in this round |
| 165 | Tall phone window | 6 | ? | ? | Not viewed since the change |

## Type and wording

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 166 | Title font | 7 | 9.3 | yes | Fits the period |
| 167 | Reading font | 7 | 9.2 | no | Clear on paper |
| 168 | Button font | 7 | 9.2 | no | Clear |
| 169 | Handwriting font | 7 | 8.8 | no | Thin at small size |
| 170 | Text size in menus | 4 | 9.2 | no | Larger |
| 171 | Text size in battle | 5 | 8.7 | no | Labels are 12 px on a laptop |
| 172 | Contrast on paper | 5 | 9.3 | yes | Dark ink |
| 173 | Contrast on leather | 5 | 9 | no | Cream on brown |
| 174 | Plain wording | 8 | 9.2 | no | Short sentences |
| 175 | Names and labels | 8 | 9.2 | no | Consistent |

## Play and controls

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 176 | Drag select | 8 | 9.2 | no | Tested |
| 177 | Move and attack | 8 | 9.2 | no | Tested |
| 178 | Queue orders | 8 | 9 | no | Tested |
| 179 | Number groups | 8 | 9 | no | Tested |
| 180 | Camera keys | 8 | 9.1 | no | Tested in the tutorial |
| 181 | Trackpad | 8 | ? | ? | Only emulated |
| 182 | Placing a building | 7 | 9.2 | no | Tested |
| 183 | Tower to tower walls | 2 | 9.4 | yes | Hover shows the wall, 32 m limit |
| 184 | Wall limit | 1 | 9.4 | yes | Tested: eight pieces |
| 185 | Gate in a slanted wall | 3 | 9.2 | no | Takes the wall's angle |
| 186 | Pathfinding | 7 | 9.1 | no | Both kingdoms reach each other on tested maps |
| 187 | Crowds | 6 | 8.8 | no | Can bunch in melee |
| 188 | Villager work loop | 8 | 9.2 | no | Tested |
| 189 | Income | 7 | 9 | no | Taxes and trade |
| 190 | Training queues | 8 | 9.2 | no | Tested |
| 191 | Levels | 8 | 9.2 | no | Tested |
| 192 | Rival king | 7 | 8.8 | no | Builds and attacks |
| 193 | Survival waves | 7 | 8.8 | no | Needs a longer play |
| 194 | Save and load | 8 | 9.2 | no | Old small-map saves cannot open |
| 195 | Tutorial | 8 | 9.1 | no | Test plays it to the end |

## Speed, sound and safety

| # | Category | Before | Now | Pass | Notes |
|---|---|---|---|---|---|
| 196 | Frame time, middle | 8 | 9.4 | yes | 16.7 ms on every map |
| 197 | Frame time, slowest 5% | 6 | 8.5 | no | 33 ms on four maps while also rendering |
| 198 | Start time | 7 | ? | ? | Measure again at the end |
| 199 | Download size | 5 | 6.5 | no | 122 MB of art, loaded by need: shrink it |
| 200 | Memory | 5 | ? | ? | Measure again at the end |
