/** Game content. Numbers are first-pass balance values. */
export type Res = 'food' | 'wood' | 'stone' | 'gold' | 'iron'
export const RES: Res[] = ['food', 'wood', 'stone', 'iron', 'gold']
export type Cost = Partial<Record<Res, number>>
export type Cls = 'worker' | 'infantry' | 'pike' | 'ranged' | 'cavalry' | 'siege' | 'royal' | 'support' | 'transport'

export interface UnitDef {
  name: string; cls: Cls; hp: number; dmg: number; armor: number; speed: number; range: number; rate: number; sight: number
  cost: Cost; time: number; pop: number; tier: number; r: number; proj?: 'arrow' | 'bolt' | 'ball' | 'rock' | 'boulder'
  vs?: Partial<Record<Cls | 'building', number>>; splash?: number; desc: string; mounted?: boolean; engine?: boolean; boss?: boolean
  /** People it can carry. */ hold?: number; naval?: boolean; fly?: boolean
}
const U = (d: UnitDef) => d
export const UNITS: Record<string, UnitDef> = {
  villager: U({ name: 'Villager', cls: 'worker', hp: 45, dmg: 4, armor: 0, speed: 3.1, range: .9, rate: 1.4, sight: 14, cost: { food: 50 }, time: 13, pop: 1, tier: 1, r: .45, desc: 'Gathers, builds and repairs. Returns to the same job after each task. Can swim across a river.' }),
  militia: U({ name: 'Militia', cls: 'infantry', hp: 70, dmg: 8, armor: 0, speed: 3.2, range: 1.2, rate: 1.3, sight: 15, cost: { food: 45, wood: 15 }, time: 11, pop: 1, tier: 1, r: .5, desc: 'Cheap defenders available from the first minute. Can swim across a river.' }),
  spearman: U({ name: 'Spearman', cls: 'pike', hp: 85, dmg: 9, armor: 1, speed: 3.0, range: 1.9, rate: 1.4, sight: 16, cost: { food: 50, wood: 30 }, time: 14, pop: 1, tier: 2, r: .5, vs: { cavalry: 2.6 }, desc: 'Long reach. Stops cavalry charges. Can swim across a river.' }),
  swordsman: U({ name: 'Swordsman', cls: 'infantry', hp: 115, dmg: 13, armor: 2, speed: 3.1, range: 1.2, rate: 1.2, sight: 16, cost: { food: 60, iron: 20 }, time: 16, pop: 1, tier: 2, r: .5, vs: { pike: 1.4 }, desc: 'Shielded line infantry. Strong against spears.' }),
  heavy: U({ name: 'Heavy infantry', cls: 'infantry', hp: 190, dmg: 19, armor: 5, speed: 2.5, range: 1.3, rate: 1.4, sight: 16, cost: { food: 85, iron: 55, gold: 20 }, time: 24, pop: 2, tier: 4, r: .55, vs: { pike: 1.4, building: 1.5 }, desc: 'Full plate. Slow and very hard to kill.' }),
  guard: U({ name: 'Royal guard', cls: 'pike', hp: 210, dmg: 21, armor: 5, speed: 2.9, range: 1.9, rate: 1.3, sight: 18, cost: { food: 90, iron: 50, gold: 60 }, time: 28, pop: 2, tier: 4, r: .55, vs: { cavalry: 2 }, desc: 'Elite halberdiers who protect the king.' }),
  archer: U({ name: 'Archer', cls: 'ranged', hp: 60, dmg: 9, armor: 0, speed: 3.3, range: 15, rate: 1.7, sight: 20, cost: { food: 45, wood: 40 }, time: 14, pop: 1, tier: 2, r: .45, proj: 'arrow', vs: { infantry: 1.1, siege: .4 }, desc: 'Long range. Needs a front line. Can swim across a river.' }),
  forester: U({ name: 'Forester', cls: 'ranged', hp: 70, dmg: 11, armor: 0, speed: 3.8, range: 17, rate: 1.7, sight: 26, cost: { food: 50, wood: 60 }, time: 16, pop: 1, tier: 2, r: .45, proj: 'arrow', vs: { infantry: 1.15, siege: .4 }, desc: 'Green-cloaked longbowmen. Fast on foot and the furthest shot of any archer.' }),
  crossbow: U({ name: 'Crossbowman', cls: 'ranged', hp: 75, dmg: 19, armor: 1, speed: 3.0, range: 14, rate: 2.8, sight: 19, cost: { food: 55, wood: 40, iron: 20 }, time: 18, pop: 1, tier: 3, r: .45, proj: 'bolt', vs: { infantry: 1.35 }, desc: 'Slow bolts that punch through armour.' }),
  musketeer: U({ name: 'Musketeer', cls: 'ranged', hp: 80, dmg: 32, armor: 1, speed: 2.9, range: 14, rate: 3.6, sight: 19, cost: { food: 60, iron: 35, gold: 35 }, time: 22, pop: 1, tier: 4, r: .45, proj: 'ball', vs: { cavalry: 1.4, infantry: 1.2 }, desc: 'Black powder volleys. Devastating, slow to reload.' }),
  medic: U({ name: 'Medic', cls: 'support', hp: 60, dmg: 0, armor: 0, speed: 3.2, range: 7, rate: 1.0, sight: 15, cost: { food: 60, gold: 30 }, time: 18, pop: 1, tier: 3, r: .45, desc: 'Heals wounded soldiers nearby.' }),
  lightcav: U({ name: 'Light cavalry', cls: 'cavalry', hp: 135, dmg: 14, armor: 1, speed: 6.0, range: 1.7, rate: 1.2, sight: 22, cost: { food: 90, gold: 25 }, time: 19, pop: 2, tier: 3, r: .85, vs: { ranged: 1.7, siege: 2, worker: 1.4 }, mounted: true, desc: 'Fast raiders. Hunt archers and siege crews.' }),
  knight: U({ name: 'Heavy knight', cls: 'cavalry', hp: 240, dmg: 25, armor: 4, speed: 5.0, range: 2.1, rate: 1.4, sight: 20, cost: { food: 110, iron: 60, gold: 50 }, time: 28, pop: 3, tier: 4, r: .9, vs: { ranged: 1.5, infantry: 1.2 }, mounted: true, desc: 'Armoured lancers whose first hit is a charge.' }),
  camel: U({ name: 'Camel rider', cls: 'cavalry', hp: 128, dmg: 14, armor: 1, speed: 5.8, range: 1.7, rate: 1.2, sight: 22, cost: { food: 90, gold: 25 }, time: 19, pop: 2, tier: 3, r: .85, vs: { ranged: 1.6, siege: 1.9, worker: 1.4 }, mounted: true, desc: 'Horses fear camels: enemy riders on horses nearby hit 20% weaker. Hunts archers and siege crews.' }),
  scimitar: U({ name: 'Scimitar guard', cls: 'infantry', hp: 210, dmg: 20, armor: 5, speed: 2.9, range: 1.9, rate: 1.3, sight: 18, cost: { food: 90, iron: 50, gold: 60 }, time: 28, pop: 2, tier: 4, r: .55, desc: 'His wide swing also cuts two more enemies beside the first. Protects the king.' }),
  ram: U({ name: 'Battering ram', cls: 'siege', hp: 420, dmg: 60, armor: 3, speed: 1.9, range: 1.5, rate: 2.4, sight: 12, cost: { wood: 160, iron: 30 }, time: 30, pop: 3, tier: 4, r: 1.4, vs: { building: 2.4, infantry: .2, cavalry: .2, ranged: .2, pike: .2 }, engine: true, desc: 'Breaks gates and walls. Shrugs off arrows.' }),
  catapult: U({ name: 'Catapult', cls: 'siege', hp: 200, dmg: 48, armor: 1, speed: 1.9, range: 25, rate: 5, sight: 24, cost: { wood: 180, iron: 50, gold: 40 }, time: 36, pop: 3, tier: 4, r: 1.4, proj: 'rock', splash: 2.6, vs: { building: 2.2 }, engine: true, desc: 'Lobs stones over walls into packed troops.' }),
  repeater: U({ name: 'Repeating ballista', cls: 'siege', hp: 190, dmg: 13, armor: 1, speed: 2.2, range: 21, rate: .55, sight: 23, cost: { wood: 170, iron: 70, gold: 30 }, time: 32, pop: 3, tier: 3, r: 1.3, proj: 'bolt', vs: { building: .6, cavalry: 1.3 }, engine: true, desc: 'A field invention that empties a rack of bolts into a charge.' }),
  trebuchet: U({ name: 'Trebuchet', cls: 'siege', hp: 220, dmg: 130, armor: 1, speed: 1.4, range: 36, rate: 8, sight: 28, cost: { wood: 260, stone: 80, gold: 90 }, time: 48, pop: 4, tier: 4, r: 1.7, proj: 'boulder', splash: 3, vs: { building: 2.6, cavalry: .5 }, engine: true, desc: 'Outranges every tower. Needs protection.' }),
  cannon: U({ name: 'Field cannon', cls: 'siege', hp: 210, dmg: 85, armor: 2, speed: 1.8, range: 27, rate: 5.2, sight: 26, cost: { iron: 160, gold: 140, wood: 60 }, time: 44, pop: 4, tier: 5, r: 1.3, proj: 'ball', splash: 1.8, vs: { building: 2.4 }, engine: true, desc: 'Renaissance firepower. Shatters stone walls.' }),
  warwagon: U({ name: 'War wagon', cls: 'siege', hp: 520, dmg: 16, armor: 6, speed: 2.4, range: 15, rate: .8, sight: 20, cost: { wood: 180, iron: 140, gold: 90 }, time: 46, pop: 4, tier: 5, r: 1.6, proj: 'bolt', engine: true, desc: 'Armoured repeating ballista. A rolling fortress.' }),
  wagon: U({ name: 'Royal wagon', cls: 'transport', hp: 480, dmg: 0, armor: 4, speed: 4.8, range: 1, rate: 1, sight: 18, cost: { wood: 140, gold: 60 }, time: 26, pop: 2, tier: 3, r: 1.5, engine: true, hold: 8, desc: 'Horse-drawn carriage. Carries eight people, the King included, quickly and under cover.' }),
  barge: U({ name: 'Transport barge', cls: 'transport', hp: 420, dmg: 0, armor: 2, speed: 4.4, range: 1, rate: 1, sight: 18, cost: { wood: 150 }, time: 22, pop: 2, tier: 2, r: 1.7, engine: true, naval: true, hold: 14, desc: 'Ferries fourteen people or engines across deep water.' }),
  galley: U({ name: 'War galley', cls: 'siege', hp: 640, dmg: 46, armor: 4, speed: 3.8, range: 24, rate: 3.4, sight: 26, cost: { wood: 260, iron: 80, gold: 60 }, time: 40, pop: 3, tier: 4, r: 1.9, proj: 'ball', splash: 1.6, vs: { building: 1.8 }, engine: true, naval: true, desc: 'Bow cannon. Rules the river and shells the banks.' }),
  balloon: U({ name: 'Royal balloon', cls: 'transport', hp: 200, dmg: 0, armor: 0, speed: 3.6, range: 1, rate: 1, sight: 38, cost: { wood: 160, gold: 120 }, time: 34, pop: 2, tier: 4, r: 1.2, engine: true, fly: true, hold: 5, desc: 'Drifts over walls and water with five passengers and sees far. Only arrows and shot can reach it.' }),
  ornithopter: U({ name: 'Ornithopter', cls: 'siege', hp: 170, dmg: 55, armor: 0, speed: 7, range: 3, rate: 3.2, sight: 26, cost: { wood: 180, iron: 120, gold: 140 }, time: 42, pop: 3, tier: 5, r: 1.2, proj: 'rock', splash: 2.8, vs: { building: 1.8 }, engine: true, fly: true, desc: 'Beating canvas wings and a rack of fire pots. Fast, fragile and terrifying.' }),
  skyscrew: U({ name: 'Aerial screw', cls: 'transport', hp: 160, dmg: 0, armor: 0, speed: 5.4, range: 1, rate: 1, sight: 30, cost: { wood: 140, iron: 40, gold: 40 }, time: 26, pop: 2, tier: 3, r: 1.2, engine: true, fly: true, hold: 3, desc: 'A spinning linen screw lifts three people over walls, forest and river.' }),
  firekite: U({ name: 'Fire kite', cls: 'ranged', hp: 130, dmg: 20, armor: 0, speed: 8.6, range: 11, rate: 1.3, sight: 28, cost: { wood: 110, gold: 90 }, time: 26, pop: 2, tier: 4, r: 1.0, proj: 'bolt', vs: { transport: 1.6, siege: 1.4, ranged: 1.3 }, engine: true, fly: true, desc: 'Quick manned kite with twin rockets. Hunts balloons, ornithopters and siege crews.' }),
  airship: U({ name: 'Royal airship', cls: 'siege', hp: 620, dmg: 78, armor: 2, speed: 3.4, range: 19, rate: 3.2, sight: 36, cost: { wood: 340, iron: 220, gold: 300 }, time: 70, pop: 5, tier: 5, r: 2.4, proj: 'ball', splash: 2.2, vs: { building: 1.7 }, engine: true, fly: true, desc: 'A gunship under a great striped envelope. Slow, tough, and it shells whole districts.' }),
  scout: U({ name: 'Scout', cls: 'infantry', hp: 55, dmg: 5, armor: 0, speed: 4.6, range: 1.2, rate: 1.3, sight: 30, cost: { food: 40 }, time: 9, pop: 1, tier: 1, r: 0.45, desc: 'Quick on foot with sharp eyes. Lights up the dark map. Can swim across a river.' }),
  shieldman: U({ name: 'Shield bearer', cls: 'infantry', hp: 160, dmg: 7, armor: 4, speed: 2.8, range: 1.2, rate: 1.4, sight: 16, cost: { food: 65, wood: 45 }, time: 16, pop: 1, tier: 2, r: 0.5, desc: 'Holds a doorway against arrows while others strike.' }),
  pikeman: U({ name: 'Pikeman', cls: 'pike', hp: 130, dmg: 15, armor: 2, speed: 2.7, range: 2.6, rate: 1.6, sight: 16, cost: { food: 65, wood: 35, iron: 15 }, time: 19, pop: 1, tier: 3, r: 0.5, vs: { cavalry: 2.6, royal: 1.3 }, desc: 'A wall of long points. Deadly to cavalry and bosses.' }),
  berserker: U({ name: 'Berserker', cls: 'infantry', hp: 150, dmg: 24, armor: 0, speed: 3.9, range: 1.3, rate: 1, sight: 16, cost: { food: 95, gold: 25 }, time: 18, pop: 1, tier: 3, r: 0.5, vs: { building: 1.4 }, desc: 'Charges fast and hits hard with no armour at all.' }),
  champion: U({ name: 'Champion', cls: 'infantry', hp: 340, dmg: 38, armor: 6, speed: 3.0, range: 1.5, rate: 1.3, sight: 18, cost: { food: 140, iron: 80, gold: 110 }, time: 36, pop: 3, tier: 5, r: 0.55, vs: { royal: 1.3 }, desc: 'Two-handed sword and years of duels. Turns a battle alone.' }),
  longbow: U({ name: 'Longbowman', cls: 'ranged', hp: 65, dmg: 14, armor: 0, speed: 3.1, range: 21, rate: 2.1, sight: 25, cost: { food: 55, wood: 70, gold: 10 }, time: 19, pop: 1, tier: 3, r: 0.45, proj: 'arrow', desc: 'Outranges towers. Keep a line of pikes in front.' }),
  handgun: U({ name: 'Hand cannoneer', cls: 'ranged', hp: 85, dmg: 26, armor: 1, speed: 2.9, range: 11, rate: 3.1, sight: 17, cost: { food: 60, iron: 30, gold: 20 }, time: 19, pop: 1, tier: 3, r: 0.45, proj: 'bolt', vs: { infantry: 1.3 }, desc: 'Short, loud and frightening. Punches through armour.' }),
  grenadier: U({ name: 'Grenadier', cls: 'ranged', hp: 110, dmg: 42, armor: 1, speed: 3.0, range: 9, rate: 3.6, sight: 17, cost: { food: 70, iron: 40, gold: 45 }, time: 24, pop: 2, tier: 4, r: 0.5, proj: 'rock', splash: 2.2, vs: { building: 1.7 }, desc: 'Throws fire pots into packed ranks and gates.' }),
  spy: U({ name: 'Spy', cls: 'support', hp: 55, dmg: 0, armor: 0, speed: 3.6, range: 1, rate: 1, sight: 20, cost: { food: 60, gold: 90 }, time: 22, pop: 1, tier: 2, r: .45, desc: 'Dresses up as an enemy villager for a minute. Beside the enemy hall he reads their plans, and you see their whole town.' }),
  assassin: U({ name: 'Assassin', cls: 'infantry', hp: 75, dmg: 48, armor: 0, speed: 4.2, range: 1.2, rate: 2.2, sight: 22, cost: { food: 80, gold: 90 }, time: 26, pop: 1, tier: 4, r: 0.45, vs: { royal: 2, ranged: 1.4 }, desc: 'Unseen even in the open until an enemy is very close. Made for kings and commanders.' }),
  standard: U({ name: 'Standard bearer', cls: 'support', hp: 110, dmg: 0, armor: 2, speed: 3.1, range: 9, rate: 1, sight: 18, cost: { food: 70, gold: 50 }, time: 20, pop: 1, tier: 3, r: 0.45, desc: 'Soldiers near the banner deal 15% more damage and recover slowly.' }),
  mortar: U({ name: 'Siege mortar', cls: 'siege', hp: 190, dmg: 95, armor: 1, speed: 1.6, range: 31, rate: 7, sight: 24, cost: { iron: 130, wood: 80, gold: 90 }, time: 42, pop: 4, tier: 4, r: 1.2, proj: 'boulder', splash: 3, vs: { building: 1.9 }, engine: true, desc: 'Lobs bombs over walls into whatever is behind them.' }),
  organgun: U({ name: 'Organ gun', cls: 'siege', hp: 210, dmg: 15, armor: 2, speed: 2.1, range: 18, rate: 0.5, sight: 21, cost: { iron: 120, wood: 90, gold: 70 }, time: 38, pop: 3, tier: 4, r: 1.2, proj: 'bolt', vs: { infantry: 1.3 }, engine: true, desc: 'Rows of barrels that sweep infantry away.' }),
  turtle: U({ name: 'Turtle engine', cls: 'siege', hp: 900, dmg: 60, armor: 9, speed: 1.8, range: 14, rate: 3.4, sight: 20, cost: { wood: 260, iron: 260, gold: 200 }, time: 64, pop: 6, tier: 5, r: 2.2, proj: 'ball', splash: 1.4, vs: { building: 1.4 }, engine: true, desc: 'Armoured shell with cannon all round. The heaviest thing on wheels.' }),
  fishboat: U({ name: 'Fishing boat', cls: 'transport', hp: 160, dmg: 0, armor: 0, speed: 3.6, range: 1, rate: 1, sight: 16, cost: { wood: 70 }, time: 14, pop: 1, tier: 2, r: 1.2, engine: true, naval: true, desc: 'Sails out, fills its nets and lands food at the nearest harbour, all on its own.' }),
  cog: U({ name: 'Great cog', cls: 'transport', hp: 780, dmg: 0, armor: 3, speed: 3.8, range: 1, rate: 1, sight: 20, cost: { wood: 280, gold: 60 }, time: 34, pop: 3, tier: 3, r: 2, engine: true, naval: true, hold: 40, desc: 'High-sided ship with room for forty people, or a whole siege train.' }),
  fireship: U({ name: 'Fire ship', cls: 'siege', hp: 260, dmg: 300, armor: 1, speed: 5.6, range: 3, rate: 1, sight: 18, cost: { wood: 140, iron: 20, gold: 40 }, time: 22, pop: 2, tier: 3, r: 1.5, splash: 6, vs: { building: 1.6 }, engine: true, naval: true, desc: 'Packed with pitch. Rams its target and blows up, taking everything near with it.' }),
  diver: U({ name: 'Diving boat', cls: 'siege', hp: 260, dmg: 110, armor: 3, speed: 3, range: 4, rate: 5, sight: 18, cost: { wood: 160, iron: 140, gold: 120 }, time: 38, pop: 3, tier: 4, r: 1.6, proj: 'ball', vs: { building: 1.3 }, engine: true, naval: true, desc: 'Creeps under the surface unseen until it strikes a hull or a harbour.' }),
  ketch: U({ name: 'Bomb ketch', cls: 'siege', hp: 520, dmg: 120, armor: 3, speed: 3, range: 34, rate: 7, sight: 28, cost: { wood: 300, iron: 160, gold: 160 }, time: 52, pop: 4, tier: 5, r: 2, proj: 'boulder', splash: 3.4, vs: { building: 2 }, engine: true, naval: true, desc: 'Deck mortar that flattens towns from far out on the water.' }),
  trooper: U({ name: 'Troop glider', cls: 'transport', hp: 210, dmg: 0, armor: 0, speed: 7.4, range: 1, rate: 1, sight: 26, cost: { wood: 170, gold: 70 }, time: 28, pop: 2, tier: 4, r: 1.6, engine: true, fly: true, hold: 10, desc: 'Drops ten soldiers behind any wall. Quick, but made of canvas.' }),
  bomber: U({ name: 'Bomber balloon', cls: 'siege', hp: 280, dmg: 90, armor: 0, speed: 3.2, range: 4, rate: 4, sight: 28, cost: { wood: 200, iron: 80, gold: 160 }, time: 44, pop: 3, tier: 4, r: 1.3, proj: 'boulder', splash: 3.6, vs: { building: 2 }, engine: true, fly: true, desc: 'Drifts over the walls and drops fire pots on whatever is below.' }),
  caravan: U({ name: 'Trade caravan', cls: 'transport', hp: 240, dmg: 0, armor: 1, speed: 2.8, range: 1, rate: 1, sight: 16, cost: { wood: 90, food: 60 }, time: 20, pop: 1, tier: 2, r: 1.5, engine: true, desc: 'Walks between your market and hall by itself. The longer the road, the more gold it earns.' }),
  decoy: U({ name: 'Decoy King', cls: 'royal', hp: 190, dmg: 4, armor: 1, speed: 3.1, range: 1.4, rate: 1.4, sight: 16, cost: { food: 80, gold: 120 }, time: 28, pop: 1, tier: 2, r: .5, desc: 'An actor in the King\'s clothes. To the enemy he looks exactly like the King, on the map too. One at a time.' }),
  general: U({ name: 'General', cls: 'infantry', hp: 420, dmg: 30, armor: 5, speed: 3.3, range: 1.5, rate: 1.2, sight: 22, cost: {}, time: 0, pop: 0, tier: 9, r: .55, desc: 'The hero of his kingdom. He leads a charge or a shield wall, grows stronger with every few kills, and comes back some time after falling.' }),
  king: U({ name: 'The King', cls: 'royal', hp: 650, dmg: 26, armor: 5, speed: 3.1, range: 1.4, rate: 1.1, sight: 22, cost: {}, time: 0, pop: 0, tier: 1, r: .5, desc: 'If the king falls, the kingdom falls. Nearby soldiers fight 15% harder.' }),
  siegelord: U({ name: 'The Siege Lord', cls: 'royal', hp: 1900, dmg: 34, armor: 6, speed: 2.2, range: 1.5, rate: 1.4, sight: 26, cost: {}, time: 0, pop: 0, tier: 9, r: .6, boss: true, vs: { building: 2 }, desc: 'Bombards your defences with siege batteries.' }),
  hordeking: U({ name: 'The Horde King', cls: 'royal', hp: 2100, dmg: 36, armor: 4, speed: 4.6, range: 2, rate: 1.1, sight: 26, cost: {}, time: 0, pop: 0, tier: 9, r: 1, boss: true, mounted: true, desc: 'Leads mass cavalry charges.' }),
  emperor: U({ name: 'The Iron Emperor', cls: 'royal', hp: 2800, dmg: 40, armor: 9, speed: 2.3, range: 1.5, rate: 1.4, sight: 24, cost: {}, time: 0, pop: 0, tier: 9, r: .6, boss: true, desc: 'Armours every soldier around him.' }),
  architect: U({ name: 'The Architect', cls: 'royal', hp: 1800, dmg: 28, armor: 5, speed: 2.6, range: 2, rate: 1.3, sight: 24, cost: {}, time: 0, pop: 0, tier: 9, r: .6, boss: true, vs: { building: 3 }, desc: 'Dismantles walls with frightening speed.' }),
  blackgeneral: U({ name: 'The Black General', cls: 'royal', hp: 2300, dmg: 44, armor: 6, speed: 3.2, range: 1.5, rate: 1.1, sight: 24, cost: {}, time: 0, pop: 0, tier: 9, r: .6, boss: true, desc: 'Sends a hidden force around your flank.' }),
}

export interface BuildDef {
  name: string; cat: 'economy' | 'military' | 'defence' | 'royal' | 'invention'; w: number; d: number; hp: number; cost: Cost; time: number; tier: number; desc: string
  pop?: number; drop?: Res[]; trains?: string[]; research?: string[]; needs?: Res; dmg?: number; range?: number; rate?: number; proj?: UnitDef['proj']; splash?: number; sight?: number
  /** With the mill power switch on: power made (above 0) or needed (below 0). */ mill?: number; hold?: number; shore?: boolean; tunnel?: boolean; spy?: boolean; flat?: boolean; line?: boolean; gate?: boolean; limit?: number; vs?: UnitDef['vs']
}
const B = (d: BuildDef) => d
export const BUILDS: Record<string, BuildDef> = {
  tc: B({ name: 'Town Center', cat: 'economy', w: 9, d: 8, hp: 2200, cost: { wood: 400, stone: 200 }, time: 90, tier: 9, pop: 10, drop: ['food', 'wood', 'stone', 'gold', 'iron'], hold: 4, trains: ['villager', 'militia', 'decoy'], dmg: 10, range: 17, rate: 1.6, proj: 'arrow', sight: 28, desc: 'The heart of the kingdom. Trains villagers and raises your kingdom level.' }),
  house: B({ name: 'House', cat: 'economy', w: 7, d: 6, hp: 520, cost: { wood: 100 }, time: 20, tier: 1, pop: 20, desc: 'Room for 20 more people. A new villager comes out by himself every 45 seconds, for free.' }),
  farm: B({ name: 'Farm', cat: 'economy', w: 14, d: 10, hp: 320, cost: { wood: 70 }, time: 14, tier: 1, drop: ['food'], needs: undefined, flat: true, desc: 'Up to five farmers grow and store food here.' }),
  lumber: B({ name: 'Lumber Mill', cat: 'economy', w: 10, d: 7, hp: 480, cost: { wood: 90 }, time: 16, tier: 1, drop: ['wood'], desc: 'Timber storage. Build beside a forest for short trips.' }),
  goldmine: B({ name: 'Gold Mine', cat: 'economy', w: 10, d: 9, hp: 560, cost: { wood: 100 }, time: 18, tier: 1, drop: ['gold'], needs: 'gold', desc: 'Must stand on a gold deposit. Miners work 80% faster.' }),
  ironmine: B({ name: 'Iron Mine', cat: 'economy', w: 10, d: 9, hp: 560, cost: { wood: 110 }, time: 18, tier: 2, drop: ['iron'], needs: 'iron', desc: 'Must stand on an iron deposit. Miners work 80% faster.' }),
  quarry: B({ name: 'Quarry', cat: 'economy', w: 11, d: 9, hp: 560, cost: { wood: 100 }, time: 18, tier: 1, drop: ['stone'], needs: 'stone', desc: 'Must stand on a stone deposit. Masons work 80% faster.' }),
  warehouse: B({ name: 'Warehouse', cat: 'economy', w: 10, d: 7, hp: 620, cost: { wood: 120 }, time: 20, tier: 1, drop: ['food', 'wood', 'stone', 'gold', 'iron'], desc: 'Stores every resource. Shortens long trips.' }),
  windmill: B({ name: 'Windmill', cat: 'economy', w: 6, d: 6, hp: 460, cost: { wood: 130, stone: 30 }, time: 22, tier: 2, mill: 6, drop: ['food'], desc: 'Farms within 22 m produce 30% more food.' }),
  market: B({ name: 'Market', cat: 'economy', w: 11, d: 9, hp: 620, cost: { wood: 160 }, time: 26, tier: 2, trains: ['caravan'], desc: 'Trade resources and earn a steady trickle of gold.' }),
  orchard: B({ name: 'Orchard', cat: 'economy', w: 10, d: 8, hp: 300, cost: { wood: 90, food: 60 }, time: 20, tier: 2, desc: 'Fruit trees that feed the town on their own. No farmers needed.' }),
  dock: B({ name: 'Harbour', cat: 'economy', w: 9, d: 7, hp: 760, cost: { wood: 170 }, time: 28, tier: 2, shore: true, trains: ['fishboat', 'barge', 'cog', 'fireship', 'galley', 'diver', 'ketch'], desc: 'Stands half on the bank, half on the water. Lands fish and builds boats.' }),
  smelter: B({ name: 'Smelter and Mint', cat: 'invention', w: 12, d: 9, hp: 900, cost: { wood: 180, stone: 160 }, time: 38, tier: 3, desc: 'Refines ore. Gold and iron are gathered 25% faster.' }),
  works: B({ name: "Inventor's Watermill", cat: 'invention', w: 14, d: 11, hp: 900, cost: { wood: 240, stone: 120, gold: 60 }, time: 38, tier: 3, mill: 10, trains: ['repeater'], desc: 'Water-driven gears. Wood, stone, gold and iron are worked 15% faster, and it builds repeating ballistas.' }),
  guildhall: B({ name: 'Guildhall', cat: 'royal', w: 13, d: 10, hp: 1100, cost: { wood: 300, stone: 260, gold: 150 }, time: 60, tier: 3, pop: 10, desc: 'The guilds repay their hall with one extra royal decree when it is finished.' }),
  barracks: B({ name: 'Barracks', cat: 'military', w: 12, d: 9, hp: 1100, cost: { wood: 160 }, time: 28, tier: 1, trains: ['militia', 'scout', 'spearman', 'shieldman', 'swordsman', 'pikeman', 'berserker', 'heavy', 'guard', 'champion'], desc: 'Trains infantry. Set a rally point behind your line.' }),
  range: B({ name: 'Archery Range', cat: 'military', w: 11, d: 8, hp: 850, cost: { wood: 180 }, time: 28, tier: 2, trains: ['archer', 'crossbow', 'longbow', 'handgun', 'musketeer', 'grenadier'], desc: 'Trains archers, crossbowmen and musketeers.' }),
  camp: B({ name: 'Forester Camp', cat: 'military', w: 9, d: 7, hp: 560, cost: { wood: 170 }, time: 24, tier: 2, trains: ['forester', 'assassin', 'spy'], drop: ['wood'], desc: 'Trains foresters and stores timber. Best at the edge of a wood.' }),
  blacksmith: B({ name: 'Blacksmith', cat: 'military', w: 8, d: 7, hp: 800, cost: { wood: 150, stone: 40 }, time: 26, tier: 2, research: ['blades', 'plate', 'fletching'], desc: 'Improves weapons, armour and arrows for the whole army.' }),
  stables: B({ name: 'Stables', cat: 'military', w: 11, d: 8, hp: 900, cost: { wood: 200, stone: 40 }, time: 30, tier: 3, trains: ['lightcav', 'knight', 'wagon'], desc: 'Trains light cavalry and heavy knights.' }),
  hospital: B({ name: 'Hospital', cat: 'military', w: 10, d: 8, hp: 700, cost: { wood: 150, stone: 80 }, time: 28, tier: 3, trains: ['medic', 'standard'], desc: 'Heals soldiers within 20 m and trains medics.' }),
  academy: B({ name: 'Academy', cat: 'invention', w: 9, d: 7, hp: 800, cost: { wood: 200, stone: 120, gold: 80 }, time: 36, tier: 3, research: ['masonry', 'logistics', 'ballistics', 'agronomy'], desc: 'Research that changes how the kingdom works.' }),
  siege: B({ name: 'Siege Workshop', cat: 'military', w: 11, d: 9, hp: 950, cost: { wood: 260, stone: 100, iron: 60 }, time: 38, tier: 4, mill: -4, trains: ['ram', 'catapult', 'organgun', 'mortar', 'trebuchet', 'cannon', 'warwagon', 'turtle'], desc: 'Builds rams, throwing engines and cannon.' }),
  glider: B({ name: 'Glider Tower', cat: 'invention', w: 7, d: 7, hp: 600, cost: { wood: 220, iron: 60 }, time: 34, tier: 3, mill: -4, trains: ['skyscrew', 'balloon', 'trooper', 'firekite', 'bomber', 'ornithopter', 'airship'], desc: 'Launches a scout glider anywhere on the map, and builds every flying machine.' }),
  tunnel: B({ name: 'Tunnel Works', cat: 'invention', w: 6, d: 6, hp: 700, cost: { wood: 160, stone: 60 }, time: 30, tier: 2, tunnel: true, desc: 'Sappers dig under rivers, walls and armies. Choose an exit anywhere you have explored within 200 m, then right-click the mouth to send people through unseen. Enemies cannot see either end until they walk right up to it.' }),
  fort: B({ name: 'Old Fortress', cat: 'royal', w: 14, d: 14, hp: 2600, cost: { stone: 1 }, time: 52, tier: 9, hold: 12, dmg: 14, range: 21, rate: 1.1, proj: 'arrow', sight: 30, desc: 'It belongs to whoever has people inside. Attackers cannot break its walls, but every hit wounds somebody inside. When the last one is dead or gone, anybody can take it.' }),
  tunnelexit: B({ name: 'Tunnel Mouth', cat: 'military', w: 6, d: 6, hp: 420, cost: {}, time: 30, tier: 9, tunnel: true, desc: 'The far end of a tunnel. People can travel either way until one end falls. It stays secret until an enemy walks up to it or sees somebody climb out.' }),
  training: B({ name: 'Training Grounds', cat: 'military', w: 12, d: 10, hp: 700, cost: { wood: 180, food: 120 }, time: 32, tier: 3, desc: 'New soldiers arrive already Seasoned.' }),
  cathedral: B({ name: 'Cathedral', cat: 'royal', w: 17, d: 18, hp: 2400, cost: { stone: 700, gold: 450, wood: 200 }, time: 95, tier: 4, desc: 'A great dome over the city. Every soldier slowly recovers health, wherever they are.' }),
  lodge: B({ name: 'Royal Lodge', cat: 'royal', w: 7, d: 7, hp: 900, cost: { wood: 160, stone: 40 }, time: 24, tier: 2, hold: 4, dmg: 9, range: 17, rate: 1.7, proj: 'arrow', sight: 26, desc: 'A stockaded refuge for the King and three others. Anyone inside is safe and heals until it falls.' }),
  keep: B({ name: 'Royal Keep', cat: 'royal', w: 14, d: 14, hp: 2600, cost: { stone: 320, wood: 120 }, time: 52, tier: 3, hold: 10, dmg: 16, range: 21, rate: 1.0, proj: 'arrow', sight: 30, desc: 'Stone refuge for the King and nine others. Every soldier inside adds to its arrows. Dig a secret passage from it, so the King can slip away.' }),
  guardhq: B({ name: 'Royal Guard Hall', cat: 'royal', w: 12, d: 11, hp: 2200, cost: { stone: 260, wood: 160, gold: 120 }, time: 48, tier: 4, hold: 12, trains: ['guard'], dmg: 18, range: 20, rate: 1.1, proj: 'bolt', sight: 28, desc: 'Trains royal guards and shelters the King among them. While it stands the King takes 25% less damage.' }),
  hillcastle: B({ name: 'Hill Castle', cat: 'royal', w: 20, d: 18, hp: 6000, cost: { stone: 900, wood: 300, gold: 400, iron: 200 }, time: 110, tier: 5, hold: 20, dmg: 60, range: 28, rate: 1.8, proj: 'ball', splash: 1.8, sight: 40, desc: 'The last refuge. Terraced walls, cannon, and room for the King and nineteen defenders. A secret passage can lead out of it.' }),
  residence: B({ name: 'Town Houses', cat: 'economy', w: 14, d: 10, hp: 1300, cost: { wood: 160, stone: 180, gold: 40 }, time: 38, tier: 4, pop: 60, desc: 'A cobbled block of family houses. Room for 60 more people, and a free villager every 20 seconds.' }),
  quarters: B({ name: 'Military Quarters', cat: 'military', w: 12, d: 9, hp: 1000, cost: { wood: 200, stone: 60 }, time: 30, tier: 3, pop: 30, desc: 'Bunks and drill yard. Room for 30 more people. A free soldier reports for duty every 40 seconds, and all training is 10% faster.' }),
  forge: B({ name: 'Royal Forge', cat: 'military', w: 12, d: 10, hp: 1300, cost: { stone: 220, iron: 120, gold: 100 }, time: 46, tier: 4, mill: -3, research: ['gunpowder', 'barding'], desc: 'Master smiths. Teaches gunpowder and barding.' }),
  platform: B({ name: 'Archer Platform', cat: 'defence', w: 4, d: 4, hp: 320, cost: { wood: 60 }, time: 12, tier: 1, dmg: 7, range: 15, rate: 1.7, proj: 'arrow', sight: 20, desc: 'A quick timber stand with two archers. Your first real defence.' }),
  cauldron: B({ name: 'Boiling Oil', cat: 'defence', w: 4, d: 4, hp: 420, cost: { wood: 60, iron: 40 }, time: 16, tier: 3, dmg: 34, range: 7, rate: 3, proj: 'rock', splash: 2.4, sight: 12, desc: 'Pours burning oil on anything that comes to the wall.' }),
  alchemist: B({ name: 'Alchemist', cat: 'invention', w: 10, d: 9, hp: 700, cost: { wood: 160, stone: 100, gold: 80 }, time: 34, tier: 3, research: ['wildfire', 'surgery'], desc: 'Strange fires and better medicine.' }),
  observatory: B({ name: 'Observatory', cat: 'invention', w: 11, d: 11, hp: 1100, cost: { stone: 300, gold: 220, iron: 60 }, time: 55, tier: 4, sight: 60, desc: 'A great telescope. Sees 60 m in every direction and uncovers anyone hiding there.' }),
  lighthouse: B({ name: 'Lighthouse', cat: 'invention', w: 7, d: 7, hp: 900, cost: { stone: 160, wood: 80 }, time: 32, tier: 2, sight: 46, desc: 'Its lamp keeps a wide circle of the map bright day and night.' }),
  university: B({ name: 'Royal Academy', cat: 'invention', w: 14, d: 12, hp: 1500, cost: { stone: 380, wood: 160, gold: 260 }, time: 60, tier: 5, mill: -3, research: ['banking', 'parts'], desc: 'Scholars of the empire. Teaches banking and standard parts.' }),
  palisade: B({ name: 'Palisade', cat: 'defence', w: 4, d: 1.4, hp: 420, cost: { wood: 12 }, time: 5, tier: 1, line: true, desc: 'Timber wall. Drag to build a line.' }),
  palgate: B({ name: 'Palisade Gate', cat: 'defence', w: 4, d: 2, hp: 520, cost: { wood: 50 }, time: 10, tier: 1, gate: true, desc: 'Opens for your people. Closed to the enemy.' }),
  spikes: B({ name: 'Wooden Spikes', cat: 'defence', w: 4, d: 1.6, hp: 180, cost: { wood: 18 }, time: 5, tier: 1, line: true, desc: 'Wounds and slows whatever charges into it.' }),
  treehouse: B({ name: 'Treehouse Lookout', cat: 'defence', w: 5, d: 5, hp: 480, cost: { wood: 110 }, time: 18, tier: 2, dmg: 10, range: 20, rate: 1.5, proj: 'arrow', sight: 40, desc: 'Archers in an old oak. The best eyes in the kingdom, but it burns easily.' }),
  tower: B({ name: 'Watchtower', cat: 'defence', w: 4, d: 4, hp: 700, cost: { wood: 90, stone: 30 }, time: 20, tier: 2, dmg: 11, range: 19, rate: 1.4, proj: 'arrow', sight: 32, desc: 'Sees far and shoots arrows.' }),
  wall: B({ name: 'Stone Wall', cat: 'defence', w: 4, d: 2, hp: 1300, cost: { stone: 24 }, time: 9, tier: 3, line: true, desc: 'Drag to build a line. Only siege engines break it quickly.' }),
  gate: B({ name: 'Stone Gatehouse', cat: 'defence', w: 8, d: 4, hp: 1900, cost: { stone: 120, iron: 20 }, time: 24, tier: 3, gate: true, desc: 'A fortified gate that opens only for your side.' }),
  archertower: B({ name: 'Archer Tower', cat: 'defence', w: 5, d: 5, hp: 1200, cost: { stone: 130, wood: 60 }, time: 28, tier: 3, dmg: 15, range: 22, rate: .9, proj: 'arrow', sight: 32, desc: 'Stone tower with a rapid rain of arrows.' }),
  ballista: B({ name: 'Ballista Tower', cat: 'defence', w: 5, d: 5, hp: 1200, cost: { stone: 150, wood: 100, iron: 50 }, time: 32, tier: 4, dmg: 62, range: 25, rate: 2.6, proj: 'bolt', sight: 32, vs: { siege: 1.8, cavalry: 1.5 }, desc: 'Heavy bolts. Best against cavalry and engines.' }),
  cannontower: B({ name: 'Cannon Tower', cat: 'defence', w: 5, d: 5, hp: 1500, cost: { stone: 200, iron: 130, gold: 80 }, time: 40, tier: 5, mill: -2, dmg: 80, range: 27, rate: 3.6, proj: 'ball', splash: 2.4, sight: 34, desc: 'The strongest defence of the age.' }),
}
/** Town Center footprint per settlement tier. */
export const TC_SIZE = [[9, 8], [11, 9], [12, 10], [18, 16], [21, 16]]
export const TIERS = ['Hamlet', 'Village', 'Town', 'Citadel', 'Empire']
export const TIER_COST: Cost[] = [{}, { food: 300, wood: 200, gold: 100 }, { food: 550, wood: 350, stone: 200, gold: 200 }, { food: 900, stone: 550, gold: 450, iron: 150 }, { food: 1400, stone: 800, gold: 900, iron: 400 }]
export const TIER_TIME = [0, 40, 55, 75, 95]

export interface Tech { name: string; levels: number; cost: Cost; time: number; desc: string; tier: number }
export const TECHS: Record<string, Tech> = {
  blades: { name: 'Tempered blades', levels: 3, cost: { food: 120, iron: 80 }, time: 35, tier: 2, desc: 'Melee damage +15%' },
  plate: { name: 'Fitted plate', levels: 3, cost: { food: 120, iron: 90 }, time: 35, tier: 2, desc: 'All soldiers +1 armour' },
  fletching: { name: 'Fletching', levels: 3, cost: { wood: 140, gold: 60 }, time: 35, tier: 2, desc: 'Ranged damage +15%' },
  masonry: { name: 'Masonry', levels: 2, cost: { stone: 200, gold: 80 }, time: 45, tier: 3, desc: 'Building health +25%' },
  logistics: { name: 'Logistics', levels: 2, cost: { food: 200, gold: 100 }, time: 45, tier: 3, desc: 'Training 20% faster' },
  ballistics: { name: 'Ballistics', levels: 2, cost: { wood: 200, gold: 120 }, time: 45, tier: 3, desc: 'Range +10%' },
  gunpowder: { name: 'Corned powder', levels: 2, cost: { iron: 140, gold: 120 }, time: 45, tier: 4, desc: 'Cannon, mortar and gun damage +20%' },
  barding: { name: 'Horse barding', levels: 2, cost: { iron: 120, food: 160 }, time: 40, tier: 4, desc: 'Cavalry takes 15% less damage' },
  wildfire: { name: 'Wild fire', levels: 2, cost: { wood: 160, gold: 90 }, time: 40, tier: 3, desc: 'Arrows and towers hurt buildings and engines 30% more' },
  surgery: { name: 'Surgery', levels: 2, cost: { food: 160, gold: 90 }, time: 40, tier: 3, desc: 'All healing +40%' },
  banking: { name: 'Banking', levels: 2, cost: { gold: 250 }, time: 50, tier: 5, desc: 'The treasury earns gold on its own' },
  parts: { name: 'Standard parts', levels: 2, cost: { iron: 200, wood: 200 }, time: 50, tier: 5, desc: 'Buildings and engines are made 20% faster' },
  agronomy: { name: 'Crop rotation', levels: 2, cost: { food: 150, wood: 150 }, time: 40, tier: 3, desc: 'Food gathering +20%' },
}

export type Mods = Record<string, number>
export type Rarity = 'Common' | 'Rare' | 'Epic' | 'Legendary' | 'Mythic'
export interface Card { name: string; rarity: Rarity; text: string; cost?: string; mods?: Mods; icon: string; now?: string }
/** Multiplicative modifiers, except keys starting with + which add. */
export const CARDS: Record<string, Card> = {
  drill: { name: 'Archery Drill', rarity: 'Common', icon: 'target', text: 'Ranged soldiers fire 25% faster.', mods: { rate_ranged: 1.25 } },
  masons: { name: 'Master Masons', rarity: 'Common', icon: 'masonry', text: 'Construction is 25% faster.', mods: { build: 1.25 } },
  veins: { name: 'Rich Veins', rarity: 'Common', icon: 'pick', text: 'Mining gains 40%.', mods: { g_gold: 1.4, g_iron: 1.4, g_stone: 1.4 } },
  harvest: { name: 'Good Harvest', rarity: 'Common', icon: 'wheat', text: 'Food gathering gains 35%.', mods: { g_food: 1.35 } },
  axes: { name: 'Two-man Saws', rarity: 'Common', icon: 'axe', text: 'Wood gathering gains 35%.', mods: { g_wood: 1.35 } },
  levy: { name: 'Open Muster', rarity: 'Common', icon: 'flag', text: 'Recruitment is 25% faster.', mods: { train: 1.25 } },
  lodgings: { name: 'Shared Lodgings', rarity: 'Common', icon: 'house', text: 'Housing capacity rises 20%.', mods: { pop: 1.2 } },
  spurs: { name: 'Silver Spurs', rarity: 'Rare', icon: 'horse', text: 'Cavalry moves 25% faster and hits 15% harder.', mods: { spd_cavalry: 1.25, dmg_cavalry: 1.15 } },
  bulwark: { name: 'Buttressed Walls', rarity: 'Rare', icon: 'wall', text: 'Walls and buildings gain 40% durability.', mods: { hp_building: 1.4 } },
  farsight: { name: 'Long Yew Bows', rarity: 'Rare', icon: 'arrows', text: 'Projectile range rises 20%.', mods: { range: 1.2 } },
  shields: { name: 'Shield Wall', rarity: 'Rare', icon: 'shield', text: 'Infantry and spearmen take 25% less arrow damage.', mods: { arrowproof: .75 } },
  scavengers: { name: 'Scavengers', rarity: 'Rare', icon: 'pouch', text: 'Every enemy killed yields 5 gold.', mods: { '+bounty': 5 } },
  convoy: { name: 'Merchant Convoy', rarity: 'Rare', icon: 'crate', text: 'Receive 350 of every resource now.', now: 'supplies' },
  reserves: { name: 'Border Reserves', rarity: 'Rare', icon: 'form', text: 'Eight swordsmen join your army now.', now: 'reserves' },
  piercing: { name: 'Piercing Volley', rarity: 'Epic', icon: 'fletching', text: 'Arrows and bolts strike a second target behind the first.', mods: { '+pierce': 1 } },
  laststand: { name: 'Last Stand', rarity: 'Epic', icon: 'heart', text: 'Soldiers below 30% health deal 60% more damage.', mods: { laststand: 1.6 } },
  impact: { name: 'Heavy Impact', rarity: 'Epic', icon: 'barrage', text: 'Siege blasts are 45% wider.', mods: { splash: 1.45 } },
  banner: { name: 'Royal Banner', rarity: 'Epic', icon: 'crown', text: "The king's aura doubles in strength and reach.", mods: { aura: 2 } },
  fire: { name: 'Fire Arrows', rarity: 'Epic', icon: 'flame', text: 'Ranged hits burn for 40% extra damage and hurt buildings.', mods: { '+fire': .4 } },
  glass: { name: 'Glass Cannon', rarity: 'Epic', icon: 'bolt', text: 'Ranged soldiers deal 80% more damage.', cost: 'They have 40% less health.', mods: { dmg_ranged: 1.8, hp_ranged: .6 } },
  legion: { name: 'Iron Legion', rarity: 'Epic', icon: 'plate', text: 'Infantry gains 4 armour.', cost: 'Infantry moves 20% slower.', mods: { '+armor_infantry': 4, spd_infantry: .8 } },
  mass: { name: 'Mass Production', rarity: 'Epic', icon: 'flags', text: 'Recruitment is twice as fast.', cost: 'Recruits have 20% less health.', mods: { train: 2, hp_all: .8 } },
  golden: { name: 'Golden Kingdom', rarity: 'Epic', icon: 'banking', text: 'Gold production doubles.', cost: 'Stone production falls 30%.', mods: { g_gold: 2, g_stone: .7 } },
  doctrine: { name: 'Fortress Doctrine', rarity: 'Legendary', icon: 'castle', text: 'Buildings gain 75% health, towers fire 30% faster.', cost: 'Construction takes 25% longer.', mods: { hp_building: 1.75, rate_tower: 1.3, build: .8 } },
  bloodlust: { name: 'Bloodlust', rarity: 'Legendary', icon: 'waraxe', text: 'All soldiers attack 30% faster.', cost: 'Healing is halved.', mods: { rate_all: 1.3, heal: .5 } },
  thunder: { name: 'Thunderhoof', rarity: 'Legendary', icon: 'barding', text: 'Cavalry strikes send a shockwave through nearby enemies.', mods: { '+thunder': 1 } },
  twin: { name: 'Twin Loading', rarity: 'Legendary', icon: 'ballistics', text: 'Siege engines fire twice as often.', mods: { rate_siege: 2 } },
  inferno: { name: 'Inferno Barrage', rarity: 'Mythic', icon: 'wildfire', text: 'Every arrow becomes two, and both burn.', mods: { '+multishot': 1, '+fire': .4 } },
  ironking: { name: 'The Iron King', rarity: 'Mythic', icon: 'royal', text: 'The king gains triple health and damage.', mods: { king: 3 } },
}
export const RARITY_WEIGHT: Record<Rarity, number> = { Common: 50, Rare: 30, Epic: 15, Legendary: 5, Mythic: 1.4 }

export interface Power { name: string; from: string; text: string; aim: boolean; charges: number }
export const POWERS: Record<string, Power> = {
  barrage: { name: 'Artillery barrage', from: 'siegelord', text: 'Bombard an area.', aim: true, charges: 2 },
  riders: { name: 'Mounted reinforcements', from: 'hordeking', text: 'Eight riders arrive at the target.', aim: true, charges: 1 },
  ironskin: { name: 'Reinforced armour', from: 'emperor', text: 'Every soldier takes half damage for 25 s.', aim: false, charges: 2 },
  blueprint: { name: 'Instant construction', from: 'architect', text: 'Finish and repair all buildings.', aim: false, charges: 1 },
  ambush: { name: 'Ambush', from: 'blackgeneral', text: 'Your army strikes for double damage for 15 s.', aim: false, charges: 2 },
  smoke: { name: 'Smoke', from: '', text: 'Story: a cloud hides everyone within 10 m of the King for 12 s.', aim: false, charges: 1 },
}
export const BOSSES = ['siegelord', 'hordeking', 'emperor', 'architect', 'blackgeneral']
/** `unfinished` keeps a map out of the New Game page and Quick Battle; saved battles on it still open. */
export const MAPS: Record<string, { file: string; blurb: string; unfinished?: true }> = {
  'Arno Valley': { file: 'arno', blurb: 'A river splits the valley. Hold the bridge and two fords.' },
  'Twin Lakes': { file: 'lakes', blurb: 'Two lakes funnel armies through the land between.' },
  'Stone Pass': { file: 'pass', blurb: 'A mountain spine with narrow gaps to defend.' },
  'Highcrown Vales': { file: 'crown', blurb: 'Each kingdom sits in a ring of mountains with one main gate to wall off.' },
  'Serpent Canyon': { file: 'canyon', blurb: 'Long cliffs overlap. Every wall of rock has a single narrow pass.' },
  'Storm Coast': { file: 'coast', blurb: 'Mountains block the land. The open sea is the way around.' },
  'Four Rivers': { file: 'rivers', blurb: 'Rivers cut the land in four. The gold island in the middle joins them.' },
  'Long Water': { file: 'longwater', blurb: 'One long river, one bank each. Only three places to cross.' },
  "King's Island": { file: 'kings', blurb: 'A rich island in a lake, with four ways in. Take it early.' },
  'Twin Isles': { file: 'isles', blurb: 'An island each. Two chains of shallows join them, and ships rule the rest.' },
  'Harbour Bay': { file: 'bay', blurb: 'A wide bay lies between you. March around it or sail across.' },
  'Three Roads': { file: 'lanes', blurb: 'Long mountains make three roads. Which one will they take?' },
  'Green Plains': { file: 'plains', blurb: 'Open land with nowhere to hide. Good for horses.' },
  'The Narrows': { file: 'narrows', blurb: 'Two seas squeeze the land to one thin strip. Hold it.' },
  'Hundred Ponds': { file: 'ponds', blurb: 'Ponds everywhere. Every march bends and every field is small.' },
  "Giant's Ring": { file: 'ring', blurb: 'A broken ring of rock guards the best gold. Four gates lead in.' },
  'Old Forest': { file: 'oldwood', blurb: 'A deep wood in the middle. Clearings, hidden gold and ambushes.' },
  'Winding River': { file: 'winding', blurb: 'A river swings from side to side. Two bridges and three fords.' },
  "Giant's Teeth": { file: 'teeth', blurb: 'Tall rocks stand like teeth. Many small gaps, no straight road.' },
  'Great Lake': { file: 'greatlake', blurb: 'One huge lake with two gold islands. Build ships.' },
  'The Fjords': { file: 'fjords', blurb: 'Two arms of water make every army zigzag.' },
}
export const READY = Object.keys(MAPS).filter(n => !MAPS[n].unfinished)
/** How the computer plays. `work` is how much its villagers bring in, against the usual. `mind` is how clever it is, 0 to 4: whether it trades, retreats, looks for the weak side, and so on. */
export interface Level { wave: number; think: number; start: number; work: number; mind: number; label: string }
export const DIFF: Record<string, Level> = {
  Beginner: { wave: .45, think: 2.4, start: .6, work: .65, mind: 0, label: 'Slow and gentle. For your first battles.' }, Easy: { wave: .65, think: 1.7, start: .8, work: .82, mind: 1, label: 'Forgiving. It trades and builds walls.' }, Normal: { wave: 1, think: 1, start: 1, work: 1, mind: 2, label: 'A fair fight. It picks soldiers that beat yours and turns back when it is losing.' },
  Hard: { wave: 1.35, think: .75, start: 1.25, work: 1.25, mind: 3, label: 'Clever. It waits for the right moment and strikes your weak side.' }, Expert: { wave: 1.75, think: .55, start: 1.6, work: 1.5, mind: 4, label: 'No mercy. It makes few mistakes and saves its wounded.' },
}
/** The sixth level has no numbers of its own: it stands somewhere between the five, at the player's strength. */
export const ADAPT = 'Fits you', FITS = 'Learns how good you are. Harder after you win, easier after you lose.'
export const levelLabel = (d: string) => d === ADAPT ? FITS : (DIFF[d] ?? DIFF.Normal).label
/** A level between the five: 0 is Beginner, 4 is Expert. */
export function blend(at: number): Level {
  const L = Object.values(DIFF), k = Math.max(0, Math.min(4, at)), a = Math.min(3, Math.floor(k)), f = k - a, m = (q: 'wave' | 'think' | 'start' | 'work' | 'mind') => L[a][q] + (L[a + 1][q] - L[a][q]) * f
  return { wave: m('wave'), think: m('think'), start: m('start'), work: m('work'), mind: m('mind'), label: FITS }
}
export const levelOf = (q: { difficulty: string; skill?: number }): Level => q.difficulty === ADAPT ? blend(q.skill ?? 1.5) : DIFF[q.difficulty] ?? DIFF.Normal
/** The player's strength after a battle, 0 to 4. A quick win counts for more, a long hard loss for less. Battles on the five fixed levels teach it something too. */
export function rate(skill: number, difficulty: string, win: boolean, minutes: number) {
  const at = Object.keys(DIFF).indexOf(difficulty), step = win ? (minutes < 15 ? .5 : .35) : (minutes > 25 ? .2 : .35); let k = skill
  if (at < 0) k += win ? step : -step; else if (win && at + .3 > k) k += Math.min(1, (at + .3 - k) * .6); else if (!win && at - .3 < k) k -= Math.min(1, (k - at + .3) * .6)
  return Math.round(Math.max(0, Math.min(4, k)) * 100) / 100
}
/** How much a delivered load is worth, for you and for the rival. Deposits still shrink by the plain amount, so they last. */
export const YIELD = [2.5, 1.5]
/** Homes that send out people by themselves: seconds between two. Villagers stop coming at `folk` for the kingdom's level; soldiers stop when there is little room left. */
export const GROWS: Record<string, number> = { house: 45, residence: 20, quarters: 40 }
export const folk = (tier: number) => 14 + tier * 6
/** Gold a second from taxes: the hall pays per kingdom level, each house a little. */
export const TAX = { hall: 1, house: .12 }
export const SUPPLY: Record<string, Record<Res, number>> = {
  Scarce: { food: 300, wood: 350, stone: 120, gold: 120, iron: 30 }, Standard: { food: 800, wood: 900, stone: 500, gold: 500, iron: 200 }, Abundant: { food: 3000, wood: 3000, stone: 2000, gold: 2000, iron: 1200 },
}

/** What each building is for, in a few words, with the icon shown on its button. */
export const ROLE: Record<string, [string, string]> = {
  tc: ['crown', 'Heart of the town: trains villagers'], house: ['house', 'Room for 20 people, and free villagers'], farm: ['wheat', 'Grows food'], lumber: ['axe', 'Wood drop-off beside a forest'], goldmine: ['coins', 'Digs gold from a gold deposit'], ironmine: ['iron', 'Digs iron from an iron deposit'], quarry: ['stone', 'Cuts stone from a stone deposit'], warehouse: ['crate', 'Stores every resource close by'], windmill: ['mill', 'Makes nearby farms grow more'], market: ['scales', 'Trade, and a steady flow of gold'], orchard: ['apple', 'Food with no farmers needed'], dock: ['ship', 'Builds boats and lands fish'], smelter: ['ingot', 'Faster gold and iron'], works: ['works', 'Faster work, repeating ballistas'], guildhall: ['seal', 'Grants one extra royal decree'],
  barracks: ['sword', 'Trains your army on foot'], range: ['bow', 'Trains archers and musketeers'], camp: ['leaf', 'Trains foresters who hide in the woods'], blacksmith: ['anvil', 'Stronger weapons and armour'], stables: ['horse', 'Trains cavalry and royal wagons'], hospital: ['cross', 'Heals soldiers, trains medics'], academy: ['book', 'Research new ideas'], siege: ['ballistics', 'Builds cannon and siege engines'], glider: ['wing', 'Builds flying machines'], training: ['target', 'New soldiers arrive experienced'], tunnel: ['tunnel', 'Secret way under the enemy'], tunnelexit: ['shovel', 'The far end of a tunnel'], residence: ['house', 'Room for 24 more people'], quarters: ['military', 'More soldiers, trained faster'], forge: ['furnace', 'Gunpowder and horse armour'], platform: ['javelins', 'Cheap early arrows'], cauldron: ['fire', 'Burns whoever reaches the wall'], alchemist: ['wildfire', 'Fire arrows and better healing'], observatory: ['telescope', 'Lights up a huge area'], lighthouse: ['beacon', 'Keeps the map bright around it'], university: ['tome', 'The finest upgrades'], cathedral: ['dome', 'Heals your army everywhere'],
  lodge: ['royal', 'Small shelter for the King'], keep: ['keep', 'Stone shelter for the King'], fort: ['castle', 'Yours while your people are inside'], guardhq: ['halberd', 'Royal guards, safer King'], hillcastle: ['castle', 'The strongest shelter of all'], palisade: ['fence', 'Cheap timber wall'], palgate: ['timbergate', 'A way through your fence'], spikes: ['spikes', 'Stops charging cavalry'], treehouse: ['eye', 'Sees far, spots hidden enemies'], tower: ['tower', 'Early warning and arrows'], wall: ['wall', 'Strong wall against armies'], gate: ['gate', 'Fortified way through a wall'], archertower: ['arrows', 'Rapid arrows'], ballista: ['bolt', 'Stops cavalry and engines'], cannontower: ['cannon', 'Heaviest defence'],
}
export const UROLE: Record<string, [string, string]> = { worker: ['hammer', 'Builds, gathers and repairs'], infantry: ['sword', 'Front line'], pike: ['spear', 'Beats cavalry'], ranged: ['bow', 'Shoots from behind the line'], cavalry: ['horse', 'Fast strikes on archers'], siege: ['cannon', 'Breaks walls and buildings'], support: ['cross', 'Heals the army'], transport: ['wagon', 'Carries people, even the King'], fishboat: ['wheat', 'Brings in food by itself'], caravan: ['coin', 'Earns gold on the road'], fireship: ['fire', 'Rams and explodes'], standard: ['flag', 'Makes nearby soldiers stronger'], scout: ['eye', 'Uncovers the dark map'], assassin: ['hidden', 'Hides, then strikes leaders'], royal: ['crown', 'Protect him: if he falls, you lose'] }

const CRAFT_ROLE: Record<string, [string, string]> = {
  balloon: ['balloon', 'Lookout that carries people over anything'], skyscrew: ['screw', 'Small flying carrier'], trooper: ['glide', 'Drops soldiers behind walls'], firekite: ['kite', 'Hunts other flying machines'], bomber: ['balloonbomb', 'Drops bombs on buildings'], ornithopter: ['ornithopter', 'Fast flying raider'], airship: ['airship', 'Royal flying warship'],
  fishboat: ['fish', 'Brings in food by itself'], barge: ['barge', 'Carries people across water'], cog: ['ship', 'Carries a whole army, engines too'], fireship: ['fire', 'Burns enemy ships by ramming them'], galley: ['ship', 'Warship with cannon'], diver: ['hidden', 'Slips under water unseen'], ketch: ['bomb', 'Shells the shore from far away'],
}
/** Units with a picture of their own, where the general one for their kind would say too little. */
const OWN: Record<string, string> = { militia: 'warhammer', heavy: 'plate', guard: 'halberd', forester: 'leaf', crossbow: 'bolt', musketeer: 'gunpowder', handgun: 'burst', grenadier: 'bomb', longbow: 'arrows', lightcav: 'sabre', camel: 'sabre', scimitar: 'blades', knight: 'barding', ram: 'ram', trebuchet: 'trebuchet', catapult: 'barrage', repeater: 'ballistics', organgun: 'fire', turtle: 'siegetower', warwagon: 'logistics', caravan: 'trade', shieldman: 'buckler', berserker: 'waraxe', champion: 'military', scout: 'falcon', standard: 'flags' }
/** A kingdom's own soldiers. Each takes the place of a common one, at the same price and with the same strength, and does one thing differently. */
export const SWAP: Record<string, Record<string, string>> = { crescent: { lightcav: 'camel', guard: 'scimitar' } }
/** Soldiers that only one kingdom has. */
export const FOREIGN = new Set(Object.values(SWAP).flatMap(q => Object.values(q)))
/** What this kingdom calls up when it trains such a soldier. */
export const ownKind = (kingdom: string, t: string) => SWAP[kingdom]?.[t] ?? t
/** A kingdom's own buildings. Each stands in for a common one, with the same price, size and strength, and does one thing differently. */
export const COURT = { trickle: .32, road: 1.15 }
export const OWN_BUILDS: Record<string, Record<string, { name: string; desc: string }>> = { crescent: { market: { name: 'Caravan court', desc: 'Trade resources and earn gold. A smaller steady trickle than a market, but every caravan brings home 15% more.' } } }
/** This kingdom's version of a building. */
export const ownBuild = (kingdom: string, t: string): BuildDef => { const o = OWN_BUILDS[kingdom]?.[t]; return o ? { ...BUILDS[t], ...o } : BUILDS[t] }
/** Camels: how near a horse must be to shy, and how much weaker its rider hits. The curved sword: how many more it cuts, how far from the first, and how hard. */
export const FRIGHT = { near: 8, less: .2 }, SWEEP = { more: 2, near: 2.2, part: .3 }
/** Icon and one-line purpose for any unit. */
export const roleOf = (t: string): [string, string] => { const r = CRAFT_ROLE[t] ?? UROLE[t] ?? UROLE[UNITS[t].cls]; return OWN[t] ? [OWN[t], r[1]] : r }
/** Spies: seconds in disguise, rest before the next one, how near the hall and how long he must listen, how long the plans help, and how close a scout or a lookout sees through it. */
export const SPY = { time: 60, wait: 30, near: 18, listen: 10, plans: 60, sharp: 9 }
/** Who and what sees through a disguise, and from how far. */
export const WARY: Record<string, number> = { scout: 9, forester: 9, assassin: 9, general: 7, king: 5, tower: 8, treehouse: 12, observatory: 20 }
