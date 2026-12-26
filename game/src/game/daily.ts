/** The daily challenge: one battle a day, the same for everybody, made from the date alone. */
import { MAPS, READY } from './data.ts'
import { KINGDOMS } from './rivals.ts'
import type { Setup, State } from './sim.ts'
export interface Goal { text: string; /** Reached, given how the battle stands. */ met: (s: State) => boolean }
export interface Challenge { day: string; setup: Setup; goal: Goal; xp: number; /** The extra rules that are on, by name. */ rules: string[] }
export const today = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
/** The day before, for counting days in a row. Noon keeps clear of the hour that summer time adds or takes. */
export const before = (day: string) => { const [y, m, d] = day.split('-').map(Number); return today(new Date(y, m - 1, d - 1, 12)) }
const RULES: [keyof Setup, string][] = [['powers', 'Kingdom powers'], ['mills', 'Mill power'], ['fresh', 'New deposits'], ['brave', 'Brave King'], ['clues', 'Clues'], ['finds', 'Lost things'], ['forts', 'Old forts'], ['weather', 'Weather and night'], ['heroes', 'Heroes'], ['spies', 'Spies']]
const LEVEL: [string, number][] = [['Easy', 150], ['Normal', 200], ['Normal', 200], ['Hard', 300]]
const won = (s: State) => !!s.over?.win
export function challenge(day: string): Challenge {
  let h = 2166136261; for (const c of 'iron' + day) h = Math.imul(h ^ c.charCodeAt(0), 16777619)
  const roll = () => { h = Math.imul(h ^ h >>> 15, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296 }, one = <T>(l: readonly T[]) => l[Math.floor(roll() * l.length)]
  const seed = 1 + Math.floor(roll() * 1e9), mode = one(['Conquest', 'Survival', 'King Hunt', 'Castle Siege'] as const), map = one(READY.filter(n => MAPS[n])), ids = Object.keys(KINGDOMS), me = one(ids), rival = one(ids.filter(k => k !== me)), [difficulty, xp] = one(LEVEL), bag = [...RULES], on = [0, 1].map(() => bag.splice(Math.floor(roll() * bag.length), 1)[0])
  const within = (n: number): Goal => ({ text: `Win within ${n} minutes`, met: s => won(s) && s.time <= n * 60 }), few = (n: number): Goal => ({ text: `Win and lose no more than ${n} people`, met: s => won(s) && s.teams[0].lost <= n }), lands = (n: number): Goal => ({ text: `Reach land ${n}`, met: s => (s.trek?.land ?? 1) >= n })
  const siege = one(['Attack', 'Defend'] as const), goal = mode === 'Survival' ? lands(difficulty === 'Hard' ? 2 : one([2, 3])) : mode === 'King Hunt' ? one<Goal>([{ text: 'Bring the enemy King home alive', met: s => won(s) && s.over?.how === 'home' }, within(45)]) : mode === 'Castle Siege' ? { text: siege === 'Attack' ? 'Storm the castle' : 'Hold the castle', met: won } : one([within(35), within(45), few(60)])
  return { day, xp, goal, rules: on.map(q => q[1]), setup: { mode, map, difficulty, supply: one(['Standard', 'Abundant']), seed, prep: mode === 'Castle Siege' ? 0 : 3, town: 1, band: one([0, 8]), limit: 200, open: false, me, rival, daily: day, siege: mode === 'Castle Siege' ? siege : undefined, ...Object.fromEntries(on.map(q => [q[0], true])) } }
}
