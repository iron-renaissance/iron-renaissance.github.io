/** Story missions played by simple scripts. Run: node tests/sim/story.ts     One plan alone, with a diary: node tests/sim/story.ts cellar Normal 3 */
import { readFileSync } from 'node:fs'
import { World, uvToXY } from '../../src/game/sim.ts'
import { P, bank } from '../../src/game/missions/1-burning-town.ts'
const map = JSON.parse(readFileSync(new URL('../../public/art/map_arno.json', import.meta.url), 'utf8'))
const make = (difficulty = 'Normal', seed = 1): any => new World(map, { mode: 'Story', mission: 1, map: 'Arno Valley', difficulty, supply: 'Standard', seed, open: true } as any)
const men = (W: any) => W.s.units.filter((u: any) => !u.team && !u.still && u.t !== 'king' && u.t !== 'wagon'), uv = (q: any) => [(q.x + q.y) * Math.SQRT1_2, (q.y - q.x) * Math.SQRT1_2].map(Math.round)
const go = (W: any, us: any[], u: number, v: number, k = 'move') => { const [x, y] = uvToXY(u, v); W.moveGroup(us.map(q => q.id), x, y, k, 'Box') }
const far = (q: any, u: number, v: number) => { const [x, y] = uvToXY(u, v); return Math.hypot(q.x - x, q.y - y) }
/** A plan is a list of steps: everybody walks (or fights) to a place, the King a little behind, until he is there. */
type Step = { to: readonly [number, number]; k?: 'move' | 'amove'; act?: (W: any) => void; until?: (W: any) => boolean; king?: readonly [number, number] }
const boat: Step = { to: P.boat, k: 'amove' }
export const PLANS: Record<string, Step[]> = {
  nothing: [{ to: [-128, -78], until: () => false }],
  bridge: [{ to: [-100, -55], k: 'amove' }, { to: [-45, -12], k: 'amove' }, { to: [0, -6], k: 'amove', king: [-45, -14], until: W => !W.s.story.groups.bridge.some((i: number) => W.uid.has(i)) }, { to: [30, 10], k: 'amove' }, { to: P.farwood, k: 'move' }, boat],
  north: [{ to: [-110, -20], k: 'amove' }, { to: P.blackwood }, { to: P.riverwood }, { to: [6, 98], k: 'amove', king: [-34, 66], until: W => !W.s.story.groups.watch.some((i: number) => W.uid.has(i)) }, { to: [24, 104], k: 'move' }, boat],
  cellar: [{ to: [-110, -20], k: 'amove' }, { to: P.blackwood }, { to: [-62, 26], k: 'amove', king: P.blackwood, until: W => W.s.story.mem.saved }, { to: [-60, 40], act: W => { const c = W.s.blds.find((b: any) => b.t === 'tunnel'); W.order(W.s.units.filter((u: any) => !u.team && !u.still && u.t !== 'wagon').map((u: any) => u.id), { k: 'enter', id: c.id }) }, until: W => { const k = W.king(0); return !k.in && uv(k)[0] > bank(W, uv(k)[1]) + 3 } }, { to: P.farwood }, boat],
  south: [{ to: [-100, -80], k: 'amove' }, { to: P.shed, act: W => { const w = W.s.units.find((u: any) => u.t === 'wagon'); W.order([W.king(0).id, ...men(W).filter((u: any) => u.t === 'archer').map((u: any) => u.id)], { k: 'enter', id: w.id }); go(W, men(W).filter((u: any) => u.t !== 'archer'), -20, -104, 'amove') }, until: W => !!W.king(0).in }, { to: [-24, -106] }, { to: [16, -104] }, { to: [70, -30] }, { to: P.farwood }, boat],
}
export function play(plan: string, difficulty: string, seed: number, diary = false, stop?: (W: any) => boolean) {
  const W = make(difficulty, seed); return follow(W, PLANS[plan], diary, stop)
}
export function follow(W: any, steps: Step[], diary = false, stop?: (W: any) => boolean) {
  let i = -1, since = -99, smoked = false; for (let n = 0; n < 20 * 900 && !W.s.over; n++) {
    const k = W.king(0), s = steps[i], done = i < 0 || (s.until ? s.until(W) : far(k, ...s.to) < 7)
    if (k && (W.s.teams[0].grip > .25 || k.hp < k.max * .4) && !smoked && W.power('smoke')) smoked = true
    if (done && i < steps.length - 1) { i++; since = -99; if (diary) console.log(`  ${W.s.time.toFixed(0)} s: step ${i} to ${steps[i].to}, ${men(W).length} men, King ${Math.round(k.hp)} at ${uv(k)}`) }
    const q = steps[i]; if (W.s.time - since > 6) { const first = since < 0; since = W.s.time; if (q.act) { if (first) q.act(W) } else { const car = k.in && W.uid.get(k.in); if (car) go(W, [car], ...q.to); else { const us = men(W).filter((u: any) => !u.in && (first || !u.tg && !u.o)); if (us.length) go(W, us, ...q.to, q.k ?? 'move'); const t = q.king ?? q.to; if (far(k, ...t) > 5) go(W, [k], t[0] - (q.k === 'amove' && !q.king ? 5 : 0), t[1]) } } }
    W.step(); if (diary) for (const e of W.ev) if (['say', 'goal', 'goaldone', 'horn', 'checkpoint', 'danger', 'power', 'over', 'msg'].includes(e.k)) console.log(`  ${W.s.time.toFixed(0)} s [${e.k}] ${e.t ?? ''} ${e.s ?? ''}`); W.ev.length = 0; if (stop?.(W)) return W
  } return W
}
const tell = (W: any) => `${W.s.over ? W.s.over.win ? 'WON ' : 'LOST' : 'open'} ${W.s.time.toFixed(0)} s, ${men(W).length} men, King ${Math.round(W.king(0)?.hp ?? 0)}, medals ${W.s.story.medals?.map((m: boolean) => m ? 1 : 0).join('') ?? '-'}${W.s.over?.win ? '' : ' ' + (W.s.over?.why ?? '')}`
if (process.argv[2]) { const [plan, level = 'Normal', seed = '1'] = process.argv.slice(2); if (plan === 'all') { for (const p of level === 'Normal' ? Object.keys(PLANS) : [level]) for (const d of ['Easy', 'Normal', 'Hard']) console.log(p.padEnd(8), d.padEnd(7), [1, 2].map(s => tell(play(p, d, s))).join(' | ')) } else console.log(tell(play(plan, level, +seed, true))); process.exit(0) }

// ------------------------------------------------------------ the checks: three hands, run at the same time
import { spawn } from 'node:child_process'
import { fileURLToPath } from 'node:url'
let bad = 0; const ok = (n: string, c: unknown, x: unknown = '') => { if (!c) bad++; console.log(c ? 'ok  ' : 'FAIL', n, x) }
const HANDS: (() => void)[] = [
  () => { const W = play('cellar', 'Normal', 1), m = W.s.story; ok('the cellar way wins', W.s.over?.win, tell(W)); ok('Edmund is saved and both ends of the tunnel stand', m.mem.saved === 1 && ['tunnel', 'tunnelexit'].every(t => W.s.blds.some((b: any) => b.t === t)), ''); ok('12 soldiers across give silver', m.medals[1] === men(W).length >= 12, m.medals)
    const H = play('bridge', 'Hard', 1); ok('storming the bridge on Hard loses', H.s.over && !H.s.over.win, tell(H)); ok('the loss is explained', /shields|wood/.test(H.s.over.why), H.s.over.why) },
  () => { const W = play('nothing', 'Normal', 1), at = W.s.time; ok('waiting for the sunrise loses', W.s.over && !W.s.over.win && at > 360, tell(W)); ok('twenty riders came at sunrise', W.s.story.groups.dawn.length === 20) },
  () => {
    // saving in the middle: both copies go on in exactly the same way
    const A = play('north', 'Normal', 1, false, W => W.s.time > 45), B: any = new World(map, A.s.setup, JSON.parse(JSON.stringify(A.save()))); ok('a loaded mission still has its goals, clock and rules', B.stage && B.s.story.goals.length === A.s.story.goals.length && B.s.story.clock.end === A.s.story.clock.end)
    const fired = Object.keys(B.s.story.fired).length; follow(B, PLANS.north.slice(3)); ok('a loaded mission can be won', B.s.over?.win, tell(B)); ok('rules that fired before saving do not fire again', B.s.story.said.filter((q: any) => q.text.startsWith('I was asleep')).length === 1, fired)
    const W = make(), k = W.king(0), T = W.s.teams[0]; ok('no hall, no purse, no resources, no villagers', !W.tc(0) || W.tc(0).still, ''); ok('nothing to spend', Object.values(T.res).every(v => v === 0)); ok('20 soldiers, a wagon and the King', men(W).length === 20 && W.s.units.some((u: any) => u.t === 'wagon') && k.name === 'King Henry')
    const h = W.s.blds.find((b: any) => b.still), was = h.hp; W.demolish(h.id); ok('scenery cannot be pulled down', W.bid.has(h.id)); for (const u of men(W)) W.give(u, { k: 'attack', id: h.id }); for (let i = 0; i < 100; i++) W.step(); ok('scenery cannot be hurt', h.hp === was)
    const boat = W.s.units.find((u: any) => u.name === 'The boat'), bx = boat.x; W.order([boat.id], { k: 'move', x: 0, y: 0 }); for (let i = 0; i < 60; i++) W.step(); ok('the boat takes no orders', boat.x === bx && boat.hp === boat.max)
    W.s.powers.push({ id: 'smoke', charges: 1, until: 99 }); k.cov = undefined; const e = W.addUnit('militia', 1, k.x + 8, k.y); W.fog(); ok('seen before the smoke', W.spots(1, k)); W.power('smoke'); ok('hidden in the smoke', k.cov && !W.spots(1, k), e.id); for (let i = 0; i < 20 * 14; i++) W.step(); ok('the smoke blows away', !W.s.story.smoke)
    for (const v of [-110, -90, -50, 0, 40, 90, 110]) { const b = bank(W, v); if (!(b > -60 && b < 60)) ok(`the river has a far bank at ${v}`, false, b) }
  }]
const hand = process.env.HAND
if (hand !== undefined) { HANDS[+hand](); process.exit(bad ? 1 : 0) }
const t0 = Date.now(), codes = await Promise.all(HANDS.map((_, i) => new Promise<number>(done => { let out = ''; const p = spawn(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, HAND: String(i) } }); p.stdout.on('data', d => out += d); p.stderr.on('data', d => out += d); p.on('close', c => { process.stdout.write(out); done(c ?? 1) }) })))
console.log(codes.some(Boolean) ? 'SOME CHECKS FAILED' : 'ALL CHECKS PASSED', `${((Date.now() - t0) / 1000).toFixed(0)} s`); process.exit(codes.some(Boolean) ? 1 : 0)
