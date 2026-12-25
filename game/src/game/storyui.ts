/** What a story mission shows on the battlefield: goals, the clock, who is speaking, hints and the last page. */
import type { UiArt } from './ui.ts'
import type { World } from './sim.ts'
import { icon } from './icons.ts'
import { clock } from './store.ts'

/** Painted portraits, cut from the pictures in art/incoming/story. */
const FACE: Record<string, string> = { Henry: 'art/story/henry.webp', Alice: 'art/story/alice.webp', Edmund: 'art/story/edmund.webp', Roland: 'art/story/roland.webp', Aldric: 'art/kings/sun-face.webp' }, TITLE: Record<string, string> = { Henry: 'King Henry', Aldric: 'King Aldric', Edmund: 'Edmund the miller' }
interface Host { world: World; sound(k: string, who?: string): void }

/** One of the sixteen painted story icons. */
export const pic = (n: string) => `<img class="sic" src="art/story/icon-${n}.webp" alt="" draggable="false">`
export class StoryHud {
  private clock = document.createElement('div'); private queue: { who: string; text: string }[] = []; private show = 0; private wait = 0; private book = false; private h: Host; private art: UiArt; private goals: HTMLElement; private box: HTMLElement
  constructor(h: Host, art: UiArt, hud: HTMLElement, goals: HTMLElement, box: HTMLElement) {
    this.h = h; this.art = art; this.goals = goals; this.box = box; this.clock.className = 'panel sclock'; this.clock.setAttribute('role', 'timer'); hud.append(this.clock); hud.classList.add('story'); hud.classList.toggle('townless', !h.world.s.story!.town); box.classList.add('speech')
  }
  static face(art: UiArt, who: string) { return FACE[who] ? `<img src="${FACE[who]}" alt="" draggable="false">` : art.img_('p.villager.azure') }
  say(who: string, text: string) { this.queue.push({ who, text }) }
  hint() { const s = this.h.world.s.story!, m = this.h.world.stage!.m; s.hints = Math.min(m.hints.length, s.hints + 1); this.book = true; this.draw() }
  log() { this.book = !this.book; this.draw() }
  /** Speech waits while people are fighting, but never for long. */
  frame(dt: number, fighting: boolean, hidden: boolean) {
    const s = this.h.world.s.story!; if (this.show > 0 && (this.show -= dt) <= 0) this.box.hidden = true
    if (this.queue.length) this.wait += dt; if (this.show <= 0 && this.queue.length && dt && (!fighting || this.wait > 9)) { const q = this.queue.shift()!; this.wait = 0; this.show = 5 + Math.max(0, q.text.length - 60) * .035; this.box.innerHTML = `${StoryHud.face(this.art, q.who)}<div><strong>${TITLE[q.who] ?? q.who}</strong><p>${q.text}</p></div>`; this.box.dataset.m = ''; this.box.hidden = false; this.h.sound('page') } if (hidden) this.box.hidden = true
    const c = s.clock, left = c ? Math.max(0, c.end - this.h.world.s.time) : 0, html = c ? `${pic('sunrise')}<small>${c.label} in</small><b>${clock(left).replace(/^0/, '')}</b>` : ''; this.clock.hidden = !c; if (this.clock.innerHTML !== html) this.clock.innerHTML = html; this.clock.classList.toggle('late', left < 60); this.draw()
  }
  private draw() {
    const s = this.h.world.s.story!, m = this.h.world.stage!.m, row = (g: typeof s.goals[number]) => `<p class="now${g.done ? ' done' : ''}${g.extra ? ' more' : ''}">${icon(g.done ? 'check' : g.extra ? 'scroll' : 'royal')}<span>${g.text}${g.note ? ` <em>${g.note}</em>` : ''}</span></p>`
    const html = `<h3>${m.name}</h3>${[...s.goals].sort((a, b) => +!!a.extra - +!!b.extra).map(row).join('')}${m.hints.slice(0, s.hints).map(t => `<p class="now clue">“${t}”</p>`).join('')}<div class="tools">${s.hints < m.hints.length ? `<button data-a="hint">${pic('hint')}${s.hints ? 'Clearer hint' : 'Hint'}</button>` : ''}<button data-a="talk" aria-expanded="${this.book}">${pic('feather')}${this.book ? 'Close' : 'Who said what'}</button></div>${this.book ? `<div class="said">${s.said.slice(-6).map(q => `<p><b>${TITLE[q.who] ?? q.who}</b> ${q.text}</p>`).join('')}</div>` : ''}`
    if (this.goals.dataset.k !== html) { this.goals.dataset.k = html; this.goals.innerHTML = html }
  }
}
export const medalRow = (names: [string, string, string], got?: [boolean, boolean, boolean]) => `<div class="medals" role="list" aria-label="Medals">${(['Bronze', 'Silver', 'Gold'] as const).map((k, i) => `<div role="listitem" class="medal ${k.toLowerCase()}${got ? got[i] ? ' got' : ' miss' : ''}">${pic('medal')}<b>${k}</b><span>${names[i]}</span></div>`).join('')}</div>`
/** The last page of a mission. */
export function storyEnd(W: World, art: UiArt, checkpoint: boolean) {
  const s = W.s.story!, m = W.stage!.m, w = W.s.over!
  return w.win ? `<small>${m.place} · ${W.s.setup.difficulty} · ${clock(W.s.time)}</small><h1>${m.name}</h1><div class="word">${StoryHud.face(art, 'Henry')}<div><strong>King Henry</strong><p>“Is there soup on this boat?”</p></div></div>${medalRow(m.medals, s.medals)}<div class="leaf"><b>A page from the notebook: ${m.page.name}</b><p>${m.page.text}</p></div><div class="pair"><button class="key" data-a="restart">Play again</button><button class="key" data-a="chapter">Story map</button></div>`
    : `<small>${m.place} · ${W.s.setup.difficulty}</small><h1>Not This Time</h1><p>${w.why}</p>${checkpoint ? '<button class="key" data-a="checkpoint">Try again from the river</button>' : ''}<div class="pair"><button class="key" data-a="restart">From the start</button><button class="key" data-a="chapter">Story map</button></div>`
}
