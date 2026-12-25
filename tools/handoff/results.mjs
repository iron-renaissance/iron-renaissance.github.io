import { open } from './drv.mjs'
const { B, p } = await open('Twin Lakes', 1366, 768, 'Survival'); const S = async n => { await p.waitForTimeout(900); await p.screenshot({ path: `shots/r_${n}.png` }) }
await p.evaluate(() => { const b = ir.battle; b.input.select([b.world.tc(0).id]) }); await S('hall')
console.log(await p.evaluate(() => { const S = ir.battle.world.s; return JSON.stringify({ council: S.council, over: S.over, wave: S.wave }) }))
await p.evaluate(() => { const W = ir.battle.world; W.s.wave.next = 0; for (let i = 0; i < 200; i++) W.step(); for (const u of [...W.s.units]) if (u.team) W.kill(u); for (let i = 0; i < 100 && !W.s.council; i++) W.step() }); await S('council')
await p.evaluate(() => { const W = ir.battle.world; if (W.s.council) W.choose(W.s.council[0]); for (let k = 0; k < 40 && !W.s.over; k++) { const q = W.king(0); if (q) W.kill(q); for (let i = 0; i < 100; i++) W.step() } }); await p.waitForTimeout(2500); await S('over'); await B.close()
