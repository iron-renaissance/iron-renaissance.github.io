# Story Mode, Chapter 1: The Lost Notebook

Eight missions, about 10 to 28 minutes each. Written 24 December 2026.
Status: a design to build from. Nothing here is in the game yet. Costs, times and strengths are first guesses and need play testing.

| File | What is in it |
|---|---|
| This page | Story, people, rules for every mission, what to build first |
| [missions/](missions/) | One page per mission: map, places, timer, goals, ways to win, speech, medals |
| [IMAGES.md](IMAGES.md) | Every picture and icon to make, with prompts |
| check.mjs | Tests that every place in the missions stands on real ground: `node story/check.mjs` |

## The story in one minute
You are the **Captain** of Arno, the smallest kingdom. Your King, **Henry**, is old, stubborn and funny. In his boot he keeps one page of a famous inventor's notebook.

One night riders without a flag burn your town to get it. King **Aldric** of Solmere, the kindest king of all, saves you. He tells you to collect the other pages before the riders do. So you travel through five kingdoms and win page after page.

But every page is a part of **one single machine**: wheels, plates, a barrel, a spring. You have been collecting it **for Aldric**. The riders were his. He lost three sons in the old wars and believes one unbeatable machine will end war for ever, if one king holds it.

He takes the pages, and he takes Henry. You bring Henry home, and at home you stop the machine, the **Iron Ox**.

Then you find a note in the wreck. *"You fought well. But this was only the calf."*

## The people
| Who | What they are like | How they talk |
|---|---|---|
| **The Captain** | You. Never named, never described, never speaks | People talk to you |
| **King Henry** of Arno | Old, brave, complains about everything. Loves soup | "I am not hiding. I am resting behind a tree." |
| **Alice** | About 20, was the inventor's apprentice. Clever, quick, honest. Reads the pages and gives the hints | "Wait. Look at the wheels. Just look at them." |
| **King Aldric** of Solmere | Warm, calm, always helpful. The traitor. He truly believes he is right | "Friends do not count favours, Captain." |
| **Roland** | Leader of the riders without a flag, the **Greycloaks**. Polite and cold | "Good evening. The boot, please." |
| **Master Corvin** | The inventor. Everyone thinks he was kidnapped. Only seen in notes until the last minute | Small notes in the page margins, signed with a raven feather |
| **The five other kings** | Torvald, Karim, Lucan, Leandro, Wei. They already have faces and voices in `rivals.ts` | Keep those voices |

## The clues that Aldric is the traitor
Fair, small and never pointed out. A player who notices them feels clever.

| Mission | Clue |
|---|---|
| 1 | Aldric's boat is already waiting, at night, before anyone could have called it |
| 2 | The Greycloaks wear your colours. Only someone who was in your town could have taken the cloth |
| 3 | The chest in the Greycloak camp is full of brand new Solmere coins |
| 4 | Lucan says: "Ask who knew which road you took." |
| 5 | Aldric sends free cannon, and is in a great hurry to have Leandro dead |
| 6 | Someone filed a mark off the gun barrels. A sun, if you look closely |
| 7 | The page drawings fit together. Then it is too late |

## What makes each mission different
| # | Name | Kingdom | Map in the game | The thinking part | Clock |
|---|---|---|---|---|---|
| 1 | [The Burning Town](missions/1-the-burning-town.md) | Arno | Arno Valley | Which way out? No building, 20 soldiers | Sunrise, 9 min |
| 2 | [Three Horns](missions/2-three-horns.md) | Norhald | Stone Pass | Three gaps, enough wood for one and a half. Is the horn lying? | Sunrise, 14 min |
| 3 | [The Price of Paper](missions/3-the-price-of-paper.md) | Zahran | Serpent Canyon | You need gold, not a victory. The robbers learn your habits | A rising price |
| 4 | [The King Who Was Not There](missions/4-the-king-who-was-not-there.md) | Astravale | Twin Lakes | A detective puzzle. Lucan hides somewhere new every time | Two wrong guesses, then 6 min |
| 5 | [The Phoenix Gate](missions/5-the-phoenix-gate.md) | Valmora | Highcrown Vales | Break in, sneak in or starve them out | Snow, 32 min |
| 6 | [Dragon Fire](missions/6-dragon-fire.md) | Jinhai | Storm Coast | Three giant guns are being cast. Which do you stop, and how? | Three gun clocks |
| 7 | [The Feast](missions/7-the-feast.md) | Solmere | Four Rivers | Something is wrong. Where do you put your guards? | 5 quiet minutes, then a chase |
| 8 | [The Iron Ox](missions/8-the-iron-ox.md) | Arno | Arno Valley | It cannot be beaten while it moves. Make it stop | Its spring |

Missions 1 and 8 use **the same map on purpose**. First you run away through the valley. In the end you defend it, and you know every ford and wood.

## Rules for every mission
1. **Say the goal, never the plan.** "Get the King to the boat." Not "go to the bridge".
2. **At least three ways to win.** Each mission page lists them.
3. **One clock at most.** It sits top centre, below the bar that is there now.
4. **Speech is short.** Two sentences at most, and never while the player is in a hard fight. The game does not stop for it.
5. **Clues are on the map,** not in long texts. A wall looks thin. Smoke rises. A cart track leads somewhere.
6. **Losing says why** in one sentence, and offers "Try again" from the start or from the last checkpoint.
7. **Hints only when asked.** The Hint button gives a small one first, then a clear one. Using hints never costs a medal.
8. **Medals:** bronze for winning, silver for winning well, gold for winning in a special way. Each one is fixed and shown before the mission starts.
9. **Levels:** the story has Easy, Normal and Hard. Numbers on the mission pages are Normal. Easy gives 30% more time and 30% fewer enemies. Hard gives 15% less time and 30% more enemies.

## Notebook pages: what you win
Each page helps in the later story missions. In normal battles nothing changes, so records stay fair. The first column of effects uses rules the game already has or nearly has. The last column is for when crafting exists.

| Won in | Page | What it does now | As a crafting part later |
|---|---|---|---|
| 1 | **Smoke** | Once per mission: a cloud hides everyone within 10 m for 12 seconds | Smoke pots |
| 2 | **Iron Skin** | Machines have 25% more health | Iron plates |
| 3 | **Great Wheels** | Wagons and machines are 20% faster | Big wheels |
| 4 | **Cloth That Flies** | Once per mission: look at any place on the map for 15 seconds | Balloon body |
| 5 | **The Drill** | Tunnels reach 150 m, up from 110 m | Drill |
| 6 | **The Cast Barrel** | Cannon cost 25% less | Cannon |
| 7 | **The Spring** | Once per mission: finish one building at once | Wind-up spring |
| 8 | **Half a page** | Nothing. It is torn. It shows one huge foot | The start of Chapter 2 |

**The secret:** smoke, plates, wheels, cloth, drill, barrel and spring are exactly the parts of the Iron Ox. In mission 7 Alice lays the pages side by side and the picture closes. The seven drawings must really fit together, see [IMAGES.md](IMAGES.md).

## Choices the game remembers
| Choice | Mission | What it changes in mission 8 |
|---|---|---|
| Saved Torvald's village | 2 | 16 axemen come, instead of 10 |
| Paid Karim the full price | 3 | 10 riders come. If you stole or haggled, none do |
| Spared King Leandro | 5 | 12 spearmen who stand up once after falling. If not: 3,000 gold and no spearmen |
| Left Wei's great workshop standing | 6 | 4 field cannon with crews |
| Found Lucan without a wrong guess | 4 | 14 longbowmen, instead of 8 |

## How a mission looks on the screen
- **Before:** the story map. Click a land and a paper card opens with the mission picture, two sentences, the three medals and Begin.
- **Top left, under the resources:** the goal list. One main goal, at most two extra goals. A finished goal gets a wax seal.
- **Top centre:** the clock of this mission.
- **Bottom centre:** speech. A round portrait, a name and the words. It stays for 5 seconds. A small scroll button opens everything said so far.
- **On the ground:** a gold ring marks the place the main goal talks about, but only when your people already know the place.
- **After:** the medal, one sentence from Henry, and the new notebook page unrolls.

At 1366 by 768 the build list and minimap must stay free. Test this first.

## What must be built
Checked in the code on 24 December 2026. The rules today know two sides, a town hall for each, and an enemy that always builds a town. Missions need more freedom.

**Step 1: needed for every mission**
1. `mission` in `Setup`, and a `story` part in the saved battle: goals done, clocks, what was said, choices.
2. A start described by data: which people, buildings, resources and extra trees. Today `fresh()` in `sim.ts` always places a hall, a King and six villagers.
3. Rules of the form **when this, do that**. *When:* time reached, place entered, building lost or built, unit lost, amount reached, no enemy left in a group. *Do:* speak, add people, give an order, open or finish a goal, start a clock, win, lose.
4. The computer enemy off or limited per mission. `rival()` runs in every battle that is not Survival.
5. Named groups of enemies with simple orders: patrol these points, guard this place, attack that.
6. Winning and losing decided by the mission. Today the capture of a king ends the battle at once.
7. On screen: goal list, clock, speech, hint button, mission end page.
8. The story map and saved progress, kept in the browser like the records.

**Step 2: needed for some missions**
| New thing | Mission |
|---|---|
| Night: a dark blue layer, with light around fires and people | 1, 2 |
| Extra trees placed by the mission. The hiding rule counts trees, so this should work at once | 1, 4, 7, 8 |
| People or buildings that belong to nobody, or cannot be hurt | 2, 3, 4 |
| One enemy group in another colour. Today each side has one colour. `black` for the Greycloaks is already in `dye.ts` | 2, 3, 7 |
| A colour for Arno: sea green. Blue is Astravale's | all |
| Choosing the road that caravans take | 3 |
| The spy with a disguise clock (already wanted in IDEAS.md). Until then use the Assassin, who is unseen in the open today | 4, 6 |
| Soldiers who change sides | 7 |
| The Iron Ox: one new Blender model and its rules | 8 |

**Order to build**
1. Step 1 together with mission 1, because it needs no town and no computer enemy.
2. Mission 2. It proves that building and waves work inside a mission.
3. **Stop and play both.** Change the rules before making more.
4. Missions 3, 5 and 6. They mostly use what exists.
5. Missions 4 and 7, with spies and changing sides.
6. Mission 8 and the ending.

**How to test:** each mission needs one automatic run that wins, one that loses, one save and load in the middle, and a real play by a person who has not read these pages.

## Not decided yet
- The names Henry, Alice, Roland, Edmund and Corvin are suggestions. The owner asked for medieval names that are familiar and easy to say (24 December 2026).
- If the player's own kingdom should be a seventh one (Arno, sea green) or one of the six. These pages assume a seventh. It needs a colour and a banner, but no special soldiers.
- If people speak aloud. These pages assume text only.
