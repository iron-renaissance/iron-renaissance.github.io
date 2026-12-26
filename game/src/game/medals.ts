/** Medals: things worth being proud of. Once won they stay won, on this computer. */
import type { Record_ } from './store.ts'
import type { State } from './sim.ts'
export interface Facts { s: State; /** All finished battles, this one included. */ all: Record_[]; /** Daily challenges won, and days in a row. */ days: number; row: number; level: number }
export interface Medal { id: string; name: string; text: string; icon: string; metal: 'bronze' | 'silver' | 'gold'; test: (f: Facts) => boolean }
const FLIPS = ['powers', 'mills', 'fresh', 'brave', 'clues', 'finds', 'forts', 'weather', 'heroes', 'spies'] as const
const won = (f: Facts, mode?: string) => !!f.s.over?.win && (!mode || f.s.setup.mode === mode), land = (f: Facts) => f.s.trek?.land ?? 0
export const MEDALS: Medal[] = [
  { id: 'first', name: 'First Victory', text: 'Win a battle.', icon: 'laurel', metal: 'bronze', test: f => won(f) },
  { id: 'march', name: 'Quick March', text: 'Win a Conquest in less than 25 minutes.', icon: 'speed', metal: 'silver', test: f => won(f, 'Conquest') && f.s.time < 1500 },
  { id: 'guest', name: 'Royal Guest', text: 'Bring the enemy King home alive in King Hunt.', icon: 'crown', metal: 'silver', test: f => won(f, 'King Hunt') && f.s.over!.how === 'home' },
  { id: 'net', name: 'No Way Out', text: 'Win by surrounding the enemy King.', icon: 'target', metal: 'silver', test: f => won(f) && f.s.over!.how === 'taken' },
  { id: 'gate', name: 'Gate Breaker', text: 'Storm a castle in Castle Siege.', icon: 'gate', metal: 'silver', test: f => won(f, 'Castle Siege') && f.s.setup.siege !== 'Defend' },
  { id: 'rock', name: 'Like a Rock', text: 'Hold your castle in Castle Siege.', icon: 'castle', metal: 'silver', test: f => won(f, 'Castle Siege') && f.s.setup.siege === 'Defend' },
  { id: 'gentle', name: 'Good Shepherd', text: 'Win and lose no more than 15 people.', icon: 'heart', metal: 'gold', test: f => won(f) && f.s.teams[0].lost <= 15 },
  { id: 'hard', name: 'Iron Will', text: 'Win against the hardest computer level.', icon: 'ingot', metal: 'gold', test: f => won(f) && f.s.setup.difficulty === TOP },
  { id: 'rules', name: 'Rule Collector', text: 'Win with five or more extra rules on.', icon: 'scroll', metal: 'silver', test: f => won(f) && FLIPS.filter(k => f.s.setup[k]).length >= 5 },
  { id: 'spy', name: 'Master Spy', text: 'Read the enemy plans three times in one battle.', icon: 'hidden', metal: 'silver', test: f => (f.s.teams[0].stolen ?? 0) >= 3 },
  { id: 'land3', name: 'Traveller', text: 'Reach land 3 in Survival.', icon: 'wagon', metal: 'bronze', test: f => land(f) >= 3 },
  { id: 'land6', name: 'Wanderer', text: 'Reach land 6 in Survival.', icon: 'flag', metal: 'silver', test: f => land(f) >= 6 },
  { id: 'land10', name: 'End of the World', text: 'Reach land 10 in Survival.', icon: 'telescope', metal: 'gold', test: f => land(f) >= 10 },
  { id: 'made', name: 'Inventor', text: 'Build your own machine in Survival.', icon: 'invention', metal: 'gold', test: f => (f.s.trek?.built ?? 0) > 0 },
  { id: 'maps', name: 'Map Maker', text: 'Win on five different maps.', icon: 'economy', metal: 'silver', test: f => new Set(f.all.filter(q => q.win).map(q => q.map)).size >= 5 },
  { id: 'crowns', name: 'Six Crowns', text: 'Win with every kingdom.', icon: 'royal', metal: 'gold', test: f => new Set(f.all.filter(q => q.win && q.me).map(q => q.me)).size >= 6 },
  { id: 'day', name: 'Word of the Day', text: 'Win a daily challenge.', icon: 'clock', metal: 'bronze', test: f => f.days > 0 },
  { id: 'week', name: 'Seven Suns', text: 'Win the daily challenge seven days in a row.', icon: 'beacon', metal: 'gold', test: f => f.row >= 7 },
  { id: 'level', name: 'Old Hand', text: 'Reach player level 10.', icon: 'tier', metal: 'gold', test: f => f.level >= 10 },
  { id: 'five', name: 'Thunder', text: 'Defeat 300 enemies in one battle.', icon: 'burst', metal: 'silver', test: f => f.s.teams[0].killed >= 300 }]
/** The hardest of the fixed computer levels. */
const TOP = 'Expert'
export const earned = (f: Facts, have: Record<string, number>) => MEDALS.filter(m => !have[m.id] && m.test(f))
