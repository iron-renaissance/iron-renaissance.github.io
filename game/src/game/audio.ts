import { Score } from './music.ts'
/** Which gun or bow a shot sounds like. `proj` is the shot in the air, `from` is the kind of soldier or engine (nothing for a tower or castle). */
export const shotSound = (proj = '', from = '') => proj === 'ball' ? from === 'musketeer' ? 'shot' : 'cannon' : from === 'handgun' || from === 'organgun' ? 'shot' : from === 'mortar' || from === 'ketch' ? 'cannon' : proj === 'rock' || proj === 'boulder' ? 'sling' : 'arrow'
/** [shortest time between two in ms, most at once, sound of the crowd (gets out of the way of horns and alarms), echo off the hills] */
const RULES: Record<string, [gap: number, most: number, crowd?: number, echo?: number]> = {
  chop: [90, 3, 1], hammer: [90, 3, 1], clash: [60, 5, 1], arrow: [55, 4, 1], hit: [70, 3, 1], shot: [70, 5, 1, .25], cannon: [110, 4, 1, .5], sling: [120, 3, 1], blast: [90, 4, 1, .35], die: [140, 3, 1], dig: [160, 2, 1], slain: [250, 2, 1], timber: [250, 2, 1, .2], collapse: [200, 2, 1, .35],
  alarm: [9000, 1, 0, .2], rival: [1500, 1, 0, .4], wave: [1500, 1, 0, .4], horn: [600, 2, 0, .4], win: [900, 1, 0, .25], lose: [900, 1, 0, .25], tier: [900, 1, 0, .2], ready: [300, 2], order: [120, 2], place: [90, 2], built: [250, 2],
}
/** Short, small sounds are lifted so the music does not cover them. Measured with tools/handoff/snd.mjs. */
const LIFT: Record<string, number> = { click: 2.4, order: 2.4, error: 1.4, chop: 1.6, hammer: 1.6, clash: 2, arrow: 1.8, hit: 1.8, die: 2, dig: 1.5, place: 1.5, ready: 1.4 }
/** Most crowd sounds at once, however big the battle is. */
const CROWD = 16
type Voice = { k: string; end: number; crowd: boolean; nodes: AudioNode[] }
type Shape = { type?: OscillatorType; at?: number; atk?: number; lp?: number }
/** Every sound is synthesised in the browser, so there are no audio files to download. */
export class Sound {
  ctx?: AudioContext; master!: GainNode; mus!: GainNode; volume = .6; music = .35
  private fx!: AudioNode; private echo!: GainNode; private duck!: GainNode; private noise!: AudioBuffer; private last: Record<string, { t: number; v: number }> = {}; private voices: Voice[] = []; private to!: AudioNode; private until = 0; private early = ''
  private now = 'off' as 'calm' | 'war' | 'off'
  get mood() { return this.now }
  /** Leaving a battle turns the mood off, and nobody calls tick() in the menus, so the music and water stop right here. */
  set mood(m: 'calm' | 'war' | 'off') { const was = this.now; this.now = m; if ((was === 'off') !== (m === 'off') && this.ctx) { const d = this.duck.gain, n = this.ctx.currentTime; d.cancelScheduledValues(n); d.setTargetAtTime(m === 'off' ? 0 : 1, n, m === 'off' ? .15 : .05) } if (m === 'off') { this.score?.hush(); this.dry(); this.pour(0); this.still() } }

  /** Everything still ringing from the battle fades in a moment. The click on the button stays. `only` fades one kind of sound. */
  private still(only = '') { const c = this.ctx; if (!c) return; for (const q of this.voices) if (only ? q.k === only : q.k !== 'click') (q.nodes[0] as GainNode).gain.setTargetAtTime(0, c.currentTime, .06) }

  /** Call from a click or key press. The browser gives no sound before that, and nothing here is even created before it. */
  wake() {
    if (!this.ctx) { try { this.ctx = new AudioContext() } catch { return } this.wire(this.ctx); document.addEventListener('visibilitychange', () => { const c = this.ctx!; if (document.hidden) void c.suspend().catch(() => {}); else void c.resume().catch(() => {}) }) }
    if (this.ctx.state !== 'running') void this.ctx.resume().then(() => { const k = this.early; this.early = ''; if (k) this.play(k) }).catch(() => {})
  }
  /** Effects and music each have a leveller, then their own volume, then one soft ceiling that the sum can never pass. */
  private wire(c: AudioContext) {
    const top = c.createWaveShaper(), curve = new Float32Array(4097); for (let i = 0; i < 4097; i++) { const x = (i / 2048 - 1) * 4, a = Math.abs(x); curve[i] = Math.sign(x) * (a < .6 ? a : .6 + .34 * Math.tanh((a - .6) / .34)) } top.curve = curve; const pre = c.createGain(); pre.gain.value = .25; pre.connect(top).connect(c.destination)
    const level = (thr: number, ratio: number, rel: number) => { const l = c.createDynamicsCompressor(); l.threshold.value = thr; l.ratio.value = ratio; l.knee.value = 12; l.attack.value = .003; l.release.value = rel; return l }
    this.master = c.createGain(); this.master.connect(pre); const l = level(-16, 5, .22); l.connect(this.master); this.fx = l
    this.duck = c.createGain(); this.duck.connect(pre); this.mus = c.createGain(); this.mus.connect(this.duck); this.musIn = level(-18, 3, .3); this.musIn.connect(this.mus)
    // one soft echo for guns and horns, as if from the hills
    this.echo = c.createGain(); const d = c.createDelay(1), f = c.createBiquadFilter(), b = c.createGain(); d.delayTime.value = .23; f.type = 'lowpass'; f.frequency.value = 1100; b.gain.value = .34; this.echo.connect(d).connect(f).connect(this.fx); f.connect(b).connect(d)
    this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate); const n = this.noise.getChannelData(0); for (let i = 0; i < n.length; i++) n[i] = Math.random() * 2 - 1; this.levels(true)
  }
  private musIn!: AudioNode
  /** Reads `volume` and `music` again. At 0 there is true silence. */
  levels(atOnce = false) { const c = this.ctx; if (!c) return; const set = (g: GainNode, v: number) => { if (atOnce) g.gain.value = v; else { g.gain.cancelScheduledValues(c.currentTime); g.gain.setTargetAtTime(v, c.currentTime, .02) } }; set(this.master, Math.max(0, this.volume) ** 1.5); set(this.mus, Math.max(0, this.music) ** 1.5 * MUSIC) }

  // ------------------------------------------------------------ parts that sounds are built from
  private tone(f: number, f2: number, T: number, g: number, { type = 'sine', at = 0, atk = .005, lp = 0 }: Shape = {}) {
    const c = this.ctx!, t = c.currentTime + at, o = c.createOscillator(), a = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2 !== f) o.frequency.exponentialRampToValueAtTime(Math.max(20, f2), t + T); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + atk); a.gain.exponentialRampToValueAtTime(.0001, t + T); a.gain.linearRampToValueAtTime(0, t + T + .01)
    if (lp) { const b = c.createBiquadFilter(); b.type = 'lowpass'; b.frequency.value = lp; b.Q.value = .5; o.connect(b).connect(a) } else o.connect(a); a.connect(this.to); o.start(t); o.stop(t + T + .02); this.until = Math.max(this.until, t + T + .02)
  }
  /** Filtered noise that can slide from one pitch to another. */
  private hiss(f: number, f2: number, q: number, T: number, g: number, type: BiquadFilterType = 'bandpass', at = 0, atk = .003) {
    const c = this.ctx!, t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.noise; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (f2 !== f) b.frequency.exponentialRampToValueAtTime(f2, t + T); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + atk); a.gain.exponentialRampToValueAtTime(.0001, t + T); a.gain.linearRampToValueAtTime(0, t + T + .01); s.connect(b).connect(a).connect(this.to); s.start(t, Math.random() * 1.9); s.stop(t + T + .02); this.until = Math.max(this.until, t + T + .02)
  }
  /** A blown horn: the note opens up as the breath arrives, then settles. `bend` is where the pitch starts, against 1. */
  private brass(f: number, at: number, L: number, g: number, bright = 1600, bend = .97, type: OscillatorType = 'sawtooth') {
    const c = this.ctx!, t = c.currentTime + at, a = c.createGain(), b = c.createBiquadFilter(); b.type = 'lowpass'; b.Q.value = .8; b.frequency.setValueAtTime(300, t); b.frequency.linearRampToValueAtTime(bright, t + .09); b.frequency.setTargetAtTime(bright * .65, t + .12, .25)
    a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .045); a.gain.linearRampToValueAtTime(g * .8, t + Math.max(.06, L - .12)); a.gain.linearRampToValueAtTime(0, t + L + .06)
    for (const m of [1, 1.004]) { const o = c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f * m * bend, t); o.frequency.exponentialRampToValueAtTime(f * m, t + Math.min(.12, L * .5)); o.connect(b); o.start(t); o.stop(t + L + .08) } b.connect(a).connect(this.to); this.until = Math.max(this.until, t + L + .08)
  }
  private bell(f: number, T: number, g: number, at = 0) { for (const [m, k, d] of [[1, 1, 1], [2.01, .35, .6], [3.02, .14, .35]]) this.tone(f * m, f * m, T * d, g * k, { at }) }

  /** Short horn call before a rival King speaks. Each kingdom has its own. */
  private call(who: string) {
    switch (who) {
      case 'star': this.brass(440, 0, .2, .15, 2300); this.brass(659, .2, .75, .15, 2400); this.brass(440, .24, .7, .08, 1500); this.bell(1319, .9, .035, .22); break // high and clear, with a small bell
      case 'crescent': this.brass(220, 0, .34, .13, 1300, 1, 'square'); this.brass(233, .32, .2, .125, 1300, 1, 'square'); this.brass(220, .5, .75, .13, 1200, 1.06, 'square'); [0, .32, .5].forEach(t => this.tone(150, 75, .16, .3, { at: t })); break // reed horn that leans on the next note, with hand drum
      case 'bear': this.brass(98, 0, 1.35, .24, 1100, .82); this.brass(147, .5, .85, .18, 1100, .9); break // one deep bull horn
      case 'dragon': for (const [m, k] of [[1, .22], [1.47, .13], [2.09, .1], [2.76, .06]]) this.tone(104 * m, 102 * m, 1.6 / Math.sqrt(m), k, { atk: .02 }); this.hiss(900, 300, .7, .5, .1, 'bandpass', 0, .02); this.brass(131, .3, .95, .17, 1100); this.brass(196, .3, .95, .13, 1100); break // gong, then two low horns
      case 'phoenix': [220, 262, 330].forEach((f, i) => this.brass(f, i * .14, .15, .18, 1700)); this.brass(440, .42, .8, .16, 2100); this.brass(277, .46, .76, .1, 1500); break // climbs, and ends bright
      default: this.brass(294, 0, .19, .17, 1900); this.brass(294, .2, .12, .15, 1800); this.brass(440, .34, .85, .15, 2000); this.brass(294, .34, .85, .11, 1500); break // sun: proud and plain
    }
  }

  /** `v` is loudness from distance to the camera, 0 to 1. `who` is a kingdom id for 'rival' (or write 'rival:bear'), or an animal for 'slain'. `pan` is left to right, -1 to 1. */
  play(k: string, v = 1, who = '', pan = 0) {
    const c = this.ctx; if (!c || !k || !(v >= .04) || this.volume <= 0) return; if (c.state !== 'running') { if (k === 'click') this.early = k; return }
    const cut = k.indexOf(':'); if (cut > 0) { who = k.slice(cut + 1); k = k.slice(0, cut) } if (v > 1) v = 1
    // too soon after the last one: skip it, unless that one was far away and this one is close
    const n = c.currentTime, [gap, most, crowd, echo] = RULES[k] ?? [40, 3], was = this.last[k], wait = was ? n - was.t : 1e5; if (wait < gap / 1000 && !(crowd && v > was.v * 2 && wait > gap / 3000)) return
    // the end of a battle belongs to the win or lose tune: a King's horn does not blow over it
    const king = k === 'rival' || k === 'wave'; if (king && n - Math.max(this.last.win?.t ?? -9, this.last.lose?.t ?? -9) < 3) return; if (k === 'win' || k === 'lose') this.still('rival')
    this.sweep(n); let same = 0, all = 0; for (const q of this.voices) { if (q.k === k) same++; if (q.crowd) all++ } if (same >= most || crowd && all >= CROWD) return
    // each voice has its own way out, so the whole of it can be taken down when it ends
    const g = c.createGain(), nodes: AudioNode[] = [g]; let end: AudioNode = g; g.gain.value = (LIFT[k] ?? 1) * (crowd ? v / Math.sqrt(1 + same * .7) / Math.sqrt(1 + all * .06) : v)
    if (crowd && v < .7) { const b = c.createBiquadFilter(); b.type = 'lowpass'; b.frequency.value = 900 + 9000 * v; b.Q.value = .5; end = end.connect(b); nodes.push(b) } if (pan) { const p = c.createStereoPanner(); p.pan.value = Math.max(-.7, Math.min(.7, pan)); end = end.connect(p); nodes.push(p) } if (echo) { const e = c.createGain(); e.gain.value = echo; end.connect(e).connect(this.echo); nodes.push(e) }
    this.to = g; this.until = 0; this.make(k, who); if (!this.until) return; end.connect(this.fx); this.last[k] = { t: n, v }; this.voices.push({ k, end: this.until + .05, crowd: !!crowd, nodes })
    if (king || k === 'alarm' || k === 'horn') { const d = this.duck.gain; d.cancelScheduledValues(n); d.setTargetAtTime(.45, n, .06); d.setTargetAtTime(1, n + 1.3, .5) }
  }
  private sweep(n: number) { if (this.voices.some(q => q.end < n)) this.voices = this.voices.filter(q => { if (q.end >= n) return true; for (const x of q.nodes) x.disconnect(); return false }) }
  private make(k: string, who: string) {
    const r = .92 + Math.random() * .16, tri = 'triangle' as const
    switch (k) {
      case 'click': this.tone(420, 260, .08, .3, { type: tri }); break
      case 'order': this.tone(300, 390, .11, .3, { type: tri }); break
      case 'error': this.tone(247, 220, .12, .2, { type: tri }); this.tone(196, 165, .18, .22, { type: tri, at: .1 }); break
      case 'chop': this.hiss(1100 * r, 700, 1.6, .1, 1.1); this.tone(290 * r, 120, .1, .4, { type: tri }); break
      case 'hammer': this.tone(640 * r, 480, .09, .28, { type: tri }); this.tone(280 * r, 170, .08, .22); this.hiss(1700, 1300, 2, .05, .6); break
      case 'clash': this.tone(1240 * r, 1180, .22, .13, { type: tri }); this.tone(1990 * r, 1900, .16, .07); this.tone(2870 * r, 2750, .09, .03); this.hiss(2400, 1400, 1, .07, .4); this.tone(330 * r, 180, .06, .2); break
      case 'arrow': this.tone(330 * r, 170, .08, .2, { type: tri }); this.hiss(1300 * r, 2400, 1.6, .24, .4, 'bandpass', .01, .03); break
      case 'hit': this.hiss(1000 * r, 400, 1, .08, .8); this.tone(220 * r, 100, .1, .3); this.tone(390 * r, 350, .16, .1, { type: tri, at: .015 }); break // arrow or bolt going in, with a small quiver
      case 'sling': this.tone(190 * r, 80, .2, .3, { type: tri }); this.hiss(800, 460, 2, .14, .6); this.hiss(400, 1000, 1.2, .6, .6, 'bandpass', .05, .16); break // wooden arm, then a heavy whoosh
      case 'shot': this.hiss(3000 * r, 1500, .5, .1, 1.5, 'bandpass', 0, .001); this.hiss(1500, 600, .6, .32, .8, 'bandpass', .006); this.tone(340 * r, 120, .1, .42); break // musket: a dry crack
      case 'cannon': this.hiss(1100, 260, .5, .5, 1.2, 'bandpass', 0, .002); this.tone(190 * r, 62, .5, .42, { type: tri, atk: .004 }); this.tone(98 * r, 36, .8, .5, { atk: .006 }); this.hiss(420, 170, .5, 1.4, 1, 'bandpass', .07, .08); break // cannon: a deep boom that rolls away
      case 'blast': this.hiss(900, 240, .5, .5, 1.1, 'bandpass'); this.tone(150 * r, 48, .4, .4, { type: tri }); [.12, .2, .31].forEach(t => this.hiss(1100 * r + t * 900, 700, 1.5, .09, .3, 'bandpass', t + Math.random() * .04)); break // ball or stone landing, bits falling
      case 'collapse': this.hiss(700, 210, .5, 1.7, 1.4, 'bandpass', 0, .03); this.tone(84, 34, 1, .32, { atk: .02 }); [.08, .24, .37, .6, .85].forEach(t => { this.hiss(800 * r, 450, 1.4, .14, .7, 'bandpass', t + Math.random() * .06); this.tone(230 * r, 110, .1, .2, { type: tri, at: t }) }); break
      case 'timber': // the trunk creaks, comes down through the leaves, and lands
        [0, .09, .16, .21].forEach((t, i) => this.tone((250 + i * 45) * r, 200 + i * 40, .08, .16, { type: 'sawtooth', at: t, lp: 1100 })); this.hiss(900, 2300, .8, .6, .4, 'bandpass', .22, .3); this.tone(150 * r, 58, .35, .24, { type: tri, at: .64 }); this.hiss(700, 280, .6, .45, .5, 'bandpass', .63); this.hiss(1900, 1100, .8, .5, .22, 'bandpass', .68, .05); break
      case 'slain': // each animal has a short, soft voice; then the body goes down in the grass
        if (who === 'sheep') [0, .07, .14].forEach((t, i) => this.tone((430 - i * 25) * r, 395 - i * 25, .09, .13, { type: tri, at: t, atk: .015 })); else if (who === 'cow') this.tone(175 * r, 128, .5, .24, { type: 'sawtooth', atk: .07, lp: 520 }); else this.hiss(1000 * r, 520, 1.2, .2, .4, 'bandpass', 0, .02)
        this.tone(170, 70, .16, .24, { type: tri, at: .24 }); this.hiss(520, 240, .7, .2, .5, 'bandpass', .24); this.hiss(1700, 1000, .8, .4, .16, 'bandpass', .27, .04); break
      case 'die': this.tone(190 * r, 85, .15, .24, { type: tri }); this.hiss(560, 260, .7, .16, .5, 'bandpass'); this.hiss(1500 * r, 1100, 3, .14, .25, 'bandpass', .05); break // a soldier falls, with a little armour
      case 'dig': this.hiss(1300 * r, 500, .9, .13, .3, 'bandpass', 0, .02); this.tone(120, 70, .08, .16, { at: .03 }); break
      case 'place': this.tone(230, 95, .17, .42, { type: tri }); this.hiss(600, 250, .8, .1, .4, 'lowpass'); this.hiss(1300, 800, 1.5, .05, .16, 'bandpass', .1); this.tone(210, 120, .07, .14, { type: tri, at: .1 }); break
      case 'built': [0, .11].forEach(t => { this.tone(520, 420, .06, .1, { type: tri, at: t }); this.tone(220, 140, .08, .2, { at: t }) }); [392, 523, 659].forEach((f, i) => this.bell(f, .7, .1, .24 + i * .09)); break // two last taps, then the chime
      case 'ready': this.bell(523, .3, .1); this.bell(659, .4, .1, .08); break
      case 'tier': [262, 330, 392, 523, 659, 784].forEach((f, i) => this.bell(f, 1.1, .11, i * .11)); [262, 392].forEach(f => this.brass(f, .55, .8, .06, 1200)); break
      case 'alarm': [0, .28].forEach(t => { this.bell(587, .6, .17, t); this.tone(880, 860, .3, .05, { type: tri, at: t }) }); break
      case 'horn': [147, 220, 294].forEach((f, i) => this.brass(f, i * .07, 1.5 - i * .07, .13, 1400)); break
      case 'rival': case 'wave': this.call(who); break
      case 'win': [294, 370, 440, 587, 740].forEach((f, i) => this.bell(f, 1.6, .13, i * .16)); [294, 440, 587].forEach(f => this.brass(f, .64, 1.1, .05, 1500)); break
      case 'lose': [294, 277, 233, 175].forEach((f, i) => { this.tone(f, f * .98, 1.5, .16, { type: tri, at: i * .34, atk: .03 }); this.tone(f / 2, f * .49, 1.5, .1, { at: i * .34, atk: .03 }) }); break
    }
  }

  // ------------------------------------------------------------ rain
  private drops?: { g: GainNode; src: AudioBufferSourceNode[]; all: AudioNode[] }; private poured = 0
  /** How hard it rains, 0 to 1. Call a few times a second. At 0 the rain fades out and everything it used is let go. */
  pour(v: number) {
    const c = this.ctx; if (!c || v === this.poured || v > 0 && c.state !== 'running') return; const n = c.currentTime
    if (!v) { const q = this.drops; this.drops = undefined; this.poured = 0; if (!q) return; q.g.gain.cancelScheduledValues(n); q.g.gain.setTargetAtTime(0, n, .3); for (const s of q.src) s.stop(n + 2); q.src[0].onended = () => { for (const x of q.all) x.disconnect() }; return }
    if (!this.drops) { // a low, even rush, and a thin patter above it
      const g = c.createGain(); g.gain.value = 0; g.connect(this.master); const src: AudioBufferSourceNode[] = [], all: AudioNode[] = [g]
      for (const [type, f, vol, rate] of [['lowpass', 900, .05, .8], ['bandpass', 3800, .022, 1]] as const) { const s = c.createBufferSource(), b = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.noise; s.loop = true; s.playbackRate.value = rate; b.type = type; b.frequency.value = f; b.Q.value = .6; a.gain.value = vol; s.connect(b).connect(a).connect(g); s.start(); src.push(s); all.push(s, b, a) }
      this.drops = { g, src, all }
    }
    this.poured = v; this.drops.g.gain.cancelScheduledValues(n); this.drops.g.gain.setTargetAtTime(v, n, .6)
  }
  // ------------------------------------------------------------ water
  private water?: { g: GainNode; src: AudioScheduledSourceNode[]; all: AudioNode[]; low: number }; private wet = 0; private wetAt = -9
  /** How much of the picture is water, 0 to 1. Call a few times a second; it fades by itself when the calls stop. */
  shore(v: number) { this.wet = Math.max(0, Math.min(1, v)) || 0; this.wetAt = this.ctx?.currentTime ?? 0 }
  private lap(c: AudioContext) {
    const n = c.currentTime, v = this.volume > 0 && n - this.wetAt < 2 ? Math.sqrt(this.wet) : 0, w = this.water
    if (!w) {
      if (v < .1) return; const g = c.createGain(), src: AudioScheduledSourceNode[] = [], all: AudioNode[] = [g]; g.gain.value = 0; g.connect(this.master)
      for (const [f, q, k, beat, rate] of [[420, .5, .1, .13, .8], [1500, .7, .035, .21, 1]]) { const s = c.createBufferSource(), b = c.createBiquadFilter(), a = c.createGain(), o = c.createOscillator(), d = c.createGain(); s.buffer = this.noise; s.loop = true; s.playbackRate.value = rate; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; a.gain.value = k; o.frequency.value = beat; d.gain.value = k * .7; o.connect(d).connect(a.gain); s.connect(b).connect(a).connect(g); s.start(); o.start(); src.push(s, o); all.push(s, b, a, o, d) }
      this.water = { g, src, all, low: 0 }; g.gain.setTargetAtTime(v, n, .8); this.lapped = v; return
    }
    if (Math.abs(v - this.lapped) > .04 || !v && this.lapped) { w.g.gain.cancelScheduledValues(n); w.g.gain.setTargetAtTime(v, n, .8); this.lapped = v; w.low = n } if (!v && n - w.low > 6) { this.water = undefined; for (const s of w.src) s.stop(); for (const x of w.all) x.disconnect() }
  }
  private lapped = 0
  private dry() { const w = this.water, c = this.ctx; if (!w || !c) return; this.water = undefined; this.wet = 0; const n = c.currentTime; w.g.gain.cancelScheduledValues(n); w.g.gain.setTargetAtTime(0, n, .25); for (const s of w.src) s.stop(n + 2); w.src[0].onended = () => { for (const x of w.all) x.disconnect() } }

  private score?: Score
  /** Call every frame of a battle. */
  tick() { const c = this.ctx; if (!c || c.state !== 'running' || this.now === 'off') return; this.sweep(c.currentTime); this.lap(c); if (this.music <= 0) { this.score?.hush(); return } this.score ??= new Score(c, this.musIn); this.score.tick(this.now === 'war') }
}
/** Brings the music slider in line with the effects slider. Measured: at the first settings calm music sits about 3 dB under a big fight. */
const MUSIC = 1
