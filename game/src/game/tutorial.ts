/** A guided first battle. Each step watches the real match and moves on when the player has done it. */
import type { World } from './sim.ts'
import type { Hud } from './ui.ts'
import type { Input } from './input.ts'
import type { Renderer } from './render.ts'
import { BUILDS, UNITS } from './data.ts'

interface Ctx { W: World; r: Renderer; input: Input; hud: Hud; mem: Record<string, number> }
interface Step { title: string; text: string; /** Buttons to ring, in order of preference. */ at?: string[]; /** Spot on the ground to point at. */ spot?: (c: Ctx) => { x: number; y: number } | undefined; begin?: (c: Ctx) => void; done: (c: Ctx) => boolean; count?: (c: Ctx) => string }
const mine = (W: World, t: string) => W.s.blds.filter(b => !b.team && !b.ruin && b.t === t), built = (W: World, t: string) => mine(W, t).some(b => b.p >= 1), men = (W: World, t: string) => W.s.units.filter(u => !u.team && u.t === t), give = (W: World, r: Partial<Record<string, number>>) => { const T = W.s.teams[0].res as Record<string, number>; for (const k in r) T[k] = Math.max(T[k], r[k]!) }
const picked = (c: Ctx, t: string) => c.input.sel.filter(i => c.W.uid.get(i)?.t === t).length, soldiers = (W: World) => W.s.units.filter(u => !u.team && !['villager', 'king'].includes(u.t))
const plan = (t: string, cat = 'economy') => [`[data-a="place:${t}"]`, `[data-a="cat:${cat}"]`, '[data-a="build"]', `[data-a="site:${t}"]`]

export const STEPS: Step[] = [
  { title: 'Look around', text: 'Move the view with the arrow keys, or double-click, hold and drag. Scroll to zoom. The dark parts of the map are places nobody of yours has seen.', begin: c => { c.mem.x = c.r.cam.x; c.mem.y = c.r.cam.y }, done: c => Math.hypot(c.r.cam.x - c.mem.x, c.r.cam.y - c.mem.y) > 160 },
  { title: 'Choose your villagers', text: 'Hold the mouse button and drag a box around the villagers beside the hall. To move the view, double-click, hold and drag. Home brings you back.', spot: c => men(c.W, 'villager')[0], done: c => picked(c, 'villager') >= 2 },
  { title: 'Gather wood', text: 'With villagers selected, right-click a tree. They cut it, carry the wood home and go back on their own.', spot: c => { const t = c.W.tc(0)!; return c.W.nearestNode(t.x, t.y, 'tree', 60) ?? undefined }, done: c => men(c.W, 'villager').filter(u => u.job?.r === 'wood').length >= 2 },
  { title: 'Build a house', text: 'Pick House in the build list on the right, then click open ground. You can also press B with a villager selected. A house makes room for twenty more people, and new villagers come out by themselves.', at: plan('house'), begin: c => give(c.W, { wood: 160 }), done: c => built(c.W, 'house'), count: c => { const b = mine(c.W, 'house')[0]; return b ? `${Math.floor(b.p * 100)}% built` : '' } },
  { title: 'Open a gold mine', text: 'Gold pays for levels. In the build list choose Gold Mine and click the marked gold deposit. The builders become miners when it is done.', at: plan('goldmine'), begin: c => give(c.W, { wood: 150 }), spot: c => { const t = c.W.tc(0)!; return mine(c.W, 'goldmine')[0] ?? c.W.nearestNode(t.x, t.y, 'gold', 60) ?? undefined }, done: c => built(c.W, 'goldmine') },
  { title: 'Feed the town', text: 'Build a Farm near the hall. Villagers who build it stay on to work it.', at: plan('farm'), begin: c => give(c.W, { wood: 150 }), done: c => built(c.W, 'farm') },
  { title: 'Train more villagers', text: 'Click the hall, then the Villager button. You can queue as many as you can pay for.', at: ['[data-a="train:villager"]', '[data-a="home"]'], spot: c => c.W.tc(0), begin: c => { give(c.W, { food: 250 }); c.mem.v = men(c.W, 'villager').length }, done: c => men(c.W, 'villager').length >= c.mem.v + 2, count: c => `${Math.max(0, Math.min(2, men(c.W, 'villager').length - c.mem.v))} of 2` },
  { title: 'Raise a barracks', text: 'Barracks train your army. Find it under Military in the build list and place one. Then the Soldiers tab lights up with everyone it can train.', at: plan('barracks', 'military'), begin: c => give(c.W, { wood: 260 }), done: c => built(c.W, 'barracks'), count: c => { const b = mine(c.W, 'barracks')[0]; return b ? `${Math.floor(b.p * 100)}% built` : '' } },
  { title: 'Muster soldiers', text: 'Click the barracks and train five Militia. Hold Shift while clicking to order five at once.', at: ['[data-a="train:militia"]'], spot: c => mine(c.W, 'barracks')[0], begin: c => { give(c.W, { food: 420, wood: 220 }); c.mem.s = soldiers(c.W).length }, done: c => soldiers(c.W).length >= c.mem.s + 5, count: c => `${Math.max(0, Math.min(5, soldiers(c.W).length - c.mem.s))} of 5` },
  { title: 'Reach level 2', text: 'Each level needs a set amount of resources and coins, and unlocks new buildings and soldiers. Click the hall and press the level button.', at: ['[data-a="tier"]', '[data-a="home"]'], spot: c => c.W.tc(0), begin: c => give(c.W, { food: 420, wood: 320, gold: 160 }), done: c => c.W.s.teams[0].tier >= 2, count: c => { const q = c.W.tc(0)?.q.find(i => i.k === 'tier'); return q ? `${Math.floor(q.p * 100)}%` : '' } },
  { title: 'Hide the King', text: 'If the King falls, you lose. Select him with K and press Take shelter. He is safe inside until the building falls.', at: ['[data-a="shelter"]', '[data-a="king"]'], spot: c => { const k = c.W.king(0); return k && !k.in ? k : undefined }, done: c => !!c.W.king(0)?.in },
  { title: 'Sneak through the forest', text: 'People on foot vanish under trees. Select a soldier and right-click the trees under the arrow. The panel says Hidden in the forest once nobody can see them.', spot: c => { const t = c.W.tc(0)!; let best: { x: number; y: number } | undefined, q = 1e9; for (const n of c.W.s.nodes) if (n.k === 'tree' && c.W.deepWoods(n.x, n.y)) { const d = Math.hypot(n.x - t.x, n.y - t.y); if (d > 14 && d < q) { q = d; best = n } } return best }, done: c => c.W.s.units.some(u => !u.team && u.t !== 'villager' && u.cov) },
  { title: 'Beat the raiders', text: 'Three raiders are coming. Select your soldiers, press A and click near them: your people advance and fight everything on the way.', at: ['[data-a="amove"]', '[data-a="army"]'], begin: c => { const t = c.W.tc(0)!, d = Math.hypot(t.x, t.y) || 1, [x, y] = c.W.grid.near(t.x - t.x / d * 40, t.y - t.y / d * 40, 1); const ids = [0, 1, 2].map(i => c.W.addUnit('militia', 1, x + i * 1.5, y).id); c.W.moveGroup(ids, t.x, t.y - 10, 'amove', 'Box', false, 1); c.hud.ping(x, y) }, spot: c => c.W.s.units.find(u => u.team === 1), done: c => !c.W.s.units.some(u => u.team === 1), count: c => `${c.W.s.units.filter(u => u.team === 1).length} left` },
]
void BUILDS; void UNITS

export class Tutorial {
  el = document.createElement('section'); private ring = document.createElement('div'); private arrow = document.createElement('div'); private mem: Record<string, number> = {}; private begun = -1; private wait = 0; private shown = ''
  constructor(private c: Omit<Ctx, 'mem'>, private finish: () => void) {
    this.el.className = 'coach panel'; this.el.setAttribute('aria-live', 'polite'); this.ring.className = 'ring'; this.arrow.className = 'arrow'; c.hud.el.append(this.el, this.ring, this.arrow); this.el.addEventListener('click', e => { const a = (e.target as HTMLElement).dataset.t; if (a === 'skip') this.next(); if (a === 'end') { c.W.s.tut = STEPS.length; this.finish() } })
  }
  private next() { this.c.W.s.tut = (this.c.W.s.tut ?? 0) + 1; this.wait = 0; if (this.c.W.s.tut >= STEPS.length) this.finish() }
  private away = false
  /** The part of the screen no panel covers at this height and width, so the arrow never points at something behind one. */
  private room(x: number) {
    const box = (q: string) => { const r = this.c.hud.el.querySelector(q)?.getBoundingClientRect(); return r?.width ? r : null }, side = box('.side'), card = box('.card'), king = box('.royal') ?? box('.mini'), quick = box('.quick'), coach = this.el.getBoundingClientRect()
    const right = (side && side.height > innerHeight * .4 ? side.left : innerWidth) - 26, X = Math.max(40, Math.min(right, x)); let bottom = innerHeight - 60; if (king && X < (quick?.right ?? king.right) + 20) bottom = Math.min(bottom, king.top - 14); if (card && X > card.left - 20) bottom = Math.min(bottom, card.top - 14)
    return { X, top: (X > coach.left - 20 && X < coach.right + 20 ? coach.bottom : 60) + 52, bottom }
  }
  frame(dt: number) {
    const { W, r, hud } = this.c, i = W.s.tut ?? 0, c = { ...this.c, mem: this.mem }, s = STEPS[i]; const off = !s || !!hud.modal; this.el.hidden = !s; if (off) { this.ring.hidden = this.arrow.hidden = true; return }
    if (this.begun !== i) { this.begun = i; s.begin?.(c) } const ok = this.wait > 0 || s.done(c); if (ok) { this.wait += dt; if (this.wait > 1.1) { this.next(); return } }
    const html = `<small>Lesson ${i + 1} of ${STEPS.length}</small><h3>${s.title}</h3><p>${s.text}</p><footer><b>${ok ? 'Done' : s.count?.(c) || (this.away ? 'Scroll the way the arrow points' : '')}</b><button data-t="skip">Skip step</button><button data-t="end">End tutorial</button></footer>`; if (html !== this.shown) { this.shown = html; this.el.innerHTML = html } this.el.classList.toggle('ok', ok)
    const b = ok ? undefined : s.at?.map(q => hud.el.querySelector<HTMLElement>(q)).find(q => q && !q.classList.contains('on')); this.ring.hidden = !b; if (b) { const q = b.getBoundingClientRect(); Object.assign(this.ring.style, { left: `${q.left - 6}px`, top: `${q.top - 6}px`, width: `${q.width + 12}px`, height: `${q.height + 12}px` }) }
    const p = ok ? undefined : s.spot?.(c); this.arrow.hidden = !p; if (!p) this.away = false; else { const [x, y] = r.toScreen(p.x, p.y, 3), { X, top, bottom } = this.room(x), Y = Math.max(top, Math.min(bottom, y)), away = X !== x || Y !== y; this.away = away; this.arrow.style.transform = `translate(${X}px,${Y}px) rotate(${away ? Math.atan2(y - Y, x - X) - Math.PI / 2 : 0}rad)` }
  }
}
