/** Your own machine, only in Survival: every beaten boss leaves a part, and a body, a weapon and an extra make a machine. No imports from the browser, so tests can use this file. */
import { UNITS } from './data.ts'
import type { UnitDef } from './data.ts'

export type Slot = 'body' | 'gun' | 'extra'
export interface Part { slot: Slot; name: string; text: string }
export const SLOTS: Record<Slot, string> = { body: 'Body', gun: 'Weapon', extra: 'Extra' }
export const PARTS: Record<string, Part> = {
  runner: { slot: 'body', name: 'Runner', text: 'Light and quick.' },
  fortress: { slot: 'body', name: 'Fortress', text: 'Very strong, but slow.' },
  beetle: { slot: 'body', name: 'Beetle', text: 'Its round shell turns arrows and bullets away.' },
  cannon: { slot: 'gun', name: 'Great cannon', text: 'Breaks buildings from far away.' },
  pipes: { slot: 'gun', name: 'Organ pipes', text: 'Many quick shots against foot soldiers.' },
  bow: { slot: 'gun', name: 'Giant crossbow', text: 'Shoots furthest of all. Good against riders and bosses.' },
  dragon: { slot: 'gun', name: 'Dragon’s mouth', text: 'Burns everybody close in front of it.' },
  plates: { slot: 'extra', name: 'Iron plates', text: 'Much more health and armour.' },
  sails: { slot: 'extra', name: 'Sails', text: 'Half as fast again.' },
  drum: { slot: 'extra', name: 'Healing drum', text: 'Heals people near it, slowly.' },
  horn: { slot: 'extra', name: 'War horn', text: 'Soldiers near it hit a fifth harder.' },
}
export const of = (slot: Slot) => Object.keys(PARTS).filter(p => PARTS[p].slot === slot)
/** Combinations with a name of their own. They are a quarter stronger, and the game tells nobody until one is built. */
export const SECRET: Record<string, string> = { 'fortress.cannon.plates': 'The Mountain', 'runner.bow.sails': 'Storm Crow', 'beetle.dragon.plates': 'Old Dragon', 'beetle.pipes.drum': 'Thunder Choir', 'fortress.bow.horn': 'King’s Answer', 'runner.dragon.horn': 'Red Comet' }
/** How near people must be to the drum or the horn. */
export const REACH = 13
const BODY: Record<string, Pick<UnitDef, 'hp' | 'armor' | 'speed'>> = { runner: { hp: 700, armor: 4, speed: 2.9 }, fortress: { hp: 1300, armor: 8, speed: 1.8 }, beetle: { hp: 850, armor: 13, speed: 2.1 } }
const GUN: Record<string, Pick<UnitDef, 'dmg' | 'range' | 'rate' | 'proj' | 'splash' | 'vs'>> = {
  cannon: { dmg: 120, range: 24, rate: 4, proj: 'ball', splash: 2.4, vs: { building: 2 } }, pipes: { dmg: 24, range: 18, rate: .45, proj: 'bolt', vs: { infantry: 1.3 } },
  bow: { dmg: 95, range: 30, rate: 2.4, proj: 'bolt', vs: { cavalry: 1.8, siege: 1.3 } }, dragon: { dmg: 21, range: 8, rate: .8, proj: 'rock', splash: 2 },
}
export const keyOf = (body: string, gun: string, extra: string) => `own:${body}.${gun}.${extra}`
/** The three parts of a machine, or nothing for any other unit. */
export const partsOf = (t: string) => t.startsWith('own:') ? t.slice(4).split('.') as [string, string, string] : null
for (const b of of('body')) for (const g of of('gun')) for (const x of of('extra')) {
  const k = `${b}.${g}.${x}`, more = SECRET[k] ? 1.25 : 1, B = BODY[b], G = GUN[g], d: UnitDef = {
    name: SECRET[k] ?? `${PARTS[b].name} with ${PARTS[g].name.toLowerCase()}`, cls: 'siege', hp: Math.round(B.hp * (x === 'plates' ? 1.4 : 1) * more), armor: B.armor + (x === 'plates' ? 3 : 0), speed: Math.round(B.speed * (x === 'sails' ? 1.5 : 1) * 10) / 10, ...G, dmg: Math.round(G.dmg * more), sight: 24,
    cost: { wood: 300, iron: 250, gold: 200 }, time: 60, pop: 5, tier: 1, r: 1.7, engine: true, desc: `Your own machine. ${PARTS[b].text} ${PARTS[g].text} ${PARTS[x].text}`,
  }
  // hidden from every list of units: it can only be made from parts
  Object.defineProperty(UNITS, keyOf(b, g, x), { value: d, enumerable: false })
}
/** Where weapon and extra stand on each body: metres in front of the middle (behind it for the extra) and height of the deck. */
export const DECK: Record<string, { gun: number; extra: number; z: number }> = { runner: { gun: .55, extra: 1.45, z: 1.15 }, fortress: { gun: .7, extra: 1.75, z: 1.98 }, beetle: { gun: .3, extra: .8, z: 1.95 } }
/** The part a boss leaves: of the kind you have fewest of, and one you do not have yet if there is any. */
export function spoil(have: string[], rnd: () => number): string {
  const n = (s: Slot) => have.filter(p => PARTS[p].slot === s).length, slots = Object.keys(SLOTS) as Slot[], least = Math.min(...slots.map(n)), slot = slots.filter(s => n(s) === least), s = slot[Math.min(slot.length - 1, Math.floor(rnd() * slot.length))], fresh = of(s).filter(p => !have.includes(p)), from = fresh.length ? fresh : of(s)
  return from[Math.min(from.length - 1, Math.floor(rnd() * from.length))]
}
