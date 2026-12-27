/** The build list on the right: every building, soldier, machine, ship and flyer, grouped by what makes it. */
import { BUILDS, RES, ROLE, TECHS, UNITS, roleOf, type BuildDef, type Cost } from './data.ts'
import { icon } from './icons.ts'
import type { World } from './sim.ts'

export interface SideBtn { act: string; label: string; cost?: Cost; time?: number; desc: string; no: string; lock: number; role?: [string, string]; stat?: string; gives: string }
interface Host { world: World; mode: { k: string; t?: string } | null }
const TABS = [['build', 'house', 'Buildings'], ['army', 'sword', 'Soldiers'], ['machine', 'cannon', 'Machines'], ['ship', 'ship', 'Ships'], ['air', 'glide', 'Flyers']] as const
type Tab = typeof TABS[number][0]
const CATS: [BuildDef['cat'], string][] = [['economy', 'Economy'], ['military', 'Military'], ['defence', 'Defence'], ['royal', 'Royal'], ['invention', 'Invention']]
const kind = (t: string): Tab => { const u = UNITS[t]; return u.naval ? 'ship' : u.fly ? 'air' : u.engine ? 'machine' : 'army' }
const plans = Object.keys(BUILDS).filter(k => k !== 'tc' && k !== 'tunnelexit' && k !== 'fort'), makers = Object.keys(BUILDS).filter(k => BUILDS[k].trains?.length)
const nameOf = (k: string) => k === 'tc' ? 'Town hall' : BUILDS[k].name

export class Sidebar {
  el = document.createElement('aside'); private tab: Tab = 'build'; private shut = false; private sig = ''; private wait = 0; private top = false; private body = document.createElement('div')
  constructor(private h: Host, private art: { url(k: string): string; img_(k: string, c?: string): string }, private bstat: (b: BuildDef) => string, private ustat: (u: typeof UNITS[string]) => string) {
    this.el.className = 'panel side'; this.el.setAttribute('aria-label', 'Build list'); this.body.className = 'plans'
  }
  /** The list that is open, or nothing. */ get now() { return this.shut ? '' : this.tab as string }
  open(t: string) { if (t === 'fold') this.shut = !this.shut; else { this.tab = t as Tab; this.shut = false; this.body.scrollTop = 0; this.top = true } this.sig = ''; this.wait = 0; this.frame(0) }
  private own(t: string) { return this.h.world.s.blds.filter(b => !b.team && !b.ruin && b.t === t) }
  private ready(t: string) { return this.own(t).some(b => b.p >= 1) }
  /** Workshops of a kind that can take an order, the least busy first. */
  makers(u: string) { return this.h.world.s.blds.filter(b => !b.team && !b.ruin && b.p >= 1 && BUILDS[b.t].trains?.includes(u)).sort((a, b) => a.q.length - b.q.length) }
  private lack(c: Cost) { const r = this.h.world.s.teams[0].res, m = RES.filter(k => (c[k] ?? 0) > r[k]); return m.length ? 'Not enough ' + m.join(', ') : '' }
  info(act: string): SideBtn | undefined {
    const [k, t] = act.split(':'), W = this.h.world, tier = W.s.teams[0].tier
    if (k === 'site' && BUILDS[t]) {
      const b = BUILDS[t], men = (b.trains ?? []).filter(q => this.h.world.knows(q)).map(q => `<span class="${UNITS[q].tier > tier ? 'far' : ''}">${icon(roleOf(q)[0])}${UNITS[q].name}${UNITS[q].tier > tier ? ` <i>Lv ${UNITS[q].tier}</i>` : ''}</span>`).join(''), arts = (b.research ?? []).map(q => `<span>${icon(q)}${TECHS[q].name}</span>`).join('')
      return { act, label: b.name, cost: b.cost, time: b.time, desc: b.desc, no: W.locked(t, 0) || this.lack(b.cost), lock: b.tier > tier ? b.tier : 0, role: ROLE[t], stat: this.bstat(b), gives: (men ? `<h4>Unlocks these people and machines</h4><div>${men}</div>` : '') + (arts ? `<h4>Unlocks these upgrades</h4><div>${arts}</div>` : '') }
    }
    if (k === 'muster' && UNITS[t]) {
      const u = UNITS[t], at = makers.filter(m => BUILDS[m].trains!.includes(t)), have = at.some(m => this.ready(m)), up = at.some(m => this.own(m).length)
      return { act, label: u.name, cost: u.cost, time: u.time, desc: u.desc + ' Shift for five. Right-click to cancel one.', no: u.tier > tier ? `Unlocks at level ${u.tier}` : !have ? up ? `${nameOf(at[0])} is still being built` : `Needs ${at.map(nameOf).join(' or ')}` : this.lack(u.cost), lock: u.tier > tier ? u.tier : 0, role: roleOf(t), stat: this.ustat(u), gives: `<h4>Made at</h4><div>${at.map(m => `<span class="${this.ready(m) ? '' : 'far'}">${icon(ROLE[m][0])}${nameOf(m)}${this.ready(m) ? '' : ' <i>not built</i>'}</span>`).join('')}</div>` }
    }
  }
  private card(act: string, art: string, role: string, name: string, short: string) { return `<button data-a="${act}" aria-label="${act[0] === 's' ? 'Site' : 'Recruit'}: ${name}"><span class="pic">${this.art.url(art) ? this.art.img_(art) : icon(role)}</span><small>${name}</small><i class="fill"></i><b></b><u>${short}</u></button>` }
  frame(dt: number) {
    this.wait -= dt; if (this.wait > 0) return; this.wait = .25; const W = this.h.world, tier = W.s.teams[0].tier, live = makers.filter(m => this.ready(m)), sig = this.tab + this.shut + tier + live.join()
    if (sig !== this.sig) {
      this.sig = sig; const y = this.body.scrollTop; this.el.classList.toggle('shut', this.shut)
      this.el.innerHTML = `<nav class="tabs">${TABS.map(([k, i, n]) => `<button data-a="tab:${k}" class="${k === this.tab && !this.shut ? 'on' : ''}" title="${n}" aria-label="${n} list" aria-pressed="${k === this.tab}">${icon(i)}</button>`).join('')}<button data-a="tab:fold" title="${this.shut ? 'Show' : 'Hide'} the build list" aria-label="${this.shut ? 'Show' : 'Hide'} the build list">${icon(this.shut ? 'back' : 'close')}</button></nav>`
      if (!this.shut) {
        const img = (k: string) => 'b.' + (k === 'house' ? tier >= 3 ? 'house3' : 'house1' : k)
        this.body.innerHTML = this.tab === 'build' ? CATS.map(([c, n]) => `<h3>${n}</h3><div class="grid">${plans.filter(k => BUILDS[k].cat === c).sort((a, b) => BUILDS[a].tier - BUILDS[b].tier).map(k => this.card('site:' + k, img(k), ROLE[k][0], this.h.world.built(0, k).name, BUILDS[k].tier > tier ? `${icon('lock')}Level ${BUILDS[k].tier}` : '')).join('')}</div>`).join('')
          : makers.map(m => { const l = BUILDS[m].trains!.filter(t => this.h.world.knows(t) && kind(t) === this.tab && (m !== 'tc' || t === 'villager')).sort((a, b) => UNITS[a].tier - UNITS[b].tier); if (!l.length) return ''; const up = live.includes(m); return `<h3 class="${up ? 'up' : ''}">${icon(up ? 'check' : 'lock')}${nameOf(m)}${up ? '' : BUILDS[m].tier > tier ? `<em>Level ${BUILDS[m].tier}</em>` : `<button data-a="site:${m}">Build it</button>`}</h3><div class="grid">${l.map(t => this.card('muster:' + t, `p.${this.h.world.kind(0, t)}.azure`, roleOf(this.h.world.kind(0, t))[0], UNITS[this.h.world.kind(0, t)].name, UNITS[t].tier > tier ? `${icon('lock')}Level ${UNITS[t].tier}` : up ? '' : `${icon('lock')}`)).join('')}</div>` }).join('')
        this.el.append(this.body); this.body.scrollTop = this.top ? 0 : y; this.top = false
      }
    }
    if (this.shut) return
    for (const e of this.body.querySelectorAll<HTMLElement>('.grid button')) {
      const act = e.dataset.a!, [k, t] = act.split(':'), q = this.info(act)!, fill = e.querySelector<HTMLElement>('.fill')!, b = e.querySelector('b')!; let p = 0, n = ''
      if (k === 'site') { const o = this.own(t), s = o.filter(x => x.p < 1); p = s.length ? Math.max(...s.map(x => x.p)) : 0; n = o.length ? String(o.length) : ''; e.classList.toggle('on', this.h.mode?.k === 'build' && this.h.mode.t === t) }
      else { let c = 0; for (const m of this.makers(t)) for (const [i, x] of m.q.entries()) if (x.t === t && x.k === 'unit') { c++; if (!i) p = Math.max(p, x.p) } n = c ? String(c) : ''; e.classList.toggle('on', c > 0) }
      const cls = q.lock || /^Needs|still/.test(q.no) ? 'locked' : q.no ? 'poor' : ''; e.classList.toggle('locked', cls === 'locked'); e.classList.toggle('poor', cls === 'poor'); e.setAttribute('aria-disabled', String(!!q.no)); fill.style.height = `${p * 100}%`; fill.hidden = !p; if (b.textContent !== n) b.textContent = n
    }
  }
}
