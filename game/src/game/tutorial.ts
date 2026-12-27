/** A guided first battle in seven parts. Each lesson shows the mouse move, circles the real button and goes on when the player has done it. Any lesson, any list and any whole part can be skipped. */
import type { World } from './sim.ts'
import type { Hud } from './ui.ts'
import type { Input } from './input.ts'
import type { Renderer } from './render.ts'
import { BUILDS, FOREIGN, TIER_COST, TIERS, UNITS } from './data.ts'
import { GUIDE } from './guide.ts'

interface Ctx { W: World; r: Renderer; input: Input; hud: Hud; mem: Record<string, number> }
type Mouse = 'left' | 'right' | 'drag' | 'wheel' | 'keys'
type Spot = { x: number; y: number } | undefined
export interface Step {
  title: string; /** Underlined words stand between underscores. */ text: string; /** The mouse move to show. */ mouse?: Mouse; /** Buttons to circle, in order of preference. */ at?: string[]; /** Spot on the ground to point at. */ spot?: (c: Ctx) => Spot; begin?: (c: Ctx) => void; done?: (c: Ctx) => boolean; count?: (c: Ctx) => string
  /** The building this lesson asks for: once it is in the hand, a good place is shown. */ place?: string; /** Things explained one after another. */ tour?: Sight[]; /** The page of How to Play with all the details. */ more: string
}
interface Sight { at: string; name: string; text: string; tab?: string; art?: string }
export interface Part { name: string; text: string; /** Makes a fresh town ready for this part, for those who jump in here. */ ready?: (c: Ctx) => void; steps: Step[] }

const mine = (W: World, t: string) => W.s.blds.filter(b => !b.team && !b.ruin && b.t === t), built = (W: World, t: string) => mine(W, t).some(b => b.p >= 1), men = (W: World, t: string) => W.s.units.filter(u => !u.team && u.t === W.kind(0, t)), give = (W: World, r: Partial<Record<string, number>>) => { const T = W.s.teams[0].res as Record<string, number>; for (const k in r) T[k] = Math.max(T[k], r[k]!) }
const picked = (c: Ctx, t: string) => c.input.sel.filter(i => c.W.uid.get(i)?.t === t).length, soldiers = (W: World) => W.s.units.filter(u => !u.team && !['villager', 'king'].includes(u.t))
const plan = (t: string, cat = 'economy') => [`[data-a="place:${t}"]`, `[data-a="cat:${cat}"]`, `[data-a="site:${t}"]`, '[data-a="tab:build"]'], pay = (c: Ctx, t: string) => give(c.W, BUILDS[t].cost)
/** Puts up a finished building beside the hall if there is none. */
const have = (c: Ctx, t: string) => { const q = c.W.tc(0); if (!q || built(c.W, t)) return; for (const [x, y] of [[18, -6], [-18, -6], [0, 20], [18, 12], [-20, 12]]) { const p = c.W.slide(t, q.x + x, q.y + y, 0, 0); if (p.ok) { c.W.addBuilding(t, p.x, p.y, 0, 0, 1); return } } }
const level = (n: number) => (c: Ctx) => { if (c.W.s.teams[0].tier < n) c.W.admin(`level ${n}`) }
const percent = (t: string) => (c: Ctx) => { const b = mine(c.W, t).find(q => q.p < 1); return b ? `${Math.floor(b.p * 100)}% built` : '' }
const put = (t: string, title: string, text: string, more: string, cat = 'economy'): Step => ({ title, text, more, mouse: 'left', at: plan(t, cat), place: t, begin: c => pay(c, t), done: c => built(c.W, t), count: percent(t) })
const train = (t: string, n: number, house: string, title: string, text: string, more: string): Step => ({ title, text, more, mouse: 'left', at: [`[data-a="train:${t}"]`, `[data-a="muster:${t}"]`], spot: c => c.input.sel.some(i => c.W.bid.get(i)?.t === house) ? undefined : mine(c.W, house)[0], begin: c => { have(c, house); give(c.W, Object.fromEntries(Object.entries(UNITS[t].cost).map(([r, q]) => [r, q! * n + 40]))); c.mem.n = men(c.W, t).length }, done: c => men(c.W, t).length >= c.mem.n + n, count: c => `${Math.max(0, Math.min(n, men(c.W, t).length - c.mem.n))} of ${n}` })
/** Every building and everybody a level opens, in the order of the lists on the right. */
const things = (L: number): Sight[] => [
  ...Object.entries(BUILDS).filter(([k, b]) => b.tier === L && k !== 'tc').map(([k, b]) => ({ at: `[data-a="site:${k}"]`, name: b.name, text: b.desc, tab: 'build', art: 'b.' + (k === 'house' ? 'house1' : k) })),
  ...Object.entries(UNITS).filter(([k, u]) => u.tier === L && !u.boss && k !== 'king' && k !== 'spy' && !FOREIGN.has(k)).map(([k, u]) => ({ at: `[data-a="muster:${k}"]`, name: u.name, text: u.desc, tab: u.naval ? 'ship' : u.fly ? 'air' : u.engine || u.cls === 'transport' ? 'machine' : 'army', art: `p.${k === 'decoy' ? 'king' : k}.azure` })),
]
const tour = (L: number): Step => ({ title: `What level ${L} gives you`, text: '', tour: things(L), more: 'Kingdom levels' })
const reach = (L: number): Step => ({ title: `Reach level ${L}`, text: `Every level opens new buildings and people. It costs goods and coins, and this time I paid. Click the _town hall_, then the _level button_. Here it goes faster than in a real battle.`, more: 'Kingdom levels', mouse: 'left', at: ['[data-a="tier"]'], spot: c => c.input.sel.includes(c.W.tc(0)?.id ?? 0) ? undefined : c.W.tc(0), begin: c => give(c.W, TIER_COST[L - 1]), done: c => c.W.s.teams[0].tier >= L, count: c => { const q = c.W.tc(0)?.q.find(i => i.k === 'tier'); return q ? `${Math.floor(q.p * 100)}%` : '' } })

export const PARTS: Part[] = [
  { name: 'Mouse and map', text: 'Look around, choose people, read the screen.', steps: [
    { title: 'Look around', text: 'Move the view with the _arrow keys_, or double-click, hold and drag. The dark parts of the map are places nobody of yours has seen.', more: 'Mouse and view', mouse: 'keys', begin: c => { c.mem.x = c.r.cam.x; c.mem.y = c.r.cam.y }, done: c => Math.hypot(c.r.cam.x - c.mem.x, c.r.cam.y - c.mem.y) > 160 },
    { title: 'Go closer', text: 'Turn the _mouse wheel_, or slide two fingers up and down. The + and − keys do the same.', more: 'Mouse and view', mouse: 'wheel', begin: c => { c.mem.z = c.r.cam.z }, done: c => Math.abs(c.r.cam.z - c.mem.z) > .06 },
    { title: 'Choose your villagers', text: '_Hold the left mouse button_ and _drag a box_ around the villagers beside the hall. The Home key brings you back to them.', more: 'Mouse and view', mouse: 'drag', spot: c => men(c.W, 'villager')[2] ?? men(c.W, 'villager')[0], done: c => picked(c, 'villager') >= 2 },
    { title: 'What is on the screen', text: '', more: 'Signs on the screen', tour: [
      { at: '.res', name: 'Your goods', text: 'Food, wood, stone, iron and gold. The last number is your people and how many may live here.' }, { at: '#q-tier', name: 'Your level', text: 'There are five: Hamlet, Village, Town, Citadel and Empire. Click it to see what each one opens.' }, { at: '.clock', name: 'Time', text: 'Pause with Space, change the speed, or open the menu with the wheel on the right.' }, { at: '.side', name: 'Build list', text: 'All buildings, soldiers, machines, ships and flyers. A lock shows the level you need.' }, { at: '.mini', name: 'Little map', text: 'Click it to jump there. Red dots are enemies.' }, { at: '.royal', name: 'Your King', text: 'His health and his own purse. If he falls, you lose. Click him to find him.' }, { at: '.quick', name: 'Shortcuts', text: 'Jump to the hall, choose the whole army, or find villagers who have nothing to do.' }] },
  ] },
  { name: 'Level 1: Hamlet', text: 'Wood, houses, gold, food and your first soldiers.', steps: [
    { title: 'Gather wood', text: 'With villagers chosen, _right-click a tree_. They cut it, carry the wood home and go back on their own.', more: 'Food, wood, stone, iron, gold', mouse: 'right', begin: c => { if (!picked(c, 'villager')) c.input.select(men(c.W, 'villager').map(u => u.id)) }, spot: c => { const t = c.W.tc(0); return t && (c.W.nearestNode(t.x, t.y, 'tree', 60) ?? undefined) }, done: c => men(c.W, 'villager').filter(u => u.job?.r === 'wood').length >= 2 },
    put('house', 'Build a house', 'Click _House_ in the list on the right, then click the ground under the arrow. A house makes room for twenty more people, and new villagers come out by themselves. The gold frame round the hall stays free, because the hall will grow.', 'Town buildings'),
    { ...put('goldmine', 'Open a gold mine', 'Gold pays for levels. Click _Gold Mine_, then the _gold deposit_ under the arrow. The builders become miners when it is done.', 'Food, wood, stone, iron, gold'), spot: c => { const t = c.W.tc(0); return t && (c.W.nearestNode(t.x, t.y, 'gold', 60) ?? undefined) } },
    put('farm', 'Feed the town', 'Click _Farm_ and place it near the hall. Villagers who build it stay on to work it.', 'Food, wood, stone, iron, gold'),
    { title: 'Train more villagers', text: 'Click the _town hall_, then _Villager_, twice. You can order as many as you can pay for.', more: 'Villagers and helpers', mouse: 'left', at: ['[data-a="train:villager"]'], spot: c => c.input.sel.includes(c.W.tc(0)?.id ?? 0) ? undefined : c.W.tc(0), begin: c => { give(c.W, { food: 250 }); c.mem.v = men(c.W, 'villager').length }, done: c => men(c.W, 'villager').length >= c.mem.v + 2, count: c => `${Math.max(0, Math.min(2, men(c.W, 'villager').length - c.mem.v))} of 2` },
    put('barracks', 'Raise a barracks', '_Barracks_ train your army. Find it under Military, a little further down the list. Then the Soldiers list lights up with everyone it can train.', 'Army buildings', 'military'),
    { title: 'Muster soldiers', text: 'Click the _barracks_ and train five _Militia_. Hold Shift while you click to order five at once.', more: 'Foot soldiers and spears', mouse: 'left', at: ['[data-a="train:militia"]', '[data-a="muster:militia"]'], spot: c => c.input.sel.some(i => c.W.bid.get(i)?.t === 'barracks') ? undefined : mine(c.W, 'barracks')[0], begin: c => { have(c, 'barracks'); give(c.W, { food: 420, wood: 220 }); c.mem.s = soldiers(c.W).length }, done: c => soldiers(c.W).length >= c.mem.s + 5, count: c => `${Math.max(0, Math.min(5, soldiers(c.W).length - c.mem.s))} of 5` },
    tour(1),
  ] },
  { name: 'Level 2: Village', text: 'Archers, a blacksmith and upgrades.', ready: c => { have(c, 'house'); have(c, 'barracks') }, steps: [reach(2), tour(2),
    put('range', 'Build an archery range', 'Archers hit from far away and beat slow foot soldiers. Click _Archery Range_ and place it.', 'Archers and gunners', 'military'), train('archer', 3, 'range', 'Train three archers', 'Click the _archery range_, then _Archer_ three times. Keep them behind your swords.', 'Who beats whom'),
    { title: 'Learn an upgrade', text: 'A blacksmith stands in your town now. Click _him_, then one of the _upgrades_. It makes every soldier of that kind better, for good.', more: 'Upgrades', mouse: 'left', at: ['[data-a="tech:blades"]', '[data-a^="tech:"]'], spot: c => c.input.sel.some(i => c.W.bid.get(i)?.t === 'blacksmith') ? undefined : mine(c.W, 'blacksmith')[0], begin: c => { have(c, 'blacksmith'); give(c.W, { food: 600, wood: 600, stone: 400, iron: 400, gold: 500 }) }, done: c => c.W.s.blds.some(b => !b.team && b.q.some(i => i.k === 'tech')) || Object.keys(c.W.s.teams[0].tech).length > 0 },
  ] },
  { name: 'Level 3: Town', text: 'Walls, horses and a hospital.', ready: c => { level(2)(c); have(c, 'house'); have(c, 'barracks') }, steps: [reach(3), tour(3),
    { title: 'Draw a wall', text: 'Click _Palisade_. Click the ground where the wall starts, then _click where it ends_. Right-click when you are finished.', more: 'Walls, gates and towers', mouse: 'left', at: plan('palisade', 'defence'), place: 'palisade', begin: c => { give(c.W, { wood: 500 }); c.mem.w = mine(c.W, 'palisade').length }, done: c => mine(c.W, 'palisade').length >= c.mem.w + 3 },
    train('lightcav', 2, 'stables', 'Ride out', 'Stables stand in your town now. Click _them_ and train two _Light Cavalry_. Riders are quick and catch archers. Spears stop them.', 'Cavalry'),
  ] },
  { name: 'Level 4: Citadel', text: 'Castles, guns and siege machines.', ready: c => { level(3)(c); have(c, 'house'); have(c, 'barracks') }, steps: [reach(4), tour(4),
    train('catapult', 1, 'siege', 'Build a catapult', 'A siege workshop stands in your town now. Click _it_ and order a _Catapult_. It breaks walls from far away, but it needs guards.', 'Siege machines'),
  ] },
  { name: 'Level 5: Empire', text: 'The biggest guns, and machines that fly.', ready: c => { level(4)(c); have(c, 'house'); have(c, 'barracks') }, steps: [reach(5), tour(5),
    train('balloon', 1, 'glider', 'Take to the air', 'A flying workshop stands in your town now. Click _it_ and order a _balloon_. It sees far and crosses rivers and mountains.', 'Flying machines'),
  ] },
  { name: 'King and battle', text: 'Hide, sneak and win a fight.', ready: c => { have(c, 'barracks'); const k = c.W.king(0); if (k) for (let i = soldiers(c.W).length; i < 7; i++) c.W.addUnit('militia', 0, k.x + i, k.y - 3) }, steps: [
    { title: 'Hide the King', text: 'If the King falls, you lose. Press _K_ to choose him and click _Take shelter_. He is safe inside until the building falls.', more: 'Keeping the King safe', mouse: 'left', at: ['[data-a="shelter"]', '.royal'], done: c => !!c.W.king(0)?.in },
    { title: 'Sneak through the forest', text: 'People on foot vanish under trees. Choose a soldier and _right-click the trees_ under the arrow. The panel says Hidden in the forest once nobody can see him.', more: 'Hiding and surprise', mouse: 'right', spot: c => { const t = c.W.tc(0); if (!t) return; let best: Spot, q = 1e9; for (const n of c.W.s.nodes) if (n.k === 'tree' && c.W.deepWoods(n.x, n.y)) { const d = Math.hypot(n.x - t.x, n.y - t.y); if (d > 14 && d < q) { q = d; best = n } } return best }, done: c => c.W.s.units.some(u => !u.team && u.t !== 'villager' && u.cov) },
    { title: 'Beat the raiders', text: 'Three raiders are coming. Choose your soldiers, press _A_ and _click near them_: your people advance and fight everything on the way.', more: 'Who beats whom', mouse: 'left', at: ['[data-a="amove"]', '[data-a="army"]'], begin: c => { const t = c.W.tc(0)!, d = Math.hypot(t.x, t.y) || 1, [x, y] = c.W.grid.near(t.x - t.x / d * 40, t.y - t.y / d * 40, 1); const ids = [0, 1, 2].map(i => c.W.addUnit('militia', 1, x + i * 1.5, y).id); c.W.moveGroup(ids, t.x, t.y - 10, 'amove', 'Box', false, 1); c.hud.ping(x, y) }, spot: c => c.W.s.units.find(u => u.team === 1), done: c => !c.W.s.units.some(u => u.team === 1), count: c => `${c.W.s.units.filter(u => u.team === 1).length} left` },
  ] },
]
/** All lessons in a row. The number kept in a save counts through this list; -1 is the page where you choose a part. */
export const STEPS = PARTS.flatMap((p, k) => p.steps.map((s, i) => ({ ...s, part: k, n: i, of: p.steps.length }))), startOf = (k: number) => STEPS.findIndex(s => s.part === k)

const MOUSE: Record<Mouse, [string, string]> = { left: ['Left click', '<path class="on" d="M20 3C10 3 5 10 5 20v4h15z"/>'], right: ['Right click', '<path class="on" d="M20 3c10 0 15 7 15 17v4H20z"/>'], drag: ['Hold and drag', '<path class="on" d="M20 3C10 3 5 10 5 20v4h15z"/><path class="go" d="M42 44h14m-5-5 5 5-5 5"/>'], wheel: ['Turn the wheel', '<rect class="on" x="16.500" y="9" width="7" height="13" rx="3.500"/><path class="go" d="M45 22v18m-5-13 5-5 5 5m-10 8 5 5 5-5"/>'], keys: ['Arrow keys', ''] }
const picture = (m: Mouse) => `<figure class="how ${m}">${m === 'keys' ? '<svg viewBox="0 0 60 56"><g class="caps"><rect x="21" y="5" width="18" height="18" rx="3"/><rect x="1" y="26" width="18" height="18" rx="3"/><rect x="21" y="26" width="18" height="18" rx="3"/><rect x="41" y="26" width="18" height="18" rx="3"/></g><path class="go" d="M30 18v-8m-3 3 3-3 3 3M14 35H6m3-3-3 3 3 3M30 31v8m-3-3 3 3 3-3M46 35h8m-3-3 3 3-3 3"/></svg>' : `<svg viewBox="0 0 60 56"><rect class="body" x="5" y="3" width="30" height="48" rx="15"/>${MOUSE[m][1]}<path class="line" d="M5 24h30M20 3v21"/></svg>`}<figcaption>${MOUSE[m][0]}</figcaption></figure>`
const lines = (t: string) => t.replace(/_([^_]+)_/g, '<u>$1</u>')
/** A circle and an underline drawn by hand. */
const CIRCLE = '<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path class="round" d="M58 3C24 0 2 20 3 51c1 32 27 47 52 46 28-1 44-22 42-50C95 18 72 2 40 7"/><path class="under" d="M2 90c22-6 40-4 58-3s28 1 38-3M12 98c24-4 44-3 70-4"/></svg>'

const QUIT = '<button class="quit" data-t="end">Skip tutorial</button>'
export class Tutorial {
  el = document.createElement('section'); private ring = document.createElement('div'); private arrow = document.createElement('div'); private hand = document.createElement('div'); private mem: Record<string, number> = {}; private begun = -2; private wait = 0; private shown = ''; private seen = 0; private site: Spot; private clock = 0
  constructor(private c: Omit<Ctx, 'mem'>, private finish: (skipped: boolean) => void) {
    this.el.className = 'coach panel'; this.el.setAttribute('aria-live', 'polite'); this.ring.className = 'ring'; this.ring.innerHTML = CIRCLE; this.arrow.className = 'arrow'; this.hand.className = 'hand'; this.hand.innerHTML = '<i></i><svg viewBox="0 0 32 40"><path d="M3 2v28l7-6 5 12 6-3-5-11h10z"/></svg>'; c.W.s.tut ??= -1; c.hud.el.append(this.el, this.ring, this.arrow, this.hand)
    this.el.addEventListener('click', e => { const a = (e.target as HTMLElement).closest<HTMLElement>('[data-t]')?.dataset.t ?? '', s = STEPS[this.now]; if (a === 'skip') this.next(); if (a === 'part') this.go(s.part + 1 < PARTS.length ? startOf(s.part + 1) : STEPS.length); if (a === 'parts') this.go(-1); if (a.startsWith('to')) this.go(startOf(+a.slice(2)), true); if (a === 'end') { this.clear(); this.c.W.s.tut = STEPS.length; this.finish(true); return } if (a === 'more') this.page(s.more); if (a === 'on') { if (++this.seen >= s.tour!.length) this.next() } if (a === 'back') this.seen = Math.max(0, this.seen - 1) })
  }
  private get now() { return this.c.W.s.tut ?? -1 }
  /** To another lesson. Whoever jumps into a part gets a town that is ready for it. */
  private go(i: number, jump = false) { const { W, hud } = this.c; W.s.tut = i; this.wait = 0; this.seen = 0; this.begun = -2; if (i >= STEPS.length) { this.clear(); this.finish(false); return } if (i < 0) return; const p = PARTS[STEPS[i].part]; if (jump || STEPS[i].n === 0) p.ready?.({ ...this.c, mem: this.mem }) }
  /** Straight to the first lesson, for somebody who has never played. */
  welcome() { this.go(0, true) }
  private next() { this.go(this.now + 1) }
  private clear() { this.ring.remove(); this.arrow.remove(); this.hand.remove(); this.el.remove() }
  /** The page of How to Play that belongs to this lesson, for those who want to know more. */
  private page(n: string) { const l = GUIDE.find(q => q.name === n); if (l) this.c.hud.dialog('menu', `<small>How this works</small><h1>${l.name}</h1><div class="lore">${l.lines.map(([t, x]) => `<p><b>${t}</b> ${x}</p>`).join('')}</div><p>The Dictionary in the main menu explains every person and building.</p><button class="key" data-a="resume">Back to the lesson</button>`) }
  private away = false
  /** The part of the screen no panel covers at this height and width, so the arrow never points at something behind one. */
  private room(x: number) {
    const box = (q: string) => { const r = this.c.hud.el.querySelector(q)?.getBoundingClientRect(); return r?.width ? r : null }, side = box('.side'), card = box('.card'), king = box('.royal') ?? box('.mini'), quick = box('.quick'), coach = this.el.getBoundingClientRect()
    const right = (side && side.height > innerHeight * .4 ? side.left : innerWidth) - 26, X = Math.max(40, Math.min(right, x)); let bottom = innerHeight - 60; if (king && X < (quick?.right ?? king.right) + 20) bottom = Math.min(bottom, king.top - 14); if (card && X > card.left - 20) bottom = Math.min(bottom, card.top - 14)
    return { X, top: (X > coach.left - 20 && X < coach.right + 20 ? coach.bottom : 60) + 52, bottom }
  }
  private write(html: string) { if (html !== this.shown) { this.shown = html; const f = (document.activeElement as HTMLElement | null)?.closest('.coach [data-t]')?.getAttribute('data-t'); this.el.innerHTML = html; if (f) this.el.querySelector<HTMLElement>(`[data-t="${f}"]`)?.focus() } }
  /** Draws the circle round a button. Wide things are underlined instead. */
  private circle(b: HTMLElement | undefined) { this.ring.hidden = !b; if (!b) return; const q = b.getBoundingClientRect(), wide = q.width > q.height * 4, m = wide ? 4 : 9; this.ring.classList.toggle('wide', wide); this.ring.classList.toggle('tall', q.height > innerHeight * .4); Object.assign(this.ring.style, { left: `${q.left - m}px`, top: `${q.top - m}px`, width: `${q.width + m * 2}px`, height: `${q.height + m * 2}px` }) }
  /** The hand moves to the place, clicks, and starts again. */
  private point(m: Mouse | undefined, x: number, y: number) {
    const show = !!m && m !== 'keys' && m !== 'wheel'; this.hand.hidden = !show; if (!show) return; const still = matchMedia('(prefers-reduced-motion:reduce)').matches, t = still ? .7 : this.clock / 2.2 % 1, e = (k: number) => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k); let X = x, Y = y; const box = this.hand.firstElementChild as HTMLElement
    if (m === 'drag') { const k = e((t - .2) / .5), w = 190 * k, h = 120 * k; X = x - 95 + w; Y = y - 60 + h; Object.assign(box.style, { width: `${w}px`, height: `${h}px`, transform: `translate(${-w}px,${-h}px)`, opacity: t > .2 && t < .92 ? '1' : '0' }) } else { const k = 1 - e(t / .5); X = x - 130 * k; Y = y + 100 * k; box.style.opacity = '0' }
    this.hand.classList.toggle('press', m === 'drag' ? t > .2 && t < .8 : t > .55 && t < .72); this.hand.style.transform = `translate(${X}px,${Y}px)`; this.hand.style.opacity = t > .94 ? '0' : '1'
  }
  frame(dt: number) {
    const { W, r, hud } = this.c, i = this.now, c = { ...this.c, mem: this.mem }, s = STEPS[i]; this.clock += dt; if (i >= STEPS.length) return; this.el.hidden = !!hud.modal; if (hud.modal) { this.ring.hidden = this.arrow.hidden = this.hand.hidden = true; return }
    if (i < 0) { this.ring.hidden = this.arrow.hidden = this.hand.hidden = true; this.el.classList.remove('ok'); this.write(`<small>How to Play</small><h3>What do you want to learn?</h3><p>Play it from the start, or choose one part. You can skip anything.</p><ol class="parts">${PARTS.map((p, k) => `<li><button data-t="to${k}"><b>${p.name}</b><span>${p.text}</span></button></li>`).join('')}</ol><footer><b></b><button data-t="end">Skip tutorial</button></footer>`); return }
    if (this.begun !== i) { this.begun = i; s.begin?.(c); this.site = undefined; this.seen = 0 }
    // levels, training and building go faster here than in a real battle
    for (const b of W.s.blds) if (!b.team && b.q[0]) b.q[0].p = Math.min(.999, b.q[0].p + dt * .06)
    const ok = !s.tour && (this.wait > 0 || !!s.done?.(c)); if (ok) { this.wait += dt; if (this.wait > 1.1) { this.next(); return } } const head = `${QUIT}<small>${PARTS[s.part].name} · ${s.n + 1} of ${s.of}</small>`, last = s.part + 1 >= PARTS.length, foot = (l: string, k: string) => `<footer><b>${l}</b>${k}<button data-t="more">How this works</button><button data-t="part">${last ? 'Skip the rest' : 'Skip this part'}</button><button data-t="parts">All parts</button></footer>`
    if (s.tour) {
      const q = s.tour[Math.min(this.seen, s.tour.length - 1)], find = () => hud.el.querySelector<HTMLElement>(q.at); let b = find(); const key = `${i}.${this.seen}`; if (this.el.dataset.k !== key) { this.el.dataset.k = key; if (q.tab && !(b && q.tab === hud.list)) { hud.openList(q.tab); b = find() } b?.scrollIntoView({ block: 'nearest' }) }
      this.write(`${head}<h3>${q.name}</h3><div class="sight">${q.art ? hud.photo(q.art) : ''}<p>${q.text}</p></div><nav><button class="key" data-t="back" ${this.seen ? '' : 'disabled'}>Back</button><span>${this.seen + 1} of ${s.tour.length}</span><button class="key" data-t="on">Next</button></nav>${foot(s.title, '<button data-t="skip">Skip this list</button>')}`)
      this.el.classList.remove('ok'); this.arrow.hidden = this.hand.hidden = true; this.circle(b ?? undefined); return
    }
    this.write(`${head}<h3>${s.title}</h3><div class="sight">${s.mouse ? picture(s.mouse) : ''}<p>${lines(s.text)}</p></div>${foot(ok ? 'Done' : s.count?.(c) || (this.away ? 'Scroll the way the arrow points' : ''), '<button data-t="skip">Skip step</button>')}`); this.el.classList.toggle('ok', ok)
    const placing = document.body.dataset.mode === 'build', b = ok || placing ? undefined : s.at?.map(q => hud.el.querySelector<HTMLElement>(q)).find(q => q && q.offsetParent && !q.classList.contains('on')) ?? undefined; if (b && this.ring.hidden) b.scrollIntoView({ block: 'nearest' }); this.circle(b)
    if (placing && s.place && !this.site) { const t = W.tc(0); let far = 1e9; if (t) for (let a = 0; a < 12; a++) { const p = W.slide(s.place, t.x + Math.cos(a / 1.91) * 19, t.y + Math.sin(a / 1.91) * 17, 0, 0), [x, y] = r.toScreen(p.x, p.y), d = Math.hypot(x - innerWidth * .36, y - innerHeight * .56); if (p.ok && d < far) { far = d; this.site = { x: p.x, y: p.y } } } }
    const p = ok ? undefined : s.place ? placing ? s.spot?.(c) ?? this.site : undefined : s.spot?.(c); this.arrow.hidden = !p; if (!p) this.away = false; else { const [x, y] = r.toScreen(p.x, p.y, 3), { X, top, bottom } = this.room(x), Y = Math.max(top, Math.min(bottom, y)), away = X !== x || Y !== y; this.away = away; this.arrow.style.transform = `translate(${X}px,${Y}px) rotate(${away ? Math.atan2(y - Y, x - X) - Math.PI / 2 : 0}rad)` }
    if (b) { const q = b.getBoundingClientRect(); this.point(s.mouse === 'right' ? 'left' : s.mouse, q.left + q.width / 2, q.top + q.height / 2) } else if (p && !this.away) { const [x, y] = r.toScreen(p.x, p.y, 0); this.point(s.mouse, x, y) } else this.hand.hidden = true
  }
}
