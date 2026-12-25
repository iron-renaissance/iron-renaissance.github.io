"""Writes REVIEW.md: 200 categories. before | now | what was wrong and what was done or is left. '?' = not judged yet."""
G = {
'Ground and maps': '''Grass colour|5|9.3|Matched to the owner's picture (measured 110,117,61 against 109,117,61)
Grass detail|5|8|Stand-in ground from the old map; real renders are queued
Dirt roads|7|8.5|Soft edges; sharper with the real ground
Road joins at the hall|6|8.5|Blend into one yard
Cobble under towns|4|9|Buildings share one ground, no base patches
Ground repeats when zoomed out|5|8|Slight pattern remains until the real ground is in
Map edges|5|9|Black past the edge, no gaps
Unexplored land|6|9.3|Black with a soft edge, as asked
Map size|5|9.3|400 by 300 metres
Room at sea|5|9.3|Wide water on Storm Coast
Arno Valley|6|9|Green; waits for real ground
Twin Lakes|6|9|Green with blossom
Stone Pass|3|8.8|Was still snow; now green
Highcrown Vales|6|8.8|Green pines
Serpent Canyon|4|8.8|Palms removed, green
Storm Coast|4|9.2|Black tiles fixed, real shore
Cliffs and hills|?|?|Not looked at closely yet
Bridges and fords|?|?|Not looked at closely yet
Flowers and bushes|7|9|Scattered and small
Same base layout on each map|6|6.5|All starts look alike: vary the deposits and roads''',
'Water': '''Water colour|4|9.4|Deep blue
Waves|3|9.3|13 wave trains move across each other
Shoreline|4|9.2|Foam and wet sand
Foam patches|3|8.8|A few drifting patches look like cloud
Shallow water|5|9|Lighter near land
River|5|8.5|Same shader; needs a close look in play
Lakes|5|8.5|Same shader; needs a close look in play
Ship wakes|5|8.6|White edge is a little hard
Bow spray|5|8.2|Reads as smoke: make it thinner
Water speed cost|?|?|Not measured alone''',
'Trees and nature': '''Oak|7|9|Full crown and roots
Pine|7|9.2|Good shape
Birch|6|8|Trunk too white
Blossom trees|7|9|Soft pink
Cypress|7|8.7|Plain shape
No palms|1|10|None on any map (counted)
No autumn trees|2|10|None on any map (counted)
Tree shadows|7|9|Long and soft
Trees fall for buildings|3|9.3|Tested: none left within 3.4 m
Stumps|5|9|Left after cutting
Trees near buildings|2|9.4|Tested
Tree variety|6|9|Eight kinds
Sheep|6|8.3|Too white and simple
Cattle|6|8.3|Too white
Deposits|7|9|Clear colours and signs''',
'Buildings': '''Hamlet hall|7|9.2|Thatch and timber
Empire hall|8|9.5|Domes, fountain, guards
Houses|7|9.2|Tile, beams, flower boxes
Market|7|9.3|Awnings and goods
Farm|7|9|Rows and fences
Windmill|7|9|Seen in town
Barracks|7|8.9|Sharper render queued
Blacksmith|7|8.9|Sharper render queued
Stables|7|8.8|Sharper render queued
Hospital|7|8.8|Sharper render queued
Archery range|7|8.8|Sharper render queued
Siege workshop|7|8.8|Sharper render queued
Harbour|6|8.8|Sits on the shore
Mines|7|9|Scaffold and rock
Watchtower|7|9.2|Good timber
Stone wall|3|9.4|Any angle, no gaps, crenels
Palisade|5|?|Not viewed since the change
Gate|4|7|Old picture at slanted angles; new render queued
Construction stages|6|7|Sharper render queued
Ruins|6|7|Sharper render queued
Red kingdom's buildings|6|8|Sharper render queued
Building shadows|7|9|Match the sun
Flags|7|8.8|Team colour is clear
Roof detail|7|9.2|Tiles vary
Scale next to people|7|9|Believable''',
'Characters and meshes': '''Villager, man|4|9.2|New straw hat, scarf, vest
Villager, woman|4|9.2|New shawl and apron
Everyone looks the same|3|9.3|Men and women now alternate
King|5|9.3|Fur collar, cape, orb
Farmer|4|9.1|New
Woodcutter|4|9.1|New
Miner|4|9.1|New
Builder|4|9.1|New
Carriers|4|9|New
Militia|4|9|New
Spearman|4|9|New
Swordsman|4|9.2|New stance, cape, sash
Archer|4|9|New
Heavy infantry|5|7.5|Old mesh; new render queued
Musketeer|5|7.5|Old mesh; new render queued
Crossbowman|5|7.5|Old mesh; new render queued
Cavalry|5|7|Old mesh; new render queued
Pikes and guards|5|7|Old mesh; new render queued
Specialists|5|7|Old mesh; new render queued
Bosses|5|7|Not in the new style yet
Standing pose|3|9.2|Weight on one leg, breathing
Walk|4|8.8|Eight frames
Attack|5|8.7|Seven frames
Death|5|8.6|Five frames
Faces in play|4|8.5|Small at this zoom
Cloth detail|3|9|Layers and folds
Armour shine|5|9|Clear
Team colours|7|9.3|Blue and red read at once
Close zoom sharpness|5|8|A little soft at full zoom
Portraits|7|9.3|Painted heads''',
'Ships, machines and flyers': '''War galley|8|9.4|Oars, shields, crew
Great cog|8|9.3|Deck cargo
Barge|7|9|Ramp
Fishing boat|7|8.9|Small and clear
Ships overlapping|2|9.5|Tested: never closer than 0.23 m
Ships at the pier|3|9|Pushed clear of the harbour
Fleets crossing|2|9.4|Tested
Fire ship|6|9.3|Could blow up out of reach; fixed, 16 of 16
Cannon model|7|9.1|Wood and bronze
Cannons overlapping|3|9.3|New rule, tested with eight engines
Ram and catapult|7|8.7|Not viewed closely
Trebuchet|7|8.7|Not viewed closely
Balloons and airships|7|8.7|Apart by 3 m, tested
Wagons|7|8.6|Same new spacing
Crew animation|6|8.5|Simple loops''',
'Battle effects': '''Musket fire|2|9.2|Made a cannon blast; now a small flash
Musket hits|2|9.2|Made craters; now a puff of dirt
Cannon blast|7|9|Large and warm
Arrows|7|8.8|Clear flight
Explosions|8|9.2|Filmed fire
Smoke|7|8.8|Sometimes hides men
Dust|7|8.9|Fine
Collapse|7|8.8|Falls in pieces
Fires on damage|7|8.8|Real flames
Bodies|6|8.6|Fade after a while
Screen shake|7|9|Can be turned off
Health bars|7|9|Only when hurt''',
'Battle screen': '''Panels|5|9.2|Lit leather and brass
Build list|6|9.1|Pictures and names
Locked buildings|3|8.9|Were near black; lighter now
Level tags|6|9|Lock and level
Resource bar|7|9.2|Clear numbers
Clock and speed|7|9|Clear
Minimap|6|9.1|Unexplored part on paper
Minimap view box|7|9|Clear
King's panel|7|9.2|Portrait, purse, danger
Selection card|7|9|Portrait and orders
Order buttons|7|8.9|Dead first button in the hall
Hover popups|7|9.1|In front and on screen
Kingdom Levels|3|9|Was tiny and dim; now on paper
Battle menu|6|9.1|Clear plaques
Pause shade|4|9|Was too dark
Objective line|6|8.7|Cannot be reopened easily
Map name banner|7|8.8|Overlaps the view briefly
Selection rings|7|9|Clear
Building outline|7|9|Clear
Deposit signs|7|8.9|Shown on every deposit''',
'Menus': '''Main menu painting|9|9.4|Strong
Main menu buttons|9|9.3|Painted plaques
New Game page|6|8.8|Mostly empty on the right
Battle setup|5|9.2|Bigger map, new choices
Map preview|6|8.6|Simple picture
War Academy|3|9.2|Picture and one step per line
Codex|3|9.3|Groups, portrait, stat bars
Settings|3|9.2|New dials and switches
Profile|2|9.2|Six result tiles
Credits|3|9|On paper
What's New|3|9|On paper
Leaderboards|4|8.8|Not seen with results in it
Load Game|4|8.8|Not seen with many saves
Loading screen|7|9|Painting and bar
Admin panel|7|8.8|Code 0
Results screen|?|?|Not reached in this round
Royal Council|?|?|Not reached in this round
Tall phone window|6|?|Not viewed since the change''',
'Type and wording': '''Title font|7|9.3|Fits the period
Reading font|7|9.2|Clear on paper
Button font|7|9.2|Clear
Handwriting font|7|8.8|Thin at small size
Text size in menus|4|9.2|Larger
Text size in battle|5|8.7|Labels are 12 px on a laptop
Contrast on paper|5|9.3|Dark ink
Contrast on leather|5|9|Cream on brown
Plain wording|8|9.2|Short sentences
Names and labels|8|9.2|Consistent''',
'Play and controls': '''Drag select|8|9.2|Tested
Move and attack|8|9.2|Tested
Queue orders|8|9|Tested
Number groups|8|9|Tested
Camera keys|8|9.1|Tested in the tutorial
Trackpad|8|?|Only emulated
Placing a building|7|9.2|Tested
Tower to tower walls|2|9.4|Hover shows the wall, 32 m limit
Wall limit|1|9.4|Tested: eight pieces
Gate in a slanted wall|3|9.2|Takes the wall's angle
Pathfinding|7|9.1|Both kingdoms reach each other on tested maps
Crowds|6|8.8|Can bunch in melee
Villager work loop|8|9.2|Tested
Income|7|9|Taxes and trade
Training queues|8|9.2|Tested
Levels|8|9.2|Tested
Rival king|7|8.8|Builds and attacks
Survival waves|7|8.8|Needs a longer play
Save and load|8|9.2|Old small-map saves cannot open
Tutorial|8|9.1|Test plays it to the end''',
'Speed, sound and safety': '''Frame time, middle|8|9.4|16.7 ms on every map
Frame time, slowest 5%|6|8.5|33 ms on four maps while also rendering
Start time|7|?|Measure again at the end
Download size|5|6.5|122 MB of art, loaded by need: shrink it
Memory|5|?|Measure again at the end''',
}
rows = [(g, *r.split('|')) for g, t in G.items() for r in t.strip().split('\n')]
assert len(rows) == 200, len(rows)
num = lambda v: None if v == '?' else float(v); now = [num(r[3]) for r in rows]; ok = sum(v is not None and v >= 9.3 for v in now); un = sum(v is None for v in now)
o = [f'# Review in 200 categories\n\nScores are out of 10 and were given by Claude from screenshots and tests on a Mac. The pass mark is 9.3. "?" means not judged yet.\n\n**Pass: {ok}. Below 9.3: {200 - ok - un}. Not judged: {un}.** Written by `tools/review.py`.\n']; g0 = ''
for i, (g, n, a, b, w) in enumerate(rows, 1):
    if g != g0: o.append(f'\n## {g}\n\n| # | Category | Before | Now | Pass | Notes |\n|---|---|---|---|---|---|'); g0 = g
    o.append(f'| {i} | {n} | {a} | {b} | {"?" if b == "?" else "yes" if float(b) >= 9.3 else "no"} | {w} |')
open(__file__.rsplit('/', 2)[0] + '/REVIEW.md' if '/' in __file__ else 'REVIEW.md', 'w').write('\n'.join(o) + '\n'); print(ok, 200 - ok - un, un)
