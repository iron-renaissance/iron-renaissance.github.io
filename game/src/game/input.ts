/** Mouse, trackpad and keyboard control. Turns gestures into simulation commands. */
import { BUILDS, UNITS } from './data.ts'
import { BURROWS, HUBS, REACH, TURNS, isAngled } from './sim.ts'
import type { End, Piece, World } from './sim.ts'
import type { Renderer } from './render.ts'
import { prefs } from './store.ts'

/** What lies on the map, in a few words. */
export const FIND: Record<string, string> = { crate: 'Lost supplies: walk up to take 200 of what you have least', tent: 'Lost soldiers: walk up and three join you', lootcart: 'Wrecked wagon: walk up to take 100 wood and 50 gold', caravan: 'Tipped caravan: walk up to take 100 food and 100 gold', chest: 'Chest of coins: walk up to take 150 gold', well: 'Healing well: people beside it get better' }
export type Mode = null | { k: 'move' | 'amove' | 'patrol' | 'guard' | 'rally' | 'repair' | 'glide' | 'dig' } | { k: 'build'; t: string; rot: number; /** Where the next stretch of wall starts. */ from?: End } | { k: 'power'; id: string }
export type Build = Extract<Mode, { k: 'build' }>
export interface Host { world: World; r: Renderer; say(m: string, bad?: boolean): void; sound(k: string, who?: string): void; changed(): void; busy(): boolean; pause(): void; cmd(key: string): boolean; mode: Mode; form: string; edge: boolean }
export const FORMS = ['Box', 'Line', 'Column', 'Wedge', 'Loose']

export class Input {
  groups: number[][] = Array.from({ length: 10 }, () => []); mx = 0; my = 0; inside = false; private keys = new Set<string>(); private down: { x: number; y: number; b: number; drag: boolean; cx: number; cy: number; /** the second press of a double click: held and moved it pulls the map, a single press draws a selection box */ pull?: boolean } | null = null; private lastClick = { t: 0, id: 0 }; /** The last short click, and who was selected before it. */ private tap = { t: -1e9, x: 0, y: 0, had: [] as number[] }; private lastGroup = { n: -1, t: 0 }; private ghostKey = ''; private touch = new Map<number, [number, number]>(); private off = new AbortController(); private h: Host; private roll = { t: 0, side: false }; /** Some computers send their menu event after the button is let go: that is not a second order. */ private lastRight = -1e9
  constructor(h: Host, el: HTMLElement) {
    this.h = h
    const o = { signal: this.off.signal }, on = <K extends keyof HTMLElementEventMap>(k: K, f: (e: HTMLElementEventMap[K]) => void) => el.addEventListener(k, f, { ...o, passive: false })
    on('pointerdown', e => this.press(e)); on('contextmenu', e => { e.preventDefault(); if (performance.now() - this.lastRight > 600 && this.down?.b !== 2) this.right(e) }); on('wheel', e => this.wheel(e))
    addEventListener('pointermove', e => this.move(e), o); addEventListener('pointerup', e => this.release(e), o); addEventListener('pointercancel', () => { this.down = null; h.r.box = null; this.touch.clear() }, o); document.addEventListener('pointerleave', () => { this.inside = false }, o)
    addEventListener('keydown', e => this.key(e), o); addEventListener('keyup', e => this.keys.delete(e.code), o); addEventListener('blur', () => { this.keys.clear(); this.down = null; h.r.box = null }, o)
  }
  destroy() { this.off.abort() }
  get sel() { return [...this.h.r.selected] }
  units() { return this.sel.filter(i => this.h.world.uid.get(i)?.team === 0) }
  select(ids: number[], add = false) { const s = this.h.r.selected; if (!add) s.clear(); for (const i of ids) s.add(i); this.h.changed() }

  private press(e: PointerEvent) {
    if (this.h.busy()) return; (document.activeElement as HTMLElement | null)?.blur?.(); this.mx = e.clientX; this.my = e.clientY; if (e.pointerType === 'touch') { this.touch.set(e.pointerId, [e.clientX, e.clientY]); if (this.touch.size === 2) { this.down = null; this.h.r.box = null; return } }
    const b = e.button === 0 && e.ctrlKey ? 2 : e.button; if (b === 2) { this.down = { x: this.mx, y: this.my, b: 2, drag: false, cx: this.h.r.cam.x, cy: this.h.r.cam.y }; return }
    this.down = { x: this.mx, y: this.my, b, pull: b === 0 && !this.h.mode && performance.now() - this.tap.t < 380 && Math.hypot(this.mx - this.tap.x, this.my - this.tap.y) < 14, drag: false, cx: this.h.r.cam.x, cy: this.h.r.cam.y }
  }
  private move(e: PointerEvent) {
    this.inside = true; if (this.touch.has(e.pointerId) && this.touch.size === 2) { const a = [...this.touch.values()], d0 = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]), m0 = [(a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2]; this.touch.set(e.pointerId, [e.clientX, e.clientY]); const b = [...this.touch.values()], d1 = Math.hypot(b[0][0] - b[1][0], b[0][1] - b[1][1]), m1 = [(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2], r = this.h.r; r.zoom(d1 / Math.max(1, d0), m1[0], m1[1]); r.cam.x -= (m1[0] - m0[0]) / r.cam.z; r.cam.y -= (m1[1] - m0[1]) / r.cam.z; return }
    this.mx = e.clientX; this.my = e.clientY; const d = this.down; if (!d) return; if (Math.hypot(this.mx - d.x, this.my - d.y) > 6 && !d.drag) { d.drag = true; if (d.pull && this.tap.had.length) this.select(this.tap.had) } if (!d.drag) return // the first click let go of everybody: moving the view takes them back
    if (d.b > 0 || d.pull) { document.body.dataset.cursor = 'pull'; this.h.r.cam.x = d.cx - (this.mx - d.x) / this.h.r.cam.z; this.h.r.cam.y = d.cy - (this.my - d.y) / this.h.r.cam.z } else if (!this.h.mode) this.h.r.box = { x0: d.x, y0: d.y, x1: this.mx, y1: this.my }
  }
  private release(e: PointerEvent) {
    this.touch.delete(e.pointerId); const d = this.down, { r, world: W } = this.h; this.down = null; if (d?.b === 2) { this.lastRight = performance.now(); if (!d.drag) this.right(e); return } const box = r.box; r.box = null; if (!d || d.b !== 0 || this.h.busy()) return; const m = this.h.mode
    if (m) { this.useMode(d, e.shiftKey); return }
    this.tap = { t: d.drag || d.pull ? -1e9 : performance.now(), x: this.mx, y: this.my, had: [...r.selected] }; if (!box && d.drag) return
    if (box) { const add = e.shiftKey, x0 = Math.min(box.x0, box.x1), x1 = Math.max(box.x0, box.x1), y0 = Math.min(box.y0, box.y1), y1 = Math.max(box.y0, box.y1), in_ = W.s.units.filter(u => { if (u.team || u.in) return false; const [x, y] = r.toScreen(u.x, u.y, 1); return x > x0 && x < x1 && y > y0 && y < y1 }), folk = in_.some(u => u.t === 'villager'), army = in_.filter(u => u.t !== 'villager' && !(folk && u.t === 'king')); const pick = army.length ? army : folk ? in_.filter(u => u.t === 'villager') : in_; if (pick.length || !add) this.select(pick.map(u => u.id), add); if (pick.length) this.h.sound('click'); return }
    const id = r.pick(W, this.mx, this.my), u = W.uid.get(id), b = W.bid.get(id), now = performance.now(); if (u && !u.team && (now - this.lastClick.t < 380 && this.lastClick.id === id || e.altKey)) { this.select(W.s.units.filter(o => { if (o.team || o.in || o.t !== u.t) return false; const [x, y] = r.toScreen(o.x, o.y); return x > 0 && y > 0 && x < r.W && y < r.H }).map(o => o.id), e.shiftKey); this.lastClick.t = 0; return } this.lastClick = { t: now, id }
    if (u || b) { if (e.shiftKey && u && !u.team) { r.selected.has(id) ? r.selected.delete(id) : r.selected.add(id); this.h.changed() } else this.select([id]); this.h.sound('click') } else if (W.nodeId.has(id)) { const n = W.nodeId.get(id)!; if (!e.shiftKey) this.select([]); this.h.say(n.k === 'find' ? FIND[n.v] : `${n.k === 'beast' ? n.v[0].toUpperCase() + n.v.slice(1) : n.k === 'tree' ? 'Timber' : n.k[0].toUpperCase() + n.k.slice(1) + ' deposit'} · ${Math.ceil(n.amt)} left`) } else if (!e.shiftKey) this.select([])
  }
  private useMode(d: { x: number; y: number; drag: boolean }, shift: boolean) {
    const { r, world: W } = this.h, m = this.h.mode!, [x, y] = r.toWorld(this.mx, this.my), us = this.units()
    if (m.k === 'build') { this.raise(m, d.drag ? r.toWorld(d.x, d.y) : null, [x, y], shift); return }
    if (m.k === 'move') W.moveGroup(us, x, y, 'move', this.h.form, shift); if (m.k === 'amove') { const id = r.pick(W, this.mx, this.my), t = W.uid.get(id) ?? W.bid.get(id); if (t && t.team === 1) W.order(us, { k: 'attack', id }, shift); else W.moveGroup(us, x, y, 'amove', this.h.form, shift) } if (m.k === 'patrol') for (const i of us) { const u = W.uid.get(i)!; W.order([i], { k: 'patrol', x, y, x2: u.x, y2: u.y }, shift) }
    if (m.k === 'guard') { const id = r.pick(W, this.mx, this.my), b = W.bid.get(id), own = b && !b.team && !b.ruin ? b : undefined, n = W.guard(us, x, y, own?.id, this.h.form, shift); this.h.say(n ? own ? `Guarding the ${BUILDS[own.t].name}` : 'Guarding this place' : 'Only soldiers can guard', !n) }
    if (m.k === 'rally') { const id = r.pick(W, this.mx, this.my); for (const i of this.sel) W.rally(i, x, y, W.nodeId.has(id) || W.bid.get(id)?.t === 'farm' ? id : undefined) } if (m.k === 'repair') { const id = r.pick(W, this.mx, this.my), b = W.bid.get(id); if (b && !b.team || W.mendable(id)) W.order(us, { k: 'build', id }, shift); else { this.h.say('Choose a damaged building or machine', true); return } }
    if (m.k === 'dig') { const why = W.dig([...this.sel].find(i => BURROWS.includes(W.bid.get(i)?.t ?? '')) ?? 0, x, y); if (why) { this.h.say(why, true); this.h.sound('error'); return } this.h.say('Digging started') }
    if (m.k === 'glide' && !W.launchGlider(x, y)) this.h.say('Glider not ready', true); if (m.k === 'power') W.power(m.id, x, y); this.mark(x, y, m.k === 'amove' || m.k === 'power' ? 0xff5a3c : 0x9dff7a); this.h.sound('order'); if (!shift) this.setMode(null)
  }
  setMode(m: Mode) { this.h.mode = m; this.ghostKey = ''; if (!m || m.k !== 'build') { this.h.r.showGhost([]); this.tag.hidden = true }; document.body.dataset.mode = m?.k ?? ''; this.h.changed() }
  private mark(x: number, y: number, c: number) { this.h.r.markers.push({ x, y, t: 0, c }) }

  /** Right-click does the sensible thing for whatever is under the pointer. */
  private right(e: MouseEvent) {
    if (this.h.busy()) return; if (this.h.mode) { this.setMode(null); return } this.mx = e.clientX; this.my = e.clientY; const [x, y] = this.h.r.toWorld(this.mx, this.my); this.smart(x, y, this.h.r.pick(this.h.world, this.mx, this.my), e.shiftKey)
  }
  smart(x: number, y: number, id: number, q: boolean) {
    const W = this.h.world, us = this.units(), t = W.uid.get(id), b = W.bid.get(id), n0 = W.nodeId.get(id), n = n0?.k === 'find' ? undefined : n0, vill = us.filter(i => W.uid.get(i)!.t === 'villager'), army = us.filter(i => W.uid.get(i)!.t !== 'villager')
    if (!us.length) { const own = this.sel.map(i => W.bid.get(i)).filter(o => o && !o.team && BUILDS[o.t].trains); if (own.length) { for (const o of own) W.rally(o!.id, x, y, n || b?.t === 'farm' || b?.node ? id : undefined); this.mark(x, y, 0xffe08a); this.h.sound('order') } return } this.h.sound('order')
    // King Hunt: a plain right click takes the King alive. Attack (A) and a click still kills him. A decoy gives nothing away
    if (t?.team === 1 && (t.t === 'king' || t.t === 'decoy') && W.s.setup.mode === 'King Hunt') { if (t.bound === undefined) W.moveGroup(us, t.x, t.y, 'amove', this.h.form, q); this.mark(t.x, t.y, 0xffd257); return }
    if (b?.t === 'fort' && b.ruin) { const go = us.filter(i => W.canEnter(W.uid.get(i)!, id)); if (go.length) { W.order(go, { k: 'enter', id }, q); this.mark(b.x, b.y, 0x7fd0ff); return } }
    if (t?.team === 1 || b?.team === 1 && !b.ruin) { W.order(us, { k: 'attack', id }, q); this.mark(t?.x ?? b!.x, t?.y ?? b!.y, 0xff5a3c); return }
    if (n?.k === 'beast' && !n.dead) { const go = army.filter(i => W.canHunt(W.uid.get(i)!)); if (go.length) { W.order(go, { k: 'hunt', id }, q); this.mark(n.x, n.y, 0xff5a3c); if (!vill.length) { const rest = army.filter(i => !go.includes(i)); if (rest.length) W.moveGroup(rest, x, y, 'move', this.h.form, q); return } } }
    if (vill.length && (n || b && !b.team && (b.p < 1 || b.hp < b.max - 1 || b.t === 'farm' || b.node))) { if (n || b!.p >= 1 && b!.hp >= b!.max - 1) W.order(vill, { k: 'gather', id }, q); else W.order(vill, { k: 'build', id }, q); this.mark(n?.x ?? b!.x, n?.y ?? b!.y, 0xffe08a); { const rest = n?.k === 'beast' && !n.dead ? army.filter(i => !W.canHunt(W.uid.get(i)!)) : army; if (rest.length) W.moveGroup(rest, x, y, 'move', this.h.form, q) } return }
    if (vill.length && W.mendable(id)) { W.order(vill, { k: 'build', id }, q); this.mark(t!.x, t!.y, 0xffe08a); if (army.length) W.moveGroup(army, x, y, 'move', this.h.form, q); return }
    const host = t && !t.team && W.holdOf(id) ? id : b && !b.team && W.holdOf(id) ? id : 0; if (host) { const go = us.filter(i => i !== host && W.canEnter(W.uid.get(i)!, host)); if (go.length) { W.order(go, { k: 'enter', id: host }, q); this.mark(t?.x ?? b!.x, t?.y ?? b!.y, 0x7fd0ff); return } }
    W.moveGroup(us, x, y, 'move', this.h.form, q); this.mark(x, y, 0x9dff7a)
  }
  private wheel(e: WheelEvent) { e.preventDefault(); if (this.h.busy()) return; const r = this.h.r; if (e.ctrlKey) { r.zoom(Math.exp(-e.deltaY * .011), e.clientX, e.clientY); return } // a wheel turns in clicks: big round steps, or on a Mac multiples of 4.000244. Fingers glide in small whole steps
    const dy = Math.abs(e.deltaY), clicks = dy / 4.000244, wheel = e.deltaMode === 1 || e.deltaX === 0 && (dy >= 80 && dy % 20 < .01 || dy % 1 > 0 && Math.abs(clicks - Math.round(clicks)) < .002), now = performance.now(), g = this.roll
    if (now - g.t > 180) g.side = Math.abs(e.deltaX) > dy * 1.3; g.t = now // a swipe keeps doing what it started as
    if (wheel) r.zoom(e.deltaY > 0 ? .88 : 1.136, e.clientX, e.clientY); else if (g.side || prefs.swipe) { r.cam.x += e.deltaX / r.cam.z; r.cam.y += e.deltaY / r.cam.z } else r.zoom(Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * .0035), e.clientX, e.clientY)
  }

  private key(e: KeyboardEvent) {
    const h = this.h, W = h.world, t = e.target as HTMLElement; if (/INPUT|SELECT|TEXTAREA/.test(t.tagName)) return; if (e.code === 'Space') { e.preventDefault(); if (t instanceof HTMLButtonElement) t.blur(); if (!e.repeat) h.pause(); return } if (h.busy()) { if (e.code === 'Escape') h.cmd('Escape'); return } this.keys.add(e.code)
    const dg = /^Digit(\d)$/.exec(e.code); if (dg) { const n = +dg[1]; if (e.ctrlKey || e.altKey || e.shiftKey || e.metaKey) { e.preventDefault(); this.groups[n] = this.sel.filter(i => W.uid.get(i)?.team === 0 || W.bid.get(i)?.team === 0); h.say(`Group ${n} assigned · ${this.groups[n].length}`) } else { const g = this.groups[n] = this.groups[n].filter(i => W.uid.has(i) || W.bid.has(i)); if (g.length) { this.select(g); const now = performance.now(); if (this.lastGroup.n === n && now - this.lastGroup.t < 420) { const u = W.uid.get(g[0]) ?? W.bid.get(g[0])!; h.r.look(u.x, u.y) } this.lastGroup = { n, t: now } } } h.changed(); return }
    if (e.ctrlKey || e.metaKey || e.altKey) return; const c = e.code
    if (c === 'Escape') { if (h.mode) this.setMode(null); else if (!h.cmd('Escape')) { if (h.r.selected.size) this.select([]); else h.cmd('Menu') } return } if (c.startsWith('Arrow') || c === 'Equal' || c === 'Minus') { if (!(t instanceof HTMLButtonElement)) e.preventDefault(); return }
    if (c === 'Backquote') { e.preventDefault(); h.cmd('Admin'); return }
    if (c === 'Home') { const b = W.tc(0); if (b) { this.select([b.id]); h.r.look(b.x, b.y) } return } if (c === 'KeyK' && !h.mode) { const k = W.king(0); if (k) { this.select([k.id]); h.r.look(k.x, k.y) } return } if (c === 'Period') { this.idle(); return } if (c === 'KeyR' && h.mode?.k === 'build') { h.mode.rot = isAngled(h.mode.t) ? (h.mode.rot + 2) % TURNS : h.mode.rot ^ 1; this.ghostKey = ''; return } if (c === 'Delete' || c === 'Backspace') { for (const i of this.sel) W.demolish(i); return }
    if (/^Key[A-Z]$/.test(c)) h.cmd(c.slice(3))
  }
  /** Price tag that follows the pointer while something is being placed. */
  private tag = Object.assign(document.createElement('div'), { className: 'bill', hidden: true })
  private bill(m: Build, p: { list: Piece[]; far?: number }) {
    const c: Record<string, number> = {}, good = p.list.filter(q => q.ok), wall = good.filter(q => BUILDS[q.t].line).length; for (const q of good) for (const [r, n] of Object.entries(BUILDS[q.t].cost)) c[r] = (c[r] ?? 0) + n!
    const why = p.list.find(q => !q.ok)?.why ?? '', cost = Object.entries(c).map(([r, n]) => `${n} ${r}`).join(' · '), far = p.far && p.far > REACH + 3 ? `Too far for a wall: ${Math.round(p.far)} of ${REACH} m` : '', what = wall ? `${wall * 4} m of ${BUILDS[good.find(q => BUILDS[q.t].line)!.t].name.toLowerCase()}` : ''
    const html = [what && `<b>${what}</b>`, cost && `<span>${cost}</span>`, (far || why) && `<i>${far || why}</i>`].filter(Boolean).join(''); if (this.tag.innerHTML !== html) this.tag.innerHTML = html; if (!this.tag.isConnected) document.querySelector('#hud')?.append(this.tag); this.tag.hidden = !html; void m
    this.tag.style.transform = `translate(${Math.min(innerWidth - 240, this.mx + 20)}px,${Math.min(innerHeight - 90, this.my + 22)}px)`
  }
  private ic = 0
  idle() { const v = this.h.world.s.units.filter(u => !u.team && u.t === 'villager' && !u.o && !u.in); if (!v.length) { this.h.say('No idle villagers'); return } const u = v[this.ic++ % v.length]; this.select([u.id]); this.h.r.look(u.x, u.y) }
  /** What a click would build right now. Lines of wall run from the last end, or from where the drag began. A tower placed after another tower brings its wall along. */
  private plan(m: Build, a: [number, number] | null, b: [number, number]): { list: Piece[]; to?: End; far?: number } {
    const W = this.h.world, d = BUILDS[m.t], one = (): Piece => { const p = W.slide(m.t, b[0], b[1], m.rot, 0); return { t: m.t, x: p.x, y: p.y, rot: p.rot ?? m.rot, ok: p.ok && W.can(0, d.cost), why: p.why || (W.can(0, d.cost) ? '' : 'Not enough resources') } }
    if (d.line) { const from = a ? W.anchor(a[0], a[1]) : m.from; if (!from) return { list: [one()] }; const to = W.anchor(b[0], b[1]); return { list: W.span(m.t, from, to.id === from.id && to.id ? { x: b[0], y: b[1] } : to), to } }
    if (HUBS.includes(m.t) && m.from) {
      const near = W.anchor(b[0], b[1], 0, 1.2), kind = W.wallKind(); if (near.id === m.from.id && near.id) return { list: [], to: near }
      const join = near.id !== undefined, q = one(), to: End = join ? near : { x: q.x, y: q.y, size: BUILDS[m.t].w }, far = Math.hypot(to.x - m.from.x, to.y - m.from.y); if (far > REACH + 3) return { list: join ? [] : [q], to, far }
      return { list: [...(join ? [] : [q]), ...W.span(kind, m.from, to)], to, far }
    }
    return { list: [one()] }
  }
  private raise(m: Build, a: [number, number] | null, b: [number, number], shift: boolean) {
    const W = this.h.world, us = this.units(), line = BUILDS[m.t].line, hub = HUBS.includes(m.t); this.ghostKey = ''
    if (line && !a && !m.from) { m.from = W.anchor(b[0], b[1]); this.h.sound('click'); this.h.say('Now click where the wall should end'); return }
    const p = this.plan(m, a, b); let n = 0, why = '', last = 0
    for (const q of p.list) { if (!q.ok) { why ||= q.why; if (q.why === 'Not enough resources') break; if (hub && q === p.list[0] && q.t === m.t) break; continue } const o = W.build(q.t, q.x, q.y, q.rot, us, n > 0 || shift); if (o) { n++; if (q.t === m.t && hub) last = o.id } else why ||= W.can(0, BUILDS[q.t].cost) ? W.place(q.t, q.x, q.y, q.rot, 0).why : 'Not enough resources' }
    if (n) this.h.sound('place'); if (why && !(n && why === 'Already built')) { this.h.say(why, true); this.h.sound('error') }
    if (line) { if (n) { const e = p.list.filter(q => q.ok).at(-1)!, c = Math.cos(e.rot * Math.PI / TURNS) * 2, s = Math.sin(e.rot * Math.PI / TURNS) * 2, o = a ? W.anchor(a[0], a[1]) : m.from!, k = (e.x - o.x) * c + (e.y - o.y) * s < 0 ? -1 : 1; m.from = p.to?.id ? p.to : { x: e.x + c * k, y: e.y + s * k } } return }
    if (hub) { if (last) { const t = W.bid.get(last)!; if (!m.from) this.h.say('Move to the next corner and click: a wall joins the towers. Right-click to finish.'); m.from = { x: t.x, y: t.y, id: t.id } } else if (n && p.to?.id) m.from = p.to; return }
    if (n && !shift) this.setMode(null)
  }
  frame(dt: number) {
    const h = this.h, r = h.r, sp = 900 * dt / Math.max(.5, r.cam.z), K = this.keys; if (h.busy()) { r.hover = 0; return } if (K.has('ArrowLeft')) r.cam.x -= sp; if (K.has('ArrowRight')) r.cam.x += sp; if (K.has('ArrowUp')) r.cam.y -= sp; if (K.has('ArrowDown')) r.cam.y += sp; if (K.has('Equal')) r.zoom(1 + dt * 1.6); if (K.has('Minus')) r.zoom(1 - dt * 1.6)
    const over = document.elementFromPoint(this.mx, this.my) === r.app.canvas
    if (h.edge && this.inside && !(this.down?.drag && !r.box && !h.mode) && document.hasFocus()) { const n = over ? 16 : 5; if (this.mx < n) r.cam.x -= sp; if (this.mx > innerWidth - n - 1) r.cam.x += sp; if (this.my < n) r.cam.y -= sp; if (this.my > innerHeight - n - 1) r.cam.y += sp }
    r.hover = over && !this.down?.drag ? r.pick(h.world, this.mx, this.my) : 0; const m = h.mode, t = h.world.uid.get(r.hover) ?? h.world.bid.get(r.hover); if (!(this.down?.drag && !r.box && (this.down.b > 0 || !h.mode))) document.body.dataset.cursor = m ? 'aim' : (t?.team === 1 || (q => q?.k === 'beast' && !q.dead)(h.world.nodeId.get(r.hover))) && this.units().length ? 'attack' : ''
    if (m?.k === 'build') { const b = r.toWorld(this.mx, this.my), a = this.down?.drag ? r.toWorld(this.down.x, this.down.y) : null, key = `${m.t}${m.rot}${Math.round(b[0] * 2)},${Math.round(b[1] * 2)}${a?.join()}${m.from?.x},${m.from?.y},${h.world.s.tick >> 3}`; if (key !== this.ghostKey) {
      this.ghostKey = key; if (m.from?.id && !h.world.bid.has(m.from.id)) m.from = undefined; const p = over ? this.plan(m, a, b) : { list: [] }, start = a ? h.world.anchor(a[0], a[1]) : m.from; r.showGhost(p.list, start && (BUILDS[m.t].line || HUBS.includes(m.t)) ? { ...start, reach: REACH } : undefined, over && !isAngled(m.t) && !BUILDS[m.t].needs ? h.world.keeps(b[0], b[1], 0) : []); this.bill(m, p)
    } } else this.tag.hidden = true
    void UNITS
  }
}
