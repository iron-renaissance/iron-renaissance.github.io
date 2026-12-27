import { skyAt } from './game/weather.ts'
import { afresh, depart } from './game/trek.ts'
import { TRICKS } from './game/lords.ts'
import { together, type Meet } from './game/friend.ts'
import './hud.css'
import { MAPS, rate, READY, RES, UNITS } from './game/data.ts'
import { Sound, shotSound } from './game/audio.ts'
import { Input } from './game/input.ts'
import type { Host, Mode } from './game/input.ts'
import { Renderer } from './game/render.ts'
import { DT, World, XP } from './game/sim.ts'
import type { Ev, MapData, Setup } from './game/sim.ts'
import { graph, Hud, lastPage, UiArt } from './game/ui.ts'
import { MISSIONS } from './game/story.ts'
import { newcomer, addRecord, addStory, addXp, dropCheck, readCheck, writeCheck, clock, level, xp, dropSave, keep, prefs, title, writeSave, winDay, award, dailies } from './game/store.ts'
import type { Save } from './game/store.ts'
import { KINGDOMS } from './game/rivals.ts'
import { Menu } from './menu.ts'
import { challenge, today } from './game/daily.ts'
import { medal } from './menu.ts'
import { Tutorial } from './game/tutorial.ts'
import './theme.css'

const SPEED: Record<string, number> = { Slow: .7, Normal: 1, Fast: 1.6, Faster: 2.4 }
/** Map files by name, read before the menu starts: it hides some maps for a moment, and a saved battle must open even then. */
const MAPFILE = Object.fromEntries(Object.entries(MAPS).map(([n, m]) => [n, m.file]))
const LESSONS = (): Setup => ({ mode: 'Survival', map: READY[0], difficulty: 'Easy', supply: 'Standard', seed: 7, tutorial: true }), fresh = newcomer()
const stage = document.querySelector<HTMLElement>('#stage')!, art = new UiArt(), sound = new Sound(); let renderer: Renderer | null = null, battle: Battle | null = null
const menu = new Menu(document.querySelector('#menu')!, art, () => void start(null), s => void start(s), () => void start(null, LESSONS()), () => void quickly(), (mission, difficulty) => { dropCheck(); void start(null, { mode: 'Story', mission, map: MISSIONS[mission].map, difficulty, supply: 'Standard', seed: Date.now() % 1e9, open: true }) }); const levels = () => { sound.volume = prefs.volume; sound.music = prefs.music; sound.levels(); if (renderer) renderer.motion = prefs.motion && !matchMedia('(prefers-reduced-motion:reduce)').matches; if (battle) battle.edge = prefs.edge }
menu.ondaily = () => void start(null, { ...challenge(today()).setup, skill: prefs.skill })
menu.onmeet = m => { m.onstart = s => void start(null, s, m) }
menu.onsound = () => { sound.wake(); sound.play('click') }; menu.onprefs = levels; levels(); addEventListener('pointerdown', () => sound.wake()); addEventListener('keydown', () => sound.wake())

/** Opens the admin panel (` or Battle Menu, Admin). Only a convenience lock: anyone reading the page can find it. */
const ADMIN_CODE = '0'; let unlocked = false
class Battle implements Host {
  mode: Mode = null; form = 'Box'; edge = prefs.edge; paused = false; speed = prefs.speed; input: Input; hud: Hud; private acc = 0; private last = performance.now(); private raf = 0; private auto = 60; private ended = false; private war = 0; coach: Tutorial | null = null; steps = 0; simMs: number[] = []
  constructor(public world: World, public r: Renderer, save: Save | null, public friend: Meet | null = null) {
    if (friend) { this.speed = 'Normal'; together(world, () => friend.duel); friend.onduel = () => { this.last = performance.now(); this.acc = 0 }; friend.onnote = () => { if (document.hidden) this.together(1) }; friend.ongone = () => { if (!world.s.over) { world.s.over = { win: true, why: 'Your friend has left the battle.' } } } }
    this.input = new Input(this, r.app.canvas); this.hud = new Hud(this, this.input, art, a => this.act(a), () => this.speed); document.body.append(this.hud.el); const c = world.tc(0) ?? world.king(0)!; r.cam.z = Math.max(.72, Math.min(1, innerWidth / 1700)); r.look(c.x, c.y - 4); if (save) { [r.cam.x, r.cam.y, r.cam.z] = save.cam; this.input.groups = save.groups } sound.mood = 'calm'; this.loop = this.loop.bind(this); this.raf = requestAnimationFrame(this.loop)
    if (world.s.setup.tutorial) this.coach = new Tutorial({ W: world, r, input: this.input, hud: this.hud }, skipped => { this.coach = null; this.hud.el.querySelectorAll('.coach,.ring,.arrow,.hand').forEach(e => e.remove()); sound.play(skipped ? 'click' : 'win'); this.hud.dialog('menu', (skipped ? '<small>How to Play</small><h1>Tutorial Skipped</h1><p>You can play it whenever you like: choose How to Play in the main menu.</p>' : '<small>How to Play</small><h1>Lessons Complete</h1><p>You can gather, build, level up, protect the King and fight. How to Play in the main menu explains everything else, one page at a time.</p>') + '<button class="key" data-a="conquest">Start a Conquest</button><button class="key" data-a="resume">Keep playing here</button><button class="key" data-a="leave">Main menu</button>') })
    else if (!save) this.hud.toast(world.stage?.m.name ?? world.s.setup.map, false, true); if (world.s.over) this.finish()
  }
  say(m: string, bad = false) { this.hud.toast(m, bad) } sound(k: string, who = '') { sound.play(k, 1, who) } changed() { this.hud.frame(1, this.paused) } busy() { return !!this.hud.modal } cmd(k: string) { return this.hud.cmd(k) }
  pause() { if (this.friend && !this.hud.modal) { this.say('A battle with a friend cannot be paused'); return } if (this.hud.modal && this.hud.modal !== 'menu') return; if (this.hud.modal === 'menu') { this.act('resume'); return } this.paused = !this.paused; if (this.paused) this.hud.toast('Paused') }
  /** With a friend: as many steps as time has passed, as far as his orders have arrived. Menus do not stop the battle. */
  private together(dt: number) {
    const d = this.friend!.duel; let n = 0; if (this.world.s.over) return 0; if (!d) { this.slow(dt, 'Your friend is still loading…'); return 0 } this.acc += dt; const t = performance.now(); while (this.acc >= DT && n < 12 && !this.world.s.over) { if (!d.step()) { this.acc = Math.min(this.acc, DT * 2); break } n++; this.steps++; this.acc -= DT }
    if (n) { this.simMs.push((performance.now() - t) / n); if (this.simMs.length > 600) this.simMs.shift(); this.stuck = 0 } if (this.acc > DT * 30) this.acc = DT * 30; if (d.split >= 0) { this.friend!.leave(); this.world.s.over = { win: false, why: 'The two computers no longer agreed about the battle, so it ended here. Nobody lost.' } }
    this.slow(n ? 0 : dt, this.friend!.link.state === 'lost' ? 'The line is down. Trying again…' : 'Waiting for your friend…'); return n
  }
  private stuck = 0; private sign: HTMLElement | null = null
  private slow(dt: number, why: string) { this.stuck = dt ? this.stuck + dt : 0; if (this.stuck < 1.2) { this.sign?.remove(); this.sign = null; return } if (!this.sign) { this.sign = document.createElement('div'); this.sign.className = 'panel wait'; this.sign.setAttribute('role', 'status'); this.hud.el.append(this.sign) } const t = this.stuck > 20 ? `${why} You can leave from the menu (Esc).` : why; if (this.sign.textContent !== t) this.sign.textContent = t }
  private late = 0
  private loop(now: number) {
    this.raf = requestAnimationFrame(this.loop); const dt = Math.min(.1, (now - this.last) / 1000); this.last = now; const hold = this.paused || !!this.hud.modal; let n = 0; if (this.friend) n = this.together(dt); else if (!hold) { this.acc += dt * SPEED[this.speed]; const t = performance.now(); while (this.acc >= DT && n++ < 6) { this.world.step(); this.steps++; this.acc -= DT } if (n) { this.simMs.push((performance.now() - t) / n); if (this.simMs.length > 600) this.simMs.shift() } if (this.acc > DT * 2) this.acc = 0; this.auto -= dt; if (this.auto < 0) { this.auto = 60; this.save(0) } }
    this.input.frame(dt); this.events(); if (this.world.s.setup.daily && (this.look += dt) > 1) { this.look = 0; if (!this.world.s.over && !this.prize) this.daily() } this.r.draw(this.world, dt, Math.min(1, this.acc / DT), !this.friend && hold); /* the panels are written on frames without a step of the rules, so the two never land together */ this.late += dt; const wait = n > 0 && this.late < .1; this.hud.fighting = this.war > 6; this.hud.frame(wait ? 0 : this.late, this.paused); if (!wait) this.late = 0; this.coach?.frame(dt); this.war -= dt; if ((this.lap -= dt) < 0) { this.lap = .4; let n = 0; for (let i = 0; i < 20; i++) { const [x, y] = this.r.toWorld(this.r.W * (i % 5 + .5) / 5, this.r.H * (Math.floor(i / 5) + .5) / 4); if (this.world.visible(x, y) && this.world.sea.openAt(x, y, 0)) n++ } sound.shore(n / 20); const S = this.world.s, sky = S.setup.weather && !S.story ? skyAt(S.setup.seed, S.time) : null; sound.pour(!this.paused && sky?.k === 'rain' ? Math.round(sky.s * 10) / 10 : 0) } sound.mood = this.war > 0 ? 'war' : 'calm'; sound.tick(); if (this.world.s.over && !this.ended) this.finish()
  }
  private lap = 0; private side(e: Ev) { return e.x === undefined ? 0 : (this.r.toScreen(e.x, e.y!)[0] / this.r.W - .5) * 1.2 }
  private near(e: Ev) { if (e.x === undefined) return 1; const [x, y] = this.r.toScreen(e.x, e.y!), d = Math.hypot((x - this.r.W / 2) / this.r.W, (y - this.r.H / 2) / this.r.H); return this.world.visible(e.x, e.y!) ? Math.max(0, 1.1 - d * 1.1) : 0 }
  private events() {
    const E = this.world.ev; for (const e of E) {
      if (e.to) continue // for the other side's screen
      this.r.event(e, this.world); const v = this.near(e), p = this.side(e)
      switch (e.k) {
        case 'fire': sound.play(shotSound(e.t, this.world.uid.get(e.id ?? 0)?.t), v, '', p); break; case 'land': sound.play(e.t === 'rock' || e.t === 'boulder' || e.t === 'ball' ? 'blast' : 'hit', v, '', p); break; case 'clash': sound.play('clash', v, '', p); this.war = Math.max(this.war, 9); break; case 'slain': sound.play('slain', v, e.t, p); break; case 'die': sound.play(UNITS[e.t!]?.engine ? 'blast' : 'die', v, '', p); break; case 'dig': sound.play('dig', v * .7, '', p); break; case 'chop': sound.play(e.t === 'wood' ? 'chop' : e.t === 'food' ? '' : 'hammer', v * .5); break; case 'hammer': sound.play('hammer', v * .7); break; case 'timber': case 'collapse': sound.play(e.k, v); break
        case 'earn': if (v > 0) this.hud.earn(e.x!, e.y!, e.t!, e.n!); break
        case 'built': if (!e.team) { sound.play('built', .8); this.say(`${this.name(e.t!)} built`) } break; case 'ready': sound.play('ready', .8); break
        case 'tier': if (!e.team) { sound.play('tier'); this.hud.toast(['', '', 'Village', 'Town', 'Citadel', 'Empire'][e.n!], false, true) } else this.say('The enemy has advanced') ; break
        case 'alarm': { this.war = Math.max(this.war, 9); const [x, y] = this.r.toScreen(e.x!, e.y!); if (x < 0 || y < 0 || x > this.r.W || y > this.r.H) { if (performance.now() - this.lastAlarm > 9000) { this.lastAlarm = performance.now(); sound.play('alarm'); this.say(e.t === 'king' ? 'The King is under attack' : UNITS[e.t!] ? 'Troops under attack' : `${this.name(e.t!)} under attack`, true); this.hud.ping(e.x!, e.y!) } } break }
        case 'wave': sound.play('horn'); this.war = 20; const J = this.world.s.trek, n = J ? J.held + 1 : e.n; this.hud.toast(e.s ? `Wave ${n}: ${e.s}` : `Wave ${n}`, false, true); for (const q of this.world.s.wave.lords ?? []) this.say(`${TRICKS[q.trick].name}: ${TRICKS[q.trick].tip}`); { const u = this.world.s.units.find(q => q.team === 1); if (u) this.hud.ping(u.x, u.y) } break
        case 'cleared': { const J = this.world.s.trek; if (this.world.s.setup.mode === 'Survival') this.hud.toast(J ? J.host !== undefined ? `Land ${J.land} is held! Now pack up` : `Wave ${J.held} of ${J.road.waves} defeated` : `Wave ${e.n} defeated`, false, true); this.save(0); break } case 'pack': sound.play('horn'); this.say('An army too big to beat is coming. Bring everybody to the King and choose a road', true); break; case 'part': sound.play('win'); this.hud.toast(`Machine part: ${e.s}`, false, true); if ((this.world.s.trek?.parts?.length ?? 0) === 1) this.say('Press the gear at the top to see your parts'); break; case 'own': sound.play('win'); this.hud.toast(e.s!, false, true); break; case 'host': sound.play('horn'); this.war = 20; this.hud.toast('The great army is here. Leave now!', true, true); break; case 'msg': if (!e.team) this.say(e.s!); break; case 'power': sound.play('horn'); break
        case 'fallen': sound.play('horn'); this.war = 20; this.hud.toast(e.s!, !e.team, true); if (e.x !== undefined && !e.team) { this.hud.ping(e.x, e.y!); this.r.look(e.x, e.y!); const k = this.world.king(0); if (k) this.input.select([k.id]) } break
        case 'shut': sound.play('error'); this.hud.toast(e.s!, false, true); this.hud.ping(e.x!, e.y!, '#ffd257'); this.r.shut = { id: e.id!, t: 6 }; break
        case 'truce': sound.play('horn'); this.hud.toast(e.s!, false, true); break
        case 'say': this.hud.tale?.say(e.t!, e.s!); break; case 'goal': sound.play('ready', .8); this.say(`New goal: ${e.s}`); break; case 'goaldone': sound.play('built', .9); this.hud.toast(`Done: ${e.s}`, false, true); break
        case 'horn': sound.play('horn', Math.max(.35, v)); this.say('The riders heard a noise', true); this.hud.ping(e.x!, e.y!, '#ff9a3c'); break; case 'find': this.hud.ping(e.x!, e.y!, '#ffd257'); break
        case 'checkpoint': writeCheck({ ...this.pack(), s: JSON.parse(JSON.stringify(this.world.save())) as Save['s'] }); break
        case 'rumour': case 'danger': sound.play('alarm'); this.hud.toast(e.s!, e.k === 'danger' || !this.world.tc(0), true); this.hud.ping(e.x!, e.y!); break
      }
    } E.length = 0
  }
  private lastAlarm = -1e5
  private name(t: string) { return UNITS[t]?.name ?? ({ tc: 'Town hall' }[t] ?? t.replace(/^\w/, c => c.toUpperCase())) }
  private pack(): Save { const s = this.world.s; return { when: Date.now(), label: `${title(s.setup)} · ${s.trek ? `Land ${s.trek.land} · ` : s.setup.mode === 'Survival' ? `Wave ${s.wave.n} · ` : ''}${clock((s.trek?.played ?? 0) + s.time)}`, s: this.world.save(), cam: [this.r.cam.x, this.r.cam.y, this.r.cam.z], groups: this.input.groups } }
  save(i: number) { return !this.friend && !this.world.s.over && writeSave(i, this.pack()) }
  act(a: string) {
    const H = this.hud; if (a === 'pause') this.pause(); if (a === 'speed') { const k = Object.keys(SPEED); this.speed = k[(k.indexOf(this.speed) + 1) % k.length] } if (a === 'tips') { prefs.tips = false; keep() } if (a === 'resume') H.close()
    if (this.friend) { if (a === 'menu') { H.dialog('menu', '<small>Playing with a friend</small><h1>Battle Menu</h1><p>The battle goes on while this is open.</p><button class="key" data-a="resume">Resume</button><button class="key" data-a="options">Settings</button><button class="key" data-a="keys">Controls</button><button class="key" data-a="leave">Leave the battle</button>'); return } if (a === 'leave' || a === 'quit') { this.friend.leave(); this.destroy(); menu.show('Home'); return } if (/^(saves|put|admin|do:|restart|speed|conquest)/.test(a)) return }
    if (a === 'menu') H.dialog('menu', `<small>${title(this.world.s.setup)}</small><h1>Battle Menu</h1><button class="key" data-a="resume">Resume</button><button class="key" data-a="saves">Save battle</button><button class="key" data-a="options">Settings</button><button class="key" data-a="keys">Controls</button><button class="key" data-a="admin">Admin</button><button class="key" data-a="restart">Restart</button><button class="key" data-a="quit">Save and quit</button>`)
    if (a === 'saves') H.dialog('menu', `<h1>Save Battle</h1>${[1, 2, 3].map(i => { let l = 'Empty'; try { l = (JSON.parse(localStorage.getItem('irSave' + i)!) as Save).label } catch { /* empty slot */ } return `<button class="key" data-a="put${i}">Slot ${i} · ${l}</button>` }).join('')}<button class="key" data-a="menu">Back</button>`); if (a.startsWith('put')) { this.say(this.save(+a.slice(3)) ? 'Battle saved' : 'This browser refused to save'); H.close() }
    if (a === 'options') { H.dialog('menu', `<h1>Settings</h1><label>Sound effects<input type="range" min="0" max="1" step=".05" data-p="volume" value="${prefs.volume}"></label><label>Music<input type="range" min="0" max="1" step=".05" data-p="music" value="${prefs.music}"></label><label>Motion and screen shake<input type="checkbox" data-p="motion" ${prefs.motion ? 'checked' : ''}></label><label>Move at screen edges<input type="checkbox" data-p="edge" ${prefs.edge ? 'checked' : ''}></label><label>Two fingers move the map<input type="checkbox" data-p="swipe" ${prefs.swipe ? 'checked' : ''}></label><label>Objective<input type="checkbox" data-p="tips" ${prefs.tips ? 'checked' : ''}></label><label>Rival King talks<input type="checkbox" data-p="talk" ${prefs.talk ? 'checked' : ''}></label><button class="key" data-a="menu">Back</button>`); H.el.querySelectorAll<HTMLInputElement>('[data-p]').forEach(i => i.oninput = () => { (prefs as unknown as Record<string, unknown>)[i.dataset.p!] = i.type === 'checkbox' ? i.checked : +i.value; keep(); levels() }) }
    if (a === 'admin') this.admin(); if (a.startsWith('do:')) { const m = this.world.admin(a.slice(3)); this.admin(m || 'Not a command', !m) }
    if (a === 'keys') H.dialog('menu', `<h1>Controls</h1><div class="stats">${[['Select', 'Click, drag'], ['Add more', 'Shift + drag'], ['Command', 'Right-click'], ['Queue orders', 'Shift'], ['Attack-move', 'A'], ['Hold, stop', 'H, S'], ['Patrol', 'P'], ['Formation', 'F'], ['Build', 'B'], ['Turn building', 'R'], ['Set group', 'Ctrl + 1–9'], ['Choose group', '1–9'], ['Idle villager', '.'], ['Town, king', 'Home, K'], ['Move view', 'Double-click and hold, arrows'], ['Zoom', 'Scroll, + −'], ['Pause', 'Space'], ['Admin', '`']].map(([x, y]) => `<span>${x}<b>${y}</b></span>`).join('')}</div><button class="key" data-a="menu">Back</button>`)
    if (a === 'chapter') { this.destroy(); menu.show('Story'); return } if (a === 'checkpoint') { const c = readCheck(); if (c) { this.destroy(); void start(c) } return }
    if (a === 'conquest') { const q = this.world.s.setup; this.destroy(); void start(null, { mode: 'Conquest', map: q.map, difficulty: 'Easy', supply: 'Standard', seed: Date.now() % 1e9 }) }
    if (a === 'gather') { this.world.callAll(); H.close(); this.say('Everybody walks to the King') } if (a.startsWith('road')) { const next = depart(this.world, +a.slice(4)); if (!next) { this.say('The King cannot leave now', true); return } const speed = this.speed; this.destroy(); void start(null, next).then(() => { if (battle) { battle.speed = speed; battle.save(0) } }); return }
    if (a === 'restart') { const day = this.world.s.setup.daily, s = day ? { ...challenge(day).setup, skill: prefs.skill } : { ...afresh(this.world.s.setup), seed: Date.now() % 1e9 }; this.destroy(); void start(null, s) } if (a === 'quit' && !this.world.s.over && !this.save(0)) { H.dialog('menu', '<h1>Not Saved</h1><p>This browser has no room left for the battle, or does not allow saving. If you leave now, this battle is lost.</p><button class="key" data-a="resume">Keep playing</button><button class="key" data-a="leave">Leave anyway</button>'); return } if (a === 'quit' || a === 'leave') { this.save(0); this.destroy(); menu.show('Home') }
  }
  /** Asks for the code once per visit, then opens the admin panel. */
  private admin(note = '', bad = false) {
    const H = this.hud, field = (label: string, go: (v: string) => void) => { const i = H.el.querySelector<HTMLInputElement>('#admin-in')!; i.setAttribute('aria-label', label); i.focus(); i.onkeydown = e => { e.stopPropagation(); if (e.key === 'Escape') this.act('resume'); if (e.key === 'Enter' || e.key === ' ' && e.target !== i) { e.preventDefault(); go(i.value) } } }
    if (!unlocked) { H.dialog('menu', `<h1>Admin</h1><p id="admin-note" role="status">Enter the code</p><input id="admin-in" class="code" type="password" inputmode="numeric" autocomplete="off"><button class="key" data-a="resume">Back</button>`); field('Admin code', v => { if (v.trim() === ADMIN_CODE) { unlocked = true; this.admin() } else { sound.play('error'); H.el.querySelector('#admin-note')!.textContent = 'Wrong code'; H.el.querySelector<HTMLInputElement>('#admin-in')!.value = '' } }); return }
    const T = this.world.s.teams[0], g = T.god ?? {}, b = (c: string, l: string, on?: boolean) => `<button data-a="do:${c}"${on === undefined ? '' : ` aria-pressed="${on}"`}>${l}</button>`
    H.dialog('menu', `<h1>Admin</h1><p id="admin-note" role="status" class="${bad ? 'bad' : ''}">${note || 'Type a command or pick one below'}</p><input id="admin-in" class="code wide" autocomplete="off" spellcheck="false" placeholder="gold 5000"><div class="admin"><h3>Money</h3><div>${b('all 1000', '+1,000 all')}${b('all 10000', '+10,000 all')}${RES.map(r => b(`${r} 1000`, `+1,000 ${r}`)).join('')}${b('purse 500', '+500 royal purse')}</div><h3>Switches</h3><div>${b('money', 'Endless money', !!g.money)}${b('fast', 'Instant building', !!g.fast)}${b('people', 'No people limit', !!g.people)}${b('safe', 'Unbeatable', !!g.safe)}${b('map', 'Show whole map', !!g.map)}</div><h3>Kingdom</h3><div>${b('level', 'Next level')}${b('level 5', 'Top level')}${b('heal', 'Heal and repair all')}${b('spawn swordsman 10', '10 swordsmen')}${b('clear', 'Remove enemy army')}</div></div><small>Also: set gold 300 · level 3 · spawn knight 5</small><button class="key" data-a="resume">Back to battle</button>`)
    field('Admin command', v => { if (v.trim()) this.act('do:' + v) }); this.changed()
  }
  /** The daily challenge counts the moment its goal is reached, even in Survival, which never ends in victory. */
  private daily() {
    const s = this.world.s, day = s.setup.daily; if (!day || this.friend || s.teams[0].god) return; const c = challenge(day); if (!c.goal.met(s) || !winDay(day)) return
    addXp(c.xp); this.prize = c.xp; if (!s.over) { this.say(`Daily challenge won! +${c.xp} XP`); sound.play('win') }
  }
  private prize = 0; private look = 0
  private finish() {
    this.daily();
    this.ended = true; const J = this.world.s.trek, held = J ? J.before + J.held : Math.max(0, this.world.s.wave.n - 1), total = (J?.played ?? 0) + this.world.s.time, s = this.world.s, T = s.teams[0], w = s.over!; if (!this.friend) dropSave(0); if (s.story) { if (w.win) { if (!T.god) addStory(s.story.id, { medals: s.story.medals!, time: s.time, level: s.setup.difficulty }); dropCheck() } sound.play(w.win ? 'win' : 'lose'); const c = readCheck(), river = !!c && c.s.story!.id === s.story.id && c.s.setup.seed === s.setup.seed; setTimeout(() => this.hud.dialog('over', lastPage(this.world, art, river)), w.win ? 2600 : 1100); return } const won = !this.friend && w.win && w.how && !T.god && !s.setup.tutorial ? XP[w.how] : 0, before = level(); if (won) addXp(won); if (!T.god && !this.friend && !s.setup.tutorial) { const wave = s.setup.mode === 'Survival'; prefs.skill = rate(prefs.skill, s.setup.difficulty, wave ? s.trek ? s.trek.land > 3 : s.wave.n > 8 : w.win, s.time / 60); keep() } if (!T.god && !this.friend) addRecord({ xp: won, mode: s.setup.mode, map: s.setup.map, difficulty: s.setup.difficulty, win: w.win, wave: held, land: s.trek?.land, time: total, when: Date.now(), me: s.setup.me }); const fresh = !T.god && !this.friend && !s.setup.tutorial ? award(s) : [], extra = (s.setup.daily && !this.friend ? `<p class="xp">${this.prize ? `Daily challenge won! +${this.prize} XP` : dailies().includes(s.setup.daily) ? 'You have already won this daily challenge' : `Daily challenge not reached: ${challenge(s.setup.daily).goal.text}`}</p>` : '') + (fresh.length ? `<div class="won" role="list" aria-label="New medals">${fresh.map(m => `<span role="listitem">${medal(m, true)}<b>${m.name}</b></span>`).join('')}</div>` : ''); sound.play(w.win ? 'win' : 'lose')
    setTimeout(() => this.hud.dialog('over', `<small>${title(s.setup)}</small><h1>${w.win ? 'Victory' : s.setup.mode === 'Survival' ? 'The Kingdom Falls' : 'Defeat'}</h1><p>${w.why}</p><div class="stats">${J ? `<span>Lands reached<b>${J.land}</b></span>${J.built ? `<span>Own machines<b>${J.built}</b></span>` : ''}` : ''}<span>Time<b>${clock(total)}</b></span>${s.setup.mode === 'Survival' ? `<span>Waves survived<b>${held}</b></span>` : ''}<span>Enemies defeated<b>${T.killed}</b></span><span>Losses<b>${T.lost}</b></span><span>Resources gathered<b>${Math.round(T.gathered)}</b></span><span>Decrees<b>${T.cards.length}</b></span></div>${this.friend ? '' : w.win && w.how && s.setup.mode === 'Castle Siege' ? `<p class="xp">${T.god ? 'No XP: admin help was used' : `+${XP[w.how]} XP. You are level ${level()}${level() > before ? ', a new level!' : ''} · ${xp()} XP`}</p>` : w.win && w.how ? `<div class="spoils" role="list" aria-label="Reward for the enemy King">${([['killed', 'Killed'], ['taken', 'Surrounded'], ['home', 'Brought home']] as const).filter(([k]) => k !== 'home' || s.setup.mode === 'King Hunt').map(([k, l]) => `<span role="listitem" class="${k === w.how ? 'got' : ''}">${l}<b>${XP[k]} XP</b></span>`).join('')}</div><p class="xp">${T.god ? 'No XP: admin help was used' : `You are level ${level()}${level() > before ? ', a new level!' : ''} · ${xp()} XP`}</p>` : ''}${extra}${graph(s.log)}<div class="pair">${this.friend ? '' : '<button class="key" data-a="restart">Play again</button>'}<button class="key" data-a="leave">Main menu</button></div>`), 1100)
  }
  destroy() { cancelAnimationFrame(this.raf); this.input.destroy(); this.hud.el.remove(); sound.mood = 'off'; document.body.className = ''; battle = null }
}
addEventListener('keydown', e => { const m = /^Digit([123])$/.exec(e.code); if (battle && m) battle.hud.numkey(+m[1]) }); addEventListener('pagehide', () => { battle?.save(0) }); document.addEventListener('visibilitychange', () => { if (document.hidden) battle?.save(0) })

/** The loading picture says which battle is coming, what is being fetched and how far it is. The bar never goes back. */
let shown = 0
const progress = (f: number, setup: Setup) => {
  shown = f <= .03 ? f : Math.max(shown, f); menu.loading(shown); const el = document.querySelector<HTMLElement>('#menu .loading'); if (!el) return; let t = el.querySelector<HTMLElement>('.coming')
  if (!t) { t = document.createElement('div'); t.className = 'coming'; t.innerHTML = '<b></b><span></span><em></em>'; el.append(t); t.querySelector('b')!.textContent = setup.tutorial ? 'How to Play' : setup.mission ? MISSIONS[setup.mission].name : setup.map }
  const n = Math.round(shown * 100); el.setAttribute('aria-valuenow', String(n)); t.querySelector('span')!.textContent = shown < .1 ? 'Opening the map' : shown < .5 ? 'Painting the land' : shown < .95 ? 'Raising the town' : 'Calling your people'; t.querySelector('em')!.textContent = `${n}%`
}
/** While the player chooses settings, quietly fetch the pictures every battle needs. The browser keeps them, so Begin Battle has less to wait for. */
let early = false
const ahead = async () => {
  if (early || renderer) return; early = true; const get = (u: string) => fetch(`art/${u}`, { priority: 'low' } as RequestInit)
  try { const files = (await Promise.all(['land.json', 'people.json'].map(async u => (await get(u)).json()))) as [{ files: string[] }, Record<string, { files: string[] }>]; for (const f of [...files[0].files, 'fx.webp', 'g_dirt.webp', 'g_cobble.webp', ...['villager.azure', 'villagerf.azure', 'king.azure', 'militia.azure'].flatMap(k => files[1][k]?.files ?? [])]) { if (renderer) return; await (await get(f)).blob() } } catch { /* the battle fetches them itself */ }
}
document.querySelector('#menu')!.addEventListener('click', e => { if ((e.target as HTMLElement).closest<HTMLElement>('[data-go]')?.dataset.go === 'New Game') setTimeout(() => void ahead(), 400) })

/** A short fight at once: a village and ten soldiers each, full stores, no peace first, on any map against any rival. The player's own choices on the page are kept. */
async function quickly() {
  const map = READY[Math.random() * READY.length | 0], me = prefs.me, foes = Object.keys(KINGDOMS).filter(k => k !== me)
  void start(null, { mode: 'Conquest', map, difficulty: prefs.difficulty, skill: prefs.skill, supply: 'Abundant', seed: Date.now() % 1e9, prep: 0, town: 2, band: 8, limit: prefs.limit, open: false, me, rival: foes[Math.random() * foes.length | 0] })
}
async function start(save: Save | null, again?: Setup, friend: Meet | null = null) {
  try {
    const t0 = performance.now(), setup: Setup = again ?? save?.s.setup ?? { mode: prefs.mode, map: prefs.map, difficulty: prefs.difficulty, skill: prefs.skill, supply: prefs.supply, seed: Date.now() % 1e9, prep: prefs.prep, town: prefs.town, open: prefs.open, me: prefs.me, rival: prefs.rival, band: prefs.band, limit: prefs.limit, powers: prefs.powers, mills: prefs.mills, fresh: prefs.fresh, brave: prefs.brave, clues: prefs.clues, finds: prefs.finds, forts: prefs.forts, weather: prefs.weather, heroes: prefs.heroes, spies: prefs.spies, siege: prefs.mode === 'Castle Siege' ? prefs.siege : undefined }; const chosen = prefs.mode; menu.scene = setup.mission ? `art/story/mission-${setup.mission}.webp` : ''; prefs.mode = setup.mode === 'Story' ? 'Conquest' : setup.mode; progress(.03, setup); prefs.mode = chosen; if (!renderer) { renderer = new Renderer(); await renderer.init(stage) } levels()
    const map = await (await fetch(`art/map_${MAPFILE[setup.map]}.json`)).json() as MapData; progress(.05, setup); await Promise.all([art.load(), renderer.loadBattle(map, f => progress(.05 + f * .93, setup), friend && !friend.host ? { ...setup, me: setup.rival, rival: setup.me } : setup)]); const w = new World(map, setup, save?.s); if (friend && !friend.host) w.swap(); battle = new Battle(w, renderer, save, friend); friend?.loaded(w); document.querySelector<HTMLElement>('#menu')!.hidden = true; readyMs = performance.now() - t0
  } catch (e) { console.error(e); menu.failed() }
}
let readyMs = 0
/** Read-only hook for the automated tests and performance measurements. */
Object.assign(window, { ir: { get battle() { return battle }, get readyMs() { return readyMs }, menu } })
menu.show('Home')
// the first visit begins with the lessons, which can be skipped at any moment; a link from a friend comes first
if (fresh && !location.hash && !location.search) void start(null, LESSONS()).then(() => battle?.coach?.welcome())
