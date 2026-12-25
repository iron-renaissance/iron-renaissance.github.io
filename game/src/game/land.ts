/** Everything flat: the painted ground in pieces, living water, and the one shared earth that lies under a whole town. */
import { Assets, Container, Geometry, GlProgram, Mesh, Shader, Sprite, Texture, UniformGroup } from 'pixi.js'
import { BUILDS } from './data.ts'
import { N } from './path.ts'
import { FOG, isAngled } from './sim.ts'
import type { MapData, World } from './sim.ts'

export type GroundMap = MapData & { tiles: [string, number, number, number, number][]; px: [number, number]; sea?: boolean }
const PPM = 36, SIN = Math.sin(40 * Math.PI / 180), Q = Math.SQRT1_2
/** Pixi drops pictures a moment later. A battle opened again at once must wait for that, or it gets a picture that is about to vanish. */
const leaving = new Map<string, Promise<unknown>>()
const drop = (u: string) => { const p = Assets.unload(u).catch(() => {}).then(() => { if (leaving.get(u) === p) leaving.delete(u) }); leaving.set(u, p) }
/** A picture, asked for again when it fails or never comes, as happens when a laptop sleeps while a battle loads. */
export const picture = async (u: string): Promise<Texture> => { for (let n = 0; ; n++) { let bell = 0; try { return await Promise.race([Assets.load<Texture>(n ? `${u}?again=${Date.now()}` : u), new Promise<never>((_, no) => { bell = window.setTimeout(() => no(new Error(`${u} is late`)), 25_000) })]) } catch (e) { if (n > 3) throw e; await new Promise(r => setTimeout(r, 400 * (n + 1))) } finally { clearTimeout(bell) } } }
const fetchTile = async (u: string) => { await leaving.get(u); return picture(u) }

/** Ground pictures are fetched as the camera comes near them and dropped again when it has been away for a while. */
export class Ground {
  private t: { f: string; x: number; y: number; w: number; h: number; s: Sprite | null; busy: boolean; idle: number }[]; private dead = false; private map: GroundMap; private host: Container
  constructor(map: MapData, host: Container) { this.map = map as GroundMap; this.host = host; const k = PPM / map.ppm; this.t = this.map.tiles.map(([f, x, y, w, h]) => ({ f: `art/${f}`, x: (x - this.map.px[0] / 2) * k, y: (y - this.map.px[1] / 2) * k, w: w * k, h: h * k, s: null, busy: false, idle: 0 })) }
  /** A small blurred picture of the whole map sits underneath, so there is never a hole while a piece loads. */
  async start() { const t = await fetchTile(`art/under_${this.map.name}.webp`).catch(() => null); if (t && !this.dead) { const s = new Sprite(t); s.width = this.map.w * PPM; s.height = this.map.d * SIN * PPM; s.position.set(-s.width / 2, -s.height / 2); this.host.addChildAt(s, 0) } const [u, v] = this.map.bases[0], x = u * PPM, y = -v * SIN * PPM; await Promise.all(this.t.filter(q => q.x < x + 900 && q.x + q.w > x - 900 && q.y < y + 600 && q.y + q.h > y - 600).map(q => this.get(q))) }
  private async get(q: Ground['t'][number]) { if (q.s || q.busy) return; q.busy = true; const t = await fetchTile(q.f).catch(() => null); q.busy = false; if (!t) { console.warn(`Missing ground picture ${q.f}`); q.idle = -30; return } if (this.dead) return; const s = q.s = new Sprite(t); s.position.set(q.x, q.y); s.width = q.w + .6; s.height = q.h + .6; this.host.addChild(s) }
  frame(c: { x: number; y: number; z: number }, W: number, H: number, dt: number) {
    const w = W / c.z / 2, h = H / c.z / 2; for (const q of this.t) { const dx = Math.max(q.x - c.x - w, c.x - w - q.x - q.w, 0), dy = Math.max(q.y - c.y - h, c.y - h - q.y - q.h, 0), d = Math.max(dx, dy); if (q.idle < 0) { q.idle += dt; continue } if (d < 420) { q.idle = 0; if (!q.s) void this.get(q) } else if (q.s && (q.idle += dt) > 25) { q.s.destroy(); q.s = null; q.idle = 0; drop(q.f) } if (q.s) q.s.visible = d <= 0 }
  }
  get loaded() { return this.t.filter(q => q.s).length }
  free() { this.dead = true; for (const q of this.t) if (q.s) { q.s.destroy(); q.s = null; drop(q.f) } }
}

const VERT = `#version 300 es
in vec2 aPosition; in vec2 aUV; out vec2 vUV; out vec2 vP; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix;
void main(){ vUV=aUV; vP=aPosition/36.0; gl_Position=vec4((uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix*vec3(aPosition,1.0)).xy,0.0,1.0); }`
const NOISE = `float h2(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*7.13+p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return vn(p)*.55+vn(p*2.13+3.7)*.29+vn(p*4.31+9.1)*.16; }`
/** Sea, lakes and rivers. The picture underneath shows the dry bed; depth decides how much of it can still be seen. */
const WATER = `#version 300 es
precision highp float; in vec2 vUV; in vec2 vP; out vec4 o; uniform sampler2D uMask; uniform float uTime; uniform vec3 uDeep; uniform vec3 uShoal; uniform vec4 uDeck[2];
${NOISE}
// Wind waves: many small trains from slightly different quarters, sharp at the crest and flat in the trough. Returns height and slope.
vec3 waves(vec2 p,float t){ float w=1.0,f=.62,sp=1.05,sum=0.0,h=0.0,ang=.55; vec2 g=vec2(0.0),q=p;
  for(int i=0;i<13;i++){ vec2 d=vec2(cos(ang),sin(ang)); float x=dot(d,q)*f+t*sp, v=exp(sin(x)-1.0), dv=v*cos(x); q-=d*dv*w*.42/f; h+=v*w; g+=d*dv*w*f; sum+=w; w*=.80; f*=1.26; sp*=1.11; ang+=2.399*(i%3==0?1.0:.24)-float(i%2)*.9; }
  return vec3(h/sum,g/sum); }
void main(){
  float t=uTime; vec2 g=vec2(vP.x,vP.y/.643);
  vec2 wob=vec2(vn(g*.7+t*.30)-.5,vn(g*.7+17.0-t*.27)-.5)*.0010; vec4 m=texture(uMask,vUV+wob); float d=m.g*3.5-.5, far=m.r*24.0-6.0;
  // sandbanks get a ragged edge instead of the straight sides of the small depth picture
  d+=(fb(g*1.15)-.5)*.46*(1.0-smoothstep(.12,.55,abs(d-.10)))*smoothstep(-.3,.6,far);
  if(d<=-.06) discard;
  // the planks of a bridge stay dry; its rail and the boats under it show through the water
  float near=0.0; for(int i=0;i<2;i++){ vec4 k=uDeck[i]; float over=step(k.x,vUV.x)*step(vUV.x,k.z), high=k.w-k.y; if(over>.5&&vUV.y>k.y&&vUV.y<k.w) discard;
    near=max(near,over*max(smoothstep(k.y-high*.42,k.y-high*.30,vUV.y)*step(vUV.y,k.y),step(k.w,vUV.y)*(1.0-smoothstep(k.w+high*.55,k.w+high*1.0,vUV.y)))); }
  float deep=smoothstep(.30,1.15,d), open=smoothstep(1.0,15.0,far)*deep, calm=.45+.55*open, gust=fb(g*.030+vec2(t*.010,-t*.006)); vec2 drift=vec2(fb(g*.09)-.5,fb(g*.09+31.0)-.5)*5.0;
  vec3 wv=waves(g+drift,t); vec2 sl=wv.yz*calm*(.55+.75*gust); vec3 n=normalize(vec3(-sl.x*.62,-sl.y*.62,1.0)), V=vec3(0.0,.766,.643);
  // light lost with depth: red goes first, so shallows turn green before the deep turns blue
  float depth=max(d,0.0)*1.15+open*4.2; vec3 body=mix(uDeep,uShoal,exp(-depth*.62)); body*=.90+.22*gust; body+=uShoal*pow(wv.x,2.2)*.20*calm;
  vec3 R=reflect(-V,n); float up=clamp(R.z,0.0,1.0); vec3 sky=mix(vec3(.66,.74,.78),vec3(.25,.42,.56),smoothstep(.15,.95,up)); float fr=.035+.80*pow(1.0-clamp(dot(n,V),0.0,1.0),3.2); vec3 c=mix(body,sky,clamp(fr*1.55,0.0,.62));
  vec3 S=normalize(vec3(-.42,-.62,.66)); float gl=pow(max(dot(R,S),0.0),150.0); c+=vec3(1.0,.95,.84)*gl*.34*(.25+.75*open);
  // the last wave slides up the sand, leaves a broken line of foam and draws back
  vec2 fw=vec2(fb(g*.9+t*.05),fb(g*.9+23.0-t*.04))*1.6; float net=abs(vn(g*1.5+fw+vec2(t*.08,-t*.04))-.5)*.8+abs(fb(g*4.6-fw-vec2(t*.10,t*.06))-.5)*1.5, lace=(1.0-smoothstep(.04,.46,net))*(.55+.45*vn(g*13.0)), reach=(fb(g*.21)-.5)*2.4+sin(t*.55+fb(g*.11)*9.0)*.35;
  float line=smoothstep(.62,.0,abs(far-.75-reach*.45))*smoothstep(-.05,.05,d), wash=smoothstep(2.6,.3,far-reach*.6)*smoothstep(-.05,.04,d); float foam=clamp(line*(.35+.65*lace)+wash*lace*.42,0.0,1.0)*.80;
  float roll=smoothstep(.90,1.0,sin((far+reach)*.95+t*.50))*smoothstep(6.5,2.0,far)*smoothstep(1.2,2.4,far)*smoothstep(.42,.62,fb(g*.35+vec2(0.0,t*.03))); foam=max(foam,roll*(.25+.75*lace)*.55);
  foam=max(foam,smoothstep(.66,.82,wv.x)*smoothstep(.56,.74,gust)*lace*open*.24);
  float al=smoothstep(-.06,.12,d)*mix(.26,.97,1.0-exp(-max(d,0.0)*1.75-open*2.0)); c=mix(c,vec3(.86,.90,.89),foam); al=max(al,foam*.92*smoothstep(-.06,.02,d)); al*=1.0-.5*near;
  // where people can wade: stones on the bed, lying still, and threads of sunlight that drift over them
  float wade=(1.0-deep)*smoothstep(-.02,.10,d)*(1.0-near), thread=1.0-abs(fb(g*.85+vec2(t*.13,-t*.09)+wv.x*.7)-.5)*2.0; c+=vec3(1.0,.97,.84)*smoothstep(.80,1.0,thread)*smoothstep(.40,.70,vn(g*.55-vec2(t*.10,t*.05)))*wade*.13;
  vec2 q=g*1.3, id=floor(q); float pick=h2(id+4.7), size=.07+.20*pow(h2(id+21.3),2.0), turn=pick*37.0; vec2 st=fract(q)-.5-(vec2(h2(id+1.3),h2(id+8.9))-.5)*.44, sr=mat2(cos(turn),sin(turn),-sin(turn),cos(turn))*st*vec2(1.0,.72+.5*h2(id+30.1)); float e=length(sr)+(vn(g*6.0)-.5)*.05, stone=smoothstep(size,size-.05,e)*step(.55,h2(id+55.5))*smoothstep(.44,.60,fb(g*.21+40.0))*wade;
  vec3 rock=mix(vec3(.37,.355,.32),vec3(.56,.53,.47),h2(id+13.1))*(1.0+.55*clamp((-st.x*.6-st.y*.8)/size,-.8,.6)); stone*=.72; o=vec4(c*al+rock*stone*(1.0-al),al+stone*(1.0-al));
}`
const TINT: Record<string, [number[], number[]]> = { green: [[.068, .225, .330], [.250, .450, .430]], spring: [[.066, .235, .350], [.250, .460, .445]], coast: [[.052, .222, .365], [.235, .475, .470]], high: [[.068, .220, .350], [.240, .430, .460]] }
const quad = (w: number, h: number) => new Geometry({ attributes: { aPosition: [-w / 2, -h / 2, w / 2, -h / 2, w / 2, h / 2, -w / 2, h / 2], aUV: [0, 0, 1, 0, 1, 1, 0, 1] }, indexBuffer: [0, 1, 2, 0, 2, 3] })
/** The planks of the bridges that run across the map, two at most, each as a box in the picture. A bridge is a thin strip of ground with water on both sides. */
export const deck = (m: { grid: string[]; w: number; d: number }) => {
  const at = (u: number, v: number) => m.grid[Math.floor((u + v) * Math.SQRT1_2 + N / 2)]?.[Math.floor((u - v) * Math.SQRT1_2 + N / 2)], L: { a: number; b: number; lo: number; hi: number }[] = []
  for (let v = -m.d / 2; v < m.d / 2; v++) { let run = 0; for (let u = -m.w / 2; u <= m.w / 2; u++) if (at(u, v) === '.' && at(u, v - 5) === 'w' && at(u, v + 5) === 'w') { if (++run > 8) { let q = L.find(o => v - o.hi < 4); if (!q) L.push(q = { a: 1e9, b: -1e9, lo: v, hi: v }); q.a = Math.min(q.a, u - run); q.b = Math.max(q.b, u); q.hi = v } } else run = 0 }
  return new Float32Array([0, 1].flatMap(i => { const q = L[i]; return q ? [(q.a - 14) / m.w + .5, .5 - (q.hi + .65) / m.d, (q.b + 14) / m.w + .5, .5 - (q.lo + .1) / m.d] : [2, 2, 2, 2] }))
}
export class Water {
  constructor(public mesh: Mesh<Geometry, Shader>, private u: UniformGroup, private url: string) {}
  static async load(map: MapData) {
    const m = map as GroundMap; if (!m.sea) return null; const url = `art/water_${m.name}.webp`, t = await fetchTile(url).catch(() => null); if (!t) return null
    const [deep, shoal] = TINT[(m as unknown as { land: string }).land] ?? TINT.green, u = new UniformGroup({ uTime: { value: 0, type: 'f32' }, uDeep: { value: new Float32Array(deep), type: 'vec3<f32>' }, uShoal: { value: new Float32Array(shoal), type: 'vec3<f32>' }, uDeck: { value: deck(m), type: 'vec4<f32>', size: 2 } })
    return new Water(new Mesh({ geometry: quad(m.w * PPM, m.d * SIN * PPM), shader: new Shader({ glProgram: GlProgram.from({ vertex: VERT, fragment: WATER, name: 'water' }), resources: { uMask: t.source, uSampler: t.source.style, waterUniforms: u } }) }), u, url)
  }
  frame(time: number, _: World) { this.u.uniforms.uTime = time % 4000 }
  free() { const s = this.mesh.shader; this.mesh.destroy(); s?.destroy(); drop(this.url) }
}

/** Under every building the same earth is painted from one world-wide pattern, so neighbouring plots run together with no seam. */
const TOWN_V = `#version 300 es
in vec2 aPosition; in vec2 aUV; in vec4 aBox; in float aKind; out vec2 vL; out vec2 vP; out vec4 vB; out float vK; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix;
void main(){ vL=aUV; vB=aBox; vK=aKind; vP=aPosition; gl_Position=vec4((uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix*vec3(aPosition,1.0)).xy,0.0,1.0); }`
const TOWN_F = `#version 300 es
precision highp float; in vec2 vL; in vec2 vP; in vec4 vB; in float vK; out vec4 o; uniform sampler2D uDirt; uniform sampler2D uStone; uniform sampler2D uMask; uniform vec2 uSize;
${NOISE}
void main(){
  vec2 g=vec2(vP.x,vP.y/.643)/36.0; float r=(fb(g*.55)-.5)*2.6+(fb(g*2.3)-.5)*.9; vec2 q=abs(vL)-vB.xy+1.0; float d=length(max(q,0.0))+min(max(q.x,q.y),0.0)-1.0+r;
  float a=smoothstep(.9,-.7,d); if(a<.01) discard; vec4 m=texture(uMask,vP/uSize+.5); a*=1.0-smoothstep(.02,.10,m.g-.10);
  vec3 dirt=texture(uDirt,vP/682.67).rgb, st=texture(uStone,vP/682.67).rgb; float k=vK*smoothstep(-.6,-1.7,d+(fb(g*1.1+8.0)-.5)*1.6); vec3 c=mix(dirt,st,k); c*=.94+.12*fb(g*.2); a*=mix(.90,1.0,k); o=vec4(c*a,a);
}`
const PAVED = new Set(['tc', 'market', 'hospital', 'academy', 'cathedral', 'guildhall', 'guardhq', 'keep', 'hillcastle', 'residence', 'quarters', 'university', 'observatory', 'fountain'])
export class Town {
  private sig = ''; constructor(public mesh: Mesh<Geometry, Shader>, private urls: string[]) {}
  static async load(map: MapData) {
    const m = map as GroundMap, urls = ['art/g_dirt.webp', 'art/g_cobble.webp'], [a, b] = await Promise.all(urls.map(fetchTile)); for (const t of [a, b]) { t.source.style.addressMode = 'repeat'; t.source.autoGenerateMipmaps = true }
    const w = m.sea ? await fetchTile(`art/water_${m.name}.webp`).catch(() => Texture.EMPTY) : Texture.EMPTY, u = new UniformGroup({ uSize: { value: new Float32Array([m.w * PPM, m.d * SIN * PPM]), type: 'vec2<f32>' } })
    return new Town(new Mesh({ geometry: Town.shape([]), shader: new Shader({ glProgram: GlProgram.from({ vertex: TOWN_V, fragment: TOWN_F, name: 'town' }), resources: { uDirt: a.source, uStone: b.source, uMask: w.source, townUniforms: u } }) }), urls)
  }
  private static shape(list: { x: number; y: number; w: number; d: number; k: number }[]) {
    const P: number[] = [], L: number[] = [], B: number[] = [], K: number[] = [], I: number[] = []; if (!list.length) list = [{ x: 9999, y: 0, w: .1, d: .1, k: 0 }]
    list.forEach((b, i) => { const W = b.w / 2 + 3, D = b.d / 2 + 3; for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const x = b.x + sx * W, y = b.y + sy * D; P.push((x + y) * Q * PPM, -(y - x) * Q * SIN * PPM); L.push(sx * W, sy * D); B.push(b.w / 2, b.d / 2, 0, 0); K.push(b.k) } I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3) })
    return new Geometry({ attributes: { aPosition: { buffer: new Float32Array(P), format: 'float32x2' }, aUV: { buffer: new Float32Array(L), format: 'float32x2' }, aBox: { buffer: new Float32Array(B), format: 'float32x4' }, aKind: { buffer: new Float32Array(K), format: 'float32' } }, indexBuffer: new Uint32Array(I) })
  }
  sync(W: World, _: (id: number) => boolean) {
    const on = W.s.blds.filter(b => !isAngled(b.t) && b.t !== 'dock' && b.t !== 'treehouse' && W.aware(b, 0) && (!b.ruin || W.s.time - b.ruin < 58)), sig = on.map(b => b.id + '.' + (b.tier ?? 0)).join(); if (sig === this.sig) return; this.sig = sig; const old = this.mesh.geometry
    const T = W.s.teams; this.mesh.geometry = Town.shape(on.map(b => { const m = b.t === 'farm' ? -.6 : BUILDS[b.t].cat === 'defence' ? .7 : b.t === 'tc' ? 2.4 : 1.5; return { x: b.x, y: b.y - (b.t === 'farm' ? 0 : .4), w: b.w + m * 2, d: b.d + m * 2, k: PAVED.has(b.t) && (b.t !== 'tc' || (b.tier ?? 1) > 1) ? T[b.team].tier > 1 ? 1 : .0 : 0 } })); old.destroy()
  }
  free() { const s = this.mesh.shader; this.mesh.destroy(); s?.destroy(); this.sig = '' ; void this.urls; void FOG }
}
