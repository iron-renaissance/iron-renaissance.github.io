/** Bosses of the endless Survival. Each is put together from a leader, the army of his land and a trick, so there are always new ones. Later they come as allies. */
import { BOSSES } from './data.ts'
export interface Lord { t: string; trick: string; name: string }
export const TRICKS: Record<string, { name: string; text: string; tip: string }> = {
  stones: { name: 'Rain of Stone', text: 'Calls down great stones on your soldiers and towers.', tip: 'Keep your soldiers apart.' },
  riders: { name: 'Call of Riders', text: 'Calls three more riders again and again.', tip: 'Have spears close by.' },
  flank: { name: 'Hidden Guard', text: 'Soldiers come out of hiding from another side.', tip: 'Leave some guards at home.' },
  breaker: { name: 'Wall-breaker', text: 'Cracks your nearest tower or wall from far away.', tip: 'Meet him outside your walls.' },
  shield: { name: 'Shield Oath', text: 'For six seconds, everybody near him takes half the damage.', tip: 'Step back until it is over.' },
  rise: { name: 'Twice-born', text: 'When he falls, he gets up once more with half his health.', tip: 'Do not run off too early.' },
  dread: { name: 'Dread', text: 'Your soldiers near him walk slowly.', tip: 'Shoot him from far away.' },
  mend: { name: 'Healing Drum', text: 'His drum heals the soldiers around him.', tip: 'Beat him before his soldiers.' },
  rob: { name: 'Robber', text: 'Takes some of your gold and food every time.', tip: 'Beat him quickly, or spend it first.' },
  hunter: { name: 'King’s Hunter', text: 'Goes straight for your King.', tip: 'Keep the King inside or well guarded.' },
}
/** What each leader did before there were tricks. */
export const OLD: Record<string, string> = { siegelord: 'stones', hordeking: 'riders', blackgeneral: 'flank', architect: 'breaker', emperor: 'shield' }
const NAMES = ['Osric', 'Wulfgar', 'Morcant', 'Brannoc', 'Godric', 'Radomir', 'Kasimir', 'Tancred', 'Leofric', 'Vukan', 'Corvin', 'Aldred', 'Hartmut', 'Rurik', 'Gawain', 'Balian', 'Edric', 'Lothar', 'Milosh', 'Theobald']
/** One boss at first, two allies from the fourth land, three from the eighth. No two alike in one land. */
export function newLords(land: number, rnd: () => number): Lord[] {
  const take = <T>(l: T[]) => l.splice(Math.min(l.length - 1, Math.floor(rnd() * l.length)), 1)[0], leaders = [...BOSSES], tricks = Object.keys(TRICKS), names = [...NAMES]
  return Array.from({ length: land >= 8 ? 3 : land >= 4 ? 2 : 1 }, () => ({ t: take(leaders), trick: take(tricks), name: take(names) }))
}
/** Allies who fight side by side protect each other. */
export const OATH = { r: 22, less: .3 }
/** His health against the usual: small in the first land, and shared out between allies. */
export const vigour = (land: number, allies: number) => (Math.min(1, .4 + (land - 1) * .15) + Math.max(0, land - 5) * .1) / Math.sqrt(Math.max(1, allies))
/** Seconds between two uses of a trick. */
export const TRICK = 14
