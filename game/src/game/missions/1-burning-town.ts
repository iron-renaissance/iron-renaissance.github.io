/** Mission 1, The Burning Town. The page with the thinking behind it: story/missions/1-the-burning-town.md */
import { N } from '../path.ts'
import { uvToXY } from '../sim.ts'
import type { Unit, World } from '../sim.ts'
import type { Mission, Stage } from '../story.ts'

/** Places on Arno Valley, in map coordinates. */
export const P = { hall: [-128, -66], blackwood: [-92, 20], riverwood: [-40, 60], farwood: [40, 80], mill: [-62, 34], cellar: [-58, 44], foxhole: [34, 58], shed: [-84, -92], bridge: [-18, -6], north: [4, 98], south: [-10, -104], boat: [14, 126], gate: [-104, -44], edge: [-152, -44] } as const
type Spot = readonly [number, number]
/** The far edge of the river at each height of the map. Fords and the bridge have no water, so the line is drawn across them. */
const banks = new WeakMap<object, Float32Array>()
export function bank(W: World, v: number) {
  let B = banks.get(W.map); if (!B) {
    B = new Float32Array(281).fill(NaN); for (let i = 0; i < 281; i++) for (let u = -60; u <= 60; u++) { const [x, y] = uvToXY(u, i - 140); if (W.map.grid[Math.floor(y + N / 2)]?.[Math.floor(x + N / 2)] === 'w') B[i] = u }
    let last = -1; for (let i = 0; i < 281; i++) if (!Number.isNaN(B[i])) { for (let j = last + 1; j < i; j++) B[j] = last < 0 ? B[i] : B[last] + (B[i] - B[last]) * (j - last) / (i - last); last = i } for (let j = last + 1; j < 281; j++) B[j] = B[last]; banks.set(W.map, B)
  } return B[Math.max(0, Math.min(280, Math.round(v) + 140))]
}
const across = (g: Stage, q: { x: number; y: number }) => { const [u, v] = g.uv(q); return u > bank(g.W, v) + 3 }
/** Rounds of the two groups of riders: town road, bridge and north ford, or town road, bridge and south ford. */
const ROUND: Record<string, Spot[]> = { riders1: [[-30, -8], [-26, 40], [-14, 94], [-26, 40], [-30, -8], [-78, -30]], riders2: [[-84, -40], [-34, -10], [-34, -52], [-30, -98], [-34, -52], [-34, -10]] }
const RIDERS = ['riders1', 'riders2']
/** Somebody blew a horn: the riders nearest to it come and look. */
const alarm = (g: Stage, x: number, y: number) => {
  const free = RIDERS.filter(r => g.group(r).length && !(g.time < (g.mem[r + 'Until'] ?? 0))).sort((a, b) => g.gap(g.group(a)[0], { x, y }) - g.gap(g.group(b)[0], { x, y }))[0]; if (!free) return; g.send(g.group(free), x, y); g.mem[free + 'Until'] = g.time + 45; g.W.ev.push({ k: 'horn', x, y })
}
const TOTAL = 360

export const burningTown: Mission = {
  id: 1, name: 'The Burning Town', map: 'Arno Valley', place: 'Arno, at night', night: true, town: false,
  brief: 'Riders without a flag have set your town on fire. Get old King Henry out alive, before the sun gives him away.',
  goal: 'Bring King Henry to the boat', clock: 'Sunrise',
  medals: ['Henry reaches the boat', '12 of your 20 soldiers cross the river with him', 'Not a Whisper: nobody sees Henry after he leaves the town'],
  hints: ['Riders love roads. Do we have to use one?', 'The mill is burning, but someone is alive in there. Old millers know old paths.'],
  killed: 'The King fell. Keep shields between him and the riders.', taken: 'The King was surrounded. He is safer in a wood than on a road.',
  end: 'Henry sits down in the boat and asks if there is soup.', page: { name: 'Smoke', text: 'From now on, once in every mission: a cloud that hides everyone within 10 metres for 12 seconds.' },

  begin(g) {
    const W = g.W, [hx, hy] = uvToXY(...P.hall)
    g.scenery('tc', 0, ...P.hall, .2); g.scenery('house', 0, -106, -62, .18); g.scenery('house', 0, -118, -90, .22); g.scenery('house', 0, -140, -86, .2); g.scenery('windmill', 0, ...P.mill, .3); g.scenery('warehouse', 0, P.shed[0] - 9, P.shed[1] - 4)
    g.wood(...P.blackwood, 13); g.wood(...P.riverwood, 10); g.wood(...P.farwood, 10)
    const k = W.addUnit('king', 0, hx, hy - 9); k.dir = -Math.PI / 2; k.name = 'King Henry'
    const [u, v] = g.uv({ x: hx, y: hy - 13 }); g.people('own', 0, 'shieldman', 4, u + 3, v); g.people('own', 0, 'militia', 10, u, v - 4); g.people('own', 0, 'archer', 6, u - 5, v)
    g.people('wagon', 0, 'wagon', 1, ...P.shed)
    const [bx, by] = W.sea.near(...uvToXY(P.boat[0] - 16, P.boat[1] - 2), 0, 40), boat = W.addUnit('cog', 0, bx, by); boat.still = true; boat.name = 'The boat'; boat.dir = Math.PI * .25; boat.coat = 'sun'; g.s.groups.boat = [boat.id]
    // the Greycloaks
    const n = g.count(8), a = Math.ceil(n / 2); g.people('looters', 1, 'militia', a, -100, -76); g.people('looters', 1, 'militia', n - a, -112, -44)
    for (const r of RIDERS) g.people(r, 1, 'lightcav', g.count(4), ...ROUND[r][0])
    g.people('bridge', 1, 'spearman', g.count(6), P.bridge[0] + 6, P.bridge[1]); g.people('bridge', 1, 'crossbow', g.count(4), P.bridge[0] + 13, P.bridge[1] + 1)
    g.people('scouts', 1, 'scout', g.count(3), P.north[0] + 8, P.north[1]); g.people('watch', 1, 'spearman', g.count(4), P.north[0] + 9, P.north[1] + 3); g.people('watch', 1, 'archer', g.count(5), P.north[0] + 16, P.north[1] + 2)
    for (const [name, at] of [['bridge', P.bridge], ['watch', P.north]] as const) g.sendTo(g.group(name), at[0] + 8, at[1], 'guard')
    g.s.torch = ['riders1', 'riders2', 'hunters', 'dawn']; g.mark(...P.boat); g.goal('boat', this.goal); g.clock('Sunrise', TOTAL); g.mem.wave = 0
  },

  tick(g) {
    const W = g.W, k = g.king; if (!k) return; const T = W.s.teams[0], trail = T.trail, out = g.s.fired.left
    // riders keep to their rounds unless somebody called them
    for (const r of RIDERS) { const us = g.group(r).filter(q => !q.o && !q.tg); if (us.length && us.length >= g.group(r).filter(q => !q.tg).length && !(g.time < (g.mem[r + 'Until'] ?? 0) && us.some(q => g.time - (q.loud ?? -9) < 6))) { const i = g.mem[r] = ((g.mem[r] ?? 0) + 1) % ROUND[r].length; g.sendTo(us, ...ROUND[r][i]) } }
    // a fight at the bridge or at the ford draws the riders. So does anybody who lets himself be seen there
    if (g.fighting('bridge')) { if (g.time > (g.mem.bridgeHorn ?? 0)) { g.mem.bridgeHorn = g.time + 50; alarm(g, ...uvToXY(P.bridge[0] - 6, P.bridge[1])) } }
    // the scouts at the ford do not fight: one of them runs for the riders
    const seen = g.group('scouts').length && !g.mem.runner ? g.near(0, P.north[0] + 4, P.north[1], 34).find(q => W.spots(1, q)) ?? (g.far(k, P.north[0] + 4, P.north[1]) < 34 && !k.in && W.spots(1, k) ? k : undefined) : undefined
    if (seen) { g.mem.runner = g.group('scouts').sort((a, b) => g.gap(b, seen) - g.gap(a, seen))[0].id; g.mem.runX = seen.x; g.mem.runY = seen.y }
    const run = W.uid.get(g.mem.runner ?? 0), to = run && RIDERS.flatMap(r => g.group(r)).sort((a, b) => g.gap(a, run) - g.gap(b, run))[0]
    if (run && !g.mem.told) { if (to && g.gap(run, to) > 14) { if (W.s.tick % 40 === 0 || !run.o) g.send([run], to.x, to.y, 'move') } else if (to) { g.mem.told = 1; alarm(g, g.mem.runX, g.mem.runY) } }
    else if (g.mem.runner && !g.mem.told && !run) { g.mem.runner = 0; g.mem.told = g.group('scouts').length ? 0 : 1 } // caught: the next one tries
    // hunters go where the King was seen last. If nobody saw him, they turn the empty town upside down
    const H = g.group('hunters'), known = out !== undefined && trail && trail.t > out ? trail : null; for (const h of H) { if (h.tg) continue; const fresh = known && known.t > (g.mem['h' + h.id] ?? -1) + 4; if (!h.o || fresh) { const p = known ?? { x: uvToXY(...P.gate)[0], y: uvToXY(...P.gate)[1] }, r = known ? 14 : 34; g.mem['h' + h.id] = known?.t ?? 0; g.send([h], p.x + (W.rnd() - .5) * r, p.y + (W.rnd() - .5) * r) } }
    // at sunrise there is nowhere left to hide
    if (W.s.tick % 40 === 0) for (const q of g.group('dawn')) if (!q.tg || g.gap(q, k) > 30) W.give(q, { k: 'amove', x: k.x, y: k.y })
    if (known) g.mem.whisper = 1; if (across(g, k)) g.mem.over = 1
    // Edmund: somebody has to stand at his door and pull
    if (g.s.fired.edmund !== undefined && !g.mem.saved) { const n = g.near(0, ...P.mill, 9).filter(q => q.t !== 'wagon').length; if (n) { if (!g.mem.pull) alarm(g, ...uvToXY(...P.mill)); g.mem.pull = Math.min(20, (g.mem.pull ?? 0) + g.dt * (n > 3 ? 1.5 : 1)); g.note('edmund', `${Math.floor(g.mem.pull * 5)}%`) } if (g.mem.pull >= 20) g.mem.saved = 1 }
  },

  rules: [
    { id: 'open1', when: g => g.time > .5, do: g => g.say('Henry', 'I was asleep! Who burns a town at this hour?') },
    { id: 'open2', when: g => g.time > 5, do: g => g.say('Alice', 'Riders without a flag. There is a boat up the river, on the far bank. Hurry!') },
    { id: 'left', when: g => g.far(g.king!, ...P.hall) > 48, do: g => g.say('Roland', 'Good evening. The boot, please.') },
    { id: 'hunters', again: 45, when: g => g.s.fired.left !== undefined && g.group('hunters').length < 15, do: g => { const over = !!g.mem.over; g.people('hunters', 1, 'militia', g.count(5), ...P.edge); if (over) g.people('hunters', 1, 'lightcav', g.count(2), P.edge[0], P.edge[1] - 6); g.mem.wave++ } },
    { id: 'smoke', when: g => { let n = 0; const k = g.king!; if (!k.in && g.time > 8) g.W.around(k.x, k.y, 15, q => { if (q.team && g.W.spots(0, q)) n++ }); return n > 0 }, do: g => { g.W.s.powers.push({ id: 'smoke', charges: 1, until: 99 }); g.say('Henry', 'Look what I had in my boot! Throw it down, and nobody will see us. But we only have one.') } },
    { id: 'wood', when: g => !!g.king!.cov && g.s.fired.left !== undefined && !g.s.smoke, do: g => g.say('Henry', 'I am not hiding. I am resting behind a tree.') },
    { id: 'edmund', when: g => g.W.s.units.some(q => !q.team && !q.still && g.far(q, ...P.mill) < 26), do: g => { g.goal('edmund', 'Help Edmund the miller', true); g.say('Edmund', 'Captain! My door is stuck!') } },
    { id: 'saved', when: g => !!g.mem.saved, do: g => {
      const W = g.W, e = g.people('edmund', 0, 'villager', 1, P.mill[0] + 6, P.mill[1] - 4)[0]; e.name = 'Edmund the miller'; e.female = undefined; const a = W.addBuilding('tunnel', ...uvToXY(...P.cellar), 0, 0, 1), b = W.addBuilding('tunnelexit', ...uvToXY(...P.foxhole), 0, 0, 1); for (const q of [a, b]) W.fell(q); a.link = b.id; b.link = a.id
      W.ev.push({ k: 'find', x: a.x, y: a.y }, { k: 'find', x: b.x, y: b.y }); g.done('edmund'); g.say('Edmund', 'Take the old cellar beside the mill. It goes under the river. My father was a smuggler. Do not tell the King.') } },
    { id: 'heard', when: g => g.time - (g.s.fired.saved ?? 1e9) > 6, do: g => g.say('Henry', 'I heard that.') },
    { id: 'over', when: g => !!g.mem.over, do: g => { g.say('Alice', 'I see your torches! No, wait. Those are not yours.'); g.checkpoint() } },
    { id: 'grey', when: g => g.left() < 120, do: g => g.say('Henry', 'Is that the sun? Tell it to wait.') },
    { id: 'sunrise', when: g => g.left() <= 0, do: g => { const [u, v] = P.edge; g.people('dawn', 1, 'lightcav', g.count(20), u + 6, v); g.s.clock = undefined; g.say('Roland', 'There he is. All riders, forward.') } },
    { id: 'boat', when: g => g.far(g.king!, ...P.boat) < 9 && across(g, g.king!), do: g => { g.say('Aldric', 'My poor friend. Come aboard. I came as soon as I heard.'); g.win() } },
  ],
  medal: g => [true, g.group('own').filter((q: Unit) => across(g, q)).length >= 12, !g.mem.whisper],
}
