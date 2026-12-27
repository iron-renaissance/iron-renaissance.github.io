/** Draws the simulation with PixiJS: painted ground, sorted sprites, projectiles, effects and fog. Reads state, never changes it. */
import { Application, Assets, Container, Graphics, Matrix, Rectangle, Sprite, Texture, TilingSprite } from 'pixi.js'
import type { RenderTexture } from 'pixi.js'
import { BUILDS, SPY, UNITS } from './data.ts'
import { BANNER, CLUE, FOG, HERO, TURNS, angleOf, isAngled, isWall, sizeOf, World } from './sim.ts'
import { DECK, partsOf } from './craft.ts'
import type { Piece } from './sim.ts'
import { Ground, Town, Water, picture } from './land.ts'
import type { Building, MapData, Setup, Unit } from './sim.ts'
import { HALF } from './path.ts'
import { Vat, dyeCanvas, liveries } from './dye.ts'
import { kingdomId } from './rivals.ts'
import { SMOKE } from './story.ts'
import { skyAt } from './weather.ts'
import type { Care } from './dye.ts'

export const PPM = 36, SIN = Math.sin(40 * Math.PI / 180), COS = Math.cos(40 * Math.PI / 180), Q = Math.SQRT1_2
/** Is x, y in front of a building (1), behind it (-1), or clear of it on screen (0)? The camera looks from the +x, -y corner. */
const side = (b: Building, x: number, y: number) => {
  const dx = x - b.x, dy = y - b.y; if (isAngled(b.t)) { const a = angleOf(b.rot), c = Math.cos(a), s = Math.sin(a); if (Math.abs(dx * c + dy * s) > b.w / 2 + .8) return 0; const face = -s - c; if (Math.abs(face) < .2) return 0; return (dy * c - dx * s) * face > 0 ? 1 : -1 }
  const w = b.w / 2, h = b.d / 2; if (Math.abs(dx + dy) > w + h + .8) return 0; const front = dx > w || dy < -h, back = dx < -w || dy > h; return front === back ? 0 : front ? 1 : -1
}
/** World metres to art pixels and back (ground plane). */
export const px = (x: number, y: number, z = 0): [number, number] => [(x + y) * Q * PPM, (-(y - x) * Q * SIN - z * COS) * PPM]
export const unpx = (sx: number, sy: number): [number, number] => { const a = sx / PPM / Q, b = -sy / PPM / SIN / Q; return [(a - b) / 2, (a + b) / 2] }

interface Frame { t: Texture; ax: number; ay: number; w: number; h: number; k?: number; of?: string; /** Painted red already, so it is never dyed. */ red?: boolean; care?: Care }
interface Sheet { files: string[]; keys: [string, number][]; on?: Promise<void>; idle: number; /** The dye, and the frames it fills, for a dyed copy. */ dye?: string; to?: Frame[]; own?: RenderTexture[] }
/** Buildings whose whole roof is blue tile, which follows the kingdom. Grey slate elsewhere stays grey. */
const TILED = new Set(['keep', 'hillcastle', 'guardhq', 'quarters', 'residence', 'tc3', 'tc4', 'tc5'])
/** Buildings some kingdoms have in their own style: the first letter of the picture's name. */
export const OWN: Record<string, string> = { crescent: 'z' }
/** The sets of pictures only one kingdom uses, fetched when it is in the battle. */
const LANDSETS: Record<string, string[]> = { crescent: ['zahran', 'court'] }, OWNSETS = new Set(Object.values(LANDSETS).flat())
/** Soldiers mostly in steel, white or green: a faint ring at their feet in the kingdom's colour shows whose they are. */
const PALE = new Set(['heavy', 'guard', 'champion', 'medic', 'forester', 'assassin', 'lightcav', 'shieldman', 'spy'])
/** Pictures without a thread of blue. */
const PLAIN = new Set(['wall', 'palisade', 'spikes', 'wallruin', 'palruin'])
/** A picture's name may start with a dye, as in `crescent/archer.azure.idle0.1`. */
const bare = (k: string) => k.slice(k.indexOf('/') + 1), coat = (k: string) => k.slice(0, k.indexOf('/') + 1)
/** Fetch a picture, trying once more past any cached copy if it comes back damaged. */

const KIN: Record<string, string[]> = {
  scout: ['militia'], shieldman: ['swordsman'], pikeman: ['spearman'], berserker: ['swordsman'], champion: ['heavy'], longbow: ['archer'], handgun: ['musketeer'], grenadier: ['musketeer'], assassin: ['forester'], standard: ['guard'], knight: ['lightcav'], medic: ['villager'],
  repeater: ['ram'], trebuchet: ['catapult'], cannon: ['catapult'], mortar: ['cannon', 'catapult'], organgun: ['cannon', 'catapult'], warwagon: ['ram'], turtle: ['ram'], wagon: ['ram'], caravan: ['wagon', 'ram'],
  residence: ['house3'], quarters: ['house3'], forge: ['blacksmith'], platform: ['tower'], cauldron: ['tower'], alchemist: ['hospital'], observatory: ['academy'], lighthouse: ['tower'], university: ['academy'],
}

/** Solmere's roofs are red in its own pictures, so its shared pictures (building stages, ruins) get red slate too. */
const care = (f: Frame, id: string): Care => id === 'sun' && f.care !== 'faint' && f.care !== 'slate' ? 'roof' : f.care ?? 'cloth'

export class Art {
  f = new Map<string, Frame>(); at = new Map<string, number[][]>(); vat!: Vat
  /** Files used from each set, so a set can be given back. */ private sets = new Map<string, string[]>()
  async load(name: string) {
    const [j] = await Promise.all([fetch(`art/${name}.json`).then(r => r.json()) as Promise<{ files: string[]; frames: Record<string, number[]>; at?: Record<string, number[][]> }>, this.people()])
    for (const [k, q] of Object.entries(j.at ?? {})) this.at.set(k, q)
    // the old sets still hold people who now have finer sheets of their own: skip them, and every file with nothing else in it
    const F = Object.entries(j.frames).filter(([k]) => !this.sheets.has(k.split('.', 2).join('.'))), need = new Set(F.map(q => q[1][0])), files = j.files.filter((_, i) => need.has(i)), tx = await Promise.all(j.files.map((f, i) => need.has(i) ? picture(`art/${f}`) : null)); this.sets.set(name, files)
    for (const [k, [p, x, y, w, h, ax, ay, sc]] of F) this.f.set(k, { t: new Texture({ source: tx[p]!.source, frame: new Rectangle(x, y, w, h) }), ax, ay, w, h, k: sc, red: k.includes('.crimson'), care: name === 'works' ? 'stage' : OWNSETS.has(name) ? 'roof' : TILED.has(k.split('.')[0]) ? 'slate' : 'cloth' })
  }
  has(name: string) { return this.sets.has(name) }
  /** Give back a whole set that this battle does not use. */
  forget(name: string) { const files = this.sets.get(name); if (!files) return; this.sets.delete(name); const src = new Set(files.map(f => Assets.get<Texture>(`art/${f}`)?.source)); for (const [k, v] of [...this.f]) if (!v.of && src.has(v.t.source)) this.f.delete(k); this.f.delete('#' + name); for (const f of files) void Assets.unload(`art/${f}`) }
  /** People are many and finely drawn, so each one's sheet is fetched the first time it is needed. Their measures are known from the start. */
  private sheets = new Map<string, Sheet>(); private index?: Promise<void>
  people() {
    return this.index ??= (async () => {
      const j = await (await fetch('art/people.json')).json() as Record<string, { files: string[]; frames: Record<string, number[]> }>
      this.enter(j); this.enter(await (await fetch('art/rigs.json')).json()) // boats, wagons and machines come the same way
    })().catch(e => { this.index = undefined; throw e })
  }
  /** The pictures of people swimming. Their list is fetched when somebody first makes for the water, and each one's sheet when he needs it. */
  private pool?: Promise<void>
  swimmers() { return this.pool ??= fetch('art/swim.json').then(r => r.json()).then(j => this.enter(j)).catch(() => { this.pool = undefined }) }
  private enter(j: Record<string, { files: string[]; frames: Record<string, number[]>; at?: Record<string, number[][]> }>) {
    for (const [id, q] of Object.entries(j)) { for (const [k, a] of Object.entries(q.at ?? {})) this.at.set(k, a); const keys: [string, number][] = []; for (const [k, [p, x, y, w, h, ax, ay, sc]] of Object.entries(q.frames)) { this.f.set(k, { t: new Texture({ source: Texture.EMPTY.source, frame: new Rectangle(x, y, w, h) }), ax, ay, w, h, k: sc, of: id, red: id.endsWith('.crimson'), care: 'faint' }); keys.push([k, p]) } this.sheets.set(id, { files: q.files, keys, idle: 0 }) }
  }
  /** The same file can serve the plain and the dyed people, so it is only let go when nobody holds it. */
  private held = new Map<string, number>()
  private hold(f: string) { this.held.set(f, (this.held.get(f) ?? 0) + 1); return picture(`art/${f}`) }
  private release(f: string) { const n = (this.held.get(f) ?? 1) - 1; if (n > 0) this.held.set(f, n); else { this.held.delete(f); void Assets.unload(`art/${f}`) } }
  /** Fetch one person's sheet, for example `archer.azure` or `crescent/archer.azure`. */
  warm(id: string): Promise<void> {
    const q = this.sheets.get(id) ?? this.copy(id); if (!q) return Promise.resolve(); q.idle = 0
    return q.on ??= Promise.all(q.files.map(f => this.hold(f))).then(tx => {
      if (q.dye && this.sheets.get(id) !== q) { q.files.forEach(f => this.release(f)); return }
      const src = q.dye ? (q.own = tx.map(t => this.vat.whole(t, q.dye!, 'faint'))).map(t => t.source) : tx.map(t => t.source); q.keys.forEach(([k, p], i) => { const t = (q.to?.[i] ?? this.f.get(k)!).t; t.source = src[p]; t.updateUvs(); t.update() }); if (q.dye) q.files.forEach(f => this.release(f))
    }).catch(() => { q.on = undefined })
  }
  private copy(id: string) { const raw = this.sheets.get(bare(id)), dye = coat(id).slice(0, -1); if (!raw || !dye) return; const q: Sheet = { files: raw.files, keys: raw.keys, idle: 0, dye, to: raw.keys.map(([k]) => { const f = this.f.get(k)!; return { ...f, of: id, t: new Texture({ source: Texture.EMPTY.source, frame: f.t.frame.clone() }) } }) }; this.sheets.set(id, q); return q }
  private blank(q: Sheet) { q.keys.forEach(([k], i) => { const t = (q.to?.[i] ?? this.f.get(k)!).t; t.source = Texture.EMPTY.source; t.update() }); if (q.own) { for (const t of q.own) this.vat.drop(t); q.own = undefined } else if (q.on && !q.dye) q.files.forEach(f => this.release(f)); q.on = undefined }
  /** Give back the memory of people nobody has seen for two minutes. */
  tidy(dt: number) { for (const q of this.sheets.values()) if (q.on && (q.idle += dt) > 120) this.blank(q) }
  /** Throw away every dyed copy: at the end of a battle, or when the graphics card has lost them. */
  strip() { for (const [id, q] of [...this.sheets]) if (q.dye) { this.sheets.delete(id); this.blank(q) } this.dyed.clear(); this.vat.empty() }
  private dyed = new Map<string, Frame>()
  get(k: string) { const f = k.includes('/') ? this.tint(k) : this.find(k); if (f?.of) { const q = this.sheets.get(f.of)!; q.idle = 0; if (!q.on) void this.warm(f.of) } return f }
  /** Has its sheet arrived? Asking fetches it. Until then a person keeps the picture he had, so nobody blinks when he picks up a tool. */
  ready(k: string) { const f = this.get(k); return !f || f.t.source !== Texture.EMPTY.source }
  /** Is there such a picture? Asking does not fetch or dye it. */
  known(k: string) { return !!this.find(bare(k)) }
  /** The undyed picture, for painting damage on. */
  raw(k: string) { return this.find(bare(k)) }
  private tint(k: string) {
    const have = this.dyed.get(k); if (have) return have; const name = bare(k), id = coat(k).slice(0, -1), f = this.find(name); if (!f) return; let out = f
    if (!f.red && !PLAIN.has(name.split('.')[0]) && !name.endsWith('~')) { if (f.of) { const at = `${id}/${f.of}`, q = this.sheets.get(at) ?? this.copy(at)!; out = q.to![q.keys.findIndex(([n]) => this.f.get(n) === f)] } else if (f.t.source !== Texture.EMPTY.source) out = { ...f, t: this.vat.frame(f.t, id, care(f, id)) } }
    this.dyed.set(k, out); return out
  }
  private find(k: string) { return this.f.get(k) ?? (k.includes('.crimson') ? this.f.get(k.replace('.crimson', '.azure')) : k.includes('.azure') ? this.f.get(k.replace('.azure', '.crimson')) : undefined) }
  /** Anything without art of its own yet borrows its closest relative, so nothing on the field is invisible. */
  borrow() { const have = new Set([...this.f.keys()].map(k => k.split('.')[0])); for (const [to, from] of Object.entries(KIN)) { if (have.has(to)) continue; const src = from.find(q => have.has(q)); if (src) for (const [k, v] of [...this.f]) if (k === src || k.startsWith(src + '.')) this.f.set(to + k.slice(src.length), v) } }
}

const soft = (r: number, stops: [number, string][]) => { const c = document.createElement('canvas'); c.width = c.height = r * 2; const g = c.getContext('2d')!, q = g.createRadialGradient(r, r, 0, r, r, r); for (const [a, b] of stops) q.addColorStop(a, b); g.fillStyle = q; g.fillRect(0, 0, r * 2, r * 2); return Texture.from(c) }
interface P { s: Sprite; x: number; y: number; z: number; vx: number; vy: number; vz: number; g: number; t: number; T: number; a: number; s0: number; s1: number; fr?: Texture[]; hold?: boolean; /** Lies on the water. */ low?: boolean }
interface UView { /** Name of the damaged picture it wears. */ rags?: string; /** Time to the next flame on a fire ship. */ lit?: number; /** Size of the damaged picture it wears, which can be sharper or softer than the whole one. */ torn?: number; /** Weapon and extra of an own machine, drawn on top of its body. */ top?: Sprite[]; s: Sprite; sh: Sprite; x: number; y: number; key: string; flash: number; born: number; dip?: number; /** In the water: he wears another picture until he is dry, which hand went in last, and the time to his next ripple. */ swam?: boolean; beat?: number; ring?: number; afloat?: boolean; /** Water in front of his legs while he wades. */ lap?: Sprite; smoke?: number }
interface BView { s: Sprite; /** Its shadow, kept apart so it falls on the ground and never on the neighbours. */ sh?: Sprite; key: string; smoke: number; shake: number; p?: number; busy?: number; fires?: Sprite[] }
/** 0 whole, 1 battered, 2 badly damaged and burning, 3 nearly a wreck. */
interface Worn { t: Texture; at: [number, number][]; key: string; own?: boolean }
export const wear = (f: number) => f > .75 ? 0 : f > .5 ? 1 : f > .25 ? 2 : 3

const DUR = { idle: 1, walk: .62, act: 1.0 }
/** Height of flying machines, in metres. */
const ALT = 12
/** Large landmarks are drawn slightly reduced so they sit well beside the town. */
/** People on foot are drawn a little larger and broader than life, so they read well from above. */
const TALL = 1.1, BROAD = 1.07, LOOKS = ['villager', 'villagerf']
const SCALE: Record<string, number> = { cathedral: .78, hillcastle: .8, works: .88, treehouse: .9 }
const TOOL: Record<string, string> = { wood: 'woodcutter', food: 'farmer', stone: 'miner', gold: 'miner', iron: 'miner' }, LOAD: Record<string, string> = { wood: 'c_wood', food: 'c_food', stone: 'c_stone', iron: 'c_stone', gold: 'c_gold' }

export class Renderer {
  private dark: { c: HTMLCanvasElement; t: Texture; s: Sprite; glow: HTMLCanvasElement } | null = null; private torches: Sprite[] = []
  app = new Application(); art = new Art(); world = new Container(); ground = new Container(); wet = new Container(); land!: Ground; water: Water | null = null; town!: Town; flat = new Container(); rings = new Graphics(); shade = new Container(); main = new Container({ sortableChildren: true }); air = new Container(); /** Signs that must stay in front of every building. */ over = new Graphics(); bars = new Graphics(); ghost = new Container()
  cam = { x: 0, y: 0, z: .8 }; W = 1; H = 1; map!: MapData; private units = new Map<number, UView>(); private blds = new Map<number, BView>(); private nodes = new Map<number, Sprite>(); private nodeSh = new Map<number, Sprite>(); private parts: P[] = []; private pool: Sprite[] = []; private shots: Sprite[] = []; private corpses: { s: Sprite; t: number; key: string; dir: number; m: boolean }[] = []
  private fogC = document.createElement('canvas'); private fogT!: Texture; private fog!: Sprite; private fogA = new Float32Array(FOG * FOG).fill(255); private fogImg!: ImageData; private T: Record<string, Texture> = {}; private fx: Record<string, Texture[]> = {}; private worn = new Map<string, Worn>(); private warm = 0; shake = 0; time = 0; private flag!: Sprite; private glider!: Sprite; private glider1!: Sprite; motion = true
  selected = new Set<number>(); hover = 0; markers: { x: number; y: number; t: number; c: number }[] = []; box: null | { x0: number; y0: number; x1: number; y1: number } = null; frames: number[] = []

  /** What each side wears: the dye in front of a picture's name, and which painted set it starts from. */
  private coats: [string, string] = ['', 'sun/']; private kits: [string, string] = ['azure', 'crimson']; private hues = ['#2f63c8', '#c22a22']; private worn_ = ''
  /** Dress both sides. Solmere has its own red pictures; Astravale is the blue original; the others are dyed from blue. */
  /** Which kingdom each side is, whatever colour it wears. */ private lands: [string, string] = ['star', 'sun']
  dress(s: Setup) { const L = liveries(s); this.lands = [kingdomId(s.me, 0), kingdomId(s.rival, 1)]; this.worn_ = `${s.me}|${s.rival}`; this.coats = L.map(q => q.id === 'star' ? '' : q.id + '/') as [string, string]; this.kits = L.map(q => q.id === 'sun' ? 'crimson' : 'azure') as [string, string]; this.hues = L.map(q => q.css) }
  /** Draw everything afresh with the present colours. */
  private repaint() { this.art.strip(); for (const q of this.worn.values()) if (q.own) q.t.destroy(true); this.worn.clear(); this.len.clear(); for (const v of [...this.blds.values(), ...this.units.values()]) { v.key = '?'; v.s.texture = Texture.EMPTY } if (this.flag) { this.set(this.flag, this.coats[0] + 'rally_flag'); this.set(this.glider, this.coats[0] + 'glider.0'); this.set(this.glider1, this.coats[1] + 'glider.0') } }

  async init(host: HTMLElement) {
    await this.app.init({ preference: 'webgl', resizeTo: window, resolution: Math.min(devicePixelRatio, 2), autoDensity: true, background: '#000000', antialias: false }); host.append(this.app.canvas); this.app.canvas.setAttribute('aria-label', 'Battlefield')
    this.art.vat = new Vat(this.app.renderer); this.app.canvas.addEventListener('webglcontextrestored', () => setTimeout(() => this.repaint(), 50)); this.app.ticker.stop(); this.world.addChild(this.ground, this.wet, this.flat, this.rings, this.shade, this.main, this.air, this.over); this.app.stage.addChild(this.world, this.bars)
    this.T.smoke = soft(32, [[0, 'rgba(255,255,255,.75)'], [.5, 'rgba(255,255,255,.35)'], [1, 'rgba(255,255,255,0)']]); this.T.fire = soft(24, [[0, 'rgba(255,250,200,1)'], [.35, 'rgba(255,180,60,.9)'], [.7, 'rgba(220,70,10,.45)'], [1, 'rgba(120,20,0,0)']]); this.T.dot = soft(8, [[0, '#fff'], [.6, '#fff'], [1, 'rgba(255,255,255,0)']])
    { // a broken patch of sea foam: many small bubbles, thinning towards the edge
      const c = document.createElement('canvas'), g = c.getContext('2d')!; c.width = c.height = 64; let q = 5; const R = () => (q = (q * 16807) % 2147483647) / 2147483647
      for (let i = 0; i < 150; i++) { const a = R() * 6.28, r = Math.sqrt(R()) * 28, b = .7 + R() * 2.1; g.fillStyle = `rgba(255,255,255,${(1 - r / 31) * (.25 + R() * .5)})`; g.beginPath(); g.arc(32 + Math.cos(a) * r, 32 + Math.sin(a) * r, b, 0, 6.29); g.fill() } this.T.foam = Texture.from(c) }
    { // one soft ripple, thicker here and thinner there, so it looks brushed on
      const c = document.createElement('canvas'), g = c.getContext('2d')!; c.width = c.height = 128; for (let i = 0; i < 72; i++) { const a = i / 72 * 6.283, n = .5 + .3 * Math.sin(a * 2 + 1) + .2 * Math.sin(a * 5); for (const [w, q] of [[9, .1], [5, .16], [2.2, .3]]) { g.strokeStyle = `rgba(255,255,255,${q * n})`; g.lineWidth = w; g.beginPath(); g.arc(64, 64, 54 + Math.sin(a * 3) * 1.2, a, a + .1); g.stroke() } } this.T.ring = Texture.from(c) }
    { // water lapping round somebody's legs: dense in the middle, ragged and thin at the rim
      const c = document.createElement('canvas'), g = c.getContext('2d')!; c.width = 128; c.height = 48; let q = 11; const R = () => (q = (q * 16807) % 2147483647) / 2147483647
      for (let i = 0; i < 420; i++) { const a = R() * 6.283, r = Math.sqrt(R()), b = 1.5 + R() * 5, n = 1 - r * r; g.fillStyle = R() < .5 ? `rgba(236,246,247,${n * .3})` : `rgba(150,190,200,${n * .22})`; g.beginPath(); g.ellipse(64 + Math.cos(a) * r * 54, 24 + Math.sin(a) * r * 17, b * 1.5, b * .8, 0, 0, 6.29); g.fill() } this.T.lap = Texture.from(c) }
    const bar = (w: number, h: number, f: (g: CanvasRenderingContext2D) => void) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')!); return Texture.from(c) }
    this.T.arrow = bar(30, 5, g => { g.fillStyle = '#6e4a24'; g.fillRect(3, 2, 22, 1.4); g.fillStyle = '#e9e2d0'; g.fillRect(0, 1, 7, 3); g.fillStyle = '#c9ced2'; g.fillRect(25, 1, 5, 3) }); this.T.bolt = bar(42, 7, g => { g.fillStyle = '#54371b'; g.fillRect(2, 2, 32, 3); g.fillStyle = '#b8bec4'; g.beginPath(); g.moveTo(32, 0); g.lineTo(42, 3.5); g.lineTo(32, 7); g.fill() })
    this.T.ball = soft(7, [[0, '#8a8a90'], [.5, '#33343a'], [.9, '#15151a'], [1, 'rgba(0,0,0,0)']]); this.T.rock = soft(12, [[0, '#c9bda6'], [.6, '#8c816d'], [.92, '#4d463a'], [1, 'rgba(0,0,0,0)']]); this.T.boulder = soft(16, [[0, '#d3c7b0'], [.6, '#8f846f'], [.92, '#4a4337'], [1, 'rgba(0,0,0,0)']])
    this.fogC.width = this.fogC.height = FOG; this.fogImg = new ImageData(FOG, FOG); this.fogT = Texture.from(this.fogC); this.fog = new Sprite(this.fogT)
  }

  async loadBattle(map: MapData, step: (f: number) => void, setup: Setup | null = null) {
    this.clear(); this.map = map; this.worn_ = ''; if (setup) this.dress(setup); if (!setup?.forts) this.art.forget('forts'); for (const [id, l] of Object.entries(LANDSETS)) if (!this.lands.includes(id)) l.forEach(k => this.art.forget(k))
    const jobs: (() => Promise<unknown>)[] = ['town', 'works', 'land', ...setup?.forts ? ['forts'] : [], ...new Set(this.lands.flatMap(id => LANDSETS[id] ?? []))].filter(k => !this.art.has(k)).map(k => () => this.art.load(k)); if (setup) jobs.push(async () => { await this.art.people(); await Promise.all(['villager', 'villagerf', 'king', 'militia'].map(q => this.art.warm(`${this.kits[0] === 'crimson' ? '' : this.coats[0]}${q}.${this.kits[0]}`))) })
    this.land = new Ground(map, this.ground); jobs.push(() => this.land.start()); jobs.push(async () => { this.water = await Water.load(map); if (this.water) this.wet.addChild(this.water.mesh) }); jobs.push(async () => { this.town = await Town.load(map); this.wet.addChild(this.town.mesh) })
    if (!this.fx.puff0) jobs.push(async () => { const j = await (await fetch('art/fx.json')).json() as { sets: Record<string, number[][]> }, t = await picture('art/fx.webp'); for (const [k, q] of Object.entries(j.sets)) this.fx[k] = q.map(([x, y, w, h]) => new Texture({ source: t.source, frame: new Rectangle(x, y, w, h) })) })
    let n = 0; await Promise.all(jobs.map(async j => { await j(); step(++n / jobs.length) }))
    this.art.borrow(); setTimeout(() => void this.loadBroken(), 2500)
    // fog canvas cells run along world x and y; map them to the screen with an affine matrix
    const o = px(-HALF, -HALF), a = px(-HALF + 2, -HALF), b = px(-HALF, -HALF + 2); this.fog.setFromMatrix(new Matrix(a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1], o[0], o[1])); this.air.addChild(this.fog); this.fogA.fill(255)
    this.flag = this.sprite(this.coats[0] + 'rally_flag'); this.flag.scale.set(this.scale('rally_flag')); this.main.addChild(this.flag); this.flag.visible = false; this.glider = this.sprite(this.coats[0] + 'glider.0'); this.air.addChild(this.glider); this.glider.visible = false; this.glider1 = this.sprite(this.coats[1] + 'glider.0'); this.air.addChild(this.glider1); this.glider1.visible = false; this.main.addChild(this.ghost); this.ghost.zIndex = 1e6
  }
  /** Buildings by where they stand on screen, so everybody can be drawn on the right side of a wall. */
  private near = new Map<number, Building[]>(); private nearN = ''
  private streets(B: Building[]) {
    const n = `${B.length}.${B.length ? B[B.length - 1].id : 0}.${this.warm >> 5}`; if (n === this.nearN) return; this.nearN = n; this.near.clear()
    for (const b of B) { if (b.ruin || b.t === 'spikes') continue; const R = (isAngled(b.t) ? b.w * .71 : (b.w + b.d) / 2) + 2, p = b.x + b.y, q = b.x - b.y; for (let i = Math.floor((p - R) / 16); i <= Math.floor((p + R) / 16); i++) for (let j = Math.floor((q - R) / 16); j <= Math.floor((q + R) / 16); j++) { const k = i * 1000 + j, l = this.near.get(k); if (l) l.push(b); else this.near.set(k, [b]) } }
  }
  /** Depth of somebody at x, y. The middle of a long building says little about its corners, so each building nearby is asked which side of its walls the person is on. */
  depth(x: number, y: number) {
    const z = x - y, l = this.near.get(Math.floor((x + y) / 16) * 1000 + Math.floor(z / 16)); if (!l) return z; let lo = -1e9, hi = 1e9
    for (const b of l) { const c = b.x - b.y, f = side(b, x, y); if (f > 0) { if (c > lo) lo = c } else if (f < 0 && c < hi) hi = c }
    return lo >= hi ? z : z <= lo ? lo + .02 + (z - lo) * 1e-4 : z >= hi ? hi - .02 + (z - hi) * 1e-4 : z
  }
  clear() { this.land?.free(); this.water?.free(); this.town?.free(); this.land = this.town = undefined!; this.water = null; this.art.strip(); this.doomed.clear(); this.warm = 0; for (const q of this.worn.values()) if (q.own) q.t.destroy(true); this.worn.clear(); for (const c of [this.ground, this.wet, this.flat, this.shade, this.main, this.air]) c.removeChildren(); this.units.clear(); this.blds.clear(); this.nodes.clear(); this.nodeSh.clear(); this.parts = []; this.pool = []; this.shots = []; this.corpses = []; this.falls = []; this.shards = []; this.scars = []; this.kick.clear(); this.trees.clear(); this.veil.clear(); this.veilSig = ''; this.beasts.clear(); this.len.clear(); this.markers = []; this.selected.clear() }
  sprite(k: string) { const s = new Sprite(Texture.EMPTY); this.set(s, k); return s }
  set(s: Sprite, k: string) { const f = this.art.get(k); if (!f) return false; s.texture = f.t; s.pivot.set(f.ax, f.ay); return true }
  private scale(k: string) { k = bare(k); return (SCALE[k] ?? SCALE[k.split('.')[0]] ?? 1) * (this.art.raw(k)?.k ?? 1) }

  /** Pictures cut off at the waterline, four depths of each: people wading in and out. */
  private cuts = new WeakMap<object, Texture[]>()
  /** Somebody in the water. At the bank he wades, cut off at the waterline; further out he has pictures of his own (made by art/blender/swim-refs/make-swim.mjs): twelve through one stroke of both arms, eight treading water. */
  private swim(u: Unit, v: UView, X: number, Y: number, dir: number, big: number, dt: number, paused: boolean) {
    const go = u.an === 'walk', deep = v.dip!, turn = (this.time / (go ? 1.35 : 2.6) + u.id * .37) % 1, who = u.t === 'villager' ? u.female ? 'villagerf' : 'villager' : u.t, pic = `${u.coat ? u.coat + '/' : this.coats[u.team]}${who}.${this.kits[u.team]}.${go ? 'swim' + Math.floor(turn * 12) : 'tread' + Math.floor(turn * 8)}.${dir}`
    v.swam = true; const afloat = this.art.known(pic) && this.art.ready(pic) && deep > .6
    if (afloat) { this.set(v.s, pic); v.s.position.set(X, Y + (1 - deep) * 5) } else {
      const f = this.art.get(v.key); if (!f) return; const step = Math.min(3, Math.floor(deep * 6)), under = (.22 + step * .26) * COS * PPM * TALL / big; let list = this.cuts.get(f.t); if (!list) this.cuts.set(f.t, list = [])
      const F = f.t.frame, line = Math.max(6, Math.min(F.height, f.ay - under)); let t = list[step]; if (!t || t.source !== f.t.source) t = list[step] = new Texture({ source: f.t.source, frame: new Rectangle(F.x, F.y, F.width, line) }); v.s.texture = t; v.s.pivot.set(f.ax, line); v.s.position.set(X, Y + 2)
      // water laps in front of him, over the cut
      const L = v.lap ??= this.main.addChild(new Sprite(this.T.lap)); L.anchor.set(.5); L.position.set(X, Y + 1); L.scale.set((Math.min(F.width, 72) * big + 12) / 128 * (1 + .06 * Math.sin(this.time * 9)), .42); L.zIndex = v.s.zIndex + .01; L.alpha = Math.min(.8, deep * 5)
    }
    if (v.lap) v.lap.visible = !afloat
    // ripples start at his chest and widen; he leaves them behind, so they draw his wake. Water flies up where a hand goes in and behind the kicking feet
    const dive = afloat && !v.afloat; v.afloat = afloat; if (paused || this.parts.length > 300) return; const c = Math.cos(u.dir), s = Math.sin(u.dir), r = () => Math.random() - .5, beat = Math.floor((turn + .44) * 2) % 2
    if ((v.ring = (v.ring ?? 0) - dt) < 0) { v.ring = go ? .42 : 1.1; const f = go ? .35 : 0; this.puff('ring', v.x + c * f, v.y + s * f, 0, { T: go ? 1.9 : 2.6, s0: go ? .16 : .24, s1: go ? .74 : .66, a: (go ? .75 : .5) * deep, c: 0xe8f4f5 }) }
    if (dive) for (let i = 0; i < 9; i++) this.puff('foam', v.x + c * (i % 3 - 1) * .5 + r() * .5, v.y + s * (i % 3 - 1) * .5 + r() * .5, .1, { T: .8, s0: .3, s1: .75, a: .9, vz: .7, vx: r(), vy: r(), c: 0xf4fafa })
    if (!go || !afloat) { v.beat = undefined; return }
    if (v.beat !== undefined && beat !== v.beat) { const e = beat ? 1 : -1; for (let i = 0; i < 3; i++) this.puff('foam', v.x + c * .72 + s * e * .22 + r() * .15, v.y + s * .72 - c * e * .22 + r() * .15, .06, { T: .55, s0: .14, s1: .34, a: .85, vz: .8, vx: r() * .7, vy: r() * .7, c: 0xf4fafa }) } v.beat = beat
    if (Math.random() < dt * 9) this.puff('foam', v.x - c * .8 + r() * .3, v.y - s * .8 + r() * .3, 0, { T: 1.1, s0: .16, s1: .46, a: .6, vx: -c * .2, vy: -s * .2, c: 0xf4fafa })
  }

  // ------------------------------------------------------------ camera
  /** Screen covered by panels on each side, so the edge of the map can be brought out from under them. */
  inset = { l: 0, r: 0, t: 0, b: 0 }
  clamp() { const w = this.map.w * PPM / 2 - 40, h = this.map.d * SIN * PPM / 2 - 40, c = this.cam, i = this.inset; c.z = Math.max(this.W / w / 2, this.H / h / 2, .34, Math.min(1.6, c.z)); const vw = this.W / c.z / 2, vh = this.H / c.z / 2, mid = (a: number, q: number, z: number) => a > z ? (a + z) / 2 : Math.max(a, Math.min(z, q)); c.x = mid(-w + vw - i.l / c.z, c.x, w - vw + i.r / c.z); c.y = mid(-h + vh - i.t / c.z, c.y, h - vh + i.b / c.z) }
  look(x: number, y: number) { [this.cam.x, this.cam.y] = px(x, y); this.clamp() }
  zoom(k: number, mx = this.W / 2, my = this.H / 2) { const a = this.toArt(mx, my); this.cam.z *= k; this.clamp(); const b = this.toArt(mx, my); this.cam.x += a[0] - b[0]; this.cam.y += a[1] - b[1]; this.clamp() }
  toArt(mx: number, my: number): [number, number] { return [(mx - this.W / 2) / this.cam.z + this.cam.x, (my - this.H / 2) / this.cam.z + this.cam.y] }
  toWorld(mx: number, my: number) { return unpx(...this.toArt(mx, my)) }
  toScreen(x: number, y: number, z = 0): [number, number] { const [a, b] = px(x, y, z); return [(a - this.cam.x) * this.cam.z + this.W / 2, (b - this.cam.y) * this.cam.z + this.H / 2] }

  // ------------------------------------------------------------ frames
  dir(a: number): [number, boolean] { let k = Math.round((-Math.PI / 4 - a) / (Math.PI / 4)) % 8; if (k < 0) k += 8; return k <= 4 ? [k, false] : [8 - k, true] }
  /** How many frames an animation has, read from the atlas so richer sheets need no code change. */
  private count(k: string) { let n = this.len.get(k); if (n === undefined) { n = 0; while (this.art.known(`${k}${n}.0`)) n++; this.len.set(k, n) } return n }
  private len = new Map<string, number>()
  /** The machine of a player: weapon and extra stand on the deck of the body and turn with it. */
  private mount(u: Unit, v: UView, dir: number, m: boolean, at: number, k: number) {
    const [body, gun, extra] = partsOf(u.t)!, q = DECK[body], a = Math.round(u.dir / (Math.PI / 4)) * Math.PI / 4, c = Math.cos(a), s = Math.sin(a), T = v.top ??= [new Sprite(), new Sprite()].map(e => this.main.addChild(e)), shot = u.an === 'act' && at < .9 ? `act${Math.min(2, Math.floor(at / .3))}` : 'idle0'
    T.forEach((e, i) => { const f = i ? -q.extra : q.gun, [x, y] = px(c * f, s * f, q.z); e.visible = this.set(e, `${this.coats[u.team]}own_${i ? extra : gun}.azure.${i ? 'idle0' : shot}.${dir}`); e.position.set(v.s.x + x * k, v.s.y + y * k); e.scale.copyFrom(v.s.scale); e.zIndex = v.s.zIndex + (i ? s - c > .1 ? .03 : .01 : .02); e.tint = v.s.tint; e.alpha = v.s.alpha; void m })
  }
  /** The pictures of the parts are only fetched when somebody has a machine. */
  private crafts() { if (this.art.has('own') || this.asked) return; this.asked = true; void this.art.load('own').then(() => { this.len.clear(); for (const v of this.units.values()) v.key = '' }).catch(() => { this.asked = false }) } private asked = false
  look2(u: Unit) { const own = partsOf(u.t); if (own) { this.crafts(); return 'own_' + own[0] } if (u.t === 'decoy') return 'king'; if (u.t === 'general') return 'champion'; if (u.t === 'spy') return u.mask ? 'villager' : 'assassin'; if (u.t !== 'villager') return u.t; if (u.car && (u.ph === 'back' || u.ph === 'out')) return LOAD[u.car.r]; if (u.o?.k === 'build') return u.haul ? LOAD[u.haul] : 'builder'; if (u.job && u.o?.k === 'gather') return TOOL[u.job.r]; return u.female ? 'villagerf' : 'villager' }
  bkey(b: Building) { const k = this.plain(b); return k && this.coats[b.team] + k }
  private plain(b: Building) { if (b.t === 'fort' && b.ruin) return 'fortold'; const rot = isAngled(b.t) ? b.rot : b.rot % 2, broke = Math.round(rot / 4) % 6; if (b.ruin && b.p < 1 && this.art.known(`${this.base(b.t, b.tier ?? 1, b.team)}.sx`)) return `${this.base(b.t, b.tier ?? 1, b.team)}.sx`; if (b.ruin) return b.t === 'palisade' || b.t === 'palgate' ? `palruin.${broke}` : b.t === 'wall' || b.t === 'gate' ? `wallruin.${broke}` : b.t === 'spikes' ? '' : this.art.known(`${this.base(b.t, b.tier ?? 1, b.team)}.s0`) ? `${this.base(b.t, b.tier ?? 1, b.team)}.s0` : 'warehouse.s0'; if (isAngled(b.t)) { const s = `${b.t}${rot}.${b.p < .45 ? 's1' : 's3'}`; return b.p < 1 && this.art.known(s) ? s : `${b.t}.${rot}` } const n = this.base(b.t, b.tier ?? 1, b.team), F = this.kits[b.team]; if (b.p < 1) { const s = `${n}.s${Math.min(4, 1 + Math.floor(b.p * 4))}`; if (this.art.known(s)) return s; if (this.art.known(`${n}.s1`)) return `${n}.s1` } return this.art.known(`${n}.${F}`) ? `${n}.${F}` : `${n}.azure` }
  private base(t: string, tier: number, team: number) { const k = this.common(t, tier, team), own = OWN[this.lands[team]]; if (!own) return k; const q = own + (k.startsWith('house') ? 'h' + k.slice(5) : k); return this.art.known(q + '.azure') ? q : k }
  private common(t: string, tier: number, team: number) { return t === 'tc' ? `tc${Math.min(tier, team ? 4 : 5)}` : t === 'house' ? (this.world_.s.teams[team].tier >= 3 ? 'house3' : 'house1') : t === 'tunnelexit' ? 'tunnel' : t === 'fort' ? 'keep' : t }
  private world_!: World

  // ------------------------------------------------------------ effects
  puff(kind: 'smoke' | 'fire' | 'dot' | 'foam' | 'ring', x: number, y: number, z: number, o: Partial<{ vx: number; vy: number; vz: number; g: number; T: number; a: number; s0: number; s1: number; c: number }> = {}) {
    if (this.parts.length > 420) return; const s = this.pool.pop() ?? new Sprite(); const fr = kind === 'smoke' ? this.fx[Math.random() < .5 ? 'puff0' : 'puff1'] : undefined; s.texture = fr?.[0] ?? this.T[kind]; s.anchor.set(.5, fr ? .56 : .5); s.rotation = fr ? Math.random() * 1.2 - .6 : 0; s.tint = o.c ?? 0xffffff; s.blendMode = kind === 'fire' ? 'add' : 'normal'; if (kind === 'foam' || kind === 'ring') { if (kind === 'foam') s.rotation = Math.random() * 6.28; this.flat.addChild(s) } else this.air.addChildAt(s, 0); this.parts.push({ s, low: kind === 'foam' || kind === 'ring', x, y, z, vx: o.vx ?? 0, vy: o.vy ?? 0, vz: o.vz ?? 0, g: o.g ?? 0, t: 0, T: o.T ?? 1, a: o.a ?? 1, s0: (o.s0 ?? .5) * (fr ? .95 : 1), s1: (o.s1 ?? 1) * (fr ? .8 : 1), fr })
  }
  /** Play one filmed effect: an explosion, a muzzle blast, a burst of dust. */
  private play(set: string, x: number, y: number, z: number, o: { T: number; s: number; a?: number; ax?: number; ay?: number; rot?: number; c?: number; vz?: number }) {
    const fr = this.fx[set]; if (!fr || this.parts.length > 520) return; const s = this.pool.pop() ?? new Sprite(); s.texture = fr[0]; s.anchor.set(o.ax ?? .5, o.ay ?? .5); s.rotation = o.rot ?? 0; s.tint = o.c ?? 0xffffff; s.blendMode = 'normal'; this.air.addChildAt(s, Math.max(0, this.air.children.indexOf(this.fog))); const m = o.rot === undefined && Math.random() < .5 ? -1 : 1
    this.parts.push({ s, x, y, z, vx: 0, vy: 0, vz: o.vz ?? 0, g: 0, t: 0, T: o.T, a: o.a ?? 1, s0: o.s * m, s1: o.s * m, fr, hold: true })
  }
  /** The break-down stages cut from the real models arrive in the background; until then damage is painted on. */
  private async loadBroken() {
    if (this.art.f.has('#broken')) return; try { await this.art.load('broken') } catch { return }
    this.art.f.set('#broken', { t: Texture.EMPTY, ax: 0, ay: 0, w: 0, h: 0 }); for (const v of [...this.blds.values(), ...this.units.values()]) if (v.key.includes('|')) { v.key = '?'; v.s.texture = Texture.EMPTY }
    for (const q of this.worn.values()) if (q.own) q.t.destroy(true); this.worn.clear()
  }
  /** A stage rendered from the broken model, dyed like any other picture. */
  private broken(key: string, stage: number): Worn | 'coming' | undefined {
    const p = bare(key).split('.'), name = p[0].replace(/^windmill\d$/, 'windmill'), id = [name, `d${stage}`, ...p.slice(2)].join('.'), f = this.art.get(coat(key) + id); if (!f) return; if (f.t.source === Texture.EMPTY.source) return 'coming'
    return { t: f.t, at: (this.art.at.get(id) ?? []).map(([x, y]): [number, number] => [f.ax + x / (f.k ?? 1), f.ay + y / (f.k ?? 1)]), key: coat(key) + id }
  }
  /** Battle damage painted into a sprite: soot, cracks, holes with charred rafters, then whole pieces missing. Kept per picture and stage, so nothing extra is downloaded. */
  private damage(key: string, stage: number, machine: boolean) {
    const id = `${key}|${stage}`, have = this.worn.get(id); if (have) return have; const real = this.broken(key, stage); if (real === 'coming') return; if (real) { this.worn.set(id, real); return real } const f = this.art.raw(key); if (!f) return; if (f.t.source === Texture.EMPTY.source) { if (f.of) void this.art.warm(f.of); return } // the undyed picture is on its way
    let sd = 7; for (const q of machine ? bare(key).split('.')[0] : bare(key)) sd = (sd * 31 + q.charCodeAt(0)) >>> 0; const R = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296 }
    const c = document.createElement('canvas'), F = f.t.frame, w = c.width = Math.ceil(F.width), h = c.height = Math.ceil(F.height), g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(f.t.source.resource as CanvasImageSource, F.x, F.y, F.width, F.height, 0, 0, w, h); if (coat(key) && !f.red) dyeCanvas(c, coat(key).slice(0, -1), care(f, coat(key).slice(0, -1)))
    const px_ = g.getImageData(0, 0, w, h).data, solid = (x: number, y: number) => x > 0 && y > 0 && x < w && y < h && px_[((y | 0) * w + (x | 0)) * 4 + 3] > 250 && px_[((y | 0) * w + (x | 0)) * 4] + px_[((y | 0) * w + (x | 0)) * 4 + 1] > 34
    const r0 = Math.max(4, Math.min(26, Math.sqrt(w * h) * (machine ? .05 : .055))), at: [number, number][] = [], want = machine ? [0, 2, 4, 6][stage] : [0, 3, 6, 9][stage], low = f.ay - (machine ? 0 : r0 * 1.2)
    for (let i = 0; i < 260 && at.length < want; i++) { const x = w * (.06 + R() * .88), y = low * (.05 + R() * .93), q = r0 * .8; if (!solid(x, y) || !solid(x - q, y) || !solid(x + q, y) || !solid(x, y - q) || !solid(x, y + q) || at.some(([a, b]) => Math.hypot(a - x, b - y) < r0 * 2.6)) continue; at.push([x, y]) }
    const jag = (x: number, y: number, r: number, k = .72) => { g.beginPath(); const n = 11, o = R() * 6; for (let i = 0; i < n; i++) { const a = o + i / n * Math.PI * 2, q = r * (.62 + R() * .62); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q * k) } g.closePath() }
    g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(38,24,12,${.05 + stage * .055})`; g.fillRect(0, 0, w, h)
    for (const [x, y] of at) for (let i = 0; i < 3; i++) { const r = r0 * (1.7 + R() * 1.5), a = x + (R() - .5) * r0 * 1.6, b = y - R() * r0 * 1.9, q = g.createRadialGradient(a, b, 0, a, b, r); q.addColorStop(0, `rgba(14,10,7,${.34 + stage * .09})`); q.addColorStop(1, 'rgba(14,10,7,0)'); g.fillStyle = q; g.fillRect(a - r, b - r, r * 2, r * 2) }
    const lines = Math.round(want * 1.4); for (let i = 0; i < lines; i++) { let x = w * (.1 + R() * .8), y = low * (.2 + R() * .75); g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 5; j++) { x += (R() - .5) * r0 * .9; y += R() * r0 * .75; g.lineTo(x, y) } g.strokeStyle = 'rgba(18,13,9,.75)'; g.lineWidth = .8 + R(); g.stroke() }
    at.forEach(([x, y], i) => { if (stage === 1 && i > 1) return; const r = r0 * (.62 + stage * .17) * (.8 + R() * .45); jag(x, y, r * 1.18); g.fillStyle = 'rgba(44,31,21,.92)'; g.fill(); g.save(); jag(x, y, r); g.fillStyle = '#0b0806'; g.fill(); g.clip()
      const q = g.createLinearGradient(x, y - r, x, y + r); q.addColorStop(0, 'rgba(0,0,0,.6)'); q.addColorStop(1, stage > 1 && i % 2 === 0 ? 'rgba(150,52,10,.55)' : 'rgba(62,44,30,.55)'); g.fillStyle = q; g.fillRect(x - r * 1.3, y - r * 1.3, r * 2.6, r * 2.6); const sl = R() < .5 ? -.55 : .55; for (let j = -1; j <= 1; j++) { g.beginPath(); g.moveTo(x + j * r * .62 - r * sl, y - r * 1.2); g.lineTo(x + j * r * .62 + r * sl * (.2 + R()), y + r * (R() * 1.2)); g.strokeStyle = ['#3a2818', '#23170e', '#4b3521'][j + 1]; g.lineWidth = Math.max(1.2, r * .15); g.stroke() } g.restore()
      g.beginPath(); g.ellipse(x, y + r * .1, r * 1.02, r * .74, 0, .15 * Math.PI, .85 * Math.PI); g.strokeStyle = 'rgba(196,172,138,.42)'; g.lineWidth = 1; g.stroke() })
    if (stage === 3) for (let i = 0, n = machine ? 2 : 4; i < n; i++) { const x = w * (.14 + (i + R() * .8) / n * .74); let y = 0; while (y < low && !solid(x, y)) y++; if (y >= low * .8) continue; const r = r0 * (machine ? 1.1 : 1.5) * (.8 + R() * .6), q = g.createRadialGradient(x, y, r * .5, x, y, r * 2.1); q.addColorStop(0, 'rgba(10,7,5,.92)'); q.addColorStop(1, 'rgba(10,7,5,0)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = q; g.fillRect(x - r * 2.1, y - r * 2.1, r * 4.2, r * 4.2); g.globalCompositeOperation = 'destination-out'; jag(x, y - r * .1, r, .95); g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-over'; if (!machine) for (let j = 0; j < 2; j++) { const a = x + (R() - .5) * r; g.beginPath(); g.moveTo(a, y + r * .95); g.lineTo(a + (R() - .5) * r * .9, y - r * (.1 + R() * .5)); g.strokeStyle = '#2a1c11'; g.lineWidth = Math.max(1.4, r * .13); g.stroke() } }
    if (stage > 1 && !machine) { g.globalCompositeOperation = 'source-over'; for (const [x] of at) for (let j = 0; j < 5; j++) { const a = x + (R() - .5) * r0 * 3, b = Math.min(h - 6, f.ay + (R() - .35) * r0 * 2 + Math.abs(a - f.ax) * -.25), r = r0 * (.12 + R() * .24); if (!solid(a, b)) continue; const v = 78 + R() * 62; g.fillStyle = 'rgba(0,0,0,.4)'; jag(a + r * .5, b + r * .35, r); g.fill(); g.fillStyle = `rgb(${v},${v * .87},${v * .7})`; jag(a, b, r); g.fill(); g.fillStyle = 'rgba(255,240,210,.2)'; jag(a - r * .2, b - r * .25, r * .5); g.fill() } }
    const out: Worn = { t: Texture.from(c), at, key, own: true }; this.worn.set(id, out); return out
  }
  /** Flames and a column of smoke stand in the holes for as long as a building stays badly damaged. */
  private burn(v: BView, stage: number, at: [number, number][], f: Frame, seed: number, W_: number) {
    const L = v.fires ??= [], n = stage < 2 || !at.length ? 0 : Math.min(at.length, stage === 2 ? 3 : W_ > 7 ? 5 : 3), smoke = !at.length ? 0 : stage === 3 && W_ > 7 ? 2 : 1, all = n * 2 + smoke; while (L.length < all) { const s = new Sprite(); this.main.addChild(s); L.push(s) } while (L.length > all) L.pop()!.destroy(); const k = v.s.scale.x, big = Math.max(.42, Math.min(1.05, W_ * .085)), t = this.time
    L.forEach((s, i) => {
      const kind = i < n ? 'fire' : i < n + smoke ? 'smoke' : 'light', j = kind === 'fire' ? i : kind === 'smoke' ? (i - n) * 2 : i - n - smoke, main = stage === 3 && j === 0 && !!this.fx.inferno0, set = kind === 'light' ? [this.T.dot] : this.fx[kind === 'smoke' ? 'plume0' : main ? 'inferno0' : `flame${(seed + i) % 2}`]; s.visible = v.s.visible && !!set; if (!s.visible) return
      const [x, y] = at[j % at.length], X = v.s.x + (x - f.ax) * k, Y = v.s.y + (y - f.ay) * k, size = big * (stage === 3 ? 1 : .78) * (1 - j * .1); s.texture = set[Math.floor(t * (kind === 'fire' ? 13 : 9) + seed * 3 + i * 7) % set.length]; s.blendMode = kind === 'light' ? 'add' : 'normal'; s.tint = kind === 'light' ? 0xff7a22 : 0xffffff
      if (kind === 'light') { const q = 120 * size / Math.max(1, s.texture.width) * 2; s.anchor.set(.5); s.scale.set(q, q * .8); s.alpha = .20 + .05 * Math.sin(t * 11 + i * 2) + .04 * Math.sin(t * 23 + i); s.position.set(X, Y - 10 * size) }
      else if (kind === 'fire') { s.anchor.set(.5, .93); s.scale.set((seed + i) % 2 ? -size : size, size); s.alpha = 1; s.position.set(X, Y + 8 * size) }
      else { const q = big * (stage === 1 ? .9 : 1.75); s.anchor.set(.25, .95); s.scale.set(q); s.alpha = stage === 1 ? .38 : .88; s.position.set(X, Y - 8) }
      s.zIndex = v.s.zIndex + W_ * .5 + (kind === 'fire' ? .3 : kind === 'smoke' ? .2 : .1)
    })
  }
  event(e: { k: string; x?: number; y?: number; t?: string; team?: number; n?: number; id?: number }, W: World) {
    const x = e.x ?? 0, y = e.y ?? 0, r = () => Math.random() - .5; if (e.x !== undefined && !W.visible(x, y) && e.k !== 'collapse') return
    if (e.k === 'dig') for (let i = 0; i < 4; i++) { this.puff('dot', x + r(), y + r(), .3, { T: .7, s0: .3, s1: .2, vz: 3.4 + Math.random() * 2, vx: r() * 4, vy: r() * 4, g: 12, c: 0x5b4227 }); this.puff('smoke', x + r() * 2, y + r() * 2, .3, { T: 1.2, s0: .3, s1: 1.3, a: .45, vz: .8, c: 0x9b8058 }) }
    // guns and engines kick back; cannon throw a tongue of flame, a rolling cloud and dust off the ground
    if (e.k === 'fire' && e.id && (e.t === 'ball' || e.t === 'boulder' || e.t === 'rock')) this.kick.set(e.id, { t: 0, a: e.n ?? 0, p: e.t === 'ball' ? 1 : .35 })
    const gun = e.k === 'fire' && e.id ? W.uid.get(e.id)?.t : undefined; if (gun === 'handgun' || gun === 'musketeer' || gun === 'organgun') { const [a, b] = px(Math.cos(e.n!), Math.sin(e.n!)); this.play('muzzle0', x + Math.cos(e.n!) * .9, y + Math.sin(e.n!) * .9, 1.35, { T: .55, s: gun === 'organgun' ? .55 : .36, ax: .06, rot: Math.atan2(b, a) }); if (Math.random() < .5) this.puff('smoke', x + Math.cos(e.n!) * 1.6, y + Math.sin(e.n!) * 1.6, 1.4, { T: 1.6, s0: .25, s1: .8, a: .6, vz: .5, c: 0xe8e4da }) }
    if (e.k === 'fire' && e.t === 'ball' && !gun && e.n !== undefined) { const c = Math.cos(e.n), q = Math.sin(e.n), [ma, mb] = px(c, q); this.play('muzzle0', x + c * 1.3, y + q * 1.3, 1.3, { T: .8, s: 1, ax: .06, rot: Math.atan2(mb, ma) }); this.play('dust0', x, y, 0, { T: 1.3, s: .6, a: .55, ay: .88 }); for (let i = 0; i < 4; i++) { const f = 1.2 + i * .42; this.puff('smoke', x + c * f, y + q * f, 1.3, { T: 1.2 + Math.random() * .9, s0: .3, s1: 1.35, a: .5, vz: 1.3, vx: c * (6 - i * .7) * Math.random(), vy: q * (6 - i * .7) * Math.random(), c: 0xefeae0 }) } for (let i = 0; i < 5; i++) this.puff('smoke', x + r() * 3, y + r() * 3, .15, { T: .9, s0: .3, s1: 1.2, a: .4, vx: r() * 5, vy: r() * 5, c: 0xb9a583 }); for (let i = 0; i < 5; i++) this.puff('dot', x + c * 1.6, y + q * 1.6, 1.3, { T: .35, s0: .14, s1: .04, vx: c * 9 + r() * 5, vy: q * 9 + r() * 5, vz: 1 + r(), g: 6, c: 0xffb347 }); this.shake = Math.max(this.shake, 2.2) }
    if (e.k === 'land' && (e.t === 'ball' || e.t === 'boulder' || e.t === 'rock')) { const s = new Sprite(this.T.smoke), [X, Y] = px(x, y); s.anchor.set(.5); s.tint = 0x1c130a; s.position.set(X, Y); s.width = e.t === 'boulder' ? 120 : 76; s.height = s.width * .62; s.alpha = .6; this.flat.addChild(s); this.scars.push({ s, t: 0 }); if (this.scars.length > 60) this.scars.shift()!.s.destroy() }
    if (e.k === 'fire' && (e.t === 'ball')) { for (let i = 0; i < 2; i++) this.puff('smoke', x + r(), y + r(), 1.4, { T: 1 + Math.random() * .6, s0: .25, s1: .95, a: .45, vz: 1.2, vx: r() * 2, vy: r() * 2, c: 0xe8e4da }) }
    if (e.k === 'land' && e.t === 'shot') for (let i = 0; i < 2; i++) this.puff('smoke', x + r() * .4, y + r() * .4, .1, { T: .5, s0: .1, s1: .4, a: .5, vz: 1.2, c: 0xb9a583 })
    if (e.k === 'land') { if (e.t === 'rock' || e.t === 'boulder' || e.t === 'ball') { const n = e.t === 'boulder' ? 6 : 4; this.play('dust0', x, y, 0, { T: 1.5, s: e.t === 'boulder' ? 1.25 : .8, ay: .88 }); if (e.t === 'ball') this.play('blast0', x, y, 0, { T: .95, s: .36, ay: .77 }); else if (e.t === 'boulder' && W.s.time > 0) this.play('blast0', x, y, 0, { T: 1.2, s: .5, ay: .77 }); for (let i = 0; i < n; i++) { this.puff('smoke', x + r() * 2, y + r() * 2, .2, { T: .8 + Math.random() * .7, s0: .4, s1: 1.4, a: .42, vz: 1.9, vx: r() * 4, vy: r() * 4, c: 0xb9a583 }); this.puff('dot', x, y, .3, { T: .7, s0: .35, s1: .25, vz: 5 + Math.random() * 3, vx: r() * 8, vy: r() * 8, g: 16, c: 0x6d5a40 }) } if (e.t === 'boulder') this.shake = Math.max(this.shake, 5) } }
    if (e.k === 'blood') { if (UNITS[e.t!].engine) for (let i = 0; i < 2; i++) this.puff('dot', x, y, 1, { T: .5, s0: .3, s1: .2, vz: 3, vx: r() * 5, vy: r() * 5, g: 14, c: 0x8a6536 }); else for (let i = 0; i < 2; i++) this.puff('dot', x, y, 1.1, { T: .35, s0: .22, s1: .12, vz: 1.6, vx: r() * 4, vy: r() * 4, g: 12, c: 0x8d1712 }) }
    if (e.k === 'slain') for (let i = 0; i < 6; i++) this.puff('dot', x, y, .8, { T: .4, s0: .22, s1: .12, vz: 1.6, vx: r() * 4, vy: r() * 4, g: 12, c: 0x8d1712 })
    if (e.k === 'clash') this.puff('fire', x, y, 1.2, { T: .1, s0: .28, s1: .1 })
    if (e.k === 'chip') this.puff('smoke', x + r() * 3, y + r() * 3, 1.5, { T: .6, s0: .3, s1: .8, a: .4, c: 0xcbb894 })
    if (e.k === 'hammer') { const st = e.t === 'stone'; for (let i = 0; i < 3; i++) this.puff('dot', x, y, .9 + Math.random() * .5, { T: .45, s0: .17, s1: .1, vz: 2 + Math.random(), vx: r() * 3.4, vy: r() * 3.4, g: 11, c: st ? 0xd8cfba : 0xd9b27a }); this.puff('smoke', x + r(), y + r(), .4, { T: 1.1, s0: .22, s1: .95, a: .38, vz: .7, vx: r(), vy: r(), c: st ? 0xc9bda3 : 0xc7a878 }); if (st && Math.random() < .5) this.puff('fire', x, y, 1, { T: .12, s0: .16, s1: .05 }) }
    if (e.k === 'chop' && e.t !== 'wood' && e.t !== 'food') { for (let i = 0; i < 2; i++) this.puff('dot', x + r() * .6, y + .6, .7, { T: .4, s0: .16, s1: .1, vz: 2.4, vx: r() * 3, vy: r() * 3, g: 11, c: 0xb8ad98 }); this.puff('smoke', x, y + .5, .3, { T: .9, s0: .2, s1: .8, a: .3, vz: .6, c: 0xc3b79e }) }
    if (e.k === 'chop' && e.t === 'wood') this.puff('dot', x, y, 1.1, { T: .5, s0: .2, s1: .15, vz: 2.4, vx: r() * 3, vy: r() * 3, g: 10, c: 0xd9b27a })
    if (e.k === 'timber') for (let i = 0; i < 9; i++) this.puff('dot', x + r() * 2, y + r() * 2, 2 + Math.random() * 3, { T: 1.1, s0: .35, s1: .2, vz: -.4, vx: r() * 2, vy: r() * 2, g: 2, c: 0x6d8f35 })
    if (e.k === 'collapse') { const w = e.n ?? 4; for (let i = 0; i < 3; i++) this.play('dust0', x + r() * w * .6, y + r() * w * .6, 0, { T: 2.4 + i * .4, s: .8 + w * .1, ay: .88 }); if (w > 5) this.play('blast0', x, y, 1, { T: 1.7, s: .5 + w * .06, ay: .77 }); for (let i = 0; i < 16; i++) this.puff('smoke', x + r() * w, y + r() * w, 1, { T: 1.4 + Math.random() * 1.6, s0: .7, s1: 2.6, a: .5, vz: 2, vx: r() * 3, vy: r() * 3, c: 0xb7a78a }); this.shake = Math.max(this.shake, w > 6 ? 9 : 4) }
    if (e.k === 'built' || e.k === 'tier') for (let i = 0; i < 14; i++) this.puff('dot', x + r() * 7, y + r() * 7, 2 + Math.random() * 4, { T: 1.2, s0: .3, s1: .1, vz: 1.5, c: 0xffdf8a })
    if (e.k === 'rank') for (let i = 0; i < 6; i++) this.puff('dot', x + r(), y + r(), 2, { T: .9, s0: .25, s1: .05, vz: 1.8, c: 0xffe08a })
    if (e.k === 'splash' || e.k === 'die' && !UNITS[e.t!].naval && !UNITS[e.t!].fly && W.map.grid[Math.floor(y + HALF)]?.[Math.floor(x + HALF)] === 'w') { for (let i = 0; i < 9; i++) this.puff('foam', x + r() * .5, y + r() * .5, .1, { T: .8, s0: .15, s1: .5, a: .8, vz: 1.6 + Math.random(), vx: r() * 1.4, vy: r() * 1.4, c: 0xf4fafa }); return }
    if (e.k === 'die') { const [d, m] = this.dir(e.n ?? 0), F = this.kits[e.team ?? 0], u = UNITS[e.t!]; if (u.engine) { this.play('blast0', x, y, u.fly ? ALT : 0, { T: 1.6, s: u.fly || u.naval ? 1 : .75, ay: .77 }); if (!u.naval) this.play('dust0', x, y, 0, { T: 1.8, s: .9, ay: .88 }); for (let i = 0; i < 7; i++) this.puff('smoke', x + r() * 2, y + r() * 2, .6, { T: 1.4, s0: .6, s1: 1.9, a: .6, vz: 1.2, c: 0x8f8371 }); return } const key = `${this.coats[e.team ?? 0]}${e.t === 'spy' ? 'assassin' : e.t}.${F}.die`, s = this.sprite(`${key}0.${d}`); [s.x, s.y] = px(x, y); const k0 = this.scale(`${key}0.${d}`) * (u.boss ? 1.18 : u.mounted ? 1 : TALL); s.scale.set(m ? -k0 : k0, k0); this.flat.addChild(s); this.corpses.push({ s, t: 0, key, dir: d, m }); if (this.corpses.length > 90) this.corpses.shift()!.s.destroy() }
  }

  /** A building breaks apart from the top down: its current picture is cut into pieces that drop, tumble and burst into dust. Works at every construction phase. */
  private shards: { s: Sprite; t: number; at: number; y0: number; fall: number; vx: number; spin: number; hit: boolean; wx: number; wy: number }[] = []
  private shatter(src: Sprite, b: Building) {
    const f = src.texture.frame, nx = Math.max(3, Math.min(9, Math.round(f.width / 42))), ny = Math.max(3, Math.min(8, Math.round(f.height / 38))), k = src.scale.x, base = src.pivot.y; if (this.shards.length > 260) return
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const w = f.width / nx, h = f.height / ny, x = i * w, y = j * h; if (y > base + 4) continue; const s = new Sprite(new Texture({ source: src.texture.source, frame: new Rectangle(f.x + x, f.y + y, w, h) })); s.anchor.set(.5); s.scale.set(k)
      const X = src.x + (x + w / 2 - src.pivot.x) * k, Y = src.y + (y + h / 2 - base) * k; s.position.set(X, Y); s.zIndex = src.zIndex + b.w + .1 + j * .01; const flat = b.t === 'farm'; this.main.addChild(s); const off = Math.abs(x + w / 2 - src.pivot.x) * .32, [wx, wy] = unpx(X, src.y - off * k)
      this.shards.push({ s, t: 0, at: .12 + (j / ny) * .55 + Math.random() * .4, y0: Y, fall: flat ? 2 : Math.max(4, (base - y - h / 2 - off) * k + Math.random() * 16), vx: (i - (nx - 1) / 2) * 9 + (Math.random() - .5) * 26, spin: (Math.random() - .5) * 2.4, hit: false, wx, wy })
    }
  }
  private tumble(dt: number) {
    for (let i = this.shards.length - 1; i >= 0; i--) {
      const q = this.shards[i]; q.t += dt; const t = q.t - q.at; if (t < 0) { q.s.x += (Math.random() - .5) * .9; continue } const d = Math.min(q.fall, 260 * t * t); if (!q.hit) { q.s.x += q.vx * dt; q.s.y = q.y0 + d; q.s.rotation += q.spin * dt }
      if (d >= q.fall && !q.hit) { q.hit = true; q.t = q.at + 10; if (Math.random() < .6) this.puff('smoke', q.wx, q.wy, .3, { T: 1.2 + Math.random(), s0: .5, s1: 2, a: .55, vz: 1.1, vx: (Math.random() - .5) * 3, vy: (Math.random() - .5) * 3, c: 0xb7a78a }) }
      if (q.hit) { q.s.alpha -= dt * 2.6; if (q.s.alpha <= 0) { q.s.texture.destroy(); q.s.destroy(); this.shards.splice(i, 1) } }
    }
  }

  // ------------------------------------------------------------ grazing animals: scenery only, never part of the saved match
  private veil = new Set<number>(); private veilSig = ''
  /** Trees standing in front of a building turn see-through, so no building is ever hidden behind leaves. */
  private uncover(W: World, dt: number) {
    const S = W.s, sig = `${S.nodes.length}.${this.trees.size}.${S.blds.map(b => b.id + (b.ruin ? 'r' : W.aware(b, 0) ? 's' : 'h')).join()}`
    if (sig !== this.veilSig) {
      this.veilSig = sig; this.veil.clear(); const B = S.blds.filter(b => (!b.ruin || b.t === 'fort') && b.t !== 'farm' && W.aware(b, 0)).map(b => { const v = this.blds.get(b.id), f = v && this.art.get(v.key), [x, y] = px(b.x, b.y), h = (b.w + b.d) * Q * PPM * .5; return { x, y, h, top: y - Math.max(60, (f?.ay ?? 120) * (f?.k ?? 1) * .85), z: b.x - b.y } })
      for (const id of this.trees) { const s = this.nodes.get(id)!, hw = s.pivot.x * Math.abs(s.scale.x) * .8, top = s.y - s.pivot.y * s.scale.y; if (B.some(b => s.zIndex > b.z && Math.abs(s.x - b.x) < hw + b.h - 14 && top < b.y - 8 && s.y > b.top + 10)) this.veil.add(id) }
    }
    const q = 1 - Math.exp(-dt * 7); for (const id of this.trees) { const s = this.nodes.get(id)!, gone = this.doomed.has(id), to = gone ? .45 : this.veil.has(id) ? .28 : 1; if (gone !== (s.tint === 0xff8f70)) s.tint = gone ? 0xff8f70 : 0xffffff; if (s.alpha !== to) s.alpha = Math.abs(s.alpha - to) < .01 ? to : s.alpha + (to - s.alpha) * q }
  }
  /** Trees that the building being placed would bring down. */ private doomed = new Set<number>()
  /** A building to point out, and for how long. */ shut?: { id: number; t: number }; private falls: { s: Sprite; t: number; d: number }[] = []; private trees = new Set<number>()
  private beasts = new Map<number, { x: number; y: number; at: number }>()
  /** Draw one animal where the rules say it is, or lying down once it has been killed. */
  private beast(n: World['s']['nodes'][number], s: Sprite, dt: number, paused: boolean) {
    let v = this.beasts.get(n.id); if (!v) this.beasts.set(n.id, v = { x: n.x, y: n.y, at: n.id % 7 }); if (!paused) { v.at += dt; const f = Math.min(1, dt * 9); v.x += (n.x - v.x) * f; v.y += (n.y - v.y) * f }
    const [d0, m] = this.dir(n.a ?? 0), dir = n.dead ? 4 : d0, go = !n.dead && Math.hypot((n.tx ?? n.x) - n.x, (n.ty ?? n.y) - n.y) > .3; const key = go ? `${n.v}.walk${Math.floor(v.at * (n.run ? 18 : 7)) % 8}.${dir}` : `${n.v}.idle${n.dead ? 0 : Math.floor(v.at * .5) % 2}.${dir}`; this.set(s, key)
    const [X, Y] = px(v.x, v.y); s.position.set(X, Y); s.zIndex = this.depth(v.x, v.y); if (n.dead) { s.scale.set(m ? -1 : 1, .82); s.rotation = m ? -1.35 : 1.35; s.tint = 0xc9b2a8; s.position.set(X - (m ? -14 : 14), Y - 8) } else s.scale.set(m ? -1 : 1, 1)
    // its shadow walks with it; pictures seen from behind the mirror have the light on the wrong side, so those get a plain soft one
    const h = this.nodeSh.get(n.id); if (h) { h.visible = !n.dead; h.position.set(X, Y); if (m || !this.art.f.has(key + '~')) { h.texture = this.T.smoke; h.pivot.set(32, 32); h.tint = 0; h.alpha = .55; h.scale.set(.95, .42) } else { this.set(h, key + '~'); h.tint = 0xffffff; h.alpha = 1; h.scale.set(this.scale(key + '~')) } }
  }

  private kick = new Map<number, { t: number; a: number; p: number }>(); private scars: { s: Sprite; t: number }[] = []
  // ------------------------------------------------------------ main draw
  draw(W: World, dt: number, alpha: number, paused: boolean) {
    if (this.worn_ !== `${W.s.setup.me}|${W.s.setup.rival}`) { this.dress(W.s.setup); this.repaint() }
    this.world_ = W; const S = W.s, t0 = performance.now(); this.W = this.app.screen.width; this.H = this.app.screen.height; if (!paused) this.time += dt; this.clamp()
    this.land.frame(this.cam, this.W, this.H, dt); this.water?.frame(this.motion ? this.time : 0, W); this.town.sync(W, id => this.blds.get(id)?.s.visible !== false); this.shake = this.motion ? Math.max(0, this.shake - dt * 14) : 0; const k = this.cam.z, sx = (Math.random() - .5) * this.shake, sy = (Math.random() - .5) * this.shake; this.world.scale.set(k); this.world.position.set(this.W / 2 - this.cam.x * k + sx, this.H / 2 - this.cam.y * k + sy)
    const [ax, ay] = this.toArt(0, 0), [bx, by] = this.toArt(this.W, this.H), see = (x: number, y: number, m: number) => x > ax - m && x < bx + m && y > ay - m && y < by + m * 1.4
    this.rings.clear(); this.bars.clear(); this.over.clear(); const G = this.rings, O = this.over, live = new Set<number>(), D = this.bars
    const hp = (sx: number, sy: number, w: number, f: number, team: number) => { D.rect(sx - w / 2 - 1, sy - 1, w + 2, 5).fill({ color: 0x120c06, alpha: .85 }).rect(sx - w / 2, sy, w * Math.max(0, f), 3).fill(team ? 0xd8412c : f > .5 ? 0x5fd23a : f > .25 ? 0xe8b52e : 0xe2542b) }
    this.uncover(W, dt)
    // trees and deposits
    for (const n of S.nodes) { let s = this.nodes.get(n.id); if (!s) { const vk = n.k === 'beast' ? `${n.v}.idle0.0` : n.v; s = this.sprite(vk); const q = this.scale(vk) * (n.k === 'tree' ? .92 + (n.id * 37 % 17) / 100 : 1); s.scale.set(q); s.tint = n.v.startsWith('t_birch') ? 0xe0d9c4 : n.k === 'beast' ? 0xe6dfcd : 0xffffff; [s.x, s.y] = px(n.x, n.y); if (this.art.f.has(vk + '~')) { const h = this.sprite(vk + '~'); h.scale.set(q * this.scale(vk + '~') / this.scale(vk)); h.position.copyFrom(s); this.shade.addChild(h); this.nodeSh.set(n.id, h) } s.zIndex = n.x - n.y; this.main.addChild(s); this.nodes.set(n.id, s); if (n.k === 'tree') this.trees.add(n.id) } if (n.k === 'beast') { s.visible = see(...px(n.x, n.y), 80) && W.visible(n.x, n.y); const h = this.nodeSh.get(n.id); if (h && !s.visible) h.visible = false; if (s.visible) { this.beast(n, s, dt, paused); if (this.hover === n.id) G.ellipse(s.x, s.y, 24, 15).stroke({ width: 2.5, color: 0xffe08a, alpha: .9 }) } continue } s.visible = see(s.x, s.y, 260) && !n.busy; if (n.k !== 'tree' && s.visible && W.s.story?.town !== false && W.known(n.x, n.y)) { const c = n.k === 'find' ? 0x7fd6ff : n.k === 'gold' ? 0xffcf3f : n.k === 'iron' ? 0xd2783c : 0xdcdcd4, X0 = this.W / 2 + (s.x - this.cam.x) * k, y = this.H / 2 + (s.y - 80 - this.cam.y) * k + Math.sin(this.time * 2 + n.id) * 4, z = 12; D.poly([X0, y - z, X0 + z, y, X0, y + z, X0 - z, y]).fill({ color: 0x1d1208, alpha: .85 }).stroke({ width: 3, color: c }); D.poly([X0 - 4, y + z + 3, X0 + 4, y + z + 3, X0, y + z + 9]).fill(c); D.circle(X0, y, 5).fill(c); G.ellipse(s.x, s.y, 74, 48).stroke({ width: 2, color: c, alpha: .35 + .2 * Math.sin(this.time * 2) }) } if (this.hover === n.id) G.ellipse(s.x, s.y, n.k === 'tree' ? 26 : 74, n.k === 'tree' ? 17 : 48).stroke({ width: 2.5, color: 0xffe08a, alpha: .9 }) }
    if (this.nodes.size > S.nodes.length) for (const [id, s] of this.nodes) if (!W.nodeId.has(id)) { this.nodes.delete(id); this.nodeSh.get(id)?.destroy(); this.nodeSh.delete(id); if (this.trees.delete(id)) this.falls.push({ s, t: 0, d: id % 2 ? 1 : -1 }); else s.destroy() }
    if (!paused) { this.tumble(dt); for (const [i, q] of this.kick) if ((q.t += dt) > .9) this.kick.delete(i); for (let i = this.scars.length - 1; i >= 0; i--) { const q = this.scars[i]; q.t += dt; q.s.alpha = .6 * Math.min(1, (24 - q.t) / 8); if (q.t > 24) { q.s.destroy(); this.scars.splice(i, 1) } } }
    // felled trees creak, crash over, and leave a stump
    for (let i = this.falls.length - 1; i >= 0; i--) { const q = this.falls[i], was = q.t; if (!paused) q.t += dt; const f = Math.min(1, q.t / 1.25); q.s.rotation = q.d * 1.42 * f * f * f; q.s.alpha = Math.max(0, Math.min(1, (6 - q.t) / 2)); if (was < 1.25 && q.t >= 1.25) { const st = this.sprite('stump'); st.scale.set(this.scale('stump')); st.position.copyFrom(q.s.position); this.flat.addChild(st); const [wx, wy] = unpx(q.s.x + q.d * 60, q.s.y); for (let j = 0; j < 8; j++) this.puff('smoke', wx + (Math.random() - .5) * 4, wy + (Math.random() - .5) * 4, .3, { T: 1, s0: .3, s1: 1.2, a: .4, vz: .8, c: 0xb9a583 }) } if (q.t > 6) { q.s.destroy(); this.falls.splice(i, 1) } }
    
    // buildings
    for (const b of S.blds) {
      live.add(b.id); let v = this.blds.get(b.id); const seen = W.aware(b, 0); if (!v) { v = { s: new Sprite(), key: '', smoke: 0, shake: 0 }; this.blds.set(b.id, v); (b.t === 'farm' ? this.flat : this.main).addChild(v.s) }
      let key = this.bkey(b); if (b.t === 'windmill' && b.p >= 1 && !b.ruin) key = `${this.coats[b.team]}windmill${1 + Math.floor(this.time * 6) % 5}.azure`; const st = b.p >= 1 && !b.ruin && !(BUILDS[b.t].line || b.t === 'spikes') ? wear(b.hp / b.max) : 0, hurt = st ? this.damage(key, st, false) : undefined, own = key; if (st) key += '|' + st; if (key !== v.key) { if (v.key && v.s.visible) { if (st > +(v.key.split('|')[1] ?? 0) && v.key !== '?') { this.play('dust0', b.x, b.y, 0, { T: 1.5, s: Math.min(1.5, .35 + b.w * .08), ay: .9 }); for (let i = 0; i < 10; i++) this.puff('dot', b.x + (Math.random() - .5) * b.w * .7, b.y + (Math.random() - .5) * b.d * .7, 2 + Math.random() * 3, { T: 1.1, s0: .22, s1: .2, a: 1, vz: 2 + Math.random() * 3, vx: (Math.random() - .5) * 5, vy: (Math.random() - .5) * 5, g: 14, c: 0xb9a98c }) } if (b.t === 'fort') { /* it only changes hands */ } else if (b.ruin) this.shatter(v.s, b); else if (b.p < 1 || /\.s\d$/.test(v.key)) for (let i = 0; i < 8; i++) this.puff('smoke', b.x + (Math.random() - .5) * b.w, b.y + (Math.random() - .5) * b.d, .4, { T: 1, s0: .4, s1: 1.4, a: .45, vz: 1, c: 0xcbb894 }) } v.key = key; if (!this.set(v.s, own)) v.s.texture = Texture.EMPTY; else if (hurt) { this.set(v.s, hurt.key); v.s.texture = hurt.t } v.s.scale.set(this.scale(hurt?.key ?? own)); const sk = `${hurt?.key ?? own}~`, sf = bare(this.art.f.has(bare(sk)) ? sk : `${own}~`); if (this.art.f.has(sf)) { v.sh ??= this.shade.addChild(new Sprite()); this.set(v.sh, sf); v.sh.scale.set(this.scale(sf)); v.sh.renderable = true } else if (v.sh) v.sh.renderable = false } const [X, Y] = px(b.x, b.y); v.s.position.set(X, Y); v.s.zIndex = b.ruin ? -1e4 : b.x - b.y; v.s.visible = see(X, Y, 560) && (b.team === 0 || seen); if (v.sh) { v.sh.position.set(X, Y); v.sh.visible = v.s.visible && !b.ruin; v.sh.alpha = v.s.alpha } if (hurt || v.fires?.length) this.burn(v, st, hurt?.at ?? [], this.art.get(hurt?.key ?? own)!, b.id, b.w); if (!v.s.visible) continue
      const line = BUILDS[b.t].line || BUILDS[b.t].gate; v.s.alpha = b.ruin && b.t !== 'fort' ? Math.max(0, Math.min(1, (60 - (S.time - b.ruin)) / 8, .15 + (S.time - b.ruin) / .9)) : b.p < 1 && (line || !/\.s\d$/.test(v.key)) ? .4 + b.p * .55 : 1; if (b.ruin) continue
      const f = b.hp / b.max; if (f < .5 && b.p >= 1 && !paused) { v.smoke -= dt; if (v.smoke < 0) { v.smoke = .7; const x = b.x + (Math.random() - .5) * b.w * .5, y = b.y + (Math.random() - .5) * b.d * .5; this.puff('smoke', x, y, 3, { T: 2.4, s0: .5, s1: 2.2, a: .5, vz: 2, vx: .7, vy: .2, c: 0x3b3630 }); if (f < .3) this.puff('dot', x, y, 3, { T: 1.1, s0: .16, s1: .05, vz: 3, vx: 1, c: 0xffa040 }) } } else if (b.q.length && !b.team && !paused && (v.smoke -= dt) < 0) { v.smoke = .5; this.puff('smoke', b.x + b.w * .2, b.y + b.d * .15, 5.4, { T: 2.6, s0: .25, s1: 1.1, a: .35, vz: 1.4, vx: .5, vy: .3, c: 0xe9e4d8 }) }
      if (b.p < 1 && !paused) { const go = b.p > (v.p ?? b.p); v.p = b.p; if (go) v.busy = .4; else v.busy = (v.busy ?? 0) - dt; if (v.busy > 0 && Math.random() < dt * (1.5 + b.w * .16)) this.puff('smoke', b.x + (Math.random() - .5) * b.w * .9, b.y + (Math.random() - .5) * b.d * .9, .3 + Math.random() * 3 * b.p, { T: 1.8, s0: .35, s1: 1.7, a: .28, vz: .7, vx: .5, vy: .2, c: 0xcfbf9d }) }
      const sel = this.selected.has(b.id); if (sel || this.hover === b.id) { G.poly(this.plot(b, .3)).stroke({ width: sel ? 3 : 2, color: b.team ? 0xff5a3c : sel ? 0x6dff45 : 0xffe08a, alpha: .95 }) }
      const well = b.t === 'fort' ? W.health(b) : f; if (sel || b.p < 1 || well < .995) { const [qx, qy] = this.toScreen(b.x, b.y, line ? 3 : 6.5 + b.w * .16); if (!b.still) hp(qx, qy, Math.min(110, b.w * 7 * k + 14), b.p < 1 ? b.p : well, b.team); if (b.q.length && sel) D.rect(qx - 30, qy + 6, 60 * b.q[0].p, 3).fill(0xf0c35a) }
    }
    if (this.blds.size > S.blds.length) for (const [id, v] of this.blds) if (!live.has(id)) { v.s.destroy(); v.sh?.destroy(); v.fires?.forEach(q => q.destroy()); this.blds.delete(id) }
    // units
    // whoever is being trained has his pictures fetched before he steps out
    if (this.warm % 40 === 0) for (const b of S.blds) for (const i of b.q) if (i.k === 'unit') for (const t of i.t === 'villager' ? LOOKS : [i.t === 'spy' ? 'assassin' : i.t]) this.art.ready(`${this.coats[b.team]}${t}.${this.kits[b.team]}.idle0.0`)
    live.clear(); this.warm++; const sm = Math.min(1, dt * 16)
    this.streets(S.blds); for (const u of S.units) {
      live.add(u.id); let v = this.units.get(u.id); if (!v) { v = { s: new Sprite(), sh: new Sprite(), x: u.x, y: u.y, key: '', flash: 0, born: this.warm < 4 ? -99 : this.time }; v.sh.tint = 0; v.sh.alpha = .3; v.sh.skew.x = -1.167; this.units.set(u.id, v); this.main.addChild(v.s); this.shade.addChild(v.sh) }
      if (Math.hypot(v.x - u.x, v.y - u.y) > 5) { v.x = u.x; v.y = u.y } v.x += (u.x - v.x) * sm; v.y += (u.y - v.y) * sm; const d0 = UNITS[u.t], [X, Y] = px(v.x, v.y), vis = (W.spots(0, u) || W.fooled(0, u)) && see(X, Y, d0.fly ? 520 : 120) && !u.hid; v.s.visible = v.sh.visible = vis; if (v.lap) v.lap.visible = false; if (v.top && !vis) for (const e of v.top) e.visible = false; if (!vis) continue
      const d = UNITS[u.t], side = u.mask ? 1 - u.team : u.team, F = this.kits[side], [dir, m] = this.dir(u.dir), at = u.at + alpha * .05; const base = `${u.coat ? u.coat + '/' : this.coats[side]}${this.look2(u)}.${F}.`, still = `${base}idle${Math.floor(this.time * 1.5 + u.id * .37) % Math.max(1, this.count(base + 'idle'))}.${dir}`; let key = still; if (u.an === 'walk' || d.fly && this.count(base + 'walk')) { const n = this.count(base + 'walk'), rate = d.engine ? .5 : 1; if (n) key = `${base}walk${Math.floor(((d.fly ? this.time * 1.5 : at * d.speed * rate / 3 / DUR.walk) + u.id * .13) * n) % n}.${dir}` } else if (u.an === 'act') { const n = this.count(base + 'act'); if (n && at < (d.engine ? 1.6 : 9)) key = `${base}act${Math.min(n - 1, Math.floor(at / (d.engine ? 1.6 : DUR.act) * n))}.${dir}` }
      const lift = d.fly ? Math.min(1, (this.time - v.born) / 3.4) : 1, alt = ALT * lift * lift * (3 - 2 * lift), us = d.engine ? wear(u.hp / u.max) : 0, uk = us ? `${key}|${us}` : key; if (uk !== v.key && (!v.key || this.art.ready(key))) { if (this.set(v.s, key)) { this.set(v.sh, key); v.torn = v.rags = undefined; if (us) { const q = this.damage(key, us, true); if (q) { this.set(v.s, q.key); v.s.texture = q.t; v.torn = this.art.get(q.key)?.k ?? 1; v.rags = q.key } } } v.key = us && v.torn === undefined ? key : uk }
      if (us > 1 && !paused && (v.smoke = (v.smoke ?? 0) - dt) < 0) { v.smoke = us === 3 ? .13 : .3; const z = (d.fly ? alt : 0) + 1.6, a = u.x + (Math.random() - .5) * d.r, b = u.y + (Math.random() - .5) * d.r; this.puff('smoke', a, b, z, { T: 2, s0: .35, s1: 1.3, a: .7, vz: 1.7, vx: .6, c: 0x4a4540 }); if (us === 3) this.play('flame0', a, b, z - 1, { T: .8, s: .34, ay: .94 }) } const man = !d.engine && !d.fly && !d.naval && d.cls !== 'transport' && !d.mounted, big = (d.boss ? 1.18 : man ? TALL : 1) * (v.torn ?? this.art.get(key)?.k ?? 1), wide = man ? big * BROAD : big, bob = d.engine && u.an === 'walk' ? Math.sin(at * 9) * .8 : d.engine && u.an === 'act' && at < .3 ? (.3 - at) * 12 : 0; v.s.position.set(X, Y - bob - (d.fly ? alt * COS * PPM + Math.sin(this.time * 1.3 + u.id) * 11 * lift : d.naval ? Math.sin(this.time * 1.6 + u.id) * 1.5 : 0)); v.s.scale.set(m ? -wide : wide, big); v.s.zIndex = d.naval || d.fly ? v.x - v.y : this.depth(v.x, v.y); v.sh.position.set(X, Y); v.sh.scale.set(m ? -wide : wide, 1.462 * big); v.s.tint = u.team === 0 && S.buffs.iron > S.time ? 0xd8e4ff : u.team === 0 && S.buffs.ambush > S.time ? 0xffd9b0 : 0xffffff
      if (v.rags) this.art.get(v.rags) // keeps the damaged picture from being given back while it is worn
      if (u.t === 'fireship' && !paused && v.s.visible && this.art.ready(key) && (v.lit = (v.lit ?? 0) - dt) < 0) { // she is alight from stem to stern: moving flames stand at the places marked on the model
        v.lit = .11; const at = this.art.at.get(bare(key)) ?? [], n = Math.floor(this.time / .11) + u.id, q = at[n % (at.length || 1)]
        if (q) { const [ax, ay] = px(1, 0), [bx, by] = px(0, 1), D = ax * by - bx * ay, sx = (m ? -q[0] : q[0]), sy = q[1] + 6, x = u.x + (sx * by - bx * sy) / D, y = u.y + (ax * sy - sx * ay) / D; this.play(`flame${n % 2}`, x, y, 0, { T: .62, s: .3 + Math.random() * .14, ay: .94 }); if (n % 5 === 0) this.puff('smoke', x, y, 1.4, { T: 2.2, s0: .35, s1: 1.4, a: .55, vz: 1.8, vx: .5, c: 0x4a4540 }) }
      }
      // swimming: pictures of their own, fetched as soon as he makes for the water
      if (man && (u.swim || u.ford)) void this.art.swimmers().then(() => this.art.known(`${u.t}.azure.swim0.0`) && this.art.ready(`${u.coat ? u.coat + '/' : this.coats[u.team]}${u.t === 'villager' && u.female ? 'villagerf' : u.t}.${F}.swim0.0`))
      v.dip = Math.max(0, Math.min(1, (v.dip ?? 0) + (u.swim ? dt * 2 : -dt * 3))); const wet = v.dip > 0 && man; if (wet) this.swim(u, v, X, Y, dir, big, dt, paused); else if (v.swam) { v.swam = v.afloat = false; this.set(v.s, v.key); v.lap?.destroy(); v.lap = undefined } v.sh.renderable = !wet
      const kb = this.kick.get(u.id); if (kb) { const f = kb.p * (kb.t < .07 ? kb.t / .07 : Math.max(0, 1 - (kb.t - .07) / .8) ** 2) * .85, [a0, b0] = px(Math.cos(kb.a) * f, Math.sin(kb.a) * f); v.s.x -= a0; v.s.y -= b0 }
      if (u.cov) { v.s.alpha = .55; if (this.selected.has(u.id)) G.ellipse(X, Y, 24, 15).stroke({ width: 2, color: 0x8fdc6a, alpha: .8 }) } else if (v.s.alpha === .55) v.s.alpha = 1; if (partsOf(u.t)) this.mount(u, v, dir, m, at, 1)
      if (d.fly) { // high above everything: it sways in the wind, and its shadow lies far off, the way the sun throws it. The higher, the softer.
        const up = alt * COS * PPM, e = lift * lift * (3 - 2 * lift); v.s.zIndex += 400; v.s.rotation = Math.sin(this.time * .9 + u.id * 1.7) * .035 * e; v.sh.visible = true; v.sh.skew.x = 0; v.sh.position.set(X + up * .8, Y - up * .34); v.sh.scale.set((m ? -big : big) * .92, big * .5); v.sh.alpha = .42 - .14 * e
        if (this.selected.has(u.id) || this.hover === u.id) for (let q = 10; q < up - 24; q += 16) G.moveTo(X, Y - q).lineTo(X, Y - q - 7).stroke({ width: 2, color: 0xffffff, alpha: .5 }) } if (d.naval && u.an === 'walk' && !paused) { // two lines of foam spread from the stern, two short ones peel off the bow
        const c = Math.cos(u.dir), q = Math.sin(u.dir); for (const e of [-1, 1]) { if (Math.random() < dt * 11) this.puff('foam', u.x - c * 3 - q * e * .7, u.y - q * 3 + c * e * .7, 0, { T: 2.8, s0: .35, s1: 1.25, a: .5, vx: -q * e * .55, vy: c * e * .55, c: 0xe6f1f2 }); if (Math.random() < dt * 9) this.puff('foam', u.x + c * 2.9 - q * e * .45, u.y + q * 2.9 + c * e * .45, 0, { T: 1.1, s0: .22, s1: .6, a: .6, vx: -q * e * 1.3 - c * .5, vy: c * e * 1.3 - q * .5, c: 0xf2f8f8 }) } }
      if (PALE.has(u.t) && !u.cov && !u.mask) { const w = (d.mounted ? 1 : .55) * PPM; G.ellipse(X, Y, w, w * SIN).fill({ color: this.hues[u.team], alpha: .3 }).stroke({ width: 1.5, color: this.hues[u.team], alpha: .75 }) }
      if (d.engine && !d.fly) v.sh.visible = false; const sel = this.selected.has(u.id), r = (d.r + .25) * PPM; if (sel || this.hover === u.id) G.ellipse(X, Y, r, r * SIN).stroke({ width: 2.6, color: u.team ? 0xff5a3c : sel ? 0x6dff45 : 0xffe08a, alpha: .95 }); if (d.boss || u.t === 'king') G.ellipse(X, Y, r * 1.5, r * 1.5 * SIN).stroke({ width: 2, color: u.team ? 0xffa02a : 0xffd75e, alpha: .5 + .3 * Math.sin(this.time * 3) })
      if (u.mask && !u.team) { // his time in disguise runs out like a clock above his head
        const f = Math.max(0, (u.mask - S.time) / SPY.time), [cx, y0] = this.toScreen(v.x, v.y, 2.35 * TALL), z = Math.max(.75, k), cy = y0 - 17 * z, q = 10 * z, low = f < .2 ? 0xff5a3c : 0xffd75e; D.circle(cx, cy, q + 2).fill({ color: 0x1a0f07, alpha: .9 }); if (f > .001) { D.moveTo(cx, cy); D.arc(cx, cy, q, -Math.PI / 2, -Math.PI / 2 + f * Math.PI * 2); D.lineTo(cx, cy); D.fill(low) } D.circle(cx, cy, q + 2).stroke({ width: 1.5, color: 0xb0843f }) }
      if (sel || u.hp < u.max * .99) { const [qx, qy] = this.toScreen(v.x, v.y, d.fly ? ALT + 4 : d.mounted ? 3.1 : partsOf(u.t) ? 5.2 : d.engine ? 3.4 : 2.35 * TALL); hp(qx, qy, (d.boss ? 60 : d.engine ? 34 : 22) * Math.max(.7, k), u.hp / u.max, u.team); if (u.rk) for (let i = 0; i < u.rk; i++) D.poly([qx - 6 + i * 6, qy - 4, qx - 3 + i * 6, qy - 8, qx + i * 6, qy - 4]).fill(0xffd75e) }
    }
    if (this.units.size > S.units.length) for (const [id, v] of this.units) if (!live.has(id)) { v.s.destroy(); v.sh.destroy(); v.lap?.destroy(); v.top?.forEach(e => e.destroy()); this.units.delete(id) }
    // corpses fade into the ground
    for (let i = this.corpses.length - 1; i >= 0; i--) { const c = this.corpses[i]; if (!paused) c.t += dt; const N = Math.max(1, this.count(c.key)), f = Math.min(N - 1, Math.floor(c.t / .7 * N)); this.set(c.s, `${c.key}${f}.${c.dir}`); c.s.alpha = Math.min(1, (40 - c.t) / 10); if (c.t > 40) { c.s.destroy(); this.corpses.splice(i, 1) } }
    // projectiles
    let n = 0; for (const q of S.shots) { if (q.t < 0) continue; const s = this.shots[n] ?? (this.shots[n] = this.main.addChild(new Sprite())); n++; const f = Math.min(1, q.t / q.T), L = Math.hypot(q.tx - q.sx, q.ty - q.sy), arc = q.k === 'ball' ? .01 : q.k === 'boulder' || q.k === 'rock' ? .32 : q.k === 'bolt' ? .05 : .16, z = (g: number) => q.h0 * (1 - g) + .9 * g + 4 * arc * L * g * (1 - g), at = (g: number) => px(q.sx + (q.tx - q.sx) * g, q.sy + (q.ty - q.sy) * g, z(g)), a = at(f), b = at(Math.min(1, f + .02)); s.texture = this.T[q.k]; s.anchor.set(.5); s.visible = W.visible(q.x, q.y) || q.team === 0; s.position.set(a[0], a[1]); s.scale.set(q.k === 'ball' && !q.splash ? .35 : 1); s.rotation = q.k === 'arrow' || q.k === 'bolt' ? (f < .98 ? Math.atan2(b[1] - a[1], b[0] - a[0]) : s.rotation) : q.t * 5; s.zIndex = q.x - q.y + 3; if (s.visible && n < 90) { const [gx, gy] = px(q.sx + (q.tx - q.sx) * f, q.sy + (q.ty - q.sy) * f), w = q.k === 'boulder' ? 13 : q.k === 'rock' ? 9 : q.k === 'arrow' || q.k === 'bolt' ? 7 : q.splash ? 6 : 0; if (w) G.ellipse(gx, gy, w, w * (q.k === 'arrow' || q.k === 'bolt' ? .22 : .6)).fill({ color: 0, alpha: .26 }) } }
    for (let i = n; i < this.shots.length; i++) this.shots[i].visible = false
    // particles
    for (let i = this.parts.length - 1; i >= 0; i--) { const p = this.parts[i]; if (!paused) { p.t += dt; p.vz -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z = Math.max(0, p.z + p.vz * dt) } const f = p.t / p.T; if (f >= 1) { p.s.removeFromParent(); this.pool.push(p.s); this.parts.splice(i, 1); continue } const [X, Y] = px(p.x, p.y, p.z); p.s.position.set(X, Y); const sc = p.s0 + (p.s1 - p.s0) * f; p.s.scale.set(sc, Math.abs(sc) * (p.low ? .7 : 1)); if (p.fr) p.s.texture = p.fr[Math.min(p.fr.length - 1, Math.floor(f * p.fr.length))]; p.s.alpha = p.a * (p.hold ? Math.min(1, (1 - f) * 5) : p.fr ? Math.min(1, (1 - f) * 2) : 1 - f) }
    // what the chosen soldiers are guarding, and a building that shuts somebody in
    { const seen = new Set<number>(); let line = 0; for (const id of this.selected) { const u = W.uid.get(id), o = u?.o; if (o?.k !== 'guard') continue; const b = o.id ? W.bid.get(o.id) : undefined, key = b?.id ?? -Math.round(o.x2! * 7 + o.y2! * 4001); if (!seen.has(key)) { seen.add(key); if (b && !b.ruin) G.poly(this.plot(b, 1.2)).stroke({ width: 3, color: 0x8fc4ff, alpha: .9 }); else { const [X, Y] = px(o.x2!, o.y2!); G.ellipse(X, Y, 60, 60 * SIN).stroke({ width: 3, color: 0x8fc4ff, alpha: .8 }) } } if (line++ < 60 && Math.hypot(u!.x - o.x!, u!.y - o.y!) > 1.5) { const [X, Y] = px(o.x!, o.y!); G.ellipse(X, Y, 9, 9 * SIN).stroke({ width: 2, color: 0x8fc4ff, alpha: .7 }) } } }
    if (this.shut) { this.shut.t -= dt; const v = this.blds.get(this.shut.id), k = this.shut.t > 0 ? .5 + .5 * Math.cos(this.shut.t * 6) : 0; if (v) v.s.tint = 0xff0000 | Math.round(255 - 60 * k) << 8 | Math.round(255 - 200 * k); if (this.shut.t <= 0) this.shut = undefined }
    // order markers and rally flag
    for (let i = this.markers.length - 1; i >= 0; i--) { const m = this.markers[i]; m.t += dt; if (m.t > .6) { this.markers.splice(i, 1); continue } const [X, Y] = px(m.x, m.y), r = 34 * (1 - m.t / .6) + 6; G.ellipse(X, Y, r, r * SIN).stroke({ width: 3, color: m.c, alpha: 1 - m.t / .7 }) }
    for (const team of [0, 1]) { const k = W.king(team), g = S.teams[team].grip ?? 0; if (!k || !(g > 0) || !W.spots(0, k)) continue; const ring = (to: number, w: number, c: number, al: number) => { for (let i = 0; i <= 40 * to; i++) { const t = -Math.PI / 2 + i / 40 * Math.PI * 2, [X, Y] = px(k.x + Math.cos(t) * 8, k.y + Math.sin(t) * 8); if (i) G.lineTo(X, Y); else G.moveTo(X, Y) } G.stroke({ width: w, color: c, alpha: al }) }; ring(1, 3, 0x3a0a05, .6); ring(g, 6, 0xff4a2e, .95) }
    // a building short of mill power: a cog above the roof, red when it stands still
    if (S.setup.mills) for (const b of S.blds) { if (b.team || b.ruin || b.p < 1) continue; const run = W.juice(b); if (run === 1) continue; const [X, y0] = px(b.x, b.y), Y = y0 - 150 - b.w * 5, a = run ? this.time * run : 0, pts: number[] = []; for (let i = 0; i < 32; i++) { const r = i % 4 < 2 ? 19 : 14, t = a + i / 32 * Math.PI * 2; pts.push(X + Math.cos(t) * r, Y + Math.sin(t) * r) } O.circle(X, Y, 27).fill({ color: 0x1a0f08, alpha: .82 }).stroke({ width: 3, color: run ? 0xffc14a : 0xff4a2e }); O.poly(pts).fill(run ? 0xffc14a : 0xff4a2e); O.circle(X, Y, 6).fill(0x1a0f08) }
    // a King with his banner up: the reach of his courage, and a banner above his head
    for (const t of [0, 1]) { const H = S.teams[t].hero, h = H && W.hero(t); if (!h || h.in || !W.spots(0, h)) continue; const v = this.units.get(h.id), [X, Y] = px(v?.x ?? h.x, v?.y ?? h.y), c = t ? 0xff5a3c : 0xffd257
      G.ellipse(X, Y, 30, 30 * SIN).stroke({ width: 4, color: c, alpha: .9 }); O.star(X, Y - 96, 5, 11, 5).fill(c).stroke({ width: 2, color: 0x2a1608 })
      for (const [to, col] of [[H.chargeTo, 0xff9a3c], [H.wallTo, 0x7fc4ff]]) if (to > S.time) { const k = Math.min(1, (HERO.time - to + S.time) * 4), r = HERO.r * PPM * k; G.ellipse(X, Y, r, r * SIN).fill({ color: col, alpha: .07 }).stroke({ width: 5, color: col, alpha: .5 + .25 * Math.sin(this.time * 6) }) } }
    for (const t of [0, 1]) { const k = S.setup.brave ? W.king(t) : undefined; if (!k?.banner || k.in) continue; const c = t ? 0xff5a3c : 0xffd257, [X, Y] = px(k.x, k.y); G.ellipse(X, Y, BANNER * PPM, BANNER * PPM * SIN).fill({ color: c, alpha: .05 }).stroke({ width: 3, color: c, alpha: .45 + .2 * Math.sin(this.time * 3) }); const y = Y - 158, w = (i: number) => Math.sin(this.time * 4 + i * 1.3) * 4; O.moveTo(X, Y - 84).lineTo(X, y).stroke({ width: 4, color: 0x3a220f }); O.poly([X + 2, y, X + 26, y + w(1), X + 56, y + w(2), X + 44, y + 17 + w(2), X + 56, y + 34 + w(2), X + 26, y + 34 + w(1), X + 2, y + 34]).fill(c).stroke({ width: 2, color: 0x1a0f08 }) }
    // footprints of a King: two small steps in the direction he went, fading with age
    for (const m of S.marks ?? []) { if (m.team && !W.visible(m.x, m.y)) continue; const al = (1 - (S.time - m.t) / CLUE) * (m.team ? .85 : .3), c = Math.cos(m.a), s = Math.sin(m.a); if (al <= 0) continue; for (const i of [-1, 1]) { const f = i * .42, w = i * .24, at = (q: number, r: number) => px(m.x + c * (f + q) - s * (w + r), m.y + s * (f + q) + c * (w + r)), sole = [[.36, 0], [.30, .11], [.12, .14], [-.06, .09], [-.06, -.09], [.12, -.14], [.30, -.11]].flatMap(([a, b]) => at(a, b)), heel = [[-.12, .10], [-.28, .10], [-.34, 0], [-.28, -.10], [-.12, -.10]].flatMap(([a, b]) => at(a, b)); for (const q of [sole, heel]) G.poly(q).fill({ color: 0x140b05, alpha: al * .78 }).stroke({ width: 1.2, color: 0xffd257, alpha: m.team ? al * .55 : 0 }) } }
    // the way under the ground, for whoever dug it
    for (const id of this.selected) { const b = W.bid.get(id), e = b && !b.team && !b.ruin ? W.bid.get(b.link ?? 0) : undefined; if (!e || e.ruin) continue; const L = Math.hypot(e.x - b!.x, e.y - b!.y), n = Math.floor(L / 3); for (let i = 1; i < n; i++) { const f = i / n, [X, Y] = px(b!.x + (e.x - b!.x) * f, b!.y + (e.y - b!.y) * f), on = f <= e.p; G.ellipse(X, Y, 13, 13 * SIN).fill({ color: 0x2a1608, alpha: on ? .8 : .3 }).stroke({ width: 3, color: 0xffd98a, alpha: on ? .9 : .3 }) } }
    // your own people on their way underground: a soft shadow and a dot in your colour, seen by nobody else
    { const ways = new Set<number>(); for (const u of S.units) { if (u.team || u.tun === undefined) continue; const q = W.below(u); if (!q) continue
      if (!ways.has(u.in!) && !this.selected.has(u.in!)) { ways.add(u.in!); const b = W.bid.get(u.in!)!, e = W.bid.get(b.link!)!, L = Math.hypot(e.x - b.x, e.y - b.y); for (let i = 1, n = Math.floor(L / 3); i < n; i++) { const [X, Y] = px(b.x + (e.x - b.x) * i / n, b.y + (e.y - b.y) * i / n); G.ellipse(X, Y, 6, 6 * SIN).fill({ color: 0x2a1608, alpha: .4 }) } }
      const [X, Y] = px(q.x, q.y), hop = Math.abs(Math.sin(this.time * 7 + u.id)) * 5; G.ellipse(X, Y, 17, 17 * SIN).fill({ color: 0x120a04, alpha: .5 }); G.circle(X, Y - 7 - hop, 6.5).fill({ color: u.t === 'king' ? 0xffd257 : 0x5fa8ff, alpha: .95 }).stroke({ width: 2, color: 0x0c1a30, alpha: .9 }) } }
    const rb = S.blds.find(b => this.selected.has(b.id) && b.team === 0 && b.rx !== undefined && BUILDS[b.t].trains); this.flag.visible = !!rb; if (rb) { const [X, Y] = px(rb.rx!, rb.ry!); this.flag.position.set(X, Y); this.flag.zIndex = rb.rx! - rb.ry!; const [cx, cy] = px(rb.x, rb.y - rb.d / 2); G.moveTo(cx, cy).lineTo(X, Y).stroke({ width: 2, color: 0xffe08a, alpha: .5 }) }
    for (const [i, sp] of [this.glider, this.glider1].entries()) { const g = W.gliderAt(i); sp.visible = !!g && (!i || W.visible(g.x, g.y)); if (!g || !sp.visible) continue; const [dir, m] = this.dir(g.a), [X, Y] = px(g.x, g.y, 14 + Math.sin(this.time * 2)); this.set(sp, `${this.coats[i]}glider.${dir}`); sp.position.set(X, Y); sp.scale.x = m ? -1 : 1 } // the enemy's glider is only seen where you can see
    this.tale(W, dt, paused, see); this.sky(W, dt, paused); if (!paused) this.art.tidy(dt); this.drawFog(W, dt); if (this.box) { const b = this.box; D.rect(Math.min(b.x0, b.x1), Math.min(b.y0, b.y1), Math.abs(b.x1 - b.x0), Math.abs(b.y1 - b.y0)).fill({ color: 0x6dff45, alpha: .1 }).stroke({ width: 1.5, color: 0x9dff7a }) }
    this.app.render(); this.frames.push(performance.now() - t0); if (this.frames.length > 600) this.frames.shift()
  }
  /** Story battles: the ring round the goal, smoke, torches and the night with its lights. */
  private tale(W: World, dt: number, paused: boolean, see: (x: number, y: number, m: number) => boolean) {
    const s = W.s.story; for (const q of this.torches) q.visible = false; if (this.dark) this.dark.s.visible = !!s?.night; if (!s) return; const G = this.rings, S = W.s, t = this.time
    if (s.mark) { const [X, Y] = px(s.mark.x, s.mark.y), r = 9 * PPM * (1 + .03 * Math.sin(t * 2.4)); G.ellipse(X, Y, r, r * SIN).fill({ color: 0xffd257, alpha: .07 }).stroke({ width: 5, color: 0xffd257, alpha: .75 }) }
    if (s.smoke && !paused) for (let i = 0; i < 3; i++) if (Math.random() < dt * 14) { const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * SMOKE.r; this.puff('smoke', s.smoke.x + Math.cos(a) * r, s.smoke.y + Math.sin(a) * r, .4, { T: 3, s0: 1.2, s1: 3, a: .3, vz: .5, vx: .3, c: 0xcfd2da }) }
    if (!s.night) return
    // torches show from far away, even where nobody of yours can see the rider
    const mine = S.units.filter(u => !u.team && !u.still), lit: [number, number][] = []; for (const [x, y, i] of W.stage!.torches()) { const v = this.units.get(i), [X, Y] = px(v?.x ?? x, v?.y ?? y); if (!see(X, Y, 200)) continue; lit.push([X, Y - 70]) }
    lit.forEach(([X, Y], i) => { const q = this.torches[i] ??= this.over.addChild(new Sprite(this.T.fire)); q.anchor.set(.5); q.blendMode = 'add'; q.visible = true; q.position.set(X + 26, Y - 6); q.scale.set(.4 + .06 * Math.sin(t * 13 + i * 2.1)) })
    const left = s.clock ? s.clock.end - S.time : 0, dawn = Math.max(0, Math.min(1, 1 - left / 120)), mix = (a: number, b: number) => Math.round(a + (b - a) * dawn), lamp = this.gloom(`rgb(${mix(66, 188)},${mix(84, 172)},${mix(142, 178)})`, 1 - dawn * .6)
    for (const b of S.blds) if (!b.ruin && b.still && b.hp < b.max * .5) { const [X, Y] = px(b.x, b.y); lamp(X, Y - 60, 10 + b.w * .6, .62 + .08 * Math.sin(t * 9 + b.id), true) } for (const [X, Y] of lit) lamp(X, Y + 50, 8, .75, true)
    const cells = new Set<string>(); for (const u of mine) { const k = `${Math.round(u.x / 4)},${Math.round(u.y / 4)}`; if (cells.has(k) || u.in) continue; cells.add(k); const [X, Y] = px(u.x, u.y); lamp(X, Y - 20, 7, .15, false) }
    if (s.mark) { const [X, Y] = px(s.mark.x, s.mark.y); lamp(X, Y - 40, 14, .55 + .35 * Math.max(0, Math.sin(t * 2.2)), true) } this.dusk()
  }
  /** A small dark sheet with holes of light, stretched over the whole screen. Gives back the lamp that burns the holes. */
  private gloom(base: string, strength: number) {
    const D = this.dark ??= (() => { const c = document.createElement('canvas'), glow = document.createElement('canvas'); c.width = 240; c.height = 135; glow.width = glow.height = 64; const g = glow.getContext('2d')!, q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(.45, '#ffffff8c'); q.addColorStop(1, '#fff0'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); const tx = Texture.from(c), s = new Sprite(tx); s.blendMode = 'multiply'; this.app.stage.addChildAt(s, 1); return { c, t: tx, s, glow } })()
    const g = D.c.getContext('2d')!, kx = 240 / this.W, ky = 135 / this.H, z = this.cam.z
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.fillStyle = base; g.fillRect(0, 0, 240, 135); g.globalCompositeOperation = 'lighter'
    const lamp = (X: number, Y: number, r: number, a: number, warm: boolean) => { const x = ((X - this.cam.x) * z + this.W / 2) * kx, y = ((Y - this.cam.y) * z + this.H / 2) * ky, w = r * PPM * z * kx, h = r * PPM * SIN * z * ky; if (x < -w || y < -h || x > 240 + w || y > 135 + h) return; g.globalAlpha = a * strength; g.drawImage(warm ? this.amber(D.glow) : D.glow, x - w, y - h, w * 2, h * 2) }
    return lamp
  }
  private dusk() { const D = this.dark!; D.t.source.update(); D.s.width = this.W; D.s.height = this.H }
  private rain?: TilingSprite; private mist?: TilingSprite
  /** Weather and night: the light, warm windows, falling rain and drifting fog. */
  private sky(W: World, dt: number, paused: boolean) {
    const q = W.s.setup.weather && !W.s.story ? skyAt(W.s.setup.seed, W.s.time) : undefined, on = (k: string) => q?.k === k && q.s > 0; if (this.rain) this.rain.visible = on('rain'); if (this.mist) this.mist.visible = on('fog'); if (!q || q.k === 'clear' || !q.s) { if (!W.s.story && this.dark) this.dark.s.visible = false; return }
    const to: Record<string, number[]> = { rain: [158, 170, 190], fog: [206, 210, 214], night: [74, 92, 150] }, c = to[q.k].map(v => Math.round(255 + (v - 255) * q.s)), lamp = this.gloom(`rgb(${c})`, q.s), t = this.time; this.dark!.s.visible = true
    if (q.k === 'night') {
      for (const b of W.s.blds) { if (b.ruin || b.p < 1 || !this.blds.get(b.id)?.s.visible || isWall(b.t)) continue; const [X, Y] = px(b.x, b.y); lamp(X, Y - 40, 6 + b.w * .75, .5 + .04 * Math.sin(t * 5 + b.id), true) }
      const cells = new Set<string>(); for (const u of W.s.units) { const k = `${Math.round(u.x / 4)},${Math.round(u.y / 4)}`; if (u.team || u.in || cells.has(k)) continue; cells.add(k); const [X, Y] = px(u.x, u.y); lamp(X, Y - 20, 7, .2, false) }
    }
    this.dusk(); if (q.k === 'night') return
    const L = q.k === 'rain' ? this.rain ??= this.veil_('rain') : this.mist ??= this.veil_('fog'), z = this.cam.z, m = this.motion && !paused ? dt : 0; L.visible = true; L.width = this.W; L.height = this.H; L.alpha = q.s * (q.k === 'rain' ? .5 : .62)
    const D = this.drift; D[0] += m * (q.k === 'rain' ? -260 : 14); D[1] += m * (q.k === 'rain' ? 1500 : 3); L.tileScale.set(q.k === 'rain' ? 1 : 2.4 * z); L.tilePosition.set(D[0] - this.cam.x * z, D[1] - this.cam.y * z)
  }
  private drift = [0, 0]
  /** One square of rain or fog that fits against itself on every side. */
  private veil_(k: 'rain' | 'fog') {
    const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d')!; let s = 7; const r = () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff }
    for (let i = 0; i < (k === 'rain' ? 190 : 60); i++) { const x = r() * n, y = r() * n, w = k === 'rain' ? 16 + r() * 26 : 60 + r() * 90, a = r(); for (const X of [x - n, x, x + n]) for (const Y of [y - n, y, y + n]) {
      if (k === 'rain') { g.strokeStyle = `rgba(214,226,240,${.22 + a * .4})`; g.lineWidth = .8 + a * .7; g.beginPath(); g.moveTo(X, Y); g.lineTo(X - w * .17, Y + w); g.stroke() }
      else { const q = g.createRadialGradient(X, Y, 0, X, Y, w); q.addColorStop(0, `rgba(226,231,234,${.16 + a * .16})`); q.addColorStop(1, 'rgba(226,231,234,0)'); g.fillStyle = q; g.fillRect(X - w, Y - w, w * 2, w * 2) } } }
    const L = new TilingSprite({ texture: Texture.from(c), width: this.W, height: this.H }); this.app.stage.addChildAt(L, 2); return L
  }
  private warmGlow?: HTMLCanvasElement
  private amber(glow: HTMLCanvasElement) { if (!this.warmGlow) { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!; g.drawImage(glow, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#ff9f52'; g.fillRect(0, 0, 64, 64); this.warmGlow = c } return this.warmGlow }
  private fv = -1; private settle = 0
  private drawFog(W: World, dt: number) {
    if (this.fv !== W.fogV) { this.fv = W.fogV; this.settle = .7 } if (this.settle <= 0) return; this.settle -= dt
    const A = this.fogA, d = this.fogImg.data, k = Math.min(1, dt * 7); for (let i = 0; i < A.length; i++) { const t = W.vis[i] || W.seen[i] ? 0 : 255; A[i] += (t - A[i]) * k; d[i * 4] = 0; d[i * 4 + 1] = 0; d[i * 4 + 2] = 0; d[i * 4 + 3] = A[i] } this.fogC.getContext('2d')!.putImageData(this.fogImg, 0, 0); this.fogT.source.update()
  }

  /** Corners of a plot on screen, turned with the piece. */
  private plot(b: { t: string; x: number; y: number; w: number; d: number; rot: number }, m = 0) { const a = isAngled(b.t) ? angleOf(b.rot) : 0, c = Math.cos(a), s = Math.sin(a), w = b.w / 2 + m, d = b.d / 2 + m; return [[-w, -d], [w, -d], [w, d], [-w, d]].flatMap(([i, j]) => px(b.x + i * c - j * s, b.y + i * s + j * c)) }
  // ------------------------------------------------------------ building ghost
  showGhost(list: Piece[], start?: { x: number; y: number; reach: number }, keeps: { x: number; y: number; w: number; d: number }[] = []) {
    while (this.ghost.children.length < list.length + 1) this.ghost.addChild(new Container()); while (this.ghost.children.length > list.length + 1) this.ghost.removeChildAt(this.ghost.children.length - 1).destroy({ children: true }); this.doomed.clear()
    const first = this.ghost.children[0] as Container; if (!first.children.length) first.addChild(new Graphics()); const g0 = first.children[0] as Graphics; g0.clear(); for (const k of keeps) { const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].flatMap(([i, j]) => px(k.x + i * k.w / 2, k.y + j * k.d / 2)); g0.poly(c).fill({ color: 0xffd35c, alpha: .1 }).stroke({ width: 2, color: 0xffd35c, alpha: .55 }) } if (start) { const [X, Y] = px(start.x, start.y), R = start.reach * PPM; for (let i = 0; i < 72; i += 2) { const a = i / 72 * Math.PI * 2, b = (i + 1) / 72 * Math.PI * 2; g0.moveTo(X + Math.cos(a) * R, Y + Math.sin(a) * R * SIN).lineTo(X + Math.cos(b) * R, Y + Math.sin(b) * R * SIN) } g0.stroke({ width: 3, color: 0xffe08a, alpha: .55 }); g0.ellipse(X, Y, 26, 17).stroke({ width: 4, color: 0xffe08a, alpha: .95 }) }
    ;[...list].sort((p, q) => p.x - p.y - q.x + q.y).forEach((q, i) => {
      const c = this.ghost.children[i + 1] as Container; if (!c.children.length) c.addChild(new Graphics(), new Sprite()); const g = c.children[0] as Graphics, s = c.children[1] as Sprite, [w, d] = sizeOf(q.t, q.rot), key = this.coats[0] + (isAngled(q.t) ? `${q.t}.${q.rot % TURNS}` : `${this.base(q.t, 1, 0)}.${this.kits[0]}`); this.set(s, key); s.scale.set(this.scale(key)); [s.x, s.y] = px(q.x, q.y); s.alpha = .8; s.tint = q.ok ? 0xd8ffc8 : 0xff7a66
      g.clear().poly(this.plot({ ...q, w, d })).fill({ color: q.ok ? 0x58e034 : 0xe03a24, alpha: .28 }).stroke({ width: 2, color: q.ok ? 0x9dff7a : 0xff6a50 }); if (q.ok) for (const n of this.world_.inTheWay({ ...q, w, d })) this.doomed.add(n.id) })
  }

  // ------------------------------------------------------------ picking
  pick(W: World, mx: number, my: number): number {
    let best = 0, bd = 1e9; const k = this.cam.z; for (const u of W.s.units) { if (u.hid || !W.spots(0, u)) continue; const d = UNITS[u.t], [sx, sy] = this.toScreen(u.x, u.y, d.fly ? ALT + 1 : d.mounted ? 1.3 : 1), rx = (d.r + .45) * PPM * k + 4, ry = (d.mounted ? 1.6 : 1.25) * PPM * k * COS + 5, q = ((mx - sx) / rx) ** 2 + ((my - sy) / ry) ** 2; if (q < 1 && q < bd) { bd = q; best = u.id } } if (best) return best
    const [x, y] = this.toWorld(mx, my), [ax, ay] = this.toArt(mx, my); let front = -1e9
    for (const b of W.s.blds) { if (b.ruin && b.t !== 'fort' || !W.aware(b, 0)) continue; const ang = isAngled(b.t) ? angleOf(b.rot) : 0, lx = (x - b.x) * Math.cos(ang) + (y - b.y) * Math.sin(ang), ly = (y - b.y) * Math.cos(ang) - (x - b.x) * Math.sin(ang), inside = Math.abs(lx) < b.w / 2 && Math.abs(ly) < b.d / 2; const v = this.blds.get(b.id), f = v && this.art.get(v.key), [bx, by] = px(b.x, b.y); const body = b.t !== 'farm' && f && Math.abs(ax - bx) < (b.w + b.d) * Q * PPM * .36 && ay < by && ay > by - f.ay * (f.k ?? 1) * .82; if ((inside || body) && b.x - b.y + (inside ? 50 : 0) > front) { front = b.x - b.y + (inside ? 50 : 0); best = b.id } } if (best) return best
    for (const n of W.s.nodes) { if (n.busy || !(n.k === 'beast' ? W.visible(n.x, n.y) : W.seen[W.fc(n.x, n.y)])) continue; const [bx, by] = px(n.x, n.y); if (n.k === 'beast') { if (Math.abs(ax - bx) < 26 && ay < by + 10 && ay > by - 42) { front = 1e9; best = n.id } continue } const tree = n.k === 'tree'; if (tree ? Math.abs(ax - bx) < 34 && ay < by + 10 && ay > by - 92 : Math.abs(ax - bx) < 80 && Math.abs(ay - by + 14) < 60) if (n.x - n.y > front) { front = n.x - n.y; best = n.id } } return best
  }
}
