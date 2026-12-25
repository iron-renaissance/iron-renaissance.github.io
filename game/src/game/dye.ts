/** Kingdom colours. Everything is painted once in blue; here the blue cloth is dyed for the other kingdoms.
 *  Steel, skin, leather, wood, grey slate and shadows hold little or no blue, so they stay as they are.
 *  Two ways, same sums: `Vat` does whole pictures on the graphics card, `dyeCanvas` does one small canvas (for panels). */
import { Container, Geometry, GlProgram, Mesh, Rectangle, RenderTexture, Shader, Texture, UniformGroup } from 'pixi.js'
import type { Renderer as Gpu, TextureSource } from 'pixi.js'
import { kingdom, kingdomId } from './rivals.ts'

/** Hue in degrees, then how much stronger and lighter than the blue cloth it is, and a plain colour for signs and small maps. */
interface Dye { h: number; s: number; v: number; css: string }
const DYES: Record<string, Dye> = {
  sun: { h: 2, s: 1.28, v: 1.12, css: '#c22a22' },
  crescent: { h: 148, s: 1.08, v: .84, css: '#1f8a52' },
  bear: { h: 204, s: .5, v: 1.06, css: '#6f93b3' },
  dragon: { h: 27, s: 1.35, v: 1.42, css: '#e07a1c' },
  phoenix: { h: 279, s: .98, v: 1, css: '#7c38b4' },
  // spare colours, worn only when two sides would look alike
  ice: { h: 200, s: .26, v: 1.5, css: '#c4dbe8' },
  amber: { h: 44, s: 1.14, v: 1.6, css: '#f0bd2c' },
  sea: { h: 170, s: 1.05, v: 1.02, css: '#1f9c86' },
  gold: { h: 44, s: 1.08, v: 1.5, css: '#e3b233' },
  black: { h: 230, s: .16, v: .44, css: '#34343c' },
}
/** What one side wears: `id` names the dye ('star' is the undyed blue), `css` is its colour for the small map and signs. */
export interface Livery { id: string; css: string }
const wearing = (id: string): Livery => ({ id, css: DYES[id]?.css ?? '#2f63c8' })
/** Colours of both sides, yours first. Look-alikes are told apart: against Astravale, Norhald wears ice blue; against Solmere, Jinhai wears amber; a twin kingdom wears gold or black. */
export function liveries(s: { me?: string; rival?: string; mode?: string }): [Livery, Livery] {
  if (s.mode === 'Story') return [wearing('sea'), wearing('black')] // Arno, and the Greycloaks
  const me = kingdomId(s.me, 0), foe = kingdomId(s.rival, 1); if (me === foe) return [wearing(me), wearing(me === 'sun' || me === 'dragon' ? 'black' : 'gold')]
  const kit = (a: string, b: string) => wearing(a === 'bear' && b === 'star' ? 'ice' : a === 'dragon' && b === 'sun' ? 'amber' : a); return [kit(me, foe), kit(foe, me)]
}
export const cloth = (id: string) => DYES[id]?.css ?? (id === 'star' ? '#2f63c8' : `#${kingdom(id, 0).color.toString(16).padStart(6, '0')}`)

/** How blue a spot must be before it counts as cloth. People and machines have no slate, so faint blue counts; `roof` also takes in slate; `stage` is for building sites, whose bluish roofs are calmed to grey slate; `slate` is for stone castles, where only flags and banners are dyed.
 *  Numbers: where cloth starts and is certain, extra strength and lightness, and how far other blue is greyed. */
export type Care = 'cloth' | 'faint' | 'roof' | 'stage' | 'slate'
const EDGE: Record<Care, [number, number, number, number, number]> = { cloth: [.30, .46, 1, 1, 0], faint: [.15, .32, 1, 1, 0], roof: [.08, .20, 1.5, .86, 0], stage: [.43, .56, 1, 1, .7], slate: [.42, .54, 1, 1, 0] }
const pure = (h: number) => [0, 8, 4].map(n => { const k = (n + h / 30) % 12; return .5 - .5 * Math.max(-1, Math.min(k - 3, 9 - k, 1)) })
const step = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t) }

/** Dye a small canvas in place, for example a portrait drawn from the blue picture. `id` is a kingdom or a `Livery` id. Astravale is left alone. */
export function dyeCanvas(c: HTMLCanvasElement, id: string, care: Care = 'faint') {
  const q = DYES[id]; if (!q || !c.width || !c.height) return c; const g = c.getContext('2d', { willReadFrequently: true })!, m = g.getImageData(0, 0, c.width, c.height), d = m.data, H = pure(q.h), [lo, hi, es, ev, calm] = EDGE[care]
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], e = d[i + 1], b = d[i + 2]; if (b <= r || b < e || !d[i + 3]) continue; const lowest = Math.min(r, e), k = b - lowest, s = k / b; if (s <= (calm ? .08 : lo)) continue
    const hue = 240 + (r - e) / k * 60, blue = step(188, 202, hue) * (1 - step(238, 256, hue)), w = step(lo, hi, s) * blue; if (!blue) continue; const t = Math.min(1, s * q.s * es), v = b * q.v * ev, grey = r * .3 + e * .59 + b * .11, z = calm * blue * step(.08, .2, s) * (1 - w)
    for (let j = 0; j < 3; j++) d[i + j] += (Math.min(255, v * (1 - t * (1 - H[j]))) - d[i + j]) * w + (grey - d[i + j]) * z
  }
  g.putImageData(m, 0, 0); return c
}

const VERT = `#version 300 es
in vec2 aPosition; in vec2 aUV; out vec2 vUV; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix;
void main(){ vUV=aUV; gl_Position=vec4((uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix*vec3(aPosition,1.0)).xy,0.0,1.0); }`
const FRAG = `#version 300 es
precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D uPic; uniform vec3 uHue; uniform vec4 uMix; uniform float uCalm;
void main(){
  vec4 p=texture(uPic,vUV); if(p.a<.004){ o=p; return; } vec3 c=p.rgb/p.a; float lo=min(c.r,c.g), k=c.b-lo;
  if(c.b>c.r&&c.b>=c.g&&k>.004){ float s=k/c.b, h=240.0+(c.r-c.g)/k*60.0, b=smoothstep(188.0,202.0,h)*(1.0-smoothstep(238.0,256.0,h)), w=smoothstep(uMix.z,uMix.w,s)*b; vec3 g=vec3(dot(c,vec3(.30,.59,.11))); g=(g-c)*uCalm*b*smoothstep(.08,.20,s)*(1.0-w); c=g+mix(c,min(vec3(1.0),c.b*uMix.y*(1.0-min(1.0,s*uMix.x)*(1.0-uHue))),w); }
  o=vec4(c*p.a,p.a);
}`
const PAGE = 2048, GAP = 2
/** Dyes on the graphics card and keeps the results in shared sheets, each picture only when it is first needed. */
export class Vat {
  private geo = new Geometry({ attributes: { aPosition: new Float32Array(8), aUV: new Float32Array(8) }, indexBuffer: [0, 1, 2, 0, 2, 3] }); private u = new UniformGroup({ uHue: { value: new Float32Array(3), type: 'vec3<f32>' }, uMix: { value: new Float32Array(4), type: 'vec4<f32>' }, uCalm: { value: 0, type: 'f32' } })
  private mesh: Mesh<Geometry, Shader> | null = null; private box = new Container(); private pages: RenderTexture[] = []; private x = 0; private y = 0; private row = 0
  /** Pictures dyed, milliseconds spent and megabytes held, for the speed checks. */
  n = 0; ms = 0; worst = 0; mb = 0
  constructor(private gpu: Gpu) {}
  private run(src: TextureSource, f: { x: number; y: number; width: number; height: number }, to: RenderTexture, x: number, y: number, id: string, care: Care, clear: boolean) {
    const t0 = performance.now(), q = DYES[id], [lo, hi, es, ev, calm] = EDGE[care], w = f.width, h = f.height, a = f.x / src.width, b = f.y / src.height, c = (f.x + w) / src.width, d = (f.y + h) / src.height
    if (!this.mesh) { this.mesh = new Mesh({ geometry: this.geo, shader: new Shader({ glProgram: GlProgram.from({ vertex: VERT, fragment: FRAG, name: 'dye' }), resources: { uPic: src, uSampler: src.style, dyeUniforms: this.u } }) }); this.box.addChild(this.mesh) }
    const P = this.geo.getBuffer('aPosition'), U = this.geo.getBuffer('aUV'); P.data.set([x, y, x + w, y, x + w, y + h, x, y + h]); U.data.set([a, b, c, b, c, d, a, d]); P.update(); U.update()
    this.mesh.shader!.resources.uPic = src; this.mesh.shader!.resources.uSampler = src.style; this.u.uniforms.uHue = new Float32Array(pure(q.h)); this.u.uniforms.uMix = new Float32Array([q.s * es, q.v * ev, lo, hi]); this.u.uniforms.uCalm = calm; this.u.update()
    this.gpu.render({ container: this.box, target: to, clear, clearColor: [0, 0, 0, 0] }); this.mesh.shader!.resources.uPic = Texture.EMPTY.source; this.mesh.shader!.resources.uSampler = Texture.EMPTY.source.style; const t = performance.now() - t0; this.n++; this.ms += t; this.worst = Math.max(this.worst, t)
  }
  private sheet(w: number, h: number) { this.mb += w * h * 4 / 1e6; return RenderTexture.create({ width: w, height: h, resolution: 1, antialias: false }) }
  /** One picture out of a larger sheet. */
  frame(t: Texture, id: string, care: Care) {
    const w = Math.ceil(t.frame.width), h = Math.ceil(t.frame.height); if (w > PAGE || h > PAGE) return t; let fresh = false; if (this.x + w > PAGE) { this.x = 0; this.y += this.row + GAP; this.row = 0 } if (!this.pages.length || this.y + h > PAGE) { this.pages.push(this.sheet(PAGE, PAGE)); this.x = this.y = this.row = 0; fresh = true }
    const to = this.pages[this.pages.length - 1], x = this.x, y = this.y; this.run(t.source, t.frame, to, x, y, id, care, fresh); this.x += w + GAP; this.row = Math.max(this.row, h); return new Texture({ source: to.source, frame: new Rectangle(x, y, t.frame.width, t.frame.height) })
  }
  /** A whole sheet at once. Give it back with `drop`. */
  whole(t: Texture, id: string, care: Care) { const s = t.source, to = this.sheet(s.width, s.height); this.run(s, { x: 0, y: 0, width: s.width, height: s.height }, to, 0, 0, id, care, true); return to }
  drop(t: RenderTexture) { this.mb -= t.source.width * t.source.height * 4 / 1e6; t.destroy(true) }
  /** Give back every shared sheet, when a battle ends. */
  empty() { for (const p of this.pages) this.drop(p); this.pages = []; this.x = this.y = this.row = 0 }
}
